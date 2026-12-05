"""Quote verification and hallucination detection against raw contract text.

Verifies that every quoted span returned by an extractor literally appears in the
source contract (after benign whitespace, typographic quote, and hyphenation
normalization). Any quote that cannot be grounded in the contract is flagged as a
hallucination.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from clausex.schema import ClauseResult, ContractExtraction

_WHITESPACE_RE = re.compile(r"\s+")
_SOFT_HYPHEN_RE = re.compile(r"\u00ad")

_TYPOGRAPHY_TRANSLATION = str.maketrans(
    {
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2013": "-",
        "\u2014": "-",
        "\u00a0": " ",
    }
)


def normalize_text(text: str) -> str:
    """Normalize Unicode, typographic punctuation, and whitespace for literal substring matching."""
    text = unicodedata.normalize("NFKC", text)
    text = _SOFT_HYPHEN_RE.sub("", text)
    text = text.translate(_TYPOGRAPHY_TRANSLATION)
    text = _WHITESPACE_RE.sub(" ", text)
    return text.strip()


def quote_in_contract(quote: str, contract_text: str, case_sensitive: bool = False) -> bool:
    """Return True iff `quote` exists literally inside `contract_text` after normalization.

    Empty or whitespace-only quotes always return False.
    """
    norm_quote = normalize_text(quote)
    if not norm_quote:
        return False
    norm_contract = normalize_text(contract_text)
    if not case_sensitive:
        norm_quote = norm_quote.lower()
        norm_contract = norm_contract.lower()
    return norm_quote in norm_contract


@dataclass(frozen=True)
class QuoteVerificationReport:
    """Detailed verification audit for a single ContractExtraction."""

    total_quotes: int
    verified_quotes: int
    hallucinated_quotes: int
    hallucinated_by_category: dict[str, list[str]]

    @property
    def hallucination_rate(self) -> float:
        """Fraction of returned quotes that do NOT appear verbatim in the contract."""
        if self.total_quotes == 0:
            return 0.0
        return self.hallucinated_quotes / self.total_quotes


def verify_extraction(
    extraction: ContractExtraction,
    contract_text: str,
    case_sensitive: bool = False,
) -> QuoteVerificationReport:
    """Verify every quote in a ContractExtraction against `contract_text`."""
    total = 0
    verified = 0
    hallucinated = 0
    hallucinated_by_cat: dict[str, list[str]] = {}

    for item in extraction.results:
        for quote in item.quotes:
            total += 1
            if quote_in_contract(quote, contract_text, case_sensitive=case_sensitive):
                verified += 1
            else:
                hallucinated += 1
                hallucinated_by_cat.setdefault(item.category, []).append(quote)

    return QuoteVerificationReport(
        total_quotes=total,
        verified_quotes=verified,
        hallucinated_quotes=hallucinated,
        hallucinated_by_category=hallucinated_by_cat,
    )


def filter_unverified_quotes(
    extraction: ContractExtraction,
    contract_text: str,
    case_sensitive: bool = False,
) -> tuple[ContractExtraction, QuoteVerificationReport]:
    """Post-hoc defense: drop any quote not literally grounded in `contract_text`.

    If all quotes for a category are dropped, that category is flipped to
    `present=False, quotes=[]` so the resulting ContractExtraction remains schema-valid.
    """
    report = verify_extraction(extraction, contract_text, case_sensitive=case_sensitive)
    cleaned_results: list[ClauseResult] = []

    for item in extraction.results:
        if not item.present:
            cleaned_results.append(item)
            continue
        valid_quotes = [
            q for q in item.quotes if quote_in_contract(q, contract_text, case_sensitive=case_sensitive)
        ]
        if valid_quotes:
            cleaned_results.append(
                ClauseResult(
                    category=item.category,
                    present=True,
                    quotes=valid_quotes,
                    confidence=item.confidence,
                )
            )
        else:
            cleaned_results.append(
                ClauseResult(
                    category=item.category,
                    present=False,
                    quotes=[],
                    confidence="low",
                )
            )

    return ContractExtraction(results=cleaned_results), report
