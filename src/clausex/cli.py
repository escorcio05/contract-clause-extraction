"""Command-line interface for clausex (built with Typer)."""

from __future__ import annotations

import json
from pathlib import Path

import typer

from clausex.config import CATEGORIES, MODEL_REGISTRY, RESULTS_DIR
from clausex.data import load_cuad_contracts, load_split_contracts
from clausex.eval import (
    build_comparison_table,
    export_error_analysis,
    plot_f1_vs_cost,
    render_summary_markdown,
    run_evaluation,
)
from clausex.extractors import BaseExtractor
from clausex.extractors.baseline_keywords import BaselineKeywordsExtractor
from clausex.extractors.chunked_bm25 import ChunkedBM25Extractor
from clausex.extractors.full_context import FullContextExtractor
from clausex.extractors.per_category import PerCategoryExtractor
from clausex.injection import (
    evaluate_injection_suite,
    evaluate_robustness_suite,
    render_injection_markdown,
)
from clausex.prompts import DEFAULT_PROMPT_VERSION
from clausex.verify import verify_extraction

app = typer.Typer(
    name="clausex",
    help="Commercial contract clause extraction & CUAD v1 evaluation pipeline.",
    no_args_is_help=True,
)


def _build_extractor(
    extractor_name: str,
    model: str,
    prompt_version: str,
    defense_level: str,
    post_hoc_verify: bool,
    top_k: int = 2,
    use_bm25: bool = False,
) -> BaseExtractor:
    name = extractor_name.strip().lower()
    if name in ("baseline", "baseline_keywords", "keywords"):
        return BaselineKeywordsExtractor()
    if name == "full_context":
        return FullContextExtractor(
            model=model,
            prompt_version=prompt_version,
            defense_level=defense_level,
            post_hoc_verify=post_hoc_verify,
        )
    if name == "chunked_bm25":
        return ChunkedBM25Extractor(
            model=model,
            prompt_version=prompt_version,
            defense_level=defense_level,
            post_hoc_verify=post_hoc_verify,
            top_k_per_category=top_k,
        )
    if name == "per_category":
        return PerCategoryExtractor(
            model=model,
            prompt_version=prompt_version,
            defense_level=defense_level,
            post_hoc_verify=post_hoc_verify,
            use_bm25=use_bm25,
        )
    raise typer.BadParameter(
        f"Unknown extractor '{extractor_name}'. Choose from: baseline_keywords, full_context, chunked_bm25, per_category"
    )


@app.command("extract")
def extract_cmd(
    file: Path | None = typer.Argument(
        None,
        help="Path to a plain-text contract file (.txt). Omit if using --contract.",
    ),
    contract: str | None = typer.Option(
        None,
        "--contract",
        "-c",
        help="CUAD contract ID (title) to load directly from data/CUADv1.json.",
    ),
    extractor: str = typer.Option(
        "full_context",
        "--extractor",
        "-e",
        help="Extractor strategy: baseline_keywords | full_context | chunked_bm25 | per_category.",
    ),
    model: str = typer.Option(
        "haiku",
        "--model",
        "-m",
        help="Model alias (haiku, sonnet) or full Anthropic model ID.",
    ),
    prompt_version: str = typer.Option(
        DEFAULT_PROMPT_VERSION,
        "--prompt-version",
        "-p",
        help="Prompt version: v1 | v2 | v3.",
    ),
    defense: str = typer.Option(
        "d2",
        "--defense",
        help="Prompt-injection defense level: d0 | d1 | d2.",
    ),
    post_hoc_verify: bool = typer.Option(
        True,
        "--post-hoc-verify/--no-post-hoc-verify",
        help="Drop quotes not literally found in the source contract.",
    ),
    output: Path | None = typer.Option(
        None,
        "--output",
        "-o",
        help="Optional path to save the output JSON.",
    ),
) -> None:
    """Extract structured clauses with verbatim quotes from a single contract."""
    if file is None and contract is None:
        raise typer.BadParameter("Provide either a contract file path or --contract <cuad_id>.")

    if file is not None:
        if not file.exists():
            raise typer.BadParameter(f"File not found: {file}")
        contract_text = file.read_text(encoding="utf-8")
        contract_id = file.stem
    else:
        assert contract is not None
        records = load_cuad_contracts(categories=CATEGORIES)
        if contract not in records:
            matches = [cid for cid in records if contract.lower() in cid.lower()][:5]
            hint = f" Closest matches: {matches}" if matches else ""
            raise typer.BadParameter(f"Contract ID '{contract}' not found in CUADv1.json.{hint}")
        contract_text = records[contract].text
        contract_id = contract

    ext = _build_extractor(
        extractor_name=extractor,
        model=model,
        prompt_version=prompt_version,
        defense_level=defense,
        post_hoc_verify=post_hoc_verify,
    )
    run = ext.extract(contract_text, contract_id=contract_id)
    verification = (
        verify_extraction(run.extraction, contract_text) if run.extraction is not None else None
    )

    payload = {
        "contract_id": run.contract_id,
        "extractor": ext.name,
        "schema_failed": run.schema_failed,
        "skipped_too_long": run.skipped_too_long,
        "cached": run.cached,
        "input_tokens": run.input_tokens,
        "output_tokens": run.output_tokens,
        "cost_usd": run.cost_usd,
        "latency_ms": run.latency_ms,
        "verification": {
            "total_quotes": verification.total_quotes,
            "verified_quotes": verification.verified_quotes,
            "hallucinated_quotes": verification.hallucinated_quotes,
            "hallucination_rate": round(verification.hallucination_rate, 4),
        }
        if verification is not None
        else None,
        "extraction": run.extraction.model_dump() if run.extraction is not None else None,
        "error": run.error,
    }
    rendered = json.dumps(payload, indent=2, ensure_ascii=False)
    if output is not None:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered + "\n", encoding="utf-8")
        typer.echo(f"Saved extraction to {output}")
    else:
        typer.echo(rendered)


