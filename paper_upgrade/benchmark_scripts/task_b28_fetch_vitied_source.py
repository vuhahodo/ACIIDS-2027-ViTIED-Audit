"""Fetch public ViTIED CSVs for read-only provenance comparison."""

from pathlib import Path

import requests


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "artifacts" / "vitied_public_source"
BASE = "https://raw.githubusercontent.com/dthn-anna/ViTIED/main/Dataset"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name in ("training_data.csv", "streaming_data.csv"):
        response = requests.get(f"{BASE}/{name}", timeout=120)
        response.raise_for_status()
        target = OUT / name
        target.write_bytes(response.content)
        print(name, len(response.content), target)


if __name__ == "__main__":
    main()
