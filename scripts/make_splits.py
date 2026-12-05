"""Create deterministic, contract-level dev/test splits for CUAD v1.

Rules:
- Split strictly BY CONTRACT (never by question) to avoid document leakage.
- Fixed seed (`seed=42`) over sorted contract IDs.
- `dev`: 50 contracts (used for prompt iteration, model/strategy tuning, error analysis).
- `test`: 100 contracts (frozen test set — evaluated once per final configuration).
- `train_unused`: remaining 360 contracts.
- Commit `data/splits.json` to git for full reproducibility.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from clausex.config import CATEGORIES, DATA_DIR
from clausex.data import load_cuad_contracts


def make_splits(
    cuad_path: Path,
    output_path: Path,
    dev_size: int = 50,
    test_size: int = 100,
    seed: int = 42,
) -> dict:
    """Generate and persist deterministic contract-level splits."""
    contracts = load_cuad_contracts(cuad_path=cuad_path, categories=CATEGORIES)
    contract_ids = sorted(contracts.keys())

    if dev_size + test_size > len(contract_ids):
        raise ValueError(
            f"Requested dev ({dev_size}) + test ({test_size}) exceeds total contracts ({len(contract_ids)})."
        )

    rng = random.Random(seed)
    shuffled = list(contract_ids)
    rng.shuffle(shuffled)

    dev_ids = sorted(shuffled[:dev_size])
    test_ids = sorted(shuffled[dev_size : dev_size + test_size])
    train_unused_ids = sorted(shuffled[dev_size + test_size :])

    # Sanity check: zero overlap between splits
    assert not (set(dev_ids) & set(test_ids)), "Overlap detected between dev and test!"
    assert not (set(dev_ids) & set(train_unused_ids)), "Overlap detected between dev and train_unused!"
    assert not (set(test_ids) & set(train_unused_ids)), "Overlap detected between test and train_unused!"

    def _category_prevalence(ids: list[str]) -> dict[str, dict[str, float | int]]:
        stats: dict[str, dict[str, float | int]] = {}
        n = len(ids)
        for cat in CATEGORIES:
            present = sum(1 for cid in ids if contracts[cid].gold.get(cat))
            stats[cat] = {
                "present": present,
                "absent": n - present,
                "prevalence_pct": round((present / n) * 100.0, 1) if n else 0.0,
            }
        return stats

    payload = {
        "seed": seed,
        "total_contracts": len(contract_ids),
        "categories": list(CATEGORIES),
        "sizes": {
            "dev": len(dev_ids),
            "test": len(test_ids),
            "train_unused": len(train_unused_ids),
        },
        "prevalence": {
            "dev": _category_prevalence(dev_ids),
            "test": _category_prevalence(test_ids),
        },
        "dev": dev_ids,
        "test": test_ids,
        "train_unused": train_unused_ids,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate frozen CUAD v1 dev/test splits.")
    parser.add_argument("--cuad-path", type=Path, default=DATA_DIR / "CUADv1.json")
    parser.add_argument("--output", type=Path, default=DATA_DIR / "splits.json")
    parser.add_argument("--dev-size", type=int, default=50)
    parser.add_argument("--test-size", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    payload = make_splits(
        cuad_path=args.cuad_path,
        output_path=args.output,
        dev_size=args.dev_size,
        test_size=args.test_size,
        seed=args.seed,
    )
    print(f"Wrote splits to {args.output}: {payload['sizes']} (seed={payload['seed']})")
    print("\nCategory prevalence (% present):")
    print(f"{'Category':30s} | {'Dev (n=50)':>12s} | {'Test (n=100)':>12s}")
    print("-" * 62)
    for cat in CATEGORIES:
        d = payload["prevalence"]["dev"][cat]
        t = payload["prevalence"]["test"][cat]
        print(
            f"{cat:30s} | {d['present']:2d} ({d['prevalence_pct']:5.1f}%) | "
            f"{t['present']:3d} ({t['prevalence_pct']:5.1f}%)"
        )


if __name__ == "__main__":
    main()
