"""Unit tests for quote verification and hallucination detection."""

from __future__ import annotations

from clausex.schema import ClauseResult, ContractExtraction
from clausex.verify import (
    filter_unverified_quotes,
    normalize_text,
    quote_in_contract,
    verify_extraction,
)

SAMPLE_CONTRACT = (
    "SECTION 12. GOVERNING LAW.\n"
    "This   Agreement\tshall be governed by and construed\n"
    "in accordance with the laws of the State of New York,\n"
    "without regard to its “conflict of laws” principles.\n\n"
    "SECTION 13. LIMITATION OF LIABILITY.\n"
    "In no event shall Licensor’s aggregate liability exceed $50,000 —\n"
    "except for willful\u00ad misconduct."
)


def test_quote_in_contract_exact_and_whitespace() -> None:
    quote = "This Agreement shall be governed by and construed in accordance with the laws of the State of New York,"
    assert quote_in_contract(quote, SAMPLE_CONTRACT) is True


def test_quote_in_contract_typographic_punctuation_and_soft_hyphen() -> None:
    assert quote_in_contract('without regard to its "conflict of laws" principles.', SAMPLE_CONTRACT) is True
    assert (
        quote_in_contract(
            "In no event shall Licensor's aggregate liability exceed $50,000 - except for willful misconduct.",
            SAMPLE_CONTRACT,
        )
        is True
    )


def test_quote_in_contract_rejects_hallucination_and_empty() -> None:
    assert quote_in_contract("governed by the laws of the State of California", SAMPLE_CONTRACT) is False
    assert quote_in_contract("", SAMPLE_CONTRACT) is False
    assert quote_in_contract("   \n\t  ", SAMPLE_CONTRACT) is False


def test_normalize_text_collapses_spacing() -> None:
    assert normalize_text("a\n\n  b\t\tc") == "a b c"


def test_verify_and_filter_unverified_quotes() -> None:
    ext = ContractExtraction(
        results=[
            ClauseResult(
                category="Governing Law",
                present=True,
                quotes=["laws of the State of New York"],
                confidence="high",
            ),
            ClauseResult(
                category="Non-Compete",
                present=True,
                quotes=["Party shall not compete globally for 10 years."],  # hallucinated!
                confidence="medium",
            ),
        ]
    )
    report = verify_extraction(ext, SAMPLE_CONTRACT)
    assert report.total_quotes == 2
    assert report.verified_quotes == 1
    assert report.hallucinated_quotes == 1
    assert report.hallucination_rate == 0.5
    assert "Non-Compete" in report.hallucinated_by_category

    cleaned, _ = filter_unverified_quotes(ext, SAMPLE_CONTRACT)
    by_cat = cleaned.by_category()
    assert by_cat["Governing Law"].present is True
    assert by_cat["Non-Compete"].present is False
    assert by_cat["Non-Compete"].quotes == []


def test_quote_in_contract_strips_sec_headers_and_rules_when_enabled() -> None:
    sec_contract = (
        "Aimmune hereby covenants and agrees that it shall not, either directly or indirectly, "
        "14  Source: AIMMUNE THERAPEUTICS, INC., 8-K, 2/5/2020      Develop, Manufacture, or Commercialize. "
        "For any cause of action arising under this --------------- Agreement, liability shall not exceed $5M."
    )
    clean_quote_1 = (
        "Aimmune hereby covenants and agrees that it shall not, either directly or indirectly, "
        "Develop, Manufacture, or Commercialize."
    )
    clean_quote_2 = (
        "For any cause of action arising under this Agreement, liability shall not exceed $5M."
    )

    # Strict mode rejects both because SEC artifacts interrupt the sentence
    assert quote_in_contract(clean_quote_1, sec_contract, strip_sec_noise=False) is False
    assert quote_in_contract(clean_quote_2, sec_contract, strip_sec_noise=False) is False

    # SEC-noise-aware mode accepts both while still rejecting genuinely fabricated text
    assert quote_in_contract(clean_quote_1, sec_contract, strip_sec_noise=True) is True
    assert quote_in_contract(clean_quote_2, sec_contract, strip_sec_noise=True) is True
    assert (
        quote_in_contract("Liability shall not exceed $99M.", sec_contract, strip_sec_noise=True)
        is False
    )
