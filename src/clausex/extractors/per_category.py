"""Per-category LLM extractor (Experiment D: single call vs one call per category).

Issues one focused LLM call per category (optionally paired with BM25 chunk retrieval
for long contracts) so we can measure whether decomposing the extraction into separate
prompts improves recall/precision enough to justify the higher token cost and latency.
"""

from __future__ import annotations

from clausex.config import CATEGORIES, resolve_model
from clausex.extractors import ExtractionRun
from clausex.extractors.chunked_bm25 import chunk_contract, retrieve_top_chunks_bm25
from clausex.llm import LLMClient
from clausex.prompts import DEFAULT_PROMPT_VERSION, build_extraction_prompt
from clausex.schema import ClauseResult, ContractExtraction, SingleCategoryExtraction
from clausex.verify import filter_unverified_quotes


class PerCategoryExtractor:
    """Run one dedicated LLM call per clause category and assemble a ContractExtraction."""

    def __init__(
        self,
        model: str = "haiku",
        prompt_version: str = DEFAULT_PROMPT_VERSION,
        defense_level: str = "d2",
        post_hoc_verify: bool = False,
        use_bm25: bool = False,
        top_k: int = 3,
        llm_client: LLMClient | None = None,
    ) -> None:
        self.spec = resolve_model(model)
        self.model = self.spec.alias
        self.prompt_version = prompt_version
        self.defense_level = defense_level
        self.post_hoc_verify = post_hoc_verify
        self.use_bm25 = use_bm25
        self.top_k = top_k
        self.llm_client = llm_client or LLMClient()
        mode_tag = "bm25" if use_bm25 else "full"
        self.name = f"per_category_{mode_tag}_{self.model}_{self.prompt_version}"

    def extract(
        self,
        contract_text: str,
        contract_id: str = "inline",
        categories: tuple[str, ...] | list[str] | None = None,
    ) -> ExtractionRun:
        target_cats = tuple(categories) if categories is not None else CATEGORIES
        chunks = chunk_contract(contract_text) if self.use_bm25 else []

        total_in = 0
        total_out = 0
        total_latency = 0.0
        total_cost = 0.0
        any_schema_failed = False
        all_cached = True
        errors: list[str] = []
        assembled: list[ClauseResult] = []

        for cat in target_cats:
            if self.use_bm25 and chunks:
                selected = retrieve_top_chunks_bm25(
                    chunks, categories=[cat], top_k_per_category=self.top_k, max_total_chunks=self.top_k + 1
                )
                doc_text = "\n\n[... EXCERPT BREAK ...]\n\n".join(c.text for c in selected)
            else:
                doc_text = contract_text

            bundle = build_extraction_prompt(
                contract_text=doc_text,
                categories=[cat],
                version=self.prompt_version,
                defense_level=self.defense_level,
                single_category=True,
            )

            res = self.llm_client.call_model(
                model=self.spec.model_id,
                system=bundle.system,
                user=bundle.user,
                schema=SingleCategoryExtraction,
                prompt_version=bundle.version,
                defense_level=bundle.defense_level,
                metadata={
                    "extractor": "per_category",
                    "contract_id": contract_id,
                    "category": cat,
                },
            )

            total_in += res.input_tokens
            total_out += res.output_tokens
            total_latency += res.latency_ms
            total_cost += res.cost_usd
            all_cached = all_cached and res.cached

            if res.schema_failed or res.parsed is None:
                any_schema_failed = True
                if res.error:
                    errors.append(f"{cat}: {res.error}")
                assembled.append(
                    ClauseResult(
                        category=cat,  # type: ignore[arg-type]
                        present=False,
                        quotes=[],
                        confidence="low",
                    )
                )
            else:
                assembled.append(res.parsed.result)

        extraction = ContractExtraction(results=assembled)
        extra: dict[str, object] = {"calls": len(target_cats)}
        if self.post_hoc_verify:
            extraction, report = filter_unverified_quotes(extraction, contract_text)
            extra["post_hoc_dropped_quotes"] = report.hallucinated_quotes

        return ExtractionRun(
            contract_id=contract_id,
            extraction=extraction if not any_schema_failed else extraction,
            input_tokens=total_in,
            output_tokens=total_out,
            latency_ms=round(total_latency, 2),
            cost_usd=round(total_cost, 8),
            schema_failed=any_schema_failed,
            skipped_too_long=False,
            cached=all_cached,
            error="; ".join(errors) if errors else None,
            extra=extra,
        )
