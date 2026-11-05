#!/usr/bin/env python3
import argparse
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.utils import read_jsonl, index_rows, write_json
from src.metrics import classification, paired_difference


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--english", required=True)
    p.add_argument("--spanish", required=True)
    p.add_argument("--adapted", required=True)
    p.add_argument("--translated", required=True)
    p.add_argument("--output", default="outputs/analysis")
    a = p.parse_args()
    sets = {
        k: index_rows(read_jsonl(getattr(a, k)))
        for k in ("english", "spanish", "adapted", "translated")
    }
    ids = sorted(sets["spanish"])
    if any(set(s) != set(ids) for s in sets.values()):
        raise ValueError("Prediction ID sets differ")
    if any(len({s[i]["label"] for s in sets.values()}) != 1 for i in ids):
        raise ValueError("Gold labels differ")
    correct = {
        k: [s[i]["prediction"] == s[i]["label"] for i in ids] for k, s in sets.items()
    }
    result = {
        "metrics": {
            k: classification(
                [s[i]["label"] for i in ids], [s[i]["prediction"] for i in ids]
            )
            for k, s in sets.items()
        },
        "transfer_gap": paired_difference(correct["spanish"], correct["english"]),
        "adaptation_gain": paired_difference(correct["spanish"], correct["adapted"]),
        "translation_gain": paired_difference(
            correct["spanish"], correct["translated"]
        ),
        "adaptation_minus_translation": paired_difference(
            correct["translated"], correct["adapted"]
        ),
    }
    out = Path(a.output)
    write_json(out / "comparison.json", result)
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots()
    ax.bar(
        list(result["metrics"]),
        [100 * m["accuracy"] for m in result["metrics"].values()],
    )
    ax.set_ylabel("Accuracy (%)")
    ax.set_ylim(0, 100)
    fig.tight_layout()
    fig.savefig(out / "accuracy.png")
    plt.close(fig)
    for name, metrics in result["metrics"].items():
        fig, ax = plt.subplots()
        ax.imshow(metrics["confusion_matrix"])
        ax.set(
            xlabel="Predicted label",
            ylabel="Gold label",
            xticks=range(3),
            yticks=range(3),
        )
        fig.tight_layout()
        fig.savefig(out / f"{name}_confusion.png")
        plt.close(fig)
    # Sample across help, harm and persistent errors, rather than only improvements.
    buckets = {"helps": [], "hurts": [], "other_errors": []}
    for i in ids:
        b = sets["spanish"][i]
        variants = [sets[k][i] for k in ("adapted", "translated")]
        base_ok = b["prediction"] == b["label"]
        other_ok = [r["prediction"] == r["label"] for r in variants]
        category = (
            "helps"
            if not base_ok and any(other_ok)
            else (
                "hurts"
                if base_ok and not all(other_ok)
                else "other_errors" if not all(other_ok + [base_ok]) else None
            )
        )
        if category:
            buckets[category].append(i)
    rng = random.Random(42)
    chosen = []
    for values in buckets.values():
        rng.shuffle(values)
    while len(chosen) < 30 and any(buckets.values()):
        for values in buckets.values():
            if values and len(chosen) < 30:
                chosen.append(values.pop())
    reviews = []
    for i in chosen:
        b = sets["spanish"][i]
        t = sets["translated"][i]
        reviews.append(
            {
                "id": i,
                "language": "es",
                "premise": b["premise"],
                "hypothesis": b["hypothesis"],
                "translated_premise": t["premise"],
                "translated_hypothesis": t["hypothesis"],
                "gold": b["label"],
                **{k + "_prediction": s[i]["prediction"] for k, s in sets.items()},
                **{
                    k + "_correct": s[i]["prediction"] == s[i]["label"]
                    for k, s in sets.items()
                },
                "failure_category": "",
                "translation_preserves_meaning": "",
                "explanation": "",
            }
        )
    if reviews:
        with (out / "manual_review.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=reviews[0])
            w.writeheader()
            w.writerows(reviews)


if __name__ == "__main__":
    main()
