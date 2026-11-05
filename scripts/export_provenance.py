#!/usr/bin/env python3
"""Copy small experiment metadata without datasets, caches or model weights."""

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="results/provenance")
    args = parser.parse_args()
    output = Path(args.output)
    sources = {
        "dataset_manifest.json": "data/prepared/manifest.json",
        "learning_curve_manifest.json": "data/prepared/learning_curve_manifest.json",
        "translation_metadata.json": "data/translated/test_es_en.jsonl.meta.json",
        **{
            f"{name}_experiment.json": f"outputs/mac/{name}/seed_42/experiment.json"
            for name in ("english", "spanish", "spanish_50", "spanish_100")
        },
    }
    # Check the entire bundle before copying, and never replace different history.
    for name, source in sources.items():
        path = Path(source)
        if not path.is_file():
            raise FileNotFoundError(path)
        target = output / name
        if target.exists() and target.read_bytes() != path.read_bytes():
            raise ValueError(
                f"Historical metadata differs: {target}; use a new output directory"
            )
    output.mkdir(parents=True, exist_ok=True)
    for name, source in sources.items():
        (output / name).write_bytes(Path(source).read_bytes())
    versions = output / "environment_at_export.txt"
    if not versions.exists():
        result = subprocess.run(
            [sys.executable, "-m", "pip", "freeze"],
            capture_output=True,
            text=True,
            check=True,
        )
        versions.write_text(result.stdout)
    print(f"Exported provenance to {output}. Environment snapshot is from export time.")


if __name__ == "__main__":
    main()
