"""Nested adaptation subsets and comparisons on aligned evaluation examples."""

import random
from collections import Counter

from .metrics import paired_difference
from .analysis import align_predictions, prediction_metrics
from .utils import index_rows

COUNTS = {50: (17, 17, 16), 100: (34, 33, 33), 200: (67, 67, 66)}


def nested_subsets(rows, seed=42):
    """Preserve the original 200-example condition and nest smaller class samples."""
    index_rows(rows)
    if len(rows) != 200 or Counter(r["label"] for r in rows) != Counter(
        dict(enumerate(COUNTS[200]))
    ):
        raise ValueError("Expected original 200-example adaptation set (67/67/66)")
    if any(r["language"] != "es" for r in rows):
        raise ValueError("Adaptation examples must be Spanish")
    rng = random.Random(seed)
    pools = {}
    for label in range(3):
        pools[label] = sorted(
            (r for r in rows if r["label"] == label), key=lambda r: r["id"]
        )
        rng.shuffle(pools[label])
    subsets = {200: rows}
    for size in (50, 100):
        selected = {
            r["id"]
            for label, count in enumerate(COUNTS[size])
            for r in pools[label][:count]
        }
        # Preserve parent order: all sizes inherit the same underlying ordering.
        subsets[size] = [r for r in rows if r["id"] in selected]
    return subsets


def score_run(baseline, predictions):
    ids, conditions = align_predictions({"baseline": baseline, "run": predictions})
    base, run = conditions["baseline"], conditions["run"]
    result = prediction_metrics([run[i] for i in ids])
    result["gain_vs_zero_shot"] = paired_difference(
        [base[i]["prediction"] == base[i]["label"] for i in ids],
        [run[i]["prediction"] == run[i]["label"] for i in ids],
    )
    return result