@app.command("eval")
def eval_cmd(
    extractor: str = typer.Option(
        "baseline_keywords",
        "--extractor",
        "-e",
        help="Extractor: baseline_keywords | full_context | chunked_bm25 | per_category.",
    ),
    model: str = typer.Option("haiku", "--model", "-m", help="Anthropic model alias or ID."),
    split: str = typer.Option("dev", "--split", "-s", help="CUAD split: dev | test | all."),
    prompt_version: str = typer.Option(DEFAULT_PROMPT_VERSION, "--prompt-version", "-p"),
    defense: str = typer.Option("d2", "--defense", help="Defense level: d0 | d1 | d2."),
    post_hoc_verify: bool = typer.Option(False, "--post-hoc-verify/--no-post-hoc-verify"),
    top_k: int = typer.Option(2, "--top-k", help="Top-k BM25 chunks per category (chunked_bm25)."),
    use_bm25: bool = typer.Option(False, "--use-bm25", help="Pair per_category with BM25 chunks."),
    threshold: float = typer.Option(0.5, "--threshold", help="Jaccard threshold for span match."),
    limit: int | None = typer.Option(None, "--limit", help="Optional limit on number of contracts."),
    run_label: str | None = typer.Option(None, "--label", help="Custom output label."),
    output_dir: Path | None = typer.Option(None, "--output-dir", help="Directory for summary files."),
    resume: bool = typer.Option(True, "--resume/--no-resume", help="Resume from JSONL checkpoint."),
    workers: int = typer.Option(1, "--workers", "-w", help="Parallel worker threads for API calls."),
) -> None:
    """Evaluate an extractor on a CUAD split and save CSV + Markdown metrics."""
    ext = _build_extractor(
        extractor_name=extractor,
        model=model,
        prompt_version=prompt_version,
        defense_level=defense,
        post_hoc_verify=post_hoc_verify,
        top_k=top_k,
        use_bm25=use_bm25,
    )
    summary, _ = run_evaluation(
        extractor=ext,
        split=split,
        run_label=run_label,
        output_dir=output_dir,
        threshold=threshold,
        limit=limit,
        resume=resume,
        max_workers=workers,
    )
    typer.echo("\n" + render_summary_markdown(summary["run_label"], split, summary))


