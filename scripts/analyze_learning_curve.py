#!/usr/bin/env python3
"""Analyze fixed-seed or replicated adaptation-size runs; never choose a winner."""

import argparse
import csv
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.learning_curve import score_run
from src.utils import read_jsonl, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", default="outputs/predictions/spanish.jsonl")
    parser.add_argument("--translated", default="outputs/predictions/translated.jsonl")
    parser.add_argument(
        "--run",
        nargs=3,
        action="append",
        required=True,
        metavar=("SIZE", "SEED", "PREDICTIONS"),
    )
    parser.add_argument("--output", default="outputs/learning_curve")
    args = parser.parse_args()
    baseline = read_jsonl(args.baseline)
    results = []
    seen = set()
    for size, seed, path in args.run:
        size, seed = int(size), int(seed)
        if size not in (50, 100, 200) or (size, seed) in seen:
            raise ValueError("Expected unique (50/100/200, seed) conditions")
        seen.add((size, seed))
        results.append(
            {
                "size": size,
                "seed": seed,
                "predictions": path,
                **score_run(baseline, read_jsonl(path)),
            }
        )
    groups = {}
    for size in sorted({r["size"] for r in results}):
        values = [r["accuracy"] for r in results if r["size"] == size]
        groups[str(size)] = {
            "runs": len(values),
            "mean_accuracy": statistics.mean(values),
            "min_accuracy": min(values),
            "max_accuracy": max(values),
            "sd_accuracy": statistics.stdev(values) if len(values) > 1 else None,
        }
    base = score_run(baseline, baseline)
    translation = score_run(baseline, read_jsonl(args.translated))
    output = Path(args.output)
    if output.exists():
        raise FileExistsError("Use a new output directory to preserve prior analysis")
    write_json(
        output / "comparison.json",
        {
            "zero_shot": base,
            "translated": translation,
            "runs": results,
            "summary_by_size": groups,
            "caveats": [
                "Exploratory extension after initial test inspection.",
                "Two epochs per size: exposure and optimizer steps vary with size.",
                "Bootstrap intervals are per fitted checkpoint, not seed variability.",
                "One nested subset chain; optimizer seeds do not measure subset variability.",
            ],
        },
    )
    with (output / "results.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "size",
                "seed",
                "accuracy",
                "macro_f1",
                "gain_pp",
                "ci95_low_pp",
                "ci95_high_pp",
            ],
        )
        writer.writeheader()
        for row in sorted(results, key=lambda r: (r["size"], r["seed"])):
            gain = row["gain_vs_zero_shot"]
            writer.writerow(
                {
                    "size": row["size"],
                    "seed": row["seed"],
                    "accuracy": row["accuracy"],
                    "macro_f1": row["macro_f1"],
                    "gain_pp": gain["difference_pp"],
                    "ci95_low_pp": gain["ci95_pp"][0],
                    "ci95_high_pp": gain["ci95_pp"][1],
                }
            )
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots()
    sizes = sorted(int(s) for s in groups)
    means = [100 * groups[str(s)]["mean_accuracy"] for s in sizes]
    ax.plot(
        [0] + sizes,
        [100 * base["accuracy"]] + means,
        marker="o",
        label="Adaptation (mean if replicated)",
    )
    for row in results:
        ax.scatter(row["size"], 100 * row["accuracy"], color="C0", alpha=0.5)
    ax.axhline(
        100 * translation["accuracy"],
        color="C1",
        linestyle="--",
        label="Translate-test",
    )
    ax.set(
        xlabel="Labeled Spanish adaptation examples",
        ylabel="Test accuracy (%)",
        xticks=[0, 50, 100, 200],
    )
    ax.legend()
    fig.tight_layout()
    fig.savefig(output / "learning_curve.png")
    plt.close(fig)
    print(f"Saved learning-curve analysis to {output}")


if __name__ == "__main__":
    main()
