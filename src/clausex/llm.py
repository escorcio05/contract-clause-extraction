"""Multi-provider LLM client (Google Gemini + Anthropic Claude) with disk cache, validation retry, backoff, and cost logs."""

from __future__ import annotations

import hashlib
import json
import random
import threading
import time
import uuid
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Generic, TypeVar

import anthropic
import httpx
from google import genai
from google.genai import errors as genai_errors
from google.genai import types as genai_types
from pydantic import BaseModel, ValidationError

from clausex.config import (
    CACHE_DIR,
    LOGS_DIR,
    ModelSpec,
    get_anthropic_api_key,
    get_gemini_api_key,
    resolve_model,
    use_vertexai_express,
)

T = TypeVar("T", bound=BaseModel)


@dataclass
class LLMCallResult(Generic[T]):
    """Outcome of a single structured LLM invocation (including failures and cache metadata)."""

    parsed: T | None
    raw_output: dict[str, Any] | str | None
    model_id: str
    input_tokens: int
    output_tokens: int
    latency_ms: float
    cost_usd: float
    cached: bool
    schema_failed: bool
    validation_retries: int
    error: str | None = None
    cache_key: str = ""


class DiskCache:
    """Deterministic SHA-256 JSON disk cache so repeated evaluations cost $0."""

    def __init__(self, cache_dir: Path | None = None) -> None:
        self.cache_dir = Path(cache_dir) if cache_dir is not None else CACHE_DIR
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def make_key(payload: dict[str, Any]) -> str:
        serialized = json.dumps(payload, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    def _path(self, key: str) -> Path:
        return self.cache_dir / key[:2] / f"{key}.json"

    def get(self, key: str) -> dict[str, Any] | None:
        path = self._path(key)
        if not path.exists():
            return None
        with path.open("r", encoding="utf-8") as fh:
            return json.load(fh)

    def set(self, key: str, value: dict[str, Any]) -> None:
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(f"{path.stem}.{uuid.uuid4().hex[:8]}.tmp")
        with tmp.open("w", encoding="utf-8") as fh:
            json.dump(value, fh, indent=2, ensure_ascii=False)
        tmp.replace(path)


def _clone_json_schema(schema: dict[str, Any]) -> dict[str, Any]:
    return json.loads(json.dumps(schema))


def _parse_json_text(raw_text: str) -> dict[str, Any] | str | None:
    text = raw_text.strip()
    if not text:
        return None
    if text.startswith("```"):
        lines = text.splitlines()
        if len(lines) >= 2 and lines[-1].strip().startswith("```"):
            text = "\n".join(lines[1:-1]).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


class LLMClient:
    """Multi-provider structured extraction client supporting Google Gemini and Anthropic Claude."""

    def __init__(
        self,
        cache_dir: Path | None = None,
        log_path: Path | None = None,
        use_cache: bool = True,
        max_rate_limit_retries: int = 5,
        base_backoff_s: float = 2.0,
        request_timeout_s: float = 90.0,
        max_tokens: int = 8192,
        temperature: float = 0.0,
        api_key: str | None = None,
        client: Any | None = None,
        gemini_client: Any | None = None,
    ) -> None:
        self.cache = DiskCache(cache_dir) if use_cache else None
        self.use_cache = use_cache
        self.log_path = Path(log_path) if log_path is not None else LOGS_DIR / "llm_calls.jsonl"
        self.max_rate_limit_retries = max_rate_limit_retries
        self.base_backoff_s = base_backoff_s
        self.request_timeout_s = request_timeout_s
        self.max_tokens = max_tokens
        self.temperature = temperature
        self._api_key = api_key
        self._anthropic_client = client
        self._gemini_client = gemini_client
        self._log_lock = threading.Lock()
        self._client_lock = threading.Lock()

    def _get_anthropic_client(self) -> anthropic.Anthropic:
        with self._client_lock:
            if self._anthropic_client is None:
                key = self._api_key or get_anthropic_api_key()
                self._anthropic_client = anthropic.Anthropic(
                    api_key=key,
                    timeout=self.request_timeout_s,
                )
            return self._anthropic_client

    def _get_gemini_client(self) -> genai.Client:
        with self._client_lock:
            if self._gemini_client is None:
                key = self._api_key or get_gemini_api_key()
                self._gemini_client = genai.Client(
                    api_key=key,
                    vertexai=use_vertexai_express(),
                    http_options=genai_types.HttpOptions(
                        timeout=int(self.request_timeout_s * 1000)
                    ),
                )
            return self._gemini_client

    def _append_log(self, entry: dict[str, Any]) -> None:
        with self._log_lock:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.log_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def _invoke_with_backoff(self, fn: Any) -> Any:
        """Execute an LLM API call with exponential backoff + jitter on transient/rate-limit errors."""
        last_exc: Exception | None = None
        for attempt in range(self.max_rate_limit_retries + 1):
            try:
                return fn()
            except (
                anthropic.RateLimitError,
                anthropic.APIConnectionError,
                anthropic.APITimeoutError,
                anthropic.InternalServerError,
            ) as exc:
                last_exc = exc
                if attempt >= self.max_rate_limit_retries:
                    raise
                sleep_s = min(60.0, self.base_backoff_s * (2**attempt) + random.uniform(0.0, 1.0))
                time.sleep(sleep_s)
            except anthropic.APIStatusError as exc:
                last_exc = exc
                if (
                    exc.status_code in (429, 500, 502, 503, 529)
                    and attempt < self.max_rate_limit_retries
                ):
                    sleep_s = min(60.0, self.base_backoff_s * (2**attempt) + random.uniform(0.0, 1.0))
                    time.sleep(sleep_s)
                else:
                    raise
            except genai_errors.APIError as exc:
                last_exc = exc
                code = getattr(exc, "code", None)
                msg = str(exc)
                # Fail fast on 24h daily quota exhaustion instead of sleeping repeatedly
                if code == 429 and ("PerDay" in msg or "requests per day" in msg.lower()):
                    raise
                if code in (429, 500, 502, 503, 504) and attempt < self.max_rate_limit_retries:
                    sleep_s = min(30.0, self.base_backoff_s * (2**attempt) + random.uniform(0.5, 1.5))
                    time.sleep(sleep_s)
                else:
                    raise
            except (httpx.TimeoutException, httpx.TransportError, TimeoutError, ConnectionError, OSError) as exc:
                last_exc = exc
                if attempt >= self.max_rate_limit_retries:
                    raise
                sleep_s = min(20.0, self.base_backoff_s * (2**attempt) + random.uniform(0.3, 1.0))
                time.sleep(sleep_s)
            except Exception as exc:
                # Handle httpx2 / httpcore2 transient socket resets & timeouts used by google-genai
                mod = type(exc).__module__
                if (mod.startswith("httpx") or mod.startswith("httpcore")) and attempt < self.max_rate_limit_retries:
                    last_exc = exc
                    sleep_s = min(20.0, self.base_backoff_s * (2**attempt) + random.uniform(0.3, 1.0))
                    time.sleep(sleep_s)
                else:
                    raise
        assert last_exc is not None
        raise last_exc

    def _raw_anthropic_request(
        self,
        spec: ModelSpec,
        system: str,
        messages: list[dict[str, Any]],
        schema_cls: type[T],
    ) -> tuple[dict[str, Any] | str | None, int, int]:
        """Call Anthropic Claude via tool use (forced where supported, auto otherwise)."""
        client = self._get_anthropic_client()
        tool_name = f"submit_{schema_cls.__name__.lower()}"
        json_schema = _clone_json_schema(schema_cls.model_json_schema())

        if spec.supports_forced_tool_choice:
            response = self._invoke_with_backoff(
                lambda: client.messages.create(
                    model=spec.model_id,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                    system=system,
                    messages=messages,
                    tools=[
                        {
                            "name": tool_name,
                            "description": (
                                f"Submit the structured {schema_cls.__name__} JSON extraction result."
                            ),
                            "input_schema": json_schema,
                        }
                    ],
                    tool_choice={"type": "tool", "name": tool_name},
                )
            )
            payload = self._extract_payload_from_anthropic_response(response, tool_name)
        else:
            try:
                response = self._invoke_with_backoff(
                    lambda: client.messages.create(
                        model=spec.model_id,
                        max_tokens=self.max_tokens,
                        temperature=self.temperature,
                        system=(
                            f"{system}\n\nYou MUST return ONLY a valid JSON object conforming to "
                            f"the `{tool_name}` tool schema by calling `{tool_name}`."
                        ),
                        messages=messages,
                        tools=[
                            {
                                "name": tool_name,
                                "description": (
                                    f"Submit the structured {schema_cls.__name__} JSON extraction result."
                                ),
                                "input_schema": json_schema,
                            }
                        ],
                        tool_choice={"type": "auto"},
                    )
                )
                payload = self._extract_payload_from_anthropic_response(response, tool_name)
            except anthropic.BadRequestError:
                response = self._invoke_with_backoff(
                    lambda: client.messages.create(
                        model=spec.model_id,
                        max_tokens=self.max_tokens,
                        temperature=self.temperature,
                        system=(
                            f"{system}\n\nRespond ONLY with raw JSON matching this schema:\n"
                            f"{json.dumps(json_schema)}"
                        ),
                        messages=messages,
                    )
                )
                payload = self._extract_payload_from_anthropic_response(response, tool_name)

        usage = getattr(response, "usage", None)
        input_tokens = int(getattr(usage, "input_tokens", 0) or 0)
        output_tokens = int(getattr(usage, "output_tokens", 0) or 0)
        return payload, input_tokens, output_tokens

    def _raw_gemini_request(
        self,
        spec: ModelSpec,
        system: str,
        messages: list[dict[str, Any]],
        schema_cls: type[T],
    ) -> tuple[dict[str, Any] | str | None, int, int]:
        """Call Google Gemini with native JSON schema constrained decoding (`response_json_schema`)."""
        client = self._get_gemini_client()
        json_schema = _clone_json_schema(schema_cls.model_json_schema())

        contents = [
            genai_types.Content(
                role="model" if m["role"] == "assistant" else "user",
                parts=[genai_types.Part.from_text(text=str(m["content"]))],
            )
            for m in messages
        ]

        config = genai_types.GenerateContentConfig(
            system_instruction=system,
            response_mime_type="application/json",
            response_json_schema=json_schema,
            temperature=self.temperature,
            max_output_tokens=self.max_tokens,
        )

        response = self._invoke_with_backoff(
            lambda: client.models.generate_content(
                model=spec.model_id,
                contents=contents,
                config=config,
            )
        )

        raw_text = getattr(response, "text", None) or ""
        payload = _parse_json_text(raw_text)

        usage = getattr(response, "usage_metadata", None)
        input_tokens = int(getattr(usage, "prompt_token_count", 0) or 0)
        cand_tokens = int(getattr(usage, "candidates_token_count", 0) or 0)
        thought_tokens = int(getattr(usage, "thoughts_token_count", 0) or 0)
        # Billed output tokens on Gemini include thinking tokens
        output_tokens = cand_tokens + thought_tokens
        return payload, input_tokens, output_tokens

    def _raw_structured_request(
        self,
        spec: ModelSpec,
        system: str,
        messages: list[dict[str, Any]],
        schema_cls: type[T],
    ) -> tuple[dict[str, Any] | str | None, int, int]:
        if spec.provider == "gemini":
            return self._raw_gemini_request(spec, system, messages, schema_cls)
        return self._raw_anthropic_request(spec, system, messages, schema_cls)

    @staticmethod
    def _extract_payload_from_anthropic_response(
        response: Any, tool_name: str
    ) -> dict[str, Any] | str | None:
        content = getattr(response, "content", []) or []
        for block in content:
            if getattr(block, "type", None) == "tool_use" and (
                getattr(block, "name", None) == tool_name or not tool_name
            ):
                return getattr(block, "input", None)
        text_parts = [
            getattr(block, "text", "")
            for block in content
            if getattr(block, "type", None) == "text"
        ]
        return _parse_json_text("\n".join(text_parts))

    def call_model(
        self,
        model: str,
        system: str,
        user: str,
        schema: type[T],
        prompt_version: str = "v1",
        defense_level: str = "d2",
        metadata: dict[str, Any] | None = None,
    ) -> LLMCallResult[T]:
        """Invoke an LLM with disk caching, Pydantic validation, and one error-guided retry.

        If Pydantic validation still fails after one retry, returns `schema_failed=True`
        instead of raising so evaluation metrics accurately capture schema failure rates.
        """
        spec = resolve_model(model)
        cache_key = DiskCache.make_key(
            {
                "provider": spec.provider,
                "model_id": spec.model_id,
                "prompt_version": prompt_version,
                "defense_level": defense_level,
                "schema": schema.__name__,
                "schema_json": schema.model_json_schema(),
                "system": system,
                "user": user,
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
            }
        )

        if self.cache is not None:
            hit = self.cache.get(cache_key)
            if hit is not None:
                parsed_obj: T | None = None
                schema_failed = bool(hit.get("schema_failed", False))
                if not schema_failed and hit.get("parsed") is not None:
                    try:
                        parsed_obj = schema.model_validate(hit["parsed"])
                    except ValidationError:
                        schema_failed = True
                return LLMCallResult(
                    parsed=parsed_obj,
                    raw_output=hit.get("raw_output"),
                    model_id=spec.model_id,
                    input_tokens=int(hit.get("input_tokens", 0)),
                    output_tokens=int(hit.get("output_tokens", 0)),
                    latency_ms=float(hit.get("latency_ms", 0.0)),
                    cost_usd=float(hit.get("cost_usd", 0.0)),
                    cached=True,
                    schema_failed=schema_failed,
                    validation_retries=int(hit.get("validation_retries", 0)),
                    error=hit.get("error"),
                    cache_key=cache_key,
                )

        t0 = time.perf_counter()
        total_in = 0
        total_out = 0
        validation_retries = 0
        parsed_obj = None
        last_error: str | None = None
        last_raw: dict[str, Any] | str | None = None

        messages: list[dict[str, Any]] = [{"role": "user", "content": user}]

        for attempt in range(2):  # 1 initial call + max 1 validation retry
            raw_payload, in_tok, out_tok = self._raw_structured_request(
                spec=spec,
                system=system,
                messages=messages,
                schema_cls=schema,
            )
            total_in += in_tok
            total_out += out_tok
            last_raw = raw_payload

            try:
                if not isinstance(raw_payload, dict):
                    raise ValueError(
                        f"Expected JSON object matching {schema.__name__}, got {type(raw_payload).__name__}"
                    )
                parsed_obj = schema.model_validate(raw_payload)
                last_error = None
                break
            except (ValidationError, ValueError) as exc:
                last_error = str(exc)
                if attempt == 0:
                    validation_retries = 1
                    messages = [
                        {"role": "user", "content": user},
                        {
                            "role": "assistant",
                            "content": json.dumps(raw_payload, ensure_ascii=False)
                            if isinstance(raw_payload, dict)
                            else str(raw_payload),
                        },
                        {
                            "role": "user",
                            "content": (
                                "Your previous output failed Pydantic schema validation with this error:\n"
                                f"{last_error}\n\n"
                                "Fix the JSON so it strictly satisfies the schema (for example, ensure "
                                "quotes=[] whenever present=False and quotes is non-empty whenever present=True) "
                                "and resubmit now."
                            ),
                        },
                    ]

        latency_ms = (time.perf_counter() - t0) * 1000.0
        cost_usd = spec.estimate_cost_usd(total_in, total_out)
        schema_failed = parsed_obj is None

        result = LLMCallResult(
            parsed=parsed_obj,
            raw_output=last_raw,
            model_id=spec.model_id,
            input_tokens=total_in,
            output_tokens=total_out,
            latency_ms=round(latency_ms, 2),
            cost_usd=round(cost_usd, 8),
            cached=False,
            schema_failed=schema_failed,
            validation_retries=validation_retries,
            error=last_error,
            cache_key=cache_key,
        )

        record_to_cache = {
            "parsed": parsed_obj.model_dump() if parsed_obj is not None else None,
            "raw_output": last_raw,
            "model_id": spec.model_id,
            "input_tokens": total_in,
            "output_tokens": total_out,
            "latency_ms": result.latency_ms,
            "cost_usd": result.cost_usd,
            "schema_failed": schema_failed,
            "validation_retries": validation_retries,
            "error": last_error,
            "prompt_version": prompt_version,
            "defense_level": defense_level,
        }
        if self.cache is not None:
            self.cache.set(cache_key, record_to_cache)

        log_entry = {
            "timestamp_utc": datetime.now(UTC).isoformat(),
            **{k: v for k, v in asdict(result).items() if k not in ("parsed", "raw_output")},
            "provider": spec.provider,
            "prompt_version": prompt_version,
            "defense_level": defense_level,
            "metadata": metadata or {},
        }
        self._append_log(log_entry)
        return result
