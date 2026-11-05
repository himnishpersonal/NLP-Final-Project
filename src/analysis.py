"""Shared alignment and scoring for saved experimental predictions."""

from .metrics import classification
from .utils import index_rows


def align_predictions(conditions):
    """Validate IDs, labels and class values before any paired comparison."""
    indexed = {name: index_rows(rows) for name, rows in conditions.items()}
    if not indexed:
        raise ValueError("No prediction conditions supplied")
    first = next(iter(indexed.values()))
    ids = sorted(first)
    if not ids or any(set(rows) != set(ids) for rows in indexed.values()):
        raise ValueError("Prediction IDs must be nonempty and identical")
    for example_id in ids:
        labels = {rows[example_id]["label"] for rows in indexed.values()}
        if len(labels) != 1:
            raise ValueError("Gold labels differ between conditions")
        for rows in indexed.values():
            row = rows[example_id]
            if row["label"] not in range(3) or row["prediction"] not in range(3):
                raise ValueError("Expected entailment/neutral/contradiction class IDs")
    return ids, indexed


def prediction_metrics(rows):
    return classification([r["label"] for r in rows], [r["prediction"] for r in rows])
