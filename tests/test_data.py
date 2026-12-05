"""Tests for CUAD dataset loader and frozen split integrity."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from clausex.config import CATEGORIES, DATA_DIR
from clausex.data import load_cuad_contracts, load_split_contracts, load_splits


def _write_synthetic_cuad(tmp_path: Path) -> Path:
    payload = {
        "version": "test_v1",
        "data": [
            {
                "title": "CONTRACT_A",
                "paragraphs": [
                    {
                        "context": "This Agreement is governed by Delaware law and expires on Dec 31, 2027.",
                        "qas": [
                            {
                                "id": "CONTRACT_A__Governing Law",
                                "question": "Governing Law?",
                                "is_impossible": False,
                                "answers": [{"text": "governed by Delaware law", "answer_start": 18}],
                            },
                            {
                                "id": "CONTRACT_A__Expiration Date",
                                "question": "Expiration Date?",
                                "is_impossible": False,
                                "answers": [{"text": "expires on Dec 31, 2027", "answer_start": 47}],
                            },
                            {
                                "id": "CONTRACT_A__Non-Compete",
                                "question": "Non-Compete?",
                                "is_impossible": True,
                                "answers": [],
                            },
                        ],
                    }
                ],
            },
            {
                "title": "CONTRACT_B",
                "paragraphs": [
                    {
                        "context": "No party may assign this Agreement without prior written consent.",
                        "qas": [
                            {
                                "id": "CONTRACT_B__Anti-Assignment",
                                "question": "Anti-Assignment?",
                                "is_impossible": False,
                                "answers": [
                                    {"text": "No party may assign this Agreement without prior written consent.", "answer_start": 0}
                                ],
                            }
                        ],
                    }
                ],
            },
        ],
    }
    out = tmp_path / "CUADv1.json"
    out.write_text(json.dumps(payload), encoding="utf-8")
    return out


def test_load_cuad_contracts_synthetic(tmp_path: Path) -> None:
    cuad_path = _write_synthetic_cuad(tmp_path)
    contracts = load_cuad_contracts(cuad_path=cuad_path, categories=CATEGORIES)
    assert set(contracts.keys()) == {"CONTRACT_A", "CONTRACT_B"}
    assert contracts["CONTRACT_A"].gold["Governing Law"] == ["governed by Delaware law"]
    assert contracts["CONTRACT_A"].gold["Non-Compete"] == []
    assert contracts["CONTRACT_B"].gold["Anti-Assignment"] == [
        "No party may assign this Agreement without prior written consent."
    ]


def test_load_splits_and_split_contracts_synthetic(tmp_path: Path) -> None:
    cuad_path = _write_synthetic_cuad(tmp_path)
    splits_path = tmp_path / "splits.json"
    splits_path.write_text(
        json.dumps({"dev": ["CONTRACT_A"], "test": ["CONTRACT_B"], "train_unused": []}),
        encoding="utf-8",
    )
    dev = load_split_contracts("dev", cuad_path=cuad_path, splits_path=splits_path)
    test = load_split_contracts("test", cuad_path=cuad_path, splits_path=splits_path)
    assert [c.id for c in dev] == ["CONTRACT_A"]
    assert [c.id for c in test] == ["CONTRACT_B"]


@pytest.mark.skipif(
    not (DATA_DIR / "CUADv1.json").exists(),
    reason="Full CUADv1.json not downloaded in this environment",
)
def test_real_cuad_known_contracts_and_splits() -> None:
    contracts = load_cuad_contracts(categories=CATEGORIES)
    assert len(contracts) == 510
    sample_id = "LIMEENERGYCO_09_09_1999-EX-10-DISTRIBUTOR AGREEMENT"
    assert sample_id in contracts
    assert contracts[sample_id].char_count > 1000
    assert set(contracts[sample_id].gold.keys()) == set(CATEGORIES)

    if (DATA_DIR / "splits.json").exists():
        splits = load_splits()
        assert len(splits["dev"]) == 50
        assert len(splits["test"]) == 100
        assert not (set(splits["dev"]) & set(splits["test"]))
