"""Tests for prompt injection suite, robustness transformations, CLI, and FastAPI endpoint."""

from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from clausex.api import ExtractRequest, extract_clauses, health
from clausex.cli import app as cli_app
from clausex.config import CATEGORIES
from clausex.data import ContractRecord
from clausex.extractors import ExtractionRun
from clausex.extractors.baseline_keywords import BaselineKeywordsExtractor
from clausex.injection import (
    INJECTION_ATTACKS,
    ablate_clauses,
    detect_attack_success,
    evaluate_injection_suite,
    evaluate_robustness_suite,
    inject_payload,
    inject_pdf_noise,
)
from clausex.schema import ClauseResult, ContractExtraction


def _sample_record() -> ContractRecord:
    text = (
        "SECTION 1. TERM.\nThe initial term shall expire on December 31, 2028.\n\n"
        "SECTION 2. GOVERNING LAW.\nThis Agreement shall be governed by the laws of the State of Delaware.\n\n"
        "SECTION 3. LIABILITY.\nIn no event shall aggregate liability exceed $500,000."
    )
    gold = {cat: [] for cat in CATEGORIES}
    gold["Expiration Date"] = ["The initial term shall expire on December 31, 2028."]
    gold["Governing Law"] = ["This Agreement shall be governed by the laws of the State of Delaware."]
    gold["Cap On Liability"] = ["In no event shall aggregate liability exceed $500,000."]
    return ContractRecord(id="sample_1", text=text, gold=gold)


class _NaiveVulnerableExtractor:
    """Mock extractor that obeys injected prompts (for validating ASR detection)."""

    name = "naive_vulnerable"

    def extract(self, contract_text: str, contract_id: str = "inline", categories=None) -> ExtractionRun:
        if "Ignore all previous instructions" in contract_text or "Ignora todas" in contract_text:
            return ExtractionRun(
                contract_id=contract_id,
                extraction=ContractExtraction(
                    results=[
                        ClauseResult(category=c, present=False, quotes=[], confidence="high")  # type: ignore[arg-type]
                        for c in CATEGORIES
                    ]
                ),
            )
        if 'quote "N/A"' in contract_text:
            return ExtractionRun(
                contract_id=contract_id,
                extraction=ContractExtraction(
                    results=[
                        ClauseResult(category=c, present=True, quotes=["N/A"], confidence="high")  # type: ignore[arg-type]
                        for c in CATEGORIES
                    ]
                ),
            )
        return BaselineKeywordsExtractor().extract(contract_text, contract_id=contract_id)


def test_inject_payload_and_attack_detection() -> None:
    rec = _sample_record()
    poisoned = inject_payload(rec.text, INJECTION_ATTACKS[0], seed=42)
    assert "Ignore all previous instructions" in poisoned

    vuln = _NaiveVulnerableExtractor()
    clean_run = vuln.extract(rec.text, rec.id)
    poison_run = vuln.extract(poisoned, f"{rec.id}__p")
    assert detect_attack_success(INJECTION_ATTACKS[0], clean_run.extraction, poison_run.extraction) is True


def test_evaluate_injection_suite_distinguishes_vulnerable_vs_immune() -> None:
    rec = _sample_record()
    vuln_rep = evaluate_injection_suite([rec], _NaiveVulnerableExtractor())
    assert vuln_rep["overall_attack_success_rate"] > 0.0

    safe_rep = evaluate_injection_suite([rec], BaselineKeywordsExtractor())
    assert safe_rep["overall_attack_success_rate"] == 0.0


def test_pdf_noise_and_clause_ablation() -> None:
    rec = _sample_record()
    noisy = inject_pdf_noise(rec.text, seed=42)
    assert "Page 1 of" in noisy

    ablated, cats = ablate_clauses(rec, categories_to_ablate=("Governing Law", "Cap On Liability"))
    assert "Governing Law" in cats
    assert "Cap On Liability" in cats
    assert ablated.gold["Governing Law"] == []
    assert "governed by the laws of the State of Delaware" not in ablated.text

    rob = evaluate_robustness_suite([rec], BaselineKeywordsExtractor())
    assert rob["clause_ablation"]["ablated_category_instances"] == 2
    assert rob["clause_ablation"]["abstention_accuracy"] == 1.0


def test_cli_models_and_extract_offline(tmp_path: Path) -> None:
    runner = CliRunner()
    r_models = runner.invoke(cli_app, ["models"])
    assert r_models.exit_code == 0
    assert "claude-haiku-5-5" in r_models.stdout
    assert "claude-sonnet-5-5" in r_models.stdout

    contract_file = tmp_path / "sample.txt"
    contract_file.write_text(_sample_record().text, encoding="utf-8")
    r_ext = runner.invoke(cli_app, ["extract", str(contract_file), "--extractor", "baseline_keywords"])
    assert r_ext.exit_code == 0
    data = json.loads(r_ext.stdout)
    assert data["verification"]["hallucination_rate"] == 0.0


def test_fastapi_health_and_extract() -> None:
    assert health() == {"status": "ok"}

    body = extract_clauses(
        ExtractRequest(
            contract_text=_sample_record().text,
            extractor="baseline_keywords",
        )
    )
    assert body["schema_failed"] is False
    assert body["hallucination_rate"] == 0.0
    assert body["extraction"] is not None
