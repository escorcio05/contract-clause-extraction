"""Guided runner for all live LLM experiments (Phases 5 & 6) — supports Gemini & Anthropic.

Usage:
    python scripts/run_full_benchmark.py --phase dev        # Experiments A-D on dev (50 contracts)
    python scripts/run_full_benchmark.py --phase injection  # Prompt injection + robustness on dev
    python scripts/run_full_benchmark.py --phase test       # Frozen test set (run ONCE!)
    python scripts/run_full_benchmark.py --phase charts     # Rebuild comparison tables & F1-vs-cost PNG
"""

from __future__ import annotations

import argparse
import json

from clausex.config import RESULTS_DIR, resolve_model
from clausex.data import load_split_contracts
from clausex.eval import (
    build_comparison_table,
    export_error_analysis,
    plot_f1_vs_cost,
    run_evaluation,
)
from clausex.extractors.baseline_keywords import BaselineKeywordsExtractor
from clausex.extractors.chunked_bm25 import ChunkedBM25Extractor
from clausex.extractors.full_context import FullContextExtractor
from clausex.extractors.per_category import PerCategoryExtractor
from clausex.injection import (
    evaluate_injection_suite,
    evaluate_robustness_suite,
    render_injection_markdown,
)


def estimate_split_cost(split: str, model_alias: str, limit: int | None = None) -> float:
    contracts = load_split_contracts(split=split, limit=limit)
    spec = resolve_model(model_alias)
    total = 0.0
    for c in contracts:
        in_tok = c.approx_tokens + 700
        out_tok = 650
        total += spec.estimate_cost_usd(in_tok, out_tok)
    return round(total, 4)


def run_dev_experiments(
    small_model: str = "gemini-flash-lite",
    large_model: str = "gemini-3-5-flash",
    best_prompt: str = "v2",
    workers: int = 4,
) -> None:
    print(f"\n=== Running Phase 5 Dev Experiments (dev split, n=50, workers={workers}) ===")
    print(f"Estimated max cost ({small_model}, full dev): ~${estimate_split_cost('dev', small_model):.3f}")
    print(f"Estimated max cost ({large_model}, full dev): ~${estimate_split_cost('dev', large_model):.3f}")

    # Baseline (free)
    run_evaluation(BaselineKeywordsExtractor(), split="dev", run_label="baseline_keywords_dev")

    # Experiment A — Prompt v1 vs v2 vs v3 (small model)
    for pv in ("v1", "v2", "v3"):
        run_evaluation(
            FullContextExtractor(model=small_model, prompt_version=pv, post_hoc_verify=True),
            split="dev",
            run_label=f"full_context_{small_model}_{pv}_dev",
            max_workers=workers,
        )

    # Experiment B — Model comparison (larger model with best prompt)
    run_evaluation(
        FullContextExtractor(model=large_model, prompt_version=best_prompt, post_hoc_verify=True),
        split="dev",
        run_label=f"full_context_{large_model}_{best_prompt}_dev",
        max_workers=workers,
    )

    # Experiment C — Context strategy (chunked BM25 vs full context)
    run_evaluation(
        ChunkedBM25Extractor(model=small_model, prompt_version=best_prompt, post_hoc_verify=True),
        split="dev",
        run_label=f"chunked_bm25_{small_model}_{best_prompt}_dev",
        max_workers=workers,
    )

    # Experiment D — Per-category vs single-call (15 contracts on dev)
    run_evaluation(
        PerCategoryExtractor(
            model=small_model, prompt_version=best_prompt, post_hoc_verify=True, use_bm25=True
        ),
        split="dev",
        limit=15,
        run_label=f"per_category_bm25_{small_model}_{best_prompt}_dev15",
        max_workers=workers,
    )

    # Step 5.5 — Export top-20 error analysis sheet for best dev config
    raw_file = RESULTS_DIR / "raw" / f"full_context_{small_model}_{best_prompt}_dev.jsonl"
    if raw_file.exists():
        export_error_analysis(
            raw_jsonl_path=raw_file,
            split="dev",
            output_md=RESULTS_DIR / "dev" / f"error_analysis_{small_model}_{best_prompt}_dev.md",
            top_n=20,
        )

    rebuild_tables_and_charts("dev")


