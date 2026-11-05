#!/usr/bin/env python3
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.utils import read_jsonl, write_json, write_jsonl, index_rows
from src.metrics import classification
from src.model import load_classifier


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--checkpoint", required=True)
    p.add_argument("--data", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--max-length", type=int, default=128)
    p.add_argument("--batch-size", type=int, default=8)
    a = p.parse_args()
    import torch

    rows = read_jsonl(a.data)
    index_rows(rows)
    if Path(a.output).exists():
        raise FileExistsError(a.output)
    tokenizer, model = load_classifier(a.checkpoint)
    device = (
        "cuda"
        if torch.cuda.is_available()
        else "mps" if torch.backends.mps.is_available() else "cpu"
    )
    model.to(device).eval()
    predictions = []
    with torch.inference_mode():
        for start in range(0, len(rows), a.batch_size):
            batch = rows[start : start + a.batch_size]
            encoded = tokenizer(
                [r["premise"] for r in batch],
                [r["hypothesis"] for r in batch],
                padding=True,
                truncation="longest_first",
                max_length=a.max_length,
                return_tensors="pt",
            ).to(device)
            probabilities = model(**encoded).logits.softmax(-1).cpu().tolist()
            for r, probs in zip(batch, probabilities):
                predictions.append(
                    {
                        **r,
                        "prediction": max(range(3), key=lambda i: probs[i]),
                        "probabilities": probs,
                        "checkpoint": a.checkpoint,
                    }
                )
    write_jsonl(a.output, predictions)
    write_json(
        a.output + ".metrics.json",
        classification(
            [r["label"] for r in predictions], [r["prediction"] for r in predictions]
        ),
    )


if __name__ == "__main__":
    main()
