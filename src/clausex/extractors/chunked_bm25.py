"""Chunked BM25 retrieval + LLM extractor (Experiment C).

Splits long contracts into overlapping token-bounded chunks (~1,200 words / ~1,600 tokens),
uses zero-cost lexical retrieval (`rank-bm25`, no embeddings required) with domain-tailored
queries per category to select top-k relevant chunks, deduplicates and merges them in
document order, and sends only the condensed evidence window to Claude.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from rank_bm25 import BM25Okapi

from clausex.config import CATEGORIES, resolve_model
from clausex.extractors import ExtractionRun
from clausex.extractors.full_context import _ensure_all_categories
from clausex.llm import LLMClient
from clausex.prompts import DEFAULT_PROMPT_VERSION, build_extraction_prompt
from clausex.schema import ContractExtraction
from clausex.verify import filter_unverified_quotes

_TOKEN_RE = re.compile(r"[a-z0-9]+")

# Lexical queries per category tuned to legal phrasing for BM25 recall
CATEGORY_BM25_QUERIES: dict[str, str] = {
    "Governing Law": "governed by construed accordance laws state jurisdiction venue conflict of laws",
    "Expiration Date": "initial term expire expiration date remain in effect period years months anniversary",
    "Anti-Assignment": "assign assignment transfer delegate prior written consent successors assigns binding",
    "Cap On Liability": "limitation of liability aggregate maximum liability shall not exceed fees paid damages cap",
    "Termination For Convenience": "terminate termination without cause convenience any reason at will prior written notice",
    "Exclusivity": "exclusive exclusivity sole distributor reseller license territory supplier compete",
    "Renewal Term": "renew renewal automatically renew successive periods extension term notice",
    "Change Of Control": "change of control merger consolidation acquisition voting stock substantially all assets ownership",
    "Non-Compete": "non compete non-compete competition competing business covenant not to compete directly indirectly",
    "Uncapped Liability": "unlimited uncapped liability limitation shall not apply carve out indemnification confidentiality gross negligence willful misconduct",
}


@dataclass(frozen=True)
class TextChunk:
    """An overlapping slice of a contract preserving original character offsets."""

    index: int
    start_word: int
    end_word: int
    text: str


def tokenize_for_bm25(text: str) -> list[str]:
    """Lowercase alphanumeric tokenizer for BM25 indexing and querying."""
    return _TOKEN_RE.findall(text.lower())


def chunk_contract(
    text: str,
    chunk_words: int = 1200,
    overlap_words: int = 200,
) -> list[TextChunk]:
    """Split contract text into overlapping word-window chunks (~1.5K tokens each).

    Preserves original exact wording by slicing via word-boundary character spans so
    verbatim quotes extracted from chunks still match the full contract literally.
    """
    if overlap_words >= chunk_words:
        raise ValueError("overlap_words must be strictly smaller than chunk_words")

    word_matches = list(re.finditer(r"\S+", text))
    if not word_matches:
        return []

    total_words = len(word_matches)
    if total_words <= chunk_words:
        return [TextChunk(index=0, start_word=0, end_word=total_words, text=text)]

    step = chunk_words - overlap_words
    chunks: list[TextChunk] = []
    start = 0
    idx = 0
    while start < total_words:
        end = min(start + chunk_words, total_words)
        char_start = word_matches[start].start()
        char_end = word_matches[end - 1].end()
        chunks.append(
            TextChunk(
                index=idx,
                start_word=start,
                end_word=end,
                text=text[char_start:char_end],
            )
        )
        if end >= total_words:
            break
        start += step
        idx += 1

    return chunks


def retrieve_top_chunks_bm25(
    chunks: list[TextChunk],
    categories: tuple[str, ...] | list[str] = CATEGORIES,
    top_k_per_category: int = 2,
    max_total_chunks: int = 12,
) -> list[TextChunk]:
    """Retrieve top-k chunks per category via BM25, deduplicated and sorted in document order."""
    if not chunks:
        return []
    if len(chunks) <= top_k_per_category:
        return list(chunks)

    tokenized_corpus = [tokenize_for_bm25(c.text) for c in chunks]
    bm25 = BM25Okapi(tokenized_corpus)

    best_score_by_idx: dict[int, float] = {}
    selected_indices: set[int] = set()

    for cat in categories:
        query_str = CATEGORY_BM25_QUERIES.get(cat, cat)
        scores = bm25.get_scores(tokenize_for_bm25(query_str))
        ranked = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)
        for chunk_idx in ranked[:top_k_per_category]:
            selected_indices.add(chunk_idx)
            score = float(scores[chunk_idx])
            if chunk_idx not in best_score_by_idx or score > best_score_by_idx[chunk_idx]:
                best_score_by_idx[chunk_idx] = score

    # Always include chunk 0 (preamble / parties / term / effective date often live at top)
    selected_indices.add(0)

    if len(selected_indices) > max_total_chunks:
        ranked_selected = sorted(
            selected_indices,
            key=lambda i: (i == 0, best_score_by_idx.get(i, 0.0)),
            reverse=True,
        )
        selected_indices = set(ranked_selected[:max_total_chunks])

    return [chunks[i] for i in sorted(selected_indices)]


class ChunkedBM25Extractor:
    """Retrieve relevant contract chunks with BM25, then extract all categories in one LLM call."""

    def __init__(
        self,
        model: str = "haiku",
        prompt_version: str = DEFAULT_PROMPT_VERSION,
        defense_level: str = "d2",
        post_hoc_verify: bool = False,
        strip_sec_noise: bool = False,
        chunk_words: int = 1200,
        overlap_words: int = 200,
        top_k_per_category: int = 2,
        max_total_chunks: int = 10,
        llm_client: LLMClient | None = None,
    ) -> None:
        self.spec = resolve_model(model)
        self.model = self.spec.alias
        self.prompt_version = prompt_version
        self.defense_level = defense_level
        self.post_hoc_verify = post_hoc_verify
        self.strip_sec_noise = strip_sec_noise
        self.chunk_words = chunk_words
        self.overlap_words = overlap_words
        self.top_k_per_category = top_k_per_category
        self.max_total_chunks = max_total_chunks
        self.llm_client = llm_client or LLMClient()
        self.name = f"chunked_bm25_{self.model}_{self.prompt_version}"

    def extract(
        self,
        contract_text: str,
        contract_id: str = "inline",
        categories: tuple[str, ...] | list[str] | None = None,
    ) -> ExtractionRun:
        target_cats = tuple(categories) if categories is not None else CATEGORIES
        chunks = chunk_contract(
            contract_text,
            chunk_words=self.chunk_words,
            overlap_words=self.overlap_words,
        )
        selected = retrieve_top_chunks_bm25(
            chunks,
            categories=target_cats,
            top_k_per_category=self.top_k_per_category,
            max_total_chunks=self.max_total_chunks,
        )

        # Stitch selected chunks with explicit excerpt markers while preserving verbatim chunk text
        condensed_text = "\n\n[... EXCERPT BREAK ...]\n\n".join(c.text for c in selected)
        compression_ratio = (
            round(len(condensed_text) / len(contract_text), 3) if contract_text else 1.0
        )

        bundle = build_extraction_prompt(
            contract_text=condensed_text,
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
            metadata={
                "extractor": "chunked_bm25",
                "contract_id": contract_id,
                "chunks_total": len(chunks),
                "chunks_selected": len(selected),
            },
        )

        extraction = res.parsed
        extra: dict[str, object] = {
            "chunks_total": len(chunks),
            "chunks_selected": len(selected),
            "compression_ratio": compression_ratio,
        }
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
