#!/usr/bin/env python3
"""Check frozen result bytes, ID alignment and reproducibility of saved metrics."""

import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.analysis import align_predictions, prediction_metrics
from src.utils import read_jsonl


def main():
    lock = json.loads(Path("results/frozen_results.json").read_text())
    for name, expected in lock["sha256"].items():
        if hashlib.sha256(Path(name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Frozen result changed: {name}")
    names = ("english", "spanish", "adapted", "translated", "adapted_50", "adapted_100")
    ids, conditions = align_predictions(
        {name: read_jsonl(f"outputs/predictions/{name}.jsonl") for name in names}
    )
    if len(ids) != 300:
        raise ValueError("Expected 300 aligned held-out examples")
    for name, rows in conditions.items():
        saved = json.loads(
            Path(f"outputs/predictions/{name}.jsonl.metrics.json").read_text()
        )
        if prediction_metrics([rows[i] for i in ids]) != saved:
            raise ValueError(f"Metrics inconsistent with predictions: {name}")
    print(
        f"Verified {len(lock['sha256'])} frozen files and six aligned prediction conditions."
    )


if __name__ == "__main__":
    main()