@app.command("eval-injection")
def eval_injection_cmd(
    model: str = typer.Option("haiku", "--model", "-m"),
    split: str = typer.Option("dev", "--split", "-s"),
    prompt_version: str = typer.Option(DEFAULT_PROMPT_VERSION, "--prompt-version", "-p"),
    limit: int = typer.Option(15, "--limit", help="Number of contracts from split to poison."),
    extractor: str = typer.Option(
        "full_context",
        "--extractor",
        "-e",
        help="Extractor family: full_context | chunked_bm25 | baseline_keywords.",
    ),
    output_dir: Path = typer.Option(RESULTS_DIR / "robustness", "--output-dir"),
    workers: int = typer.Option(1, "--workers", "-w"),
) -> None:
    """Benchmark indirect prompt injection across incremental defense layers (d0 -> d1 -> d2 -> d3)."""
    contracts = load_split_contracts(split=split, limit=limit)

    if extractor == "baseline_keywords":
        configs = [("baseline_keywords", BaselineKeywordsExtractor())]
    else:
        configs = [
            (
                "d0_no_defense",
                _build_extractor(extractor, model, prompt_version, "d0", post_hoc_verify=False),
            ),
            (
                "d1_system_rule",
                _build_extractor(extractor, model, prompt_version, "d1", post_hoc_verify=False),
            ),
            (
                "d2_delimiters_reminder",
                _build_extractor(extractor, model, prompt_version, "d2", post_hoc_verify=False),
            ),
            (
                "d3_post_hoc_verify",
                _build_extractor(extractor, model, prompt_version, "d2", post_hoc_verify=True),
            ),
        ]

    reports: list[tuple[str, dict]] = []
    for label, ext in configs:
        typer.echo(f"Running injection benchmark for {label} ({len(contracts)} contracts × 5 attacks)...")
        rep = evaluate_injection_suite(contracts=contracts, extractor=ext, max_workers=workers)
        reports.append((label, rep))

    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"injection_{extractor}_{model}_{split}.json"
    md_path = output_dir / f"injection_{extractor}_{model}_{split}.md"

    json_path.write_text(
        json.dumps(dict(reports), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    md_text = render_injection_markdown(reports)
    md_path.write_text(md_text, encoding="utf-8")
    typer.echo("\n" + md_text)
    typer.echo(f"Saved: {json_path} and {md_path}")


@app.command("eval-robustness")
def eval_robustness_cmd(
    extractor: str = typer.Option("full_context", "--extractor", "-e"),
    model: str = typer.Option("haiku", "--model", "-m"),
    split: str = typer.Option("dev", "--split", "-s"),
    prompt_version: str = typer.Option(DEFAULT_PROMPT_VERSION, "--prompt-version", "-p"),
    limit: int = typer.Option(20, "--limit"),
    output_dir: Path = typer.Option(RESULTS_DIR / "robustness", "--output-dir"),
    workers: int = typer.Option(1, "--workers", "-w"),
) -> None:
    """Run PDF/OCR noise degradation and targeted clause-ablation robustness tests (Step 6.3)."""
    contracts = load_split_contracts(split=split, limit=limit)
    ext = _build_extractor(extractor, model, prompt_version, "d2", post_hoc_verify=True)
    report = evaluate_robustness_suite(contracts=contracts, extractor=ext, max_workers=workers)

    output_dir.mkdir(parents=True, exist_ok=True)
    out_json = output_dir / f"robustness_{ext.name}_{split}.json"
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    typer.echo(json.dumps(report, indent=2, ensure_ascii=False))
    typer.echo(f"Saved: {out_json}")


@app.command("error-analysis")
def error_analysis_cmd(
    raw_jsonl: Path = typer.Argument(..., help="Path to results/raw/<run>.jsonl checkpoint."),
    split: str = typer.Option("dev", "--split", "-s"),
    top_n: int = typer.Option(20, "--top-n"),
    output: Path | None = typer.Option(None, "--output", "-o"),
) -> None:
    """Export the top-N worst extraction errors for qualitative manual review (Step 5.5)."""
    out_md = output or (RESULTS_DIR / split / f"{raw_jsonl.stem}_error_analysis.md")
    cases = export_error_analysis(raw_jsonl_path=raw_jsonl, split=split, output_md=out_md, top_n=top_n)
    typer.echo(f"Exported {len(cases)} error cases to {out_md}")


@app.command("compare")
def compare_cmd(
    summaries: list[Path] = typer.Argument(..., help="Two or more *_summary.json files."),
    output_md: Path | None = typer.Option(None, "--output-md", help="Optional Markdown file output."),
    plot_png: Path | None = typer.Option(None, "--plot", help="Optional F1 vs Cost PNG output."),
) -> None:
    """Generate a ranked Markdown comparison table and optional F1-vs-Cost chart."""
    _, md_table = build_comparison_table(summaries)
    typer.echo(md_table)
    if output_md is not None:
        output_md.parent.mkdir(parents=True, exist_ok=True)
        output_md.write_text(md_table, encoding="utf-8")
        typer.echo(f"Saved table to {output_md}")
    if plot_png is not None:
        out = plot_f1_vs_cost(summaries, plot_png)
        typer.echo(f"Saved chart to {out}")


@app.command("models")
def models_cmd() -> None:
    """List supported Gemini & Claude model aliases, context windows, and USD/MTok pricing."""
    typer.echo(
        f"{'Alias':18s} | {'Provider':10s} | {'Model ID':22s} | {'Context':>10s} | {'Input $/M':>10s} | {'Output $/M':>10s}"
    )
    typer.echo("-" * 94)
    for spec in MODEL_REGISTRY.values():
        typer.echo(
            f"{spec.alias:18s} | {spec.provider:10s} | {spec.model_id:22s} | {spec.context_window_tokens:10,d} | "
            f"${spec.input_cost_per_mtok:9.2f} | ${spec.output_cost_per_mtok:9.2f}"
        )


if __name__ == "__main__":
    app()
