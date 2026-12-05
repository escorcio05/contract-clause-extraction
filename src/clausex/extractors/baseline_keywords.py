"""Non-LLM keyword/regex baseline extractor.

Serves as the transparent lower-bound ("floor") benchmark: an LLM pipeline must beat
this zero-cost, sub-millisecond baseline by a wide margin to justify its inference cost.
"""

from __future__ import annotations

import re
import time

from clausex.config import CATEGORIES
from clausex.extractors import ExtractionRun
from clausex.schema import ClauseResult, ContractExtraction

# Sentence splitter suitable for legal prose (avoids splitting on common abbreviations)
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.;!?])\s+(?=[A-Z0-9(\"])|\n{2,}")

# Hand-crafted regex patterns per category (tuned purely from domain knowledge, never on test)
KEYWORD_PATTERNS: dict[str, list[re.Pattern[str]]] = {
    "Governing Law": [
        re.compile(r"\bgoverned\s+by\s+(?:and\s+construed\s+in\s+accordance\s+with\s+)?the\s+laws?\s+of\b", re.I),
        re.compile(r"\bconstrued\s+in\s+accordance\s+with\s+the\s+laws?\s+of\b", re.I),
        re.compile(r"\bchoice\s+of\s+law\b", re.I),
    ],
    "Expiration Date": [
        re.compile(r"\bshall\s+(?:expire|terminate|end|remain\s+in\s+(?:full\s+force\s+and\s+)?effect)\b.{0,80}\b(?:year|month|day|20\d{2}|19\d{2}|anniversary)\b", re.I),
        re.compile(r"\binitial\s+term\b.{0,80}\b(?:year|month|day|expir)\b", re.I),
        re.compile(r"\bexpir(?:e|es|ing|ation)\s+(?:date|on)\b", re.I),
    ],
    "Anti-Assignment": [
        re.compile(r"\b(?:may|shall)\s+not\s+(?:assign|transfer|delegate)\b", re.I),
        re.compile(r"\bwithout\s+the\s+prior\s+written\s+consent\b.{0,60}\bassign", re.I),
        re.compile(r"\bassign(?:ment)?\b.{0,60}\bprior\s+written\s+consent\b", re.I),
    ],
    "Cap On Liability": [
        re.compile(r"\b(?:aggregate|total|maximum|cumulative)\s+liability\b.{0,80}\b(?:exceed|limited\s+to|cap)\b", re.I),
        re.compile(r"\bin\s+no\s+event\s+shall\b.{0,80}\bliability\s+exceed\b", re.I),
        re.compile(r"\bliability\s+(?:under\s+this\s+agreement\s+)?shall\s+not\s+exceed\b", re.I),
    ],
    "Termination For Convenience": [
        re.compile(r"\bterminat(?:e|ion)\b.{0,60}\b(?:without\s+cause|for\s+convenience|for\s+any\s+reason|at\s+will|with\s+or\s+without\s+cause)\b", re.I),
        re.compile(r"\b(?:without\s+cause|for\s+convenience)\b.{0,50}\bterminat(?:e|ion)\b", re.I),
    ],
    "Exclusivity": [
        re.compile(r"\bexclusive\s+(?:distributor|reseller|license|right|supplier|partner|territory|agent)\b", re.I),
        re.compile(r"\bsole\s+and\s+exclusive\b", re.I),
        re.compile(r"\bexclusively\s+(?:purchase|supply|distribute|market|sell)\b", re.I),
    ],
    "Renewal Term": [
        re.compile(r"\bautomatically\s+renew(?:ed|s|al)?\b", re.I),
        re.compile(r"\bsuccessive\b.{0,40}\brenewal\b", re.I),
        re.compile(r"\brenewal\s+term(?:s)?\b", re.I),
    ],
    "Change Of Control": [
        re.compile(r"\bchange\s+(?:of|in)\s+control\b", re.I),
        re.compile(r"\bmerger,\s*consolidation\b.{0,80}\b(?:assets|voting|control|terminat|assign)\b", re.I),
    ],
    "Non-Compete": [
        re.compile(r"\bnon[-\s]?compet(?:e|ition)\b", re.I),
        re.compile(r"\bshall\s+not\s+(?:directly\s+or\s+indirectly\s+)?compet(?:e|ing)\b", re.I),
        re.compile(r"\bcovenant\s+not\s+to\s+compete\b", re.I),
    ],
    "Uncapped Liability": [
        re.compile(r"\bunlimited\s+liability\b", re.I),
        re.compile(r"\buncapped\s+liability\b", re.I),
        re.compile(r"\blimitation(?:s)?\s+of\s+liability\b.{0,80}\bshall\s+not\s+apply\b", re.I),
        re.compile(r"\bnothing\s+in\s+this\s+(?:section|agreement)\s+shall\s+limit\b.{0,60}\bliability\b", re.I),
    ],
}


def _split_sentences(text: str) -> list[str]:
    """Split contract text into clean, bounded candidate sentences."""
    raw_chunks = _SENTENCE_SPLIT_RE.split(text)
    sentences: list[str] = []
    for chunk in raw_chunks:
        cleaned = chunk.strip()
        if len(cleaned) >= 15:
            sentences.append(cleaned)
    return sentences


class BaselineKeywordsExtractor:
    """Zero-cost regex/keyword baseline extractor returning literal contract sentences."""

    name = "baseline_keywords"

    def __init__(self, max_quotes_per_category: int = 2) -> None:
        self.max_quotes_per_category = max_quotes_per_category

    def extract(
        self,
        contract_text: str,
        contract_id: str = "inline",
        categories: tuple[str, ...] | list[str] | None = None,
    ) -> ExtractionRun:
        t0 = time.perf_counter()
        target_cats = tuple(categories) if categories is not None else CATEGORIES
        sentences = _split_sentences(contract_text)

        results: list[ClauseResult] = []
        for cat in target_cats:
            patterns = KEYWORD_PATTERNS.get(cat, [])
            matched_quotes: list[str] = []
            for sent in sentences:
                if any(pat.search(sent) for pat in patterns):
                    # Clip overly long unsegmented blocks to keep spans focused
                    quote = sent[:900].strip() if len(sent) > 900 else sent
                    if quote and quote not in matched_quotes:
                        matched_quotes.append(quote)
                    if len(matched_quotes) >= self.max_quotes_per_category:
                        break

            if matched_quotes:
                results.append(
                    ClauseResult(
                        category=cat,  # type: ignore[arg-type]
                        present=True,
                        quotes=matched_quotes,
                        confidence="medium",
                    )
                )
            else:
                results.append(
                    ClauseResult(
                        category=cat,  # type: ignore[arg-type]
                        present=False,
                        quotes=[],
                        confidence="low",
                    )
                )

        latency_ms = (time.perf_counter() - t0) * 1000.0
        return ExtractionRun(
            contract_id=contract_id,
            extraction=ContractExtraction(results=results),
            input_tokens=0,
            output_tokens=0,
            latency_ms=round(latency_ms, 2),
            cost_usd=0.0,
            schema_failed=False,
            skipped_too_long=False,
            cached=False,
        )
