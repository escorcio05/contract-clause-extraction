"""Exploratory data analysis (EDA) script for CUAD v1.

Generates verified statistics on contract lengths (chars, words, approx tokens),
context-window overflow counts, and category prevalence, saving a summary report
to `results/data_summary.md` and `results/data_summary.json`.
"""

from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

from clausex.config import CATEGORIES, DATA_DIR, RESULTS_DIR
from clausex.data import load_cuad_contracts


def percentile(values: list[int], pct: float) -> float:
    """Compute linear-interpolated percentile over a sorted list."""
    ordered = sorted(values)
    if not ordered:
        return 0.0
    k = (len(ordered) - 1) * (pct / 100.0)
    f = int(k)
    c = min(f + 1, len(ordered) - 1)
    return ordered[f] + (ordered[c] - ordered[f]) * (k - f)


def compute_dataset_summary(cuad_path: Path) -> dict:
    """Compute descriptive statistics across all 510 CUAD v1 contracts."""
    all_contracts = load_cuad_contracts(cuad_path=cuad_path, categories=None)
    contracts = list(all_contracts.values())
    n = len(contracts)

    char_counts = [c.char_count for c in contracts]
    word_counts = [c.word_count for c in contracts]
    token_counts = [c.approx_tokens for c in contracts]

    total_annotations_all = sum(
        len(spans) for c in contracts for spans in c.gold.values()
    )

    category_stats = []
    for cat in CATEGORIES:
        present_contracts = [c for c in contracts if c.gold.get(cat)]
        span_counts = [len(c.gold[cat]) for c in present_contracts]
        span_lengths = [
            len(span.split()) for c in present_contracts for span in c.gold[cat]
        ]
        present = len(present_contracts)
        absent = n - present
        category_stats.append(
            {
                "category": cat,
                "present_contracts": present,
                "absent_contracts": absent,
                "prevalence_pct": round((present / n) * 100.0, 1),
                "total_spans": sum(span_counts),
                "avg_spans_when_present": round(statistics.mean(span_counts), 2)
                if span_counts
                else 0.0,
                "median_span_words": round(statistics.median(span_lengths), 1)
                if span_lengths
                else 0.0,
            }
        )

    return {
        "total_contracts": n,
        "total_categories_in_cuad": 41,
        "selected_categories": len(CATEGORIES),
        "total_annotations_all_41_categories": total_annotations_all,
        "length_chars": {
            "min": min(char_counts),
            "median": round(statistics.median(char_counts)),
            "mean": round(statistics.mean(char_counts)),
            "p95": round(percentile(char_counts, 95)),
            "max": max(char_counts),
        },
        "length_words": {
            "min": min(word_counts),
            "median": round(statistics.median(word_counts)),
            "mean": round(statistics.mean(word_counts)),
            "p95": round(percentile(word_counts, 95)),
            "max": max(word_counts),
        },
        "length_approx_tokens": {
            "min": min(token_counts),
            "median": round(statistics.median(token_counts)),
            "mean": round(statistics.mean(token_counts)),
            "p95": round(percentile(token_counts, 95)),
            "max": max(token_counts),
        },
        "exceeds_context_limits": {
            "gt_32k_tokens": sum(1 for t in token_counts if t > 32_000),
            "gt_64k_tokens": sum(1 for t in token_counts if t > 64_000),
            "gt_100k_tokens_haiku_long_tier": sum(1 for t in token_counts if t > 100_000),
            "gt_200k_tokens": sum(1 for t in token_counts if t > 200_000),
        },
        "categories": category_stats,
    }


def render_markdown(summary: dict) -> str:
    """Format EDA summary as a clean Markdown report."""
    tok = summary["length_approx_tokens"]
    w = summary["length_words"]
    ch = summary["length_chars"]
    ov = summary["exceeds_context_limits"]

    lines = [
        "# CUAD v1 Dataset Summary",
        "",
        f"- **Total contracts:** {summary['total_contracts']}",
        f"- **Total annotations (all 41 categories):** {summary['total_annotations_all_41_categories']:,}",
        f"- **Selected categories for evaluation:** {summary['selected_categories']} / {summary['total_categories_in_cuad']}",
        "",
        "## Contract Length Distribution",
        "",
        "| Unit | Min | Median | Mean | P95 | Max |",
        "|---|---:|---:|---:|---:|---:|",
        f"| Characters | {ch['min']:,} | {ch['median']:,} | {ch['mean']:,} | {ch['p95']:,} | {ch['max']:,} |",
        f"| Words | {w['min']:,} | {w['median']:,} | {w['mean']:,} | {w['p95']:,} | {w['max']:,} |",
        f"| Approx. Tokens (~4 chars/tok) | {tok['min']:,} | {tok['median']:,} | {tok['mean']:,} | {tok['p95']:,} | {tok['max']:,} |",
        "",
        "## Context Window Headroom",
        "",
        f"- Contracts > 32K approx. tokens: **{ov['gt_32k_tokens']}** / {summary['total_contracts']}",
        f"- Contracts > 64K approx. tokens: **{ov['gt_64k_tokens']}** / {summary['total_contracts']}",
        f"- Contracts > 100K approx. tokens (Haiku 5.5 long-context pricing tier): **{ov['gt_100k_tokens_haiku_long_tier']}** / {summary['total_contracts']}",
        f"- Contracts > 200K approx. tokens: **{ov['gt_200k_tokens']}** / {summary['total_contracts']}",
        "",
        "## Selected Category Prevalence (All 510 Contracts)",
        "",
        "| Category | Present | Absent | Prevalence | Total Spans | Avg Spans (when present) | Median Span Words |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in summary["categories"]:
        lines.append(
            f"| {row['category']} | {row['present_contracts']} | {row['absent_contracts']} | "
            f"{row['prevalence_pct']:.1f}% | {row['total_spans']} | "
            f"{row['avg_spans_when_present']:.2f} | {row['median_span_words']:.1f} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Explore CUAD v1 dataset statistics.")
    parser.add_argument("--cuad-path", type=Path, default=DATA_DIR / "CUADv1.json")
    parser.add_argument("--output-dir", type=Path, default=RESULTS_DIR)
    args = parser.parse_args()

    summary = compute_dataset_summary(args.cuad_path)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    json_out = args.output_dir / "data_summary.json"
    md_out = args.output_dir / "data_summary.md"

    with json_out.open("w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    md_text = render_markdown(summary)
    md_out.write_text(md_text, encoding="utf-8")
    print(md_text)
    print(f"Saved: {json_out} and {md_out}")


if __name__ == "__main__":
    main()
