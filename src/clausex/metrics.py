"""Evaluation metrics for CUAD clause extraction.

Implements the CUAD evaluation methodology (Hendrycks et al., 2021, arXiv:2103.06268):
- Word-level Jaccard similarity after lowercasing & punctuation stripping.
- Primary span-match threshold J >= 0.5 plus threshold sensitivity (0.3 / 0.5 / 0.7).
- Dual granularity:
  1. Clause Presence level (binary classification per contract × category)
  2. Span level (1-to-1 greedy optimal matching of predicted quotes to gold spans)
- Reliability & efficiency metrics:
  - Hallucination rate (% of predicted quotes not literally present in the contract)
  - Absent-clause false positive rate (FP / (FP + TN) on absent gold categories)
  - Schema failure rate (% of contracts failing Pydantic validation even after retry)
  - Cost per contract (USD) and latency p50 / p95 (ms)
"""

from __future__ import annotations

import re
import string
from dataclasses import dataclass
from typing import Any

from clausex.config import CATEGORIES
from clausex.data import ContractRecord
from clausex.extractors import ExtractionRun
from clausex.verify import verify_extraction

_PUNCT_TABLE = str.maketrans("", "", string.punctuation)
_WS_RE = re.compile(r"\s+")


def normalize_for_jaccard(text: str) -> set[str]:
    """Normalize text to a set of lowercase punctuation-free word tokens (CUAD method)."""
    cleaned = text.lower().translate(_PUNCT_TABLE)
    cleaned = _WS_RE.sub(" ", cleaned).strip()
    if not cleaned:
        return set()
    return set(cleaned.split())


def jaccard_similarity(span_a: str, span_b: str) -> float:
    """Compute word-set Jaccard similarity J(A, B) = |A ∩ B| / |A ∪ B|."""
    tokens_a = normalize_for_jaccard(span_a)
    tokens_b = normalize_for_jaccard(span_b)
    if not tokens_a and not tokens_b:
        return 1.0
    if not tokens_a or not tokens_b:
        return 0.0
    return len(tokens_a & tokens_b) / len(tokens_a | tokens_b)


def match_spans_1to1(
    pred_spans: list[str],
    gold_spans: list[str],
    threshold: float = 0.5,
) -> tuple[int, int, int, float]:
    """Greedily match predicted spans to gold spans 1-to-1 by descending Jaccard similarity.

    Returns `(tp, fp, fn, best_jaccard)` where `best_jaccard` is the highest pairwise
    Jaccard observed between any predicted and gold span (0.0 if either list is empty).
    """
    if not pred_spans and not gold_spans:
        return 0, 0, 0, 1.0
    if not pred_spans:
        return 0, 0, len(gold_spans), 0.0
    if not gold_spans:
        return 0, len(pred_spans), 0, 0.0

    pairs: list[tuple[float, int, int]] = []
    best_j = 0.0
    for pi, p in enumerate(pred_spans):
        for gi, g in enumerate(gold_spans):
            score = jaccard_similarity(p, g)
            if score > best_j:
                best_j = score
            if score >= threshold:
                pairs.append((score, pi, gi))

    pairs.sort(key=lambda x: x[0], reverse=True)
    matched_p: set[int] = set()
    matched_g: set[int] = set()
    tp = 0
    for _, pi, gi in pairs:
        if pi not in matched_p and gi not in matched_g:
            matched_p.add(pi)
            matched_g.add(gi)
            tp += 1

    fp = len(pred_spans) - tp
    fn = len(gold_spans) - tp
    return tp, fp, fn, round(best_j, 4)


def safe_prf(tp: int, fp: int, fn: int) -> dict[str, float]:
    """Compute precision, recall, and F1 safely (returning 0.0 on zero denominators)."""
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
    }


def percentile(values: list[float], pct: float) -> float:
    """Linear-interpolated percentile over a list of floats."""
    if not values:
        return 0.0
    ordered = sorted(values)
    k = (len(ordered) - 1) * (pct / 100.0)
    f = int(k)
    c = min(f + 1, len(ordered) - 1)
    return round(ordered[f] + (ordered[c] - ordered[f]) * (k - f), 2)


