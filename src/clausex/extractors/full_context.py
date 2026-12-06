"""Full-context single-call LLM extractor.

Passes the entire contract (framed with explicit delimiters) to Claude and extracts
all target categories in a single structured call. Explicitly checks context-window
headroom and records contracts exceeding the configured token ceiling as skipped.
"""

from __future__ import annotations

from clausex.config import CATEGORIES, resolve_model
from clausex.extractors import ExtractionRun
from clausex.llm import LLMClient
from clausex.prompts import DEFAULT_PROMPT_VERSION, build_extraction_prompt
from clausex.schema import ClauseResult, ContractExtraction
from clausex.verify import filter_unverified_quotes


def _ensure_all_categories(
    extraction: ContractExtraction,
    categories: tuple[str, ...] | list[str],
) -> ContractExtraction:
    """Guarantee every requested category has an entry (missing ones default to absent)."""
    by_cat = extraction.by_category()
    ordered: list[ClauseResult] = []
    for cat in categories:
        if cat in by_cat:
            ordered.append(by_cat[cat])
        else:
            ordered.append(
                ClauseResult(
                    category=cat,  # type: ignore[arg-type]
                    present=False,
                    quotes=[],
                    confidence="low",
                )
            )
    return ContractExtraction(results=ordered)


class FullContextExtractor:
    """Extract all clause categories in a single full-document LLM call."""

    def __init__(
        self,
        model: str = "haiku",
        prompt_version: str = DEFAULT_PROMPT_VERSION,
        defense_level: str = "d2",
        post_hoc_verify: bool = False,
        strip_sec_noise: bool = False,
        max_input_tokens: int | None = None,
        llm_client: LLMClient | None = None,
    ) -> None:
        self.spec = resolve_model(model)
        self.model = self.spec.alias
        self.prompt_version = prompt_version
        self.defense_level = defense_level
        self.post_hoc_verify = post_hoc_verify
        self.strip_sec_noise = strip_sec_noise
        # Leave headroom for system prompt + output tokens
        self.max_input_tokens = max_input_tokens or int(self.spec.context_window_tokens * 0.85)
        self.llm_client = llm_client or LLMClient()
        self.name = f"full_context_{self.model}_{self.prompt_version}"

    def extract(
        self,
        contract_text: str,
        contract_id: str = "inline",
        categories: tuple[str, ...] | list[str] | None = None,
    ) -> ExtractionRun:
        target_cats = tuple(categories) if categories is not None else CATEGORIES
        approx_tokens = max(1, round(len(contract_text) / 4))
        if approx_tokens > self.max_input_tokens:
            return ExtractionRun(
                contract_id=contract_id,
                extraction=None,
                skipped_too_long=True,
                error=(
                    f"Contract approx {approx_tokens:,} tokens exceeds max_input_tokens "
                    f"({self.max_input_tokens:,}); use chunked_bm25 extractor."
                ),
            )

        bundle = build_extraction_prompt(
            contract_text=contract_text,
            categories=target_cats,
            version=self.prompt_version,
            defense_level=self.defense_level,
            single_category=False,
        )

        res = self.llm_client.call_model(
            model=self.spec.model_id,
            system=bundle.system,
            user=bundle.user,
            schema=ContractExtraction,
            prompt_version=bundle.version,
            defense_level=bundle.defense_level,
            metadata={"extractor": "full_context", "contract_id": contract_id},
        )

        extraction = res.parsed
        extra: dict[str, object] = {}
        if extraction is not None:
            extraction = _ensure_all_categories(extraction, target_cats)
            if self.post_hoc_verify:
                extraction, report = filter_unverified_quotes(
                    extraction, contract_text, strip_sec_noise=self.strip_sec_noise
                )
                extra["post_hoc_dropped_quotes"] = report.hallucinated_quotes

        return ExtractionRun(
            contract_id=contract_id,
            extraction=extraction,
            input_tokens=res.input_tokens,
            output_tokens=res.output_tokens,
            latency_ms=res.latency_ms,
            cost_usd=res.cost_usd,
            schema_failed=res.schema_failed,
            skipped_too_long=False,
            cached=res.cached,
            error=res.error,
            extra=extra,
        )
