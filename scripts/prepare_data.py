#!/usr/bin/env python3
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import LABELS, aligned, partition, statistics
from src.utils import fingerprint, write_json, write_jsonl


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", default="data/prepared")
    p.add_argument("--revision", default="main")
    p.add_argument("--seed", type=int, default=42)
    a = p.parse_args()
    from datasets import load_dataset
    from huggingface_hub import HfApi

    revision = HfApi().dataset_info("facebook/xnli", revision=a.revision).sha
    # Load only English training text; multilingual training would needlessly
    # materialize fifteen translations for each of 392k source examples.
    training = load_dataset("facebook/xnli", "en", split="train", revision=revision)
    dataset = {
        split: load_dataset(
            "facebook/xnli", "all_languages", split=split, revision=revision
        )
        for split in ("validation", "test")
    }
    if dataset["test"].features["label"].names != LABELS:
        raise ValueError("Unexpected dataset label mapping")
    data = {
        split: [aligned(r, split, i) for i, r in enumerate(dataset[split])]
        for split in ("validation", "test")
    }
    data["train"] = [
        {"en": {"id": f"train:{i}", "language": "en", **r}}
        for i, r in enumerate(training)
    ]
    splits = partition(data, a.seed)
    out = Path(a.output)
    if (out / "manifest.json").exists():
        raise FileExistsError(
            "Prepared data already exists; use a new output directory"
        )
    manifest = {
        "dataset": "facebook/xnli",
        "revision": revision,
        "seed": a.seed,
        "labels": LABELS,
        "splits": {},
        "sampling": "stratified; test 100 per class; adaptation 67/67/66; validation 100 per class",
    }
    for name, rows in splits.items():
        write_jsonl(out / f"{name}.jsonl", rows)
        manifest["splits"][name] = {
            **statistics(rows),
            "sha256": fingerprint(rows),
            "ids": [r["id"] for r in rows],
        }
    write_json(out / "manifest.json", manifest)
    print({k: len(v) for k, v in splits.items()})


if __name__ == "__main__":
    main()
