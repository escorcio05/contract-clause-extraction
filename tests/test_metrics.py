"""Unit and integration tests for evaluation metrics, edge cases, and oracle/empty extractors."""

from __future__ import annotations

from clausex.config import CATEGORIES
from clausex.data import ContractRecord
from clausex.extractors import ExtractionRun
from clausex.metrics import (
    bootstrap_confidence_intervals,
    evaluate_predictions,
    jaccard_similarity,
    match_spans_1to1,
    paired_bootstrap_comparison,
)
from clausex.schema import ClauseResult, ContractExtraction


def _make_sample_contracts() -> list[ContractRecord]:
    c1_text = (
        "This Agreement shall be governed by the laws of the State of Delaware. "
        "Neither party may assign this Agreement without prior written consent."
    )
    c2_text = (
        "The initial term shall expire on December 31, 2028. "
        "Licensor's aggregate liability shall not exceed $250,000."
    )
    c1_gold = {cat: [] for cat in CATEGORIES}
    c1_gold["Governing Law"] = ["This Agreement shall be governed by the laws of the State of Delaware."]
    c1_gold["Anti-Assignment"] = ["Neither party may assign this Agreement without prior written consent."]

    c2_gold = {cat: [] for cat in CATEGORIES}
    c2_gold["Expiration Date"] = ["The initial term shall expire on December 31, 2028."]
    c2_gold["Cap On Liability"] = ["Licensor's aggregate liability shall not exceed $250,000."]

    return [
        ContractRecord(id="c1", text=c1_text, gold=c1_gold),
        ContractRecord(id="c2", text=c2_text, gold=c2_gold),
    ]


class OracleExtractor:
    """Fake extractor returning exact gold annotations — must achieve F1 = 1.0."""

    name = "oracle"

    def extract(self, contract: ContractRecord) -> ExtractionRun:
        results = [
            ClauseResult(
                category=cat,  # type: ignore[arg-type]
                present=bool(contract.gold[cat]),
                quotes=list(contract.gold[cat]),
                confidence="high",
            )
            for cat in CATEGORIES
        ]
        return ExtractionRun(
            contract_id=contract.id,
            extraction=ContractExtraction(results=results),
            latency_ms=10.0,
            cost_usd=0.001,
        )


class EmptyExtractor:
    """Fake extractor returning all absent — must achieve recall = 0.0 and absent FPR = 0.0."""

    name = "empty"

    def extract(self, contract: ContractRecord) -> ExtractionRun:
        results = [
            ClauseResult(category=cat, present=False, quotes=[], confidence="low")  # type: ignore[arg-type]
            for cat in CATEGORIES
        ]
        return ExtractionRun(
            contract_id=contract.id,
            extraction=ContractExtraction(results=results),
            latency_ms=5.0,
            cost_usd=0.0,
        )


def test_jaccard_similarity_basic_and_edge_cases() -> None:
    assert jaccard_similarity("governed by Delaware law.", "governed by delaware law") == 1.0
    assert jaccard_similarity("", "") == 1.0
    assert jaccard_similarity("abc", "") == 0.0
    # Overlap = {governed, by, law} (3), union = {governed, by, delaware, california, law} (5) -> 0.6
    assert abs(jaccard_similarity("governed by Delaware law", "governed by California law") - 0.6) < 1e-6


def test_match_spans_1to1_threshold() -> None:
    tp, fp, fn, best_j = match_spans_1to1(
        pred_spans=["governed by Delaware law"],
        gold_spans=["governed by Delaware law and courts"],
        threshold=0.5,
    )
    assert tp == 1 and fp == 0 and fn == 0
    assert best_j >= 0.5

    # Huge over-long prediction drops Jaccard below 0.5
    tp2, fp2, fn2, best_j2 = match_spans_1to1(
        pred_spans=["governed by Delaware law " + " ".join(f"extra{i}" for i in range(40))],
        gold_spans=["governed by Delaware law"],
        threshold=0.5,
    )
    assert tp2 == 0 and fp2 == 1 and fn2 == 1
    assert best_j2 < 0.2


