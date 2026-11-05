#!/usr/bin/env python3
"""Freeze nested 50/100-example subsets within the existing Spanish 200."""

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.learning_curve import COUNTS, nested_subsets
from src.utils import fingerprint, read_jsonl, write_json, write_jsonl


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default="data/prepared")
    parser.add_argument("--seed", type=int, default=42, help="Subset selection seed")
    args = parser.parse_args()
    directory = Path(args.data_dir)
    rows = read_jsonl(directory / "adapt_es.jsonl")
    subsets = nested_subsets(rows, args.seed)
    validation = read_jsonl(directory / "validation_es.jsonl")
    test = read_jsonl(directory / "test_es.jsonl")
    held_ids = {r["id"] for r in validation + test}
    if held_ids & {r["id"] for r in rows}:
        raise ValueError("Adaptation overlaps evaluation IDs")
    manifest = {
        "subset_seed": args.seed,
        "parent_sha256": fingerprint(rows),
        "validation_sha256": fingerprint(validation),
        "test_sha256": fingerprint(test),
        "design_note": (
            "Exploratory extension specified after observing the original 200-example "
            "test results. Two epochs per size; update counts and token budgets vary. "
            "No hyperparameters selected using these test results."
        ),
        "subsets": {
            str(size): {
                "n": size,
                "class_counts": dict(enumerate(COUNTS[size])),
                "sha256": fingerprint(subset),
                "ids": [r["id"] for r in subset],
            }
            for size, subset in subsets.items()
        },
    }
    path = directory / "learning_curve_manifest.json"
    if path.exists():
        if json.loads(path.read_text()) != json.loads(json.dumps(manifest)):
            raise ValueError(
                "Existing learning-curve manifest differs; refusing changes"
            )
    for size in (50, 100):
        destination = directory / f"adapt_es_{size}.jsonl"
        if destination.exists() and read_jsonl(destination) != subsets[size]:
            raise ValueError(f"Refusing to overwrite different subset: {destination}")
    for size in (50, 100):
        write_jsonl(directory / f"adapt_es_{size}.jsonl", subsets[size])
    write_json(path, manifest)
    print("Frozen nested subsets: 50 ⊂ 100 ⊂ original 200; held-out sets unchanged.")


if __name__ == "__main__":
    main()