def run_injection_experiments(
    small_model: str = "gemini-flash-lite",
    best_prompt: str = "v2",
    limit: int = 12,
) -> None:
    print(f"\n=== Running Phase 6 Prompt Injection & Robustness Suite (dev, n={limit}) ===")
    contracts = load_split_contracts(split="dev", limit=limit)

    defenses = [
        (
            "d0_no_defense",
            FullContextExtractor(
                model=small_model, prompt_version=best_prompt, defense_level="d0", post_hoc_verify=False
            ),
        ),
        (
            "d1_system_rule",
            FullContextExtractor(
                model=small_model, prompt_version=best_prompt, defense_level="d1", post_hoc_verify=False
            ),
        ),
        (
            "d2_delimiters_reminder",
            FullContextExtractor(
                model=small_model, prompt_version=best_prompt, defense_level="d2", post_hoc_verify=False
            ),
        ),
        (
            "d3_post_hoc_verify",
            FullContextExtractor(
                model=small_model, prompt_version=best_prompt, defense_level="d2", post_hoc_verify=True
            ),
        ),
    ]
    reports = []
    for label, ext in defenses:
        print(f"  -> Testing {label} ...")
        rep = evaluate_injection_suite(contracts=contracts, extractor=ext)
        reports.append((label, rep))

    out_dir = RESULTS_DIR / "robustness"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"injection_{small_model}_dev.json").write_text(
        json.dumps(dict(reports), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out_dir / f"injection_{small_model}_dev.md").write_text(
        render_injection_markdown(reports), encoding="utf-8"
    )

    rob_contracts = load_split_contracts(split="dev", limit=15)
    rob = evaluate_robustness_suite(
        contracts=rob_contracts,
        extractor=FullContextExtractor(
            model=small_model, prompt_version=best_prompt, defense_level="d2", post_hoc_verify=True
        ),
    )
    (out_dir / f"robustness_{small_model}_dev.json").write_text(
        json.dumps(rob, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"Saved injection & robustness reports to {out_dir}")


def run_final_test_evaluation(
    small_model: str = "gemini-flash-lite",
    large_model: str = "gemini-3-5-flash",
    best_prompt: str = "v2",
    workers: int = 4,
) -> None:
    print(f"\n=== Running Frozen Test Set Evaluation (test split, n=100, workers={workers}) ===")
    print(f"Estimated max cost ({small_model} full): ~${estimate_split_cost('test', small_model):.3f}")
    print(f"Estimated max cost ({large_model} full): ~${estimate_split_cost('test', large_model):.3f}")

    final_dir = RESULTS_DIR / "final"
    configs = [
        ("baseline_keywords_test", BaselineKeywordsExtractor()),
        (
            f"full_context_{small_model}_{best_prompt}_test",
            FullContextExtractor(
                model=small_model, prompt_version=best_prompt, defense_level="d2", post_hoc_verify=True
            ),
        ),
        (
            f"chunked_bm25_{small_model}_{best_prompt}_test",
            ChunkedBM25Extractor(
                model=small_model, prompt_version=best_prompt, defense_level="d2", post_hoc_verify=True
            ),
        ),
        (
            f"full_context_{large_model}_{best_prompt}_test",
            FullContextExtractor(
                model=large_model, prompt_version=best_prompt, defense_level="d2", post_hoc_verify=True
            ),
        ),
        (
            f"chunked_bm25_{large_model}_{best_prompt}_test",
            ChunkedBM25Extractor(
                model=large_model, prompt_version=best_prompt, defense_level="d2", post_hoc_verify=True
            ),
        ),
    ]
    for label, ext in configs:
        run_evaluation(
            ext,
            split="test",
            run_label=label,
            output_dir=final_dir,
            max_workers=1 if label == "baseline_keywords_test" else workers,
        )

    rebuild_tables_and_charts("final")


def rebuild_tables_and_charts(subdir: str = "final") -> None:
    target_dir = RESULTS_DIR / subdir
    summaries = sorted(target_dir.glob("*_summary.json"))
    if not summaries:
        print(f"No *_summary.json files found in {target_dir}")
        return
    _, md_table = build_comparison_table(summaries)
    (target_dir / "comparison_table.md").write_text(md_table, encoding="utf-8")
    plot_f1_vs_cost(summaries, target_dir / "f1_vs_cost.png")
    print(f"Updated {target_dir / 'comparison_table.md'} and {target_dir / 'f1_vs_cost.png'}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Orchestrate clausex Phase 5 & 6 benchmarks.")
    parser.add_argument(
        "--phase",
        choices=["dev", "injection", "test", "charts", "all"],
        required=True,
    )
    parser.add_argument("--small-model", default="gemini-flash-lite")
    parser.add_argument("--large-model", default="gemini-3-5-flash")
    parser.add_argument(
        "--prompt-version",
        default="v2",
        choices=["v1", "v2", "v3"],
        help="Winning prompt version selected on dev (default: v2).",
    )
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--injection-limit", type=int, default=12)
    args = parser.parse_args()

    if args.phase in ("dev", "all"):
        run_dev_experiments(
            small_model=args.small_model,
            large_model=args.large_model,
            best_prompt=args.prompt_version,
            workers=args.workers,
        )
    if args.phase in ("injection", "all"):
        run_injection_experiments(
            small_model=args.small_model,
            best_prompt=args.prompt_version,
            limit=args.injection_limit,
        )
    if args.phase in ("test", "all"):
        run_final_test_evaluation(
            small_model=args.small_model,
            large_model=args.large_model,
            best_prompt=args.prompt_version,
            workers=args.workers,
        )
    if args.phase == "charts":
        rebuild_tables_and_charts("dev")
        rebuild_tables_and_charts("final")


if __name__ == "__main__":
    main()
