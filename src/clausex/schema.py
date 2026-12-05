"""Pydantic schemas for structured contract clause extraction."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Category = Literal[
    "Governing Law",
    "Expiration Date",
    "Anti-Assignment",
    "Cap On Liability",
    "Termination For Convenience",
    "Exclusivity",
    "Renewal Term",
    "Change Of Control",
    "Non-Compete",
    "Uncapped Liability",
]

Confidence = Literal["low", "medium", "high"]


class ClauseResult(BaseModel):
    """Extraction result for a single clause category within a contract."""

    model_config = ConfigDict(extra="forbid")

    category: Category = Field(description="Exact CUAD clause category name.")
    present: bool = Field(
        description="True if the contract contains at least one clause in this category; False otherwise."
    )
    quotes: list[str] = Field(
        default_factory=list,
        description=(
            "Exact verbatim substrings copied from the contract supporting this clause. "
            "Must be empty when present=False and non-empty when present=True."
        ),
    )
    confidence: Confidence = Field(
        description="Model self-assessed confidence in this extraction ('low', 'medium', or 'high')."
    )

    @model_validator(mode="after")
    def validate_presence_and_quotes(self) -> ClauseResult:
        # Strip whitespace-only quotes before checking coherence
        cleaned = [q.strip() for q in self.quotes if q and q.strip()]
        self.quotes = cleaned

        if not self.present and self.quotes:
            raise ValueError("quotes must be empty when present=False")
        if self.present and not self.quotes:
            raise ValueError("present=True requires at least one non-empty quote")
        return self


class ContractExtraction(BaseModel):
    """Full structured extraction output for a contract across requested categories."""

    model_config = ConfigDict(extra="forbid")

    results: list[ClauseResult] = Field(
        description="One ClauseResult entry per requested clause category."
    )

    @model_validator(mode="after")
    def validate_unique_categories(self) -> ContractExtraction:
        seen: set[str] = set()
        duplicates: list[str] = []
        for item in self.results:
            if item.category in seen:
                duplicates.append(item.category)
            seen.add(item.category)
        if duplicates:
            raise ValueError(f"Duplicate categories in extraction results: {duplicates}")
        return self

    def by_category(self) -> dict[str, ClauseResult]:
        """Return a mapping from category name to ClauseResult."""
        return {item.category: item for item in self.results}


class SingleCategoryExtraction(BaseModel):
    """Schema used by per-category extractors (one category per LLM call)."""

    model_config = ConfigDict(extra="forbid")

    result: ClauseResult = Field(description="Extraction result for the single requested category.")
