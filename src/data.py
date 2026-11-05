"""Language alignment and deterministic sampling without model dependencies."""

import random
import re
from collections import Counter

LABELS = ["entailment", "neutral", "contradiction"]


def normalize(text):
    return re.sub(r"\s+", " ", text.strip().casefold())


def aligned(row, split, position):
    hypothesis = row["hypothesis"]
    languages, texts = hypothesis["language"], hypothesis["translation"]
    if len(languages) != len(texts) or len(set(languages)) != len(languages):
        raise ValueError("Malformed hypothesis language mapping")
    hypotheses = dict(zip(languages, texts))
    label = row["label"]
    if label not in range(3):
        raise ValueError("Unexpected label")
    records = {}
    for lang in ("en", "es"):
        premise = row["premise"][lang]
        hyp = hypotheses[lang]
        if not premise.strip() or not hyp.strip():
            raise ValueError("Empty sentence")
        records[lang] = {
            "id": f"{split}:{position}",
            "language": lang,
            "premise": premise,
            "hypothesis": hyp,
            "label": label,
        }
    return records


def balanced(rows, counts, seed):
    rng = random.Random(seed)
    result = []
    for label, count in enumerate(counts):
        pool = sorted(
            (r for r in rows if r["en"]["label"] == label), key=lambda r: r["en"]["id"]
        )
        if len(pool) < count:
            raise ValueError(f"Insufficient examples for label {label}")
        result.extend(rng.sample(pool, count))
    rng.shuffle(result)
    return result


def premise_key(row):
    return normalize(row["en"]["premise"])


def pair_key(row):
    return (premise_key(row), normalize(row["en"]["hypothesis"]))


def partition(data, seed=42):
    # Official held-out splits are never moved into training. Group validation by
    # English premise so parallel versions and related hypotheses stay together.
    test_pairs = {pair_key(r) for r in data["test"]}
    test_premises = {premise_key(r) for r in data["test"]}
    dev = [r for r in data["validation"] if premise_key(r) not in test_premises]
    adapt = balanced(dev, [67, 67, 66], seed)
    adapt_premises = {premise_key(r) for r in adapt}
    validation = balanced(
        [r for r in dev if premise_key(r) not in adapt_premises], [100] * 3, seed + 1
    )
    forbidden = {pair_key(r) for r in data["validation"]} | test_pairs
    train = balanced(
        [r for r in data["train"] if pair_key(r) not in forbidden],
        [3334, 3333, 3333],
        seed + 2,
    )
    test = balanced(data["test"], [100] * 3, seed + 3)
    return {
        "train_en": [r["en"] for r in train],
        "adapt_es": [r["es"] for r in adapt],
        **{f"validation_{l}": [r[l] for r in validation] for l in ("en", "es")},
        **{f"test_{l}": [r[l] for r in test] for l in ("en", "es")},
    }


def statistics(rows):
    return {"n": len(rows), "labels": dict(Counter(r["label"] for r in rows))}
