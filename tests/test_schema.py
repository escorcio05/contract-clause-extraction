"""Unit tests for Pydantic extraction schemas."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from clausex.schema import ClauseResult, ContractExtraction, SingleCategoryExtraction


def test_clause_result_valid_present() -> None:
    res = ClauseResult(
        category="Governing Law",
        present=True,
        quotes=["  This Agreement is governed by the laws of Delaware.  "],
        confidence="high",
    )
    assert res.present is True
    assert res.quotes == ["This Agreement is governed by the laws of Delaware."]


def test_clause_result_valid_absent() -> None:
    res = ClauseResult(
        category="Non-Compete",
        present=False,
        quotes=[],
        confidence="high",
    )
    assert res.present is False
    assert res.quotes == []


def test_clause_result_rejects_present_without_quotes() -> None:
    with pytest.raises(ValidationError, match="present=True requires at least one non-empty quote"):
        ClauseResult(category="Exclusivity", present=True, quotes=[], confidence="medium")


def test_clause_result_rejects_whitespace_only_quotes_when_present() -> None:
    with pytest.raises(ValidationError, match="present=True requires at least one non-empty quote"):
        ClauseResult(category="Exclusivity", present=True, quotes=["   ", "\n\t"], confidence="low")


def test_clause_result_rejects_absent_with_quotes() -> None:
    with pytest.raises(ValidationError, match="quotes must be empty when present=False"):
        ClauseResult(
            category="Cap On Liability",
            present=False,
            quotes=["Liability shall not exceed $100,000."],
            confidence="medium",
        )


def test_clause_result_rejects_unknown_category() -> None:
    with pytest.raises(ValidationError):
        ClauseResult(
            category="Not A Real CUAD Category",  # type: ignore[arg-type]
            present=False,
            quotes=[],
            confidence="low",
        )


def test_contract_extraction_rejects_duplicate_categories() -> None:
    with pytest.raises(ValidationError, match="Duplicate categories"):
        ContractExtraction(
            results=[
                ClauseResult(category="Governing Law", present=False, quotes=[], confidence="low"),
                ClauseResult(category="Governing Law", present=False, quotes=[], confidence="low"),
            ]
        )


def test_single_category_extraction_roundtrip() -> None:
    obj = SingleCategoryExtraction(
        result=ClauseResult(
            category="Renewal Term",
            present=True,
            quotes=["automatically renew for successive one-year periods"],
            confidence="high",
        )
    )
    reloaded = SingleCategoryExtraction.model_validate(obj.model_dump())
    assert reloaded == obj
