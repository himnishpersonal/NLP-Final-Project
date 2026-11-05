#!/usr/bin/env python3
"""Measure truncation before freezing the sequence length."""

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.utils import read_jsonl, write_json


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data-dir", default="data/prepared")
    p.add_argument("--output", default="outputs/lengths.json")
    a = p.parse_args()
    from transformers import AutoTokenizer

    t = AutoTokenizer.from_pretrained("FacebookAI/xlm-roberta-base")
    results = {}
    for path in sorted(Path(a.data_dir).glob("*.jsonl")):
        rows = read_jsonl(path)
        lengths = [
            len(t(r["premise"], r["hypothesis"], truncation=False)["input_ids"])
            for r in rows
        ]
        results[path.stem] = {
            "n": len(lengths),
            "max": max(lengths),
            "examples_over_128": [r for r, n in zip(rows, lengths) if n > 128][:10],
            **{
                f"fraction_over_{n}": sum(x > n for x in lengths) / len(lengths)
                for n in (128, 256, 512)
            },
        }
    write_json(a.output, results)


if __name__ == "__main__":
    main()
