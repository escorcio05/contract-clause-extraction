"""Extractor interface and registry for clausex."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from clausex.schema import ContractExtraction


@dataclass
class ExtractionRun:
    """Output of running an extractor on a single contract."""

    contract_id: str
    extraction: ContractExtraction | None
    input_tokens: int = 0
    output_tokens: int = 0
    latency_ms: float = 0.0
    cost_usd: float = 0.0
    schema_failed: bool = False
    skipped_too_long: bool = False
    cached: bool = False
    error: str | None = None
    extra: dict[str, object] = field(default_factory=dict)


class BaseExtractor(Protocol):
    """Protocol implemented by every clause extractor (rule-based, LLM, or mock)."""

    name: str

    def extract(
        self,
        contract_text: str,
        contract_id: str = "inline",
        categories: tuple[str, ...] | list[str] | None = None,
    ) -> ExtractionRun: ...
