"""Integration tests for eval.py runner, checkpoint resume, error analysis, comparison table, and chart."""

from __future__ import annotations

import json
from pathlib import Path

from clausex.config import CATEGORIES
from clausex.eval import (
    build_comparison_table,
    export_error_analysis,
    plot_f1_vs_cost,
    run_evaluation,
)
from clausex.extractors.baseline_keywords import BaselineKeywordsExtractor


def _setup_mini_dataset(tmp_path: Path) -> tuple[Path, Path]:
    cuad = {
        "version": "mini",
        "data": [
            {
                "title": "DOC_1",
                "paragraphs": [
                    {
                        "context": (
                            "This Agreement shall be governed by the laws of the State of New York. "
                            "Neither party may assign this Agreement without prior written consent."
                        ),
                        "qas": [
                            {
                                "id": "DOC_1__Governing Law",
                                "is_impossible": False,
                                "answers": [
                                    {
                                        "text": "This Agreement shall be governed by the laws of the State of New York.",
                                        "answer_start": 0,
                                    }
                                ],
                            },
                            {
                                "id": "DOC_1__Anti-Assignment",
                                "is_impossible": False,
                                "answers": [
                                    {
                                        "text": "Neither party may assign this Agreement without prior written consent.",
                                        "answer_start": 71,
                                    }
                                ],
                            },
                        ],
                    }
                ],
            },
            {
                "title": "DOC_2",
                "paragraphs": [
                    {
                        "context": (
                            "The initial term shall expire on December 31, 2029. "
                            "In no event shall aggregate liability exceed $100,000."
                        ),
                        "qas": [
                            {
                                "id": "DOC_2__Expiration Date",
                                "is_impossible": False,
                                "answers": [
                                    {
                                        "text": "The initial term shall expire on December 31, 2029.",
                                        "answer_start": 0,
                                    }
                                ],
                            },
                            {
                                "id": "DOC_2__Cap On Liability",
                                "is_impossible": False,
                                "answers": [
                                    {
                                        "text": "In no event shall aggregate liability exceed $100,000.",
                                        "answer_start": 52,
                                    }
                                ],
                            },
                        ],
                    }
                ],
            },
        ],
    }
    cuad_path = tmp_path / "CUADv1.json"
    cuad_path.write_text(json.dumps(cuad), encoding="utf-8")

    splits_path = tmp_path / "splits.json"
    splits_path.write_text(
        json.dumps({"dev": ["DOC_1", "DOC_2"], "test": ["DOC_2"], "train_unused": []}),
        encoding="utf-8",
    )
    return cuad_path, splits_path


def test_run_evaluation_resume_comparison_and_plot(tmp_path: Path) -> None:
    cuad_path, splits_path = _setup_mini_dataset(tmp_path)
    out_dir = tmp_path / "results" / "dev"
    raw_dir = tmp_path / "results" / "raw"

    ext = BaselineKeywordsExtractor()
    summary1, runs1 = run_evaluation(
        extractor=ext,
        split="dev",
        run_label="baseline_mini",
        output_dir=out_dir,
        raw_dir=raw_dir,
        cuad_path=cuad_path,
        splits_path=splits_path,
        categories=CATEGORIES,
        show_progress=False,
    )
    assert len(runs1) == 2
    assert summary1["span_micro"]["f1"] > 0.8
    assert (out_dir / "baseline_mini_summary.json").exists()
    assert (out_dir / "baseline_mini_summary.md").exists()
    assert (out_dir / "baseline_mini_per_contract.csv").exists()
    assert (raw_dir / "baseline_mini.jsonl").exists()

    # Second run resumes from checkpoint without duplicating JSONL lines
    summary2, _ = run_evaluation(
        extractor=ext,
        split="dev",
        run_label="baseline_mini",
        output_dir=out_dir,
        raw_dir=raw_dir,
        cuad_path=cuad_path,
        splits_path=splits_path,
        resume=True,
        show_progress=False,
    )
    assert summary2["span_micro"]["f1"] == summary1["span_micro"]["f1"]
    lines = (raw_dir / "baseline_mini.jsonl").read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 2

    # Comparison table + PNG chart
    summary_file = out_dir / "baseline_mini_summary.json"
    rows, md = build_comparison_table([summary_file])
    assert len(rows) == 1
    assert "baseline_mini" in md

    chart_path = plot_f1_vs_cost([summary_file], tmp_path / "f1_vs_cost.png")
    assert chart_path.exists()
    assert chart_path.stat().st_size > 1000


def test_export_error_analysis_runs_cleanly(tmp_path: Path, monkeypatch) -> None:
    cuad_path, splits_path = _setup_mini_dataset(tmp_path)
    raw_dir = tmp_path / "raw"
    out_dir = tmp_path / "out"

    run_evaluation(
        extractor=BaselineKeywordsExtractor(),
        split="dev",
        run_label="err_test",
        output_dir=out_dir,
        raw_dir=raw_dir,
        cuad_path=cuad_path,
        splits_path=splits_path,
        show_progress=False,
    )
    # Patch default loader paths so export_error_analysis uses synthetic fixture
    monkeypatch.setattr("clausex.data.DATA_DIR", tmp_path)
    out_md = tmp_path / "errors.md"
    cases = export_error_analysis(raw_dir / "err_test.jsonl", split="dev", output_md=out_md, top_n=10)
    assert out_md.exists()
    assert isinstance(cases, list)
