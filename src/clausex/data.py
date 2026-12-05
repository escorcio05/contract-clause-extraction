"""Loader for CUAD v1 contracts, gold expert annotations, and deterministic splits."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from clausex.config import CATEGORIES, DATA_DIR


@dataclass(frozen=True)
class ContractRecord:
    """A single commercial contract with its CUAD v1 gold-standard annotations."""

    id: str
    text: str
    gold: dict[str, list[str]]

    @property
    def char_count(self) -> int:
        return len(self.text)

    @property
    def word_count(self) -> int:
        return len(self.text.split())

    @property
    def approx_tokens(self) -> int:
        """Fast heuristic token estimate (~4 characters per English legal token)."""
        return max(1, round(len(self.text) / 4))


def _extract_category_from_qa_id(qa_id: str) -> str:
    """Extract canonical CUAD category name from a SQuAD-style QA ID (`<title>__<Category>`)."""
    if "__" in qa_id:
        return qa_id.rsplit("__", 1)[-1].strip()
    return qa_id.strip()


def load_cuad_contracts(
    cuad_path: Path | None = None,
    categories: tuple[str, ...] | list[str] | None = CATEGORIES,
) -> dict[str, ContractRecord]:
    """Load CUAD v1 contracts and gold spans indexed by contract ID (title).

    Parameters
    ----------
    cuad_path:
        Path to `CUADv1.json`. Defaults to `DATA_DIR / "CUADv1.json"`.
    categories:
        Subset of categories to retain. Pass `None` to retain all 41 CUAD categories.
    """
    path = Path(cuad_path) if cuad_path is not None else DATA_DIR / "CUADv1.json"
    if not path.exists():
        raise FileNotFoundError(
            f"CUAD dataset not found at '{path}'. Run `python scripts/download_data.py` first."
        )

    with path.open("r", encoding="utf-8") as fh:
        raw = json.load(fh)

    allowed = set(categories) if categories is not None else None
    contracts: dict[str, ContractRecord] = {}

    for doc in raw.get("data", []):
        contract_id = doc["title"]
        paragraphs = doc.get("paragraphs", [])
        if not paragraphs:
            continue

        # In CUAD v1 every contract has exactly 1 paragraph containing the full text.
        text = "\n\n".join(p["context"] for p in paragraphs)
        gold: dict[str, list[str]] = (
            {cat: [] for cat in categories} if categories is not None else {}
        )

        for para in paragraphs:
            for qa in para.get("qas", []):
                cat = _extract_category_from_qa_id(qa["id"])
                if allowed is not None and cat not in allowed:
                    continue
                if cat not in gold:
                    gold[cat] = []
                if qa.get("is_impossible", False):
                    continue
                # Deduplicate identical spans while preserving order
                seen_spans = set(gold[cat])
                for ans in qa.get("answers", []):
                    span = ans.get("text", "").strip()
                    if span and span not in seen_spans:
                        gold[cat].append(span)
                        seen_spans.add(span)

        contracts[contract_id] = ContractRecord(id=contract_id, text=text, gold=gold)

    return contracts


def load_splits(splits_path: Path | None = None) -> dict[str, list[str]]:
    """Load frozen split contract IDs (`dev`, `test`, `train_unused`) from `data/splits.json`."""
    path = Path(splits_path) if splits_path is not None else DATA_DIR / "splits.json"
    if not path.exists():
        raise FileNotFoundError(
            f"Splits file not found at '{path}'. Run `python scripts/make_splits.py` first."
        )
    with path.open("r", encoding="utf-8") as fh:
        payload = json.load(fh)
    return {
        "dev": list(payload["dev"]),
        "test": list(payload["test"]),
        "train_unused": list(payload.get("train_unused", [])),
    }


def load_split_contracts(
    split: str,
    cuad_path: Path | None = None,
    splits_path: Path | None = None,
    categories: tuple[str, ...] | list[str] | None = CATEGORIES,
    limit: int | None = None,
) -> list[ContractRecord]:
    """Load ordered ContractRecord objects for a named split ('dev', 'test', 'all')."""
    all_contracts = load_cuad_contracts(cuad_path=cuad_path, categories=categories)

    if split == "all":
        ids = sorted(all_contracts.keys())
    else:
        splits = load_splits(splits_path=splits_path)
        if split not in splits:
            raise ValueError(f"Unknown split '{split}'. Expected one of: dev, test, train_unused, all")
        ids = splits[split]

    if limit is not None:
        ids = ids[:limit]

    missing = [cid for cid in ids if cid not in all_contracts]
    if missing:
        raise KeyError(f"{len(missing)} contract IDs from split '{split}' missing in CUADv1.json")

    return [all_contracts[cid] for cid in ids]
