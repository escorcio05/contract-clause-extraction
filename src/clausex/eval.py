"""Evaluation runner, resumable checkpointing, error analysis, comparison tables, and charts."""

from __future__ import annotations

import csv
import json
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from tqdm import tqdm

from clausex.config import CATEGORIES, RESULTS_DIR
from clausex.data import ContractRecord, load_split_contracts
from clausex.extractors import BaseExtractor, ExtractionRun
from clausex.metrics import (
    bootstrap_confidence_intervals,
    evaluate_predictions,
    match_spans_1to1,
)
from clausex.schema import ContractExtraction
from clausex.verify import quote_in_contract


def _serialize_run(run: ExtractionRun) -> dict[str, Any]:
    return {
        "contract_id": run.contract_id,
        "extraction": run.extraction.model_dump() if run.extraction is not None else None,
        "input_tokens": run.input_tokens,
        "output_tokens": run.output_tokens,
        "latency_ms": run.latency_ms,
        "cost_usd": run.cost_usd,
        "schema_failed": run.schema_failed,
        "skipped_too_long": run.skipped_too_long,
        "cached": run.cached,
        "error": run.error,
        "extra": run.extra,
    }


def _deserialize_run(payload: dict[str, Any]) -> ExtractionRun:
    ext_raw = payload.get("extraction")
    extraction = ContractExtraction.model_validate(ext_raw) if ext_raw is not None else None
    return ExtractionRun(
        contract_id=payload["contract_id"],
        extraction=extraction,
        input_tokens=int(payload.get("input_tokens", 0)),
        output_tokens=int(payload.get("output_tokens", 0)),
        latency_ms=float(payload.get("latency_ms", 0.0)),
        cost_usd=float(payload.get("cost_usd", 0.0)),
        schema_failed=bool(payload.get("schema_failed", False)),
        skipped_too_long=bool(payload.get("skipped_too_long", False)),
        cached=bool(payload.get("cached", False)),
        error=payload.get("error"),
        extra=dict(payload.get("extra") or {}),
    )


def _load_checkpoint(checkpoint_path: Path) -> dict[str, ExtractionRun]:
    completed: dict[str, ExtractionRun] = {}
    if not checkpoint_path.exists():
        return completed
    with checkpoint_path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            run = _deserialize_run(row)
            completed[run.contract_id] = run
    return completed


