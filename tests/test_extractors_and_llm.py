"""Unit tests for keyword baseline, BM25 chunking, full/per-category extractors, and LLMClient caching/retries."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from clausex.config import CATEGORIES
from clausex.extractors.baseline_keywords import BaselineKeywordsExtractor
from clausex.extractors.chunked_bm25 import (
    ChunkedBM25Extractor,
    chunk_contract,
    retrieve_top_chunks_bm25,
)
from clausex.extractors.full_context import FullContextExtractor
from clausex.extractors.per_category import PerCategoryExtractor
from clausex.llm import LLMClient
from clausex.schema import ContractExtraction


@dataclass
class _FakeUsage:
    input_tokens: int = 1200
    output_tokens: int = 250


@dataclass
class _FakeToolBlock:
    type: str = "tool_use"
    name: str = "submit_contractextraction"
    input: dict[str, Any] | None = None


@dataclass
class _FakeResponse:
    content: list[Any]
    usage: _FakeUsage


class _ScriptedAnthropicClient:
    """Offline fake Anthropic client returning scripted payloads without network calls."""

    def __init__(self, payloads: list[dict[str, Any]], tool_name: str = "submit_contractextraction") -> None:
        self.payloads = list(payloads)
        self.tool_name = tool_name
        self.calls = 0
        self.messages = self

    def create(self, **kwargs: Any) -> _FakeResponse:
        idx = min(self.calls, len(self.payloads) - 1)
        self.calls += 1
        return _FakeResponse(
            content=[_FakeToolBlock(name=self.tool_name, input=self.payloads[idx])],
            usage=_FakeUsage(input_tokens=1000, output_tokens=200),
        )


SAMPLE_TEXT = (
    "DISTRIBUTOR AGREEMENT. The initial term shall expire on December 31, 2027. "
    "This Agreement shall automatically renew for successive one-year renewal terms. "
    "Either party may terminate this Agreement without cause upon 30 days prior written notice. "
    "Neither party may assign this Agreement without the prior written consent of the other party. "
    "In no event shall aggregate liability exceed $100,000. "
    "Nothing in this Agreement shall limit liability for gross negligence or indemnification. "
    "Distributor is appointed as exclusive distributor in the Territory. "
    "Distributor shall not compete directly or indirectly during the Term. "
    "A Change of Control shall be deemed an assignment requiring consent. "
    "This Agreement shall be governed by the laws of the State of New York."
)


def test_baseline_keywords_extracts_literal_quotes() -> None:
    ext = BaselineKeywordsExtractor()
    run = ext.extract(SAMPLE_TEXT, contract_id="sample")
    assert run.extraction is not None
    assert run.cost_usd == 0.0
    by_cat = run.extraction.by_category()
    assert by_cat["Governing Law"].present is True
    assert by_cat["Anti-Assignment"].present is True
    assert by_cat["Cap On Liability"].present is True
    assert by_cat["Termination For Convenience"].present is True
    assert by_cat["Change Of Control"].present is True


def test_chunk_contract_and_bm25_retrieval() -> None:
    filler = " ".join(["standard commercial terms and definitions"] * 600)
    long_doc = f"{filler}\n\nThis Agreement shall be governed by the laws of Delaware.\n\n{filler}"
    chunks = chunk_contract(long_doc, chunk_words=500, overlap_words=100)
    assert len(chunks) >= 3
    selected = retrieve_top_chunks_bm25(chunks, categories=["Governing Law"], top_k_per_category=1)
    combined = "\n".join(c.text for c in selected)
    assert "governed by the laws of Delaware" in combined


def test_llm_client_validation_retry_and_disk_cache(tmp_path: Path) -> None:
    invalid_payload = {
        "results": [
            # Invalid: present=True with empty quotes!
            {"category": "Governing Law", "present": True, "quotes": [], "confidence": "high"}
        ]
    }
    valid_payload = {
        "results": [
            {
                "category": "Governing Law",
                "present": True,
                "quotes": ["This Agreement shall be governed by the laws of the State of New York."],
                "confidence": "high",
            }
        ]
    }
    fake_api = _ScriptedAnthropicClient([invalid_payload, valid_payload])
    llm = LLMClient(
        cache_dir=tmp_path / "cache",
        log_path=tmp_path / "logs" / "calls.jsonl",
        client=fake_api,
    )

    # First call: fails validation once, retries once, succeeds!
    r1 = llm.call_model(
        model="haiku",
        system="sys",
        user="user",
        schema=ContractExtraction,
        prompt_version="v2",
    )
    assert r1.schema_failed is False
    assert r1.validation_retries == 1
    assert r1.cached is False
    assert fake_api.calls == 2
    assert (tmp_path / "logs" / "calls.jsonl").exists()

    # Second identical call: served from disk cache with ZERO additional API calls!
    r2 = llm.call_model(
        model="haiku",
        system="sys",
        user="user",
        schema=ContractExtraction,
        prompt_version="v2",
    )
    assert r2.cached is True
    assert r2.parsed == r1.parsed
    assert fake_api.calls == 2


def test_llm_client_records_double_schema_failure(tmp_path: Path) -> None:
    bad = {"results": [{"category": "Governing Law", "present": False, "quotes": ["oops"], "confidence": "low"}]}
    fake_api = _ScriptedAnthropicClient([bad, bad])
    llm = LLMClient(cache_dir=tmp_path / "cache", log_path=tmp_path / "log.jsonl", client=fake_api)

    res = llm.call_model(model="haiku", system="s", user="u", schema=ContractExtraction)
    assert res.schema_failed is True
    assert res.parsed is None
    assert res.validation_retries == 1


def test_full_context_skips_too_long_and_filters_hallucinations(tmp_path: Path) -> None:
    payload = {
        "results": [
            {
                "category": "Governing Law",
                "present": True,
                "quotes": [
                    "This Agreement shall be governed by the laws of the State of New York.",
                    "Fabricated quote not in contract.",
                ],
                "confidence": "high",
            }
        ]
    }
    fake_api = _ScriptedAnthropicClient([payload])
    llm = LLMClient(cache_dir=tmp_path / "cache", log_path=tmp_path / "log.jsonl", client=fake_api)

    ext = FullContextExtractor(model="haiku", post_hoc_verify=True, llm_client=llm)
    run = ext.extract(SAMPLE_TEXT, contract_id="doc1")
    assert run.extraction is not None
    by_cat = run.extraction.by_category()
    assert len(by_cat) == len(CATEGORIES)
    assert by_cat["Governing Law"].quotes == [
        "This Agreement shall be governed by the laws of the State of New York."
    ]
    assert run.extra.get("post_hoc_dropped_quotes") == 1

    # Context overflow skip check
    tiny_ext = FullContextExtractor(model="haiku", max_input_tokens=10, llm_client=llm)
    skipped = tiny_ext.extract(SAMPLE_TEXT, contract_id="huge")
    assert skipped.skipped_too_long is True
    assert skipped.extraction is None


def test_chunked_bm25_and_per_category_extractors_offline(tmp_path: Path) -> None:
    # Chunked BM25
    payload = {
        "results": [
            {
                "category": "Governing Law",
                "present": True,
                "quotes": ["This Agreement shall be governed by the laws of the State of New York."],
                "confidence": "high",
            }
        ]
    }
    llm_bm25 = LLMClient(
        cache_dir=tmp_path / "c1",
        log_path=tmp_path / "l1.jsonl",
        client=_ScriptedAnthropicClient([payload]),
    )
    bm25_ext = ChunkedBM25Extractor(model="haiku", llm_client=llm_bm25)
    run = bm25_ext.extract(SAMPLE_TEXT, contract_id="doc_bm25")
    assert run.extraction is not None
    assert run.extraction.by_category()["Governing Law"].present is True

    # Per-category extractor (single category subset)
    single_payload = {
        "result": {
            "category": "Governing Law",
            "present": True,
            "quotes": ["This Agreement shall be governed by the laws of the State of New York."],
            "confidence": "high",
        }
    }
    llm_pc = LLMClient(
        cache_dir=tmp_path / "c2",
        log_path=tmp_path / "l2.jsonl",
        client=_ScriptedAnthropicClient(
            [single_payload], tool_name="submit_singlecategoryextraction"
        ),
    )
    pc_ext = PerCategoryExtractor(model="haiku", use_bm25=True, llm_client=llm_pc)
    pc_run = pc_ext.extract(SAMPLE_TEXT, contract_id="doc_pc", categories=["Governing Law"])
    assert pc_run.extraction is not None
    assert pc_run.extraction.by_category()["Governing Law"].present is True


def test_llm_client_gemini_provider_offline(tmp_path: Path) -> None:
    import json

    @dataclass
    class _FakeGeminiUsage:
        prompt_token_count: int = 900
        candidates_token_count: int = 120
        thoughts_token_count: int = 30

    @dataclass
    class _FakeGeminiResponse:
        text: str
        usage_metadata: _FakeGeminiUsage

    class _FakeGeminiClient:
        def __init__(self) -> None:
            self.calls = 0
            self.models = self

        def generate_content(self, **kwargs: Any) -> _FakeGeminiResponse:
            self.calls += 1
            payload = {
                "results": [
                    {
                        "category": "Governing Law",
                        "present": True,
                        "quotes": ["This Agreement shall be governed by the laws of the State of New York."],
                        "confidence": "high",
                    }
                ]
            }
            return _FakeGeminiResponse(
                text=json.dumps(payload),
                usage_metadata=_FakeGeminiUsage(),
            )

    fake_gem = _FakeGeminiClient()
    llm = LLMClient(
        cache_dir=tmp_path / "gem_cache",
        log_path=tmp_path / "gem_log.jsonl",
        gemini_client=fake_gem,
    )
    r1 = llm.call_model(
        model="gemini-flash-lite",
        system="sys",
        user="user",
        schema=ContractExtraction,
        prompt_version="v2",
    )
    assert r1.schema_failed is False
    assert r1.input_tokens == 900
    assert r1.output_tokens == 150  # 120 candidates + 30 thoughts
    assert r1.cost_usd > 0
    assert fake_gem.calls == 1

    # Cache hit on 2nd call
    r2 = llm.call_model(
        model="gemini-flash-lite",
        system="sys",
        user="user",
        schema=ContractExtraction,
        prompt_version="v2",
    )
    assert r2.cached is True
    assert fake_gem.calls == 1
