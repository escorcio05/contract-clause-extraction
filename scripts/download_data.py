"""Download and extract the official CUAD v1 dataset into data/.

Dataset source: The Atticus Project (CUAD v1, CC BY 4.0)
Paper: Hendrycks et al. (2021), arXiv:2103.06268
"""

from __future__ import annotations

import argparse
import shutil
import urllib.request
import zipfile
from pathlib import Path

DEFAULT_URLS = [
    "https://github.com/TheAtticusProject/cuad/raw/main/data.zip",
    "https://zenodo.org/records/4595826/files/CUAD_v1.zip?download=1",
]


def download_cuad(data_dir: Path, force: bool = False) -> Path:
    """Download CUAD v1 and ensure `CUADv1.json` is extracted into `data_dir`."""
    data_dir.mkdir(parents=True, exist_ok=True)
    target_json = data_dir / "CUADv1.json"
    if target_json.exists() and not force:
        print(f"CUAD dataset already present at {target_json}. Use --force to re-download.")
        return target_json

    zip_path = data_dir / "cuad_data.zip"
    last_error: Exception | None = None

    for url in DEFAULT_URLS:
        try:
            print(f"Downloading CUAD v1 from {url} ...")
            urllib.request.urlretrieve(url, zip_path)
            break
        except Exception as exc:  # noqa: BLE001
            print(f"Download failed from {url}: {exc}")
            last_error = exc
    else:
        raise RuntimeError(
            "Unable to download CUAD v1 from official mirrors. "
            "Download manually from https://huggingface.co/datasets/theatticusproject/cuad "
            f"and place CUADv1.json in {data_dir}."
        ) from last_error

    print(f"Extracting {zip_path} into {data_dir} ...")
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(data_dir)

    # Some mirrors nest files under CUAD_v1/ or data/ — normalize CUADv1.json to data_dir root
    if not target_json.exists():
        found = list(data_dir.rglob("CUADv1.json")) + list(data_dir.rglob("CUAD_v1.json"))
        if found:
            shutil.copy2(found[0], target_json)

    zip_path.unlink(missing_ok=True)

    if not target_json.exists():
        raise FileNotFoundError(
            f"Archive extracted, but CUADv1.json was not found under {data_dir}."
        )

    print(f"Ready: {target_json} ({target_json.stat().st_size / 1_000_000:.1f} MB)")
    return target_json


def main() -> None:
    parser = argparse.ArgumentParser(description="Download CUAD v1 dataset into data/.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "data",
        help="Destination directory for CUAD files.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-download even if data/CUADv1.json already exists.",
    )
    args = parser.parse_args()
    download_cuad(args.data_dir, force=args.force)


if __name__ == "__main__":
    main()
