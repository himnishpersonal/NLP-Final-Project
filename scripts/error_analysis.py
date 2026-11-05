#!/usr/bin/env python3
"""Create a targeted human-review set with all five Spanish conditions."""

import argparse
import csv
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import LABELS
from src.analysis import align_predictions
from src.utils import fingerprint, read_jsonl, write_json

CONDITIONS = {
    "zero_shot": "spanish.jsonl",
    "adapt_50": "adapted_50.jsonl",
    "adapt_100": "adapted_100.jsonl",
    "adapt_200": "adapted.jsonl",
    "translate_test": "translated.jsonl",
}
REVIEW_FIELDS = [
    "reviewer",
    "review_status",
    "failure_category",
    "translation_preserves_meaning",
    "translation_changed_relation",
    "proposed_translated_label",
    "explanation",
]


def candidate_tags(rows, reference):
    gold = rows["zero_shot"]["label"]
    pred = {k: r["prediction"] for k, r in rows.items()}
    tags = []
    if pred["adapt_50"] == gold and pred["adapt_200"] != gold:
        tags.append("50_correct_200_wrong")
        if pred["zero_shot"] != gold:
            tags.append("50_improvement_lost_200")
    if gold == 1 and pred["adapt_200"] == 2:
        tags.append("neutral_predicted_contradiction_200")
    if gold == 2 and pred["zero_shot"] != 2 and pred["adapt_200"] == 2:
        tags.append("contradiction_corrected_200")
    # Prediction changes are a triage signal only; they do not prove bad translation.
    if pred["translate_test"] != reference["prediction"]:
        tags.append("translation_vs_english_reference_disagreement")
    # Provisional agent-selected fidelity checks after inspecting source/MT text.
    if rows["zero_shot"]["id"] in (
        "test:4623",
        "test:4853",
        "test:930",
        "test:903",
        "test:2106",
        "test:3720",
        "test:1649",
        "test:1821",
    ):
        tags.append("translation_fidelity_candidate")
    return tags