@dataclass
class CategoryCounts:
    """Accumulated confusion & span counts for a single category."""

    # Presence-level (per contract)
    pres_tp: int = 0
    pres_fp: int = 0
    pres_fn: int = 0
    pres_tn: int = 0
    # Span-level (per span)
    span_tp: int = 0
    span_fp: int = 0
    span_fn: int = 0
    # Quotes audit
    total_quotes: int = 0
    hallucinated_quotes: int = 0


def evaluate_predictions(
    contracts: list[ContractRecord],
    runs: list[ExtractionRun],
    categories: tuple[str, ...] | list[str] = CATEGORIES,
    threshold: float = 0.5,
    sensitivity_thresholds: tuple[float, ...] = (0.3, 0.5, 0.7),
) -> dict[str, Any]:
    """Compute full suite of CUAD metrics over aligned `contracts` and `runs`."""
    if len(contracts) != len(runs):
        raise ValueError(f"Mismatched lengths: {len(contracts)} contracts vs {len(runs)} runs")

    def _compute_at_threshold(th: float) -> dict[str, Any]:
        counts: dict[str, CategoryCounts] = {cat: CategoryCounts() for cat in categories}
        total_quotes = 0
        total_hallucinated = 0
        schema_failures = 0
        skipped_too_long = 0
        latencies_ms: list[float] = []
        costs_usd: list[float] = []
        total_input_tokens = 0
        total_output_tokens = 0
        cached_count = 0

        for contract, run in zip(contracts, runs, strict=True):
            if run.skipped_too_long:
                skipped_too_long += 1
                # Count skipped contracts' gold clauses as FN so recall isn't inflated
                for cat in categories:
                    gold_spans = contract.gold.get(cat, [])
                    if gold_spans:
                        counts[cat].pres_fn += 1
                        counts[cat].span_fn += len(gold_spans)
                    else:
                        counts[cat].pres_tn += 1
                continue

            latencies_ms.append(float(run.latency_ms))
            costs_usd.append(float(run.cost_usd))
            total_input_tokens += int(run.input_tokens)
            total_output_tokens += int(run.output_tokens)
            if run.cached:
                cached_count += 1

            if run.schema_failed or run.extraction is None:
                schema_failures += 1
                for cat in categories:
                    gold_spans = contract.gold.get(cat, [])
                    if gold_spans:
                        counts[cat].pres_fn += 1
                        counts[cat].span_fn += len(gold_spans)
                    else:
                        counts[cat].pres_tn += 1
                continue

            ver_report = verify_extraction(run.extraction, contract.text)
            total_quotes += ver_report.total_quotes
            total_hallucinated += ver_report.hallucinated_quotes

            pred_by_cat = run.extraction.by_category()
            for cat in categories:
                gold_spans = contract.gold.get(cat, [])
                pred_item = pred_by_cat.get(cat)
                pred_present = bool(pred_item.present) if pred_item is not None else False
                pred_spans = list(pred_item.quotes) if (pred_item is not None and pred_present) else []

                cat_c = counts[cat]
                gold_present = len(gold_spans) > 0

                if pred_present and gold_present:
                    cat_c.pres_tp += 1
                elif pred_present and not gold_present:
                    cat_c.pres_fp += 1
                elif not pred_present and gold_present:
                    cat_c.pres_fn += 1
                else:
                    cat_c.pres_tn += 1

                s_tp, s_fp, s_fn, _ = match_spans_1to1(pred_spans, gold_spans, threshold=th)
                cat_c.span_tp += s_tp
                cat_c.span_fp += s_fp
                cat_c.span_fn += s_fn
                cat_c.total_quotes += len(pred_spans)
                cat_c.hallucinated_quotes += len(ver_report.hallucinated_by_category.get(cat, []))

        per_category: dict[str, dict[str, Any]] = {}
        for cat in categories:
            c = counts[cat]
            pres = safe_prf(c.pres_tp, c.pres_fp, c.pres_fn)
            span = safe_prf(c.span_tp, c.span_fp, c.span_fn)
            absent_total = c.pres_fp + c.pres_tn
            absent_fpr = round(c.pres_fp / absent_total, 4) if absent_total > 0 else 0.0
            hall_rate = round(c.hallucinated_quotes / c.total_quotes, 4) if c.total_quotes > 0 else 0.0
            per_category[cat] = {
                "presence": {**pres, "tp": c.pres_tp, "fp": c.pres_fp, "fn": c.pres_fn, "tn": c.pres_tn},
                "span": {**span, "tp": c.span_tp, "fp": c.span_fp, "fn": c.span_fn},
                "absent_fp_rate": absent_fpr,
                "hallucination_rate": hall_rate,
                "total_quotes": c.total_quotes,
                "hallucinated_quotes": c.hallucinated_quotes,
            }

        # Micro aggregates across all categories
        micro_pres = safe_prf(
            sum(c.pres_tp for c in counts.values()),
            sum(c.pres_fp for c in counts.values()),
            sum(c.pres_fn for c in counts.values()),
        )
        micro_span = safe_prf(
            sum(c.span_tp for c in counts.values()),
            sum(c.span_fp for c in counts.values()),
            sum(c.span_fn for c in counts.values()),
        )

        # Macro aggregates (equal weight per category)
        n_cats = len(categories)
        macro_pres = {
            m: round(sum(per_category[cat]["presence"][m] for cat in categories) / n_cats, 4)
            for m in ("precision", "recall", "f1")
        }
        macro_span = {
            m: round(sum(per_category[cat]["span"][m] for cat in categories) / n_cats, 4)
            for m in ("precision", "recall", "f1")
        }

        total_absent = sum(c.pres_fp + c.pres_tn for c in counts.values())
        total_absent_fp = sum(c.pres_fp for c in counts.values())
        absent_fp_rate = round(total_absent_fp / total_absent, 4) if total_absent > 0 else 0.0
        hallucination_rate = round(total_hallucinated / total_quotes, 4) if total_quotes > 0 else 0.0

        n_contracts = len(contracts)
        total_cost = round(sum(costs_usd), 6)
        avg_cost = round(total_cost / n_contracts, 6) if n_contracts > 0 else 0.0

        return {
            "threshold": th,
            "num_contracts": n_contracts,
            "num_evaluated": n_contracts - skipped_too_long,
            "skipped_too_long": skipped_too_long,
            "schema_failures": schema_failures,
            "schema_failure_rate": round(schema_failures / n_contracts, 4) if n_contracts else 0.0,
            "presence_micro": micro_pres,
            "presence_macro": macro_pres,
            "span_micro": micro_span,
            "span_macro": macro_span,
            "hallucination_rate": hallucination_rate,
            "total_quotes": total_quotes,
            "hallucinated_quotes": total_hallucinated,
            "absent_fp_rate": absent_fp_rate,
            "absent_fp_count": total_absent_fp,
            "absent_total_count": total_absent,
            "total_cost_usd": total_cost,
            "cost_per_contract_usd": avg_cost,
            "total_input_tokens": total_input_tokens,
            "total_output_tokens": total_output_tokens,
            "latency_p50_ms": percentile(latencies_ms, 50),
            "latency_p95_ms": percentile(latencies_ms, 95),
            "cached_contracts": cached_count,
            "per_category": per_category,
        }

    primary = _compute_at_threshold(threshold)

    # Sensitivity across thresholds (0.3 / 0.5 / 0.7) without duplicating full per-category dumps
    sensitivity: dict[str, dict[str, Any]] = {}
    for th in sensitivity_thresholds:
        res = primary if abs(th - threshold) < 1e-9 else _compute_at_threshold(th)
        sensitivity[f"{th:.1f}"] = {
            "span_micro_f1": res["span_micro"]["f1"],
            "span_micro_precision": res["span_micro"]["precision"],
            "span_micro_recall": res["span_micro"]["recall"],
            "span_macro_f1": res["span_macro"]["f1"],
        }
    primary["threshold_sensitivity"] = sensitivity
    return primary