def render_summary_markdown(run_label: str, split: str, summary: dict[str, Any]) -> str:
    """Render an evaluation summary dictionary into a readable GitHub-flavored Markdown report."""
    lines = [
        f"# Evaluation Report — `{run_label}` ({split} split)",
        "",
        "## Headline Metrics",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Contracts evaluated | {summary['num_evaluated']} / {summary['num_contracts']} (skipped: {summary['skipped_too_long']}) |",
        f"| **Span Micro F1** (Jaccard >= {summary['threshold']:.1f}) | **{summary['span_micro']['f1']:.4f}** (P={summary['span_micro']['precision']:.4f}, R={summary['span_micro']['recall']:.4f}) |",
        f"| **Span Macro F1** (Jaccard >= {summary['threshold']:.1f}) | **{summary['span_macro']['f1']:.4f}** (P={summary['span_macro']['precision']:.4f}, R={summary['span_macro']['recall']:.4f}) |",
        f"| **Presence Micro F1** | **{summary['presence_micro']['f1']:.4f}** (P={summary['presence_micro']['precision']:.4f}, R={summary['presence_micro']['recall']:.4f}) |",
        f"| **Presence Macro F1** | **{summary['presence_macro']['f1']:.4f}** (P={summary['presence_macro']['precision']:.4f}, R={summary['presence_macro']['recall']:.4f}) |",
        f"| Hallucination rate | {summary['hallucination_rate'] * 100:.2f}% ({summary['hallucinated_quotes']}/{summary['total_quotes']} quotes) |",
        f"| Absent-clause FP rate | {summary['absent_fp_rate'] * 100:.2f}% ({summary['absent_fp_count']}/{summary['absent_total_count']}) |",
        f"| Schema failure rate | {summary['schema_failure_rate'] * 100:.2f}% ({summary['schema_failures']}/{summary['num_contracts']}) |",
        f"| Cost per contract | ${summary['cost_per_contract_usd']:.5f} (total: ${summary['total_cost_usd']:.4f}) |",
        f"| Latency p50 / p95 | {summary['latency_p50_ms']:.1f} ms / {summary['latency_p95_ms']:.1f} ms |",
        "",
        "## Per-Category Breakdown",
        "",
        "| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for cat, stats in summary["per_category"].items():
        lines.append(
            f"| {cat} | {stats['presence']['f1']:.4f} | "
            f"{stats['span']['precision']:.4f} | {stats['span']['recall']:.4f} | "
            f"{stats['span']['f1']:.4f} | {stats['absent_fp_rate'] * 100:.1f}% | "
            f"{stats['hallucination_rate'] * 100:.1f}% |"
        )

    lines.extend(
        [
            "",
            "## Jaccard Threshold Sensitivity",
            "",
            "| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |",
            "|---:|---:|---:|---:|---:|",
        ]
    )
    for th_key, s in summary.get("threshold_sensitivity", {}).items():
        lines.append(
            f"| >= {th_key} | {s['span_micro_precision']:.4f} | {s['span_micro_recall']:.4f} | "
            f"{s['span_micro_f1']:.4f} | {s['span_macro_f1']:.4f} |"
        )
    lines.append("")
    return "\n".join(lines)


def _write_per_contract_csv(
    contracts: list[ContractRecord],
    runs: list[ExtractionRun],
    csv_path: Path,
    threshold: float = 0.5,
) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "contract_id",
        "approx_tokens",
        "span_tp",
        "span_fp",
        "span_fn",
        "pres_tp",
        "pres_fp",
        "pres_fn",
        "pres_tn",
        "hallucinated_quotes",
        "total_quotes",
        "schema_failed",
        "skipped_too_long",
        "input_tokens",
        "output_tokens",
        "cost_usd",
        "latency_ms",
        "cached",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for contract, run in zip(contracts, runs, strict=True):
            s_tp = s_fp = s_fn = p_tp = p_fp = p_fn = p_tn = hall = tot_q = 0
            pred_map = run.extraction.by_category() if run.extraction is not None else {}
            for cat in CATEGORIES:
                gold = contract.gold.get(cat, [])
                item = pred_map.get(cat)
                pred_present = bool(item.present) if item is not None else False
                pred = list(item.quotes) if (item is not None and pred_present) else []

                if pred_present and gold:
                    p_tp += 1
                elif pred_present and not gold:
                    p_fp += 1
                elif not pred_present and gold:
                    p_fn += 1
                else:
                    p_tn += 1

                tp, fp, fn, _ = match_spans_1to1(pred, gold, threshold=threshold)
                s_tp += tp
                s_fp += fp
                s_fn += fn
                for q in pred:
                    tot_q += 1
                    if not quote_in_contract(q, contract.text):
                        hall += 1

            writer.writerow(
                {
                    "contract_id": contract.id,
                    "approx_tokens": contract.approx_tokens,
                    "span_tp": s_tp,
                    "span_fp": s_fp,
                    "span_fn": s_fn,
                    "pres_tp": p_tp,
                    "pres_fp": p_fp,
                    "pres_fn": p_fn,
                    "pres_tn": p_tn,
                    "hallucinated_quotes": hall,
                    "total_quotes": tot_q,
                    "schema_failed": run.schema_failed,
                    "skipped_too_long": run.skipped_too_long,
                    "input_tokens": run.input_tokens,
                    "output_tokens": run.output_tokens,
                    "cost_usd": run.cost_usd,
                    "latency_ms": run.latency_ms,
                    "cached": run.cached,
                }
            )


def run_evaluation(
    extractor: BaseExtractor,
    split: str = "dev",
    run_label: str | None = None,
    output_dir: Path | None = None,
    raw_dir: Path | None = None,
    cuad_path: Path | None = None,
    splits_path: Path | None = None,
    categories: tuple[str, ...] | list[str] = CATEGORIES,
    threshold: float = 0.5,
    limit: int | None = None,
    resume: bool = True,
    show_progress: bool = True,
    max_workers: int = 1,
) -> tuple[dict[str, Any], list[ExtractionRun]]:
    """Run an extractor over a CUAD split with checkpoint resume and artifact export."""
    contracts = load_split_contracts(
        split=split,
        cuad_path=cuad_path,
        splits_path=splits_path,
        categories=categories,
        limit=limit,
    )
    label = run_label or f"{extractor.name}_{split}"
    out_dir = Path(output_dir) if output_dir is not None else RESULTS_DIR / split
    r_dir = Path(raw_dir) if raw_dir is not None else RESULTS_DIR / "raw"
    out_dir.mkdir(parents=True, exist_ok=True)
    r_dir.mkdir(parents=True, exist_ok=True)

    checkpoint_path = r_dir / f"{label}.jsonl"
    completed = _load_checkpoint(checkpoint_path) if resume else {}
    if not resume and checkpoint_path.exists():
        checkpoint_path.unlink()

    pending = [c for c in contracts if c.id not in completed]
    results_by_id: dict[str, ExtractionRun] = dict(completed)
    write_lock = threading.Lock()

    def _run_one(contract: ContractRecord) -> ExtractionRun:
        run = extractor.extract(
            contract_text=contract.text,
            contract_id=contract.id,
            categories=categories,
        )
        with write_lock, checkpoint_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(_serialize_run(run), ensure_ascii=False) + "\n")
        return run

    if max_workers > 1 and len(pending) > 1:
        pbar = (
            tqdm(total=len(contracts), initial=len(completed), desc=f"Evaluating {label}", unit="contract")
            if show_progress
            else None
        )
        pool = ThreadPoolExecutor(max_workers=max_workers)
        try:
            futures = {pool.submit(_run_one, c): c.id for c in pending}
            for fut in as_completed(futures):
                run = fut.result()
                results_by_id[run.contract_id] = run
                if pbar is not None:
                    pbar.update(1)
        except Exception:
            pool.shutdown(wait=False, cancel_futures=True)
            raise
        else:
            pool.shutdown(wait=True)
        finally:
            if pbar is not None:
                pbar.close()
    else:
        iterator = (
            tqdm(contracts, desc=f"Evaluating {label}", unit="contract")
            if show_progress
            else contracts
        )
        for contract in iterator:
            if contract.id in results_by_id:
                continue
            results_by_id[contract.id] = _run_one(contract)

    runs = [results_by_id[c.id] for c in contracts]

    summary = evaluate_predictions(
        contracts=contracts,
        runs=runs,
        categories=categories,
        threshold=threshold,
    )
    summary["bootstrap_95_ci"] = bootstrap_confidence_intervals(
        contracts=contracts,
        runs=runs,
        categories=categories,
        threshold=threshold,
    )
    summary["run_label"] = label
    summary["extractor"] = extractor.name
    summary["split"] = split

    summary_json = out_dir / f"{label}_summary.json"
    summary_md = out_dir / f"{label}_summary.md"
    per_contract_csv = out_dir / f"{label}_per_contract.csv"

    with summary_json.open("w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    summary_md.write_text(render_summary_markdown(label, split, summary), encoding="utf-8")
    _write_per_contract_csv(contracts, runs, per_contract_csv, threshold=threshold)

    return summary, runs


def extract_error_cases(
    contracts: list[ContractRecord],
    runs: list[ExtractionRun],
    top_n: int = 20,
    threshold: float = 0.5,
) -> list[dict[str, Any]]:
    """Identify and classify the worst `top_n` contract-category errors for qualitative inspection."""
    cases: list[dict[str, Any]] = []

    for contract, run in zip(contracts, runs, strict=True):
        if run.extraction is None:
            cases.append(
                {
                    "contract_id": contract.id,
                    "category": "ALL",
                    "error_type": "schema_or_length_failure",
                    "best_jaccard": 0.0,
                    "gold_spans": [],
                    "pred_quotes": [],
                    "detail": run.error or "No extraction returned",
                }
            )
            continue

        pred_map = run.extraction.by_category()
        for cat in CATEGORIES:
            gold = contract.gold.get(cat, [])
            item = pred_map.get(cat)
            pred = list(item.quotes) if (item is not None and item.present) else []
            tp, fp, fn, best_j = match_spans_1to1(pred, gold, threshold=threshold)
            if fp == 0 and fn == 0:
                continue

            hallucinated = [q for q in pred if not quote_in_contract(q, contract.text)]
            if hallucinated:
                err_type = "hallucinated_quote"
            elif not gold and pred:
                err_type = "false_positive_on_absent"
            elif gold and not pred:
                err_type = "missed_clause"
            elif best_j >= 0.2:
                err_type = "partial_span_mismatch"
            else:
                err_type = "wrong_span_low_overlap"

            cases.append(
                {
                    "contract_id": contract.id,
                    "category": cat,
                    "error_type": err_type,
                    "best_jaccard": best_j,
                    "gold_spans": gold,
                    "pred_quotes": pred,
                    "detail": f"tp={tp}, fp={fp}, fn={fn}",
                }
            )

    severity_rank = {
        "schema_or_length_failure": 0,
        "hallucinated_quote": 1,
        "false_positive_on_absent": 2,
        "wrong_span_low_overlap": 3,
        "missed_clause": 4,
        "partial_span_mismatch": 5,
    }
    cases.sort(key=lambda c: (severity_rank.get(c["error_type"], 9), c["best_jaccard"], c["contract_id"]))
    return cases[:top_n]


def export_error_analysis(
    raw_jsonl_path: Path,
    split: str = "dev",
    output_md: Path | None = None,
    top_n: int = 20,
    threshold: float = 0.5,
) -> list[dict[str, Any]]:
    """Export top-N errors from a saved raw JSONL run into a structured Markdown review sheet."""
    contracts = load_split_contracts(split=split)
    run_map = _load_checkpoint(raw_jsonl_path)
    aligned_contracts: list[ContractRecord] = []
    aligned_runs: list[ExtractionRun] = []
    for c in contracts:
        if c.id in run_map:
            aligned_contracts.append(c)
            aligned_runs.append(run_map[c.id])

    cases = extract_error_cases(aligned_contracts, aligned_runs, top_n=top_n, threshold=threshold)

    # Count by error type across ALL errors in the run
    all_errors = extract_error_cases(aligned_contracts, aligned_runs, top_n=10_000, threshold=threshold)
    type_counts: dict[str, int] = {}
    for err in all_errors:
        type_counts[err["error_type"]] = type_counts.get(err["error_type"], 0) + 1

    lines = [
        f"# Error Analysis — `{raw_jsonl_path.stem}` ({split})",
        "",
        f"Total contract-category errors: **{len(all_errors)}**",
        "",
        "## Error Type Distribution",
        "",
        "| Error Type | Count | Share |",
        "|---|---:|---:|",
    ]
    for etype, cnt in sorted(type_counts.items(), key=lambda x: x[1], reverse=True):
        pct = (cnt / len(all_errors) * 100.0) if all_errors else 0.0
        lines.append(f"| `{etype}` | {cnt} | {pct:.1f}% |")

    lines.extend(["", f"## Top {len(cases)} Worst Cases for Manual Review", ""])
    for idx, case in enumerate(cases, start=1):
        gold_preview = " | ".join(s[:220].replace("\n", " ") for s in case["gold_spans"]) or "(none)"
        pred_preview = " | ".join(s[:220].replace("\n", " ") for s in case["pred_quotes"]) or "(none)"
        lines.extend(
            [
                f"### {idx}. `{case['contract_id']}` — **{case['category']}** (`{case['error_type']}`)",
                f"- Best Jaccard: `{case['best_jaccard']:.4f}` ({case['detail']})",
                f"- **Gold:** {gold_preview}",
                f"- **Pred:** {pred_preview}",
                "",
            ]
        )

    if output_md is not None:
        output_md.parent.mkdir(parents=True, exist_ok=True)
        output_md.write_text("\n".join(lines), encoding="utf-8")

    return cases


def build_comparison_table(summary_paths: list[Path]) -> tuple[list[dict[str, Any]], str]:
    """Combine multiple `*_summary.json` files into a sorted comparison table."""
    rows: list[dict[str, Any]] = []
    for path in summary_paths:
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        rows.append(
            {
                "config": data.get("run_label", path.stem),
                "split": data.get("split", ""),
                "span_f1_micro": data["span_micro"]["f1"],
                "span_f1_macro": data["span_macro"]["f1"],
                "presence_f1_micro": data["presence_micro"]["f1"],
                "hallucination_pct": round(data["hallucination_rate"] * 100.0, 2),
                "absent_fpr_pct": round(data["absent_fp_rate"] * 100.0, 2),
                "schema_fail_pct": round(data["schema_failure_rate"] * 100.0, 2),
                "cost_per_contract_usd": data["cost_per_contract_usd"],
                "latency_p50_ms": data["latency_p50_ms"],
                "latency_p95_ms": data["latency_p95_ms"],
            }
        )

    rows.sort(key=lambda r: r["span_f1_micro"], reverse=True)

    lines = [
        "| Configuration | Split | Span F1 (Micro) | Span F1 (Macro) | Presence F1 | Hallucination | Absent FPR | Cost / Contract | Latency p50 / p95 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| `{r['config']}` | {r['split']} | **{r['span_f1_micro']:.4f}** | "
            f"{r['span_f1_macro']:.4f} | {r['presence_f1_micro']:.4f} | "
            f"{r['hallucination_pct']:.2f}% | {r['absent_fpr_pct']:.1f}% | "
            f"${r['cost_per_contract_usd']:.5f} | "
            f"{r['latency_p50_ms']:.0f} / {r['latency_p95_ms']:.0f} ms |"
        )
    return rows, "\n".join(lines) + "\n"


def _pretty_plot_label(raw: str) -> str:
    """Convert run labels into compact, readable chart annotations."""
    mapping = {
        "baseline_keywords_test": "Regex Baseline (test)",
        "baseline_keywords_dev": "Regex Baseline (dev)",
        "full_context_flash_lite_v2_raw_test": "Gemini 3.5 Flash-Lite\nFull Context (raw)",
        "full_context_flash_lite_v2_strict_verified_test": "Gemini 3.5 Flash-Lite\nFull + Strict Verify",
        "full_context_flash_lite_v2_sec_verified_test": "Gemini 3.5 Flash-Lite\nFull + SEC Verify",
        "chunked_bm25_flash_lite_v2_raw_test": "Gemini 3.5 Flash-Lite\nBM25 Chunked (raw)",
        "chunked_bm25_flash_lite_v2_strict_verified_test": "Gemini 3.5 Flash-Lite\nBM25 + Strict Verify",
        "chunked_bm25_flash_lite_v2_sec_verified_test": "Gemini 3.5 Flash-Lite\nBM25 + SEC Verify",
        "full_context_gemini31_flash_lite_v2_raw_test": "Gemini 3.1 Flash-Lite\nFull Context (raw)",
        "full_context_gemini31_flash_lite_v2_verified_test": "Gemini 3.1 Flash-Lite\nFull + Strict Verify",
        "chunked_bm25_gemini31_flash_lite_v2_raw_test": "Gemini 3.1 Flash-Lite\nBM25 Chunked (raw)",
        "chunked_bm25_gemini31_flash_lite_v2_verified_test": "Gemini 3.1 Flash-Lite\nBM25 + Strict Verify",
        "expA_full_flash_lite_v1_dev": "3.5 Flash-Lite (v1)",
        "expA_full_flash_lite_v2_dev": "3.5 Flash-Lite (v2)",
        "expA_full_flash_lite_v3_dev": "3.5 Flash-Lite (v3)",
        "expB_full_gemini35flash_v2_dev": "Gemini 3.5 Flash (v2)",
        "expC_chunked_bm25_flash_lite_v2_dev": "3.5 Flash-Lite BM25 (v2)",
        "expD_per_category_flash_lite_v2_dev15": "3.5 Flash-Lite Per-Cat (n=15)",
    }
    return mapping.get(raw, raw)


def plot_f1_vs_cost(summary_paths: list[Path], output_png: Path) -> Path:
    """Generate a clean, non-overlapping portfolio-ready F1 vs Cost/Contract scatter chart."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows, _ = build_comparison_table(summary_paths)
    if not rows:
        raise ValueError("No summary JSON files provided to plot.")

    # Load optional 95% bootstrap CIs keyed by run_label
    ci_by_config: dict[str, tuple[float, float]] = {}
    for p in summary_paths:
        data = json.loads(p.read_text(encoding="utf-8"))
        ci = data.get("bootstrap_95_ci", {}).get("span_micro_f1")
        if ci:
            lbl = data.get("run_label", p.stem)
            ci_by_config[lbl] = (float(ci["ci_low"]), float(ci["ci_high"]))

    fig, ax = plt.subplots(figsize=(10.8, 6.2), dpi=180)
    costs = [r["cost_per_contract_usd"] * 100.0 for r in rows]  # US cents per contract
    span_f1s = [r["span_f1_micro"] for r in rows]
    pres_f1s = [r["presence_f1_micro"] for r in rows]

    # Plot Pareto frontier line on Span F1
    by_cost = sorted(zip(costs, span_f1s, strict=True), key=lambda p: (p[0], -p[1]))
    frontier_x: list[float] = []
    frontier_y: list[float] = []
    best_so_far = -1.0
    for cx, cy in by_cost:
        if cy > best_so_far:
            frontier_x.append(cx)
            frontier_y.append(cy)
            best_so_far = cy
    if len(frontier_x) >= 2:
        ax.plot(
            frontier_x,
            frontier_y,
            linestyle="--",
            linewidth=1.4,
            color="#93c5fd",
            label="Span F1 Pareto Frontier",
            zorder=2,
        )

    # Optional 95% bootstrap CI error bars on Span Micro F1
    has_ci = False
    for r, x, y in zip(rows, costs, span_f1s, strict=True):
        if r["config"] in ci_by_config:
            lo, hi = ci_by_config[r["config"]]
            ax.errorbar(
                x,
                y,
                yerr=[[max(0.0, y - lo)], [max(0.0, hi - y)]],
                fmt="none",
                ecolor="#93c5fd",
                elinewidth=1.4,
                capsize=3,
                zorder=3,
            )
            has_ci = True

    span_label = (
        "Span Micro F1 (Jaccard >= 0.5, ±95% bootstrap CI)"
        if has_ci
        else "Span Micro F1 (Jaccard >= 0.5)"
    )
    ax.scatter(costs, span_f1s, s=105, color="#1d4ed8", edgecolors="white", linewidth=0.8, label=span_label, zorder=4)
    ax.scatter(costs, pres_f1s, s=80, marker="^", color="#059669", edgecolors="white", linewidth=0.6, alpha=0.85, label="Presence Micro F1", zorder=3)

    # Place non-overlapping annotations by sorting points by (cost, span_f1) and alternating vertical offsets
    indexed = sorted(
        enumerate(zip(rows, costs, span_f1s, strict=True)),
        key=lambda item: (round(item[1][1], 4), item[1][2]),
    )
    explicit_offsets: dict[str, tuple[int, int, str]] = {
        "baseline_keywords_test": (12, 10, "left"),
        "baseline_keywords_dev": (12, 10, "left"),
        "chunked_bm25_gemini31_flash_lite_v2_raw_test": (-16, 26, "right"),
        "chunked_bm25_gemini31_flash_lite_v2_verified_test": (-18, -36, "right"),
        "full_context_gemini31_flash_lite_v2_raw_test": (-18, -56, "right"),
        "full_context_gemini31_flash_lite_v2_verified_test": (-10, -48, "right"),
        "chunked_bm25_flash_lite_v2_raw_test": (0, 44, "center"),
        "chunked_bm25_flash_lite_v2_sec_verified_test": (6, -54, "center"),
        "chunked_bm25_flash_lite_v2_strict_verified_test": (14, -46, "left"),
        "full_context_flash_lite_v2_raw_test": (16, 26, "left"),
        "full_context_flash_lite_v2_sec_verified_test": (16, -24, "left"),
        "full_context_flash_lite_v2_strict_verified_test": (16, -42, "left"),
        "expC_chunked_bm25_flash_lite_v2_dev": (-14, 24, "right"),
        "expA_full_flash_lite_v2_dev": (16, 36, "left"),
        "expA_full_flash_lite_v3_dev": (20, -24, "left"),
        "expA_full_flash_lite_v1_dev": (-12, -38, "right"),
        "expD_per_category_flash_lite_v2_dev15": (-14, 18, "right"),
        "expB_full_gemini35flash_v2_dev": (14, 14, "left"),
    }
    fallback_offsets = [(12, 16, "left"), (-12, -34, "right"), (14, 28, "left"), (-14, -42, "right")]
    for rank, (_, (r, x, y)) in enumerate(indexed):
        dx, dy, ha = explicit_offsets.get(r["config"], fallback_offsets[rank % len(fallback_offsets)])
        ax.annotate(
            _pretty_plot_label(r["config"]),
            (x, y),
            textcoords="offset points",
            xytext=(dx, dy),
            ha=ha,
            fontsize=8.2,
            color="#111827",
            bbox={"boxstyle": "round,pad=0.22", "facecolor": "white", "edgecolor": "#d1d5db", "alpha": 0.9},
            arrowprops={"arrowstyle": "-", "color": "#9ca3af", "lw": 0.8},
            zorder=5,
        )

    max_cost = max(costs) if costs else 1.0
    ax.set_xlim(-max_cost * 0.06, max_cost * 1.38 + 0.05)
    ax.set_ylim(0.15, 1.02)
    ax.set_title("CUAD Clause Extraction: Quality (F1) vs Cost per Contract", fontsize=12.5, fontweight="bold", pad=14)
    ax.set_xlabel("Cost per Contract (US cents)", fontsize=10.5)
    ax.set_ylabel("Micro F1 Score", fontsize=10.5)
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend(frameon=True, loc="lower right", fontsize=9)
    fig.tight_layout()

    output_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_png)
    plt.close(fig)
    return output_png
