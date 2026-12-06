"""Offline statistical analysis script (zero API calls — uses cached JSONL checkpoints).

Computes:
1. Contract-level 95% bootstrap confidence intervals (1,000 resamples) for every dev & test run.
2. Paired bootstrap significance tests (delta, 95% CI, p-value) for headline comparisons.
3. Exact paired Experiment D comparison on the SAME 15 dev contracts.
4. SEC-noise-aware verifier ablation (Raw vs Strict filter vs SEC-noise-aware filter on test n=100).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from clausex.config import RESULTS_DIR
from clausex.data import ContractRecord, load_split_contracts
from clausex.eval import _load_checkpoint, _write_per_contract_csv, render_summary_markdown
from clausex.extractors import ExtractionRun
from clausex.metrics import (
    bootstrap_confidence_intervals,
    evaluate_predictions,
    paired_bootstrap_comparison,
)
from clausex.verify import filter_unverified_quotes


def _load_aligned(
    contracts: list[ContractRecord], raw_path: Path
) -> tuple[list[ContractRecord], list[ExtractionRun]]:
    run_map = _load_checkpoint(raw_path)
    aligned_c = [c for c in contracts if c.id in run_map]
    aligned_r = [run_map[c.id] for c in aligned_c]
    return aligned_c, aligned_r


def _apply_post_hoc_filter(
    contracts: list[ContractRecord],
    runs: list[ExtractionRun],
    strip_sec_noise: bool,
) -> tuple[list[ExtractionRun], int]:
    filtered_runs: list[ExtractionRun] = []
    total_dropped = 0
    for c, r in zip(contracts, runs, strict=True):
        if r.extraction is None:
            filtered_runs.append(r)
            continue
        cleaned_ext, report = filter_unverified_quotes(
            r.extraction, c.text, strip_sec_noise=strip_sec_noise
        )
        total_dropped += report.hallucinated_quotes
        filtered_runs.append(
            ExtractionRun(
                contract_id=r.contract_id,
                extraction=cleaned_ext,
                input_tokens=r.input_tokens,
                output_tokens=r.output_tokens,
                latency_ms=r.latency_ms,
                cost_usd=r.cost_usd,
                schema_failed=r.schema_failed,
                skipped_too_long=r.skipped_too_long,
                cached=True,
                error=r.error,
                extra={**r.extra, "post_hoc_dropped_quotes": report.hallucinated_quotes},
            )
        )
    return filtered_runs, total_dropped


def _save_run_summary(
    contracts: list[ContractRecord],
    runs: list[ExtractionRun],
    label: str,
    extractor_name: str,
    split: str,
    out_dir: Path,
) -> dict[str, Any]:
    summary = evaluate_predictions(contracts, runs)
    summary["bootstrap_95_ci"] = bootstrap_confidence_intervals(
        contracts, runs, n_bootstrap=1000, seed=42
    )
    summary["run_label"] = label
    summary["extractor"] = extractor_name
    summary["split"] = split
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{label}_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out_dir / f"{label}_summary.md").write_text(
        render_summary_markdown(label, split, summary), encoding="utf-8"
    )
    _write_per_contract_csv(contracts, runs, out_dir / f"{label}_per_contract.csv")
    return summary


def main() -> None:
    raw_dir = RESULTS_DIR / "raw"
    final_dir = RESULTS_DIR / "final"
    dev_dir = RESULTS_DIR / "dev"

    dev_contracts = load_split_contracts("dev")
    test_contracts = load_split_contracts("test")

    report: dict[str, Any] = {
        "test_bootstrap_cis": {},
        "dev_bootstrap_cis": {},
        "paired_comparisons": {},
        "paired_expD_dev15": {},
        "sec_verifier_ablation_test": {},
    }

    # 1. Materialize verified (strict & SEC-aware) test summaries for Gemini 3.5 Flash-Lite (n=100)
    for base_label, ext_name in [
        ("full_context_flash_lite_v2_raw_test", "full_context_gemini-flash-lite_v2"),
        ("chunked_bm25_flash_lite_v2_raw_test", "chunked_bm25_gemini-flash-lite_v2"),
    ]:
        raw_path = raw_dir / f"{base_label}.jsonl"
        if not raw_path.exists():
            continue
        c_list, r_raw = _load_aligned(test_contracts, raw_path)
        _save_run_summary(c_list, r_raw, base_label, ext_name, "test", final_dir)

        strict_runs, strict_dropped = _apply_post_hoc_filter(c_list, r_raw, strip_sec_noise=False)
        strict_label = base_label.replace("_raw_test", "_strict_verified_test")
        strict_sum = _save_run_summary(c_list, strict_runs, strict_label, ext_name, "test", final_dir)

        sec_runs, sec_dropped = _apply_post_hoc_filter(c_list, r_raw, strip_sec_noise=True)
        sec_label = base_label.replace("_raw_test", "_sec_verified_test")
        sec_sum = _save_run_summary(c_list, sec_runs, sec_label, ext_name, "test", final_dir)

        raw_sum = evaluate_predictions(c_list, r_raw)
        report["sec_verifier_ablation_test"][base_label] = {
            "n_contracts": len(c_list),
            "raw_span_f1": raw_sum["span_micro"]["f1"],
            "raw_presence_f1": raw_sum["presence_micro"]["f1"],
            "raw_non_verbatim_quotes": raw_sum["hallucinated_quotes"],
            "raw_total_quotes": raw_sum["total_quotes"],
            "raw_non_verbatim_rate": raw_sum["hallucination_rate"],
            "strict_filter": {
                "dropped_quotes": strict_dropped,
                "span_f1": strict_sum["span_micro"]["f1"],
                "f1_delta_vs_raw": round(strict_sum["span_micro"]["f1"] - raw_sum["span_micro"]["f1"], 4),
                "presence_f1": strict_sum["presence_micro"]["f1"],
                "span_ci_95": strict_sum["bootstrap_95_ci"]["span_micro_f1"],
            },
            "sec_aware_filter": {
                "dropped_quotes": sec_dropped,
                "quotes_recovered_vs_strict": strict_dropped - sec_dropped,
                "span_f1": sec_sum["span_micro"]["f1"],
                "f1_delta_vs_raw": round(sec_sum["span_micro"]["f1"] - raw_sum["span_micro"]["f1"], 4),
                "f1_recovered_vs_strict": round(sec_sum["span_micro"]["f1"] - strict_sum["span_micro"]["f1"], 4),
                "presence_f1": sec_sum["presence_micro"]["f1"],
                "span_ci_95": sec_sum["bootstrap_95_ci"]["span_micro_f1"],
            },
        }

    # 2. Compute 95% bootstrap CIs for all test runs
    test_runs_by_label: dict[str, tuple[list[ContractRecord], list[ExtractionRun]]] = {}
    for name in [
        "baseline_keywords_test",
        "full_context_flash_lite_v2_raw_test",
        "chunked_bm25_flash_lite_v2_raw_test",
        "full_context_gemini31_flash_lite_v2_raw_test",
        "chunked_bm25_gemini31_flash_lite_v2_raw_test",
    ]:
        p = raw_dir / f"{name}.jsonl"
        if p.exists():
            c_list, r_list = _load_aligned(test_contracts, p)
            test_runs_by_label[name] = (c_list, r_list)
            ci = bootstrap_confidence_intervals(c_list, r_list, n_bootstrap=1000, seed=42)
            report["test_bootstrap_cis"][name] = ci
            # Also refresh bootstrap_95_ci inside summary JSON if present
            sum_path = final_dir / f"{name}_summary.json"
            if sum_path.exists():
                data = json.loads(sum_path.read_text(encoding="utf-8"))
                data["bootstrap_95_ci"] = ci
                sum_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    # 3. Compute 95% bootstrap CIs for all dev runs
    dev_runs_by_label: dict[str, tuple[list[ContractRecord], list[ExtractionRun]]] = {}
    for name in [
        "baseline_keywords_dev",
        "expA_full_flash_lite_v1_dev",
        "expA_full_flash_lite_v2_dev",
        "expA_full_flash_lite_v3_dev",
        "expB_full_gemini35flash_v2_dev",
        "expC_chunked_bm25_flash_lite_v2_dev",
        "expD_per_category_flash_lite_v2_dev15",
    ]:
        p = raw_dir / f"{name}.jsonl"
        if p.exists():
            c_list, r_list = _load_aligned(dev_contracts, p)
            dev_runs_by_label[name] = (c_list, r_list)
            ci = bootstrap_confidence_intervals(c_list, r_list, n_bootstrap=1000, seed=42)
            report["dev_bootstrap_cis"][name] = ci
            sum_path = dev_dir / f"{name}_summary.json"
            if sum_path.exists():
                data = json.loads(sum_path.read_text(encoding="utf-8"))
                data["bootstrap_95_ci"] = ci
                sum_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    # 4. Paired bootstrap significance tests
    def _paired(label: str, store: dict, key_a: str, key_b: str) -> None:
        if key_a not in store or key_b not in store:
            return
        ca, ra = store[key_a]
        cb, rb = store[key_b]
        map_a = {r.contract_id: r for r in ra}
        map_b = {r.contract_id: r for r in rb}
        common_c = [c for c in ca if c.id in map_a and c.id in map_b]
        common_a = [map_a[c.id] for c in common_c]
        common_b = [map_b[c.id] for c in common_c]
        report["paired_comparisons"][label] = paired_bootstrap_comparison(
            common_c, common_a, common_b, n_bootstrap=1000, seed=42
        )

    _paired(
        "test_35lite_bm25_vs_full",
        test_runs_by_label,
        "chunked_bm25_flash_lite_v2_raw_test",
        "full_context_flash_lite_v2_raw_test",
    )
    _paired(
        "test_35lite_full_vs_baseline",
        test_runs_by_label,
        "full_context_flash_lite_v2_raw_test",
        "baseline_keywords_test",
    )
    _paired(
        "test_31lite_bm25_vs_full",
        test_runs_by_label,
        "chunked_bm25_gemini31_flash_lite_v2_raw_test",
        "full_context_gemini31_flash_lite_v2_raw_test",
    )
    _paired(
        "test_35lite_vs_31lite_full",
        test_runs_by_label,
        "full_context_flash_lite_v2_raw_test",
        "full_context_gemini31_flash_lite_v2_raw_test",
    )
    _paired(
        "dev_v2_vs_v1",
        dev_runs_by_label,
        "expA_full_flash_lite_v2_dev",
        "expA_full_flash_lite_v1_dev",
    )
    _paired(
        "dev_35flash_vs_35lite",
        dev_runs_by_label,
        "expB_full_gemini35flash_v2_dev",
        "expA_full_flash_lite_v2_dev",
    )
    _paired(
        "dev_bm25_vs_full",
        dev_runs_by_label,
        "expC_chunked_bm25_flash_lite_v2_dev",
        "expA_full_flash_lite_v2_dev",
    )

    # 5. Exact paired Experiment D comparison on the SAME 15 dev contracts
    if "expD_per_category_flash_lite_v2_dev15" in dev_runs_by_label:
        c15, r_expd = dev_runs_by_label["expD_per_category_flash_lite_v2_dev15"]
        ids15 = {c.id for c in c15}
        expd_aligned: dict[str, list[ExtractionRun]] = {}
        for key in [
            "baseline_keywords_dev",
            "expA_full_flash_lite_v2_dev",
            "expC_chunked_bm25_flash_lite_v2_dev",
            "expB_full_gemini35flash_v2_dev",
            "expD_per_category_flash_lite_v2_dev15",
        ]:
            if key not in dev_runs_by_label:
                continue
            _, r_all = dev_runs_by_label[key]
            rmap = {r.contract_id: r for r in r_all if r.contract_id in ids15}
            sub_r = [rmap[c.id] for c in c15]
            expd_aligned[key] = sub_r
            ev = evaluate_predictions(c15, sub_r)
            ci = bootstrap_confidence_intervals(c15, sub_r, n_bootstrap=1000, seed=42)
            report["paired_expD_dev15"][key] = {
                "n": len(c15),
                "span_f1": ev["span_micro"]["f1"],
                "span_ci_95": ci["span_micro_f1"],
                "presence_f1": ev["presence_micro"]["f1"],
                "absent_fpr": ev["absent_fp_rate"],
                "cost_per_contract_usd": ev["cost_per_contract_usd"],
                "latency_p50_ms": ev["latency_p50_ms"],
            }
        if "expC_chunked_bm25_flash_lite_v2_dev" in expd_aligned:
            report["paired_comparisons"]["dev15_per_cat_vs_bm25"] = paired_bootstrap_comparison(
                c15,
                expd_aligned["expD_per_category_flash_lite_v2_dev15"],
                expd_aligned["expC_chunked_bm25_flash_lite_v2_dev"],
                n_bootstrap=1000,
                seed=42,
            )
        if "expA_full_flash_lite_v2_dev" in expd_aligned:
            report["paired_comparisons"]["dev15_per_cat_vs_full"] = paired_bootstrap_comparison(
                c15,
                expd_aligned["expD_per_category_flash_lite_v2_dev15"],
                expd_aligned["expA_full_flash_lite_v2_dev"],
                n_bootstrap=1000,
                seed=42,
            )

    out_json = final_dir / "statistical_analysis.json"
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"\nSaved statistical analysis to {out_json}")


if __name__ == "__main__":
    main()