def test_oracle_extractor_achieves_perfect_f1() -> None:
    contracts = _make_sample_contracts()
    oracle = OracleExtractor()
    runs = [oracle.extract(c) for c in contracts]
    metrics = evaluate_predictions(contracts, runs, threshold=0.5)

    assert metrics["span_micro"]["f1"] == 1.0
    assert metrics["presence_micro"]["f1"] == 1.0
    assert metrics["hallucination_rate"] == 0.0
    assert metrics["absent_fp_rate"] == 0.0
    assert metrics["schema_failure_rate"] == 0.0
    assert set(metrics["threshold_sensitivity"].keys()) == {"0.3", "0.5", "0.7"}


def test_empty_extractor_achieves_zero_recall_and_zero_absent_fpr() -> None:
    contracts = _make_sample_contracts()
    empty = EmptyExtractor()
    runs = [empty.extract(c) for c in contracts]
    metrics = evaluate_predictions(contracts, runs, threshold=0.5)

    assert metrics["span_micro"]["recall"] == 0.0
    assert metrics["span_micro"]["f1"] == 0.0
    assert metrics["presence_micro"]["recall"] == 0.0
    assert metrics["absent_fp_rate"] == 0.0


def test_schema_failure_and_hallucination_are_counted() -> None:
    contracts = _make_sample_contracts()
    # Run 0: schema failed; Run 1: predicts a hallucinated quote on an absent category
    bad_ext = ContractExtraction(
        results=[
            ClauseResult(
                category="Non-Compete",
                present=True,
                quotes=["This quote does not exist anywhere in the contract."],
                confidence="high",
            )
        ]
        + [
            ClauseResult(category=cat, present=False, quotes=[], confidence="low")  # type: ignore[arg-type]
            for cat in CATEGORIES
            if cat != "Non-Compete"
        ]
    )
    runs = [
        ExtractionRun(contract_id="c1", extraction=None, schema_failed=True, latency_ms=200.0),
        ExtractionRun(contract_id="c2", extraction=bad_ext, schema_failed=False, latency_ms=300.0),
    ]
    metrics = evaluate_predictions(contracts, runs, threshold=0.5)

    assert metrics["schema_failures"] == 1
    assert metrics["schema_failure_rate"] == 0.5
    assert metrics["hallucination_rate"] == 1.0
    assert metrics["absent_fp_count"] == 1
    assert metrics["latency_p50_ms"] == 250.0


def test_all_absent_contracts_no_zero_division() -> None:
    c = ContractRecord(id="empty_doc", text="Hello world agreement.", gold={cat: [] for cat in CATEGORIES})
    run = EmptyExtractor().extract(c)
    metrics = evaluate_predictions([c], [run])
    assert metrics["absent_fp_rate"] == 0.0
    assert metrics["hallucination_rate"] == 0.0


def test_bootstrap_ci_and_paired_comparison() -> None:
    contracts = _make_sample_contracts() * 5  # 10 contracts
    oracle_runs = [OracleExtractor().extract(c) for c in contracts]
    empty_runs = [EmptyExtractor().extract(c) for c in contracts]

    ci = bootstrap_confidence_intervals(contracts, oracle_runs, n_bootstrap=200, seed=42)
    assert ci["span_micro_f1"]["ci_low"] == 1.0
    assert ci["span_micro_f1"]["ci_high"] == 1.0

    paired = paired_bootstrap_comparison(contracts, oracle_runs, empty_runs, n_bootstrap=200, seed=42)
    assert paired["span_micro_f1"]["delta"] == 1.0
    assert paired["span_micro_f1"]["significant_05"] is True
    assert paired["span_micro_f1"]["p_value"] == 0.0
