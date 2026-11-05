"""Metrics and paired uncertainty; no training dependencies."""

import random


def classification(gold, predicted):
    if not gold or len(gold) != len(predicted):
        raise ValueError("Expected equally sized nonempty predictions and labels")
    matrix = [[0] * 3 for _ in range(3)]
    for g, p in zip(gold, predicted):
        if g not in range(3) or p not in range(3):
            raise ValueError("Labels must be 0, 1, 2")
        matrix[g][p] += 1
    f1 = []
    for i in range(3):
        tp = matrix[i][i]
        denominator = sum(matrix[i]) + sum(row[i] for row in matrix)
        f1.append(2 * tp / denominator if denominator else 0.0)
    return {
        "n": len(gold),
        "accuracy": sum(matrix[i][i] for i in range(3)) / len(gold),
        "macro_f1": sum(f1) / 3,
        "per_class_f1": f1,
        "confusion_matrix": matrix,
    }


def paired_difference(first, second, seed=42, repetitions=10000):
    """Accuracy(second) - Accuracy(first), in percentage points."""
    if not first or len(first) != len(second) or repetitions < 1:
        raise ValueError("Invalid paired observations or bootstrap count")
    differences = [int(b) - int(a) for a, b in zip(first, second)]
    rng = random.Random(seed)
    n = len(differences)
    draws = sorted(
        100 * sum(rng.choices(differences, k=n)) / n for _ in range(repetitions)
    )
    return {
        "difference_pp": 100 * sum(differences) / n,
        "ci95_pp": [
            draws[int(0.025 * (repetitions - 1))],
            draws[int(0.975 * (repetitions - 1))],
        ],
        "bootstrap_repetitions": repetitions,
        "seed": seed,
    }