def select_cases(tags, seed=42):
    rng = random.Random(seed)
    selected = []
    quotas = [
        ("50_improvement_lost_200", 8),
        ("neutral_predicted_contradiction_200", 8),
        ("contradiction_corrected_200", 8),
        ("translation_fidelity_candidate", 6),
    ]
    assigned = {}
    pools = {tag: sorted(i for i, t in tags.items() if tag in t) for tag, _ in quotas}
    for tag, n in quotas:
        candidates = [i for i in pools[tag] if i not in assigned]
        if tag == "translation_fidelity_candidate":
            priority = [
                "test:4623",
                "test:4853",
                "test:930",
                "test:903",
                "test:2106",
                "test:3720",
                "test:1649",
                "test:1821",
            ]
            candidates.sort(key=priority.index)
        else:
            rng.shuffle(candidates)
        for i in candidates[:n]:
            selected.append(i)
            assigned[i] = tag
    remaining = sorted(i for i, t in tags.items() if t and i not in assigned)
    rng.shuffle(remaining)
    for i in remaining[: 30 - len(selected)]:
        selected.append(i)
        assigned[i] = "additional_targeted_case"
    if len(selected) != 30:
        raise ValueError("Insufficient targeted cases for a 30-case review")
    return selected, assigned, pools


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions", default="outputs/predictions")
    parser.add_argument("--output", default="outputs/error_review_final")
    parser.add_argument(
        "--existing-review", default="outputs/analysis/manual_review.csv"
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--candidate-notes", default="report/review_candidate_notes.json"
    )
    args = parser.parse_args()
    output = Path(args.output)
    if output.exists():
        raise FileExistsError(
            "Use a new output directory to preserve human annotations"
        )
    directory = Path(args.predictions)
    ids, indexed = align_predictions(
        {
            **{name: read_jsonl(directory / file) for name, file in CONDITIONS.items()},
            "english_reference": read_jsonl(directory / "english.jsonl"),
        }
    )
    reference = indexed.pop("english_reference")
    sets = indexed
    for i in ids:
        base = sets["zero_shot"][i]
        for name in ("adapt_50", "adapt_100", "adapt_200"):
            if any(sets[name][i][f] != base[f] for f in ("premise", "hypothesis")):
                raise ValueError("Spanish inputs differ")
    tags = {
        i: candidate_tags({k: s[i] for k, s in sets.items()}, reference[i]) for i in ids
    }
    selected, assigned, pools = select_cases(tags, args.seed)
    existing = {}
    if Path(args.existing_review).exists():
        with Path(args.existing_review).open(newline="") as stream:
            existing = {r["id"]: r for r in csv.DictReader(stream)}
    note_path = Path(args.candidate_notes)
    notes = json.loads(note_path.read_text()) if note_path.exists() else {}
    rows = []
    for i in selected:
        base = sets["zero_shot"][i]
        translated = sets["translate_test"][i]
        row = {
            "id": i,
            "language": "es",
            "selection_group": assigned[i],
            "all_candidate_tags": "; ".join(tags[i]),
            "gold_label": LABELS[base["label"]],
            "spanish_premise": base["premise"],
            "spanish_hypothesis": base["hypothesis"],
            "english_reference_premise": reference[i]["premise"],
            "english_reference_hypothesis": reference[i]["hypothesis"],
            "machine_translated_premise": translated["premise"],
            "machine_translated_hypothesis": translated["hypothesis"],
            "english_reference_prediction": LABELS[reference[i]["prediction"]],
        }
        for name, s in sets.items():
            row[name + "_prediction"] = LABELS[s[i]["prediction"]]
            row[name + "_correct"] = s[i]["prediction"] == base["label"]
        row["agent_candidate_observation_unverified"] = notes.get(i, "")
        for field in REVIEW_FIELDS:
            row[field] = existing.get(i, {}).get(field, "")
        rows.append(row)
    output.mkdir(parents=True)
    with (output / "manual_review_all_conditions.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    write_json(
        output / "selection_manifest.json",
        {
            "seed": args.seed,
            "selected_ids": selected,
            "selection_group_counts": dict(Counter(assigned.values())),
            "candidate_pool_counts": {k: len(v) for k, v in pools.items()},
            "selected_tag_counts": dict(Counter(t for i in selected for t in tags[i])),
            "input_fingerprints": {
                k: fingerprint(list(s.values())) for k, s in sets.items()
            },
            "note": "Translation-fidelity candidates are provisional agent-selected cases from text inspection. Other pools are prediction-based. Targeted, overlapping diagnostic pools; not a representative failure sample. Translation disagreement is not evidence of meaning change. Human fields are unverified until reviewed.",
        },
    )
    lines = [
        "# Human review: 30 targeted cases",
        "",
        "Labels and correctness are measured. Causes and translation fidelity require human verification.",
        "The English reference supports comparison; it is not a literal-translation requirement. Valid paraphrases may differ.",
        "For translation, check entities, negation, quantities, modality, tense and whether the NLI relation is preserved.",
        "Suggested categories: negation, quantifier, lexical ambiguity, syntax, translation artifact, annotation ambiguity, other, uncertain.",
        "",
    ]
    for n, row in enumerate(rows, 1):
        lines += [
            f"## {n}. {row['id']} — {row['gold_label']}",
            f"Selection: {row['all_candidate_tags']}",
            f"Spanish premise: {row['spanish_premise']}",
            f"Spanish hypothesis: {row['spanish_hypothesis']}",
            f"English reference premise: {row['english_reference_premise']}",
            f"English reference hypothesis: {row['english_reference_hypothesis']}",
            f"Machine premise: {row['machine_translated_premise']}",
            f"Machine hypothesis: {row['machine_translated_hypothesis']}",
            "Predictions: "
            + "; ".join(f"{name}: {row[name+'_prediction']}" for name in CONDITIONS),
            "Provisional agent observation (requires human verification): "
            + row["agent_candidate_observation_unverified"],
            "Human finding: [pending]",
            "",
        ]
    (output / "review_packet.md").write_text("\n\n".join(lines).rstrip() + "\n")
    print(
        json.dumps(
            {
                "selected": len(rows),
                "pools": {k: len(v) for k, v in pools.items()},
                "groups": dict(Counter(assigned.values())),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
