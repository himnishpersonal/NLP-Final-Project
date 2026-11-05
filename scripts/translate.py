#!/usr/bin/env python3
"""Generate and resume a provenance-checked Spanish-to-English cache."""

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.utils import fingerprint, read_jsonl, write_json, write_jsonl, index_rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data/prepared/test_es.jsonl")
    p.add_argument("--output", default="data/translated/test_es_en.jsonl")
    a = p.parse_args()
    import torch
    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
    from huggingface_hub import HfApi

    rows = read_jsonl(a.data)
    index_rows(rows)
    name = "facebook/nllb-200-distilled-600M"
    meta_path = Path(a.output + ".meta.json")
    if meta_path.exists():
        import json

        meta = json.loads(meta_path.read_text())
        if meta["input_hash"] != fingerprint(rows):
            raise ValueError("Translation input changed")
    else:
        if Path(a.output).exists():
            raise ValueError("Cache lacks provenance")
        meta = {
            "model": name,
            "revision": HfApi().model_info(name).sha,
            "input_hash": fingerprint(rows),
            "src_lang": "spa_Latn",
            "tgt_lang": "eng_Latn",
            "num_beams": 4,
            "max_new_tokens": 512,
        }
        write_json(meta_path, meta)
    cached = index_rows(read_jsonl(a.output)) if Path(a.output).exists() else {}
    if not set(cached) <= set(index_rows(rows)):
        raise ValueError("Unexpected cached IDs")
    if len(cached) == len(rows):
        return
    tokenizer = AutoTokenizer.from_pretrained(
        name, revision=meta["revision"], src_lang="spa_Latn"
    )
    device = (
        "cuda"
        if torch.cuda.is_available()
        else "mps" if torch.backends.mps.is_available() else "cpu"
    )
    model = (
        AutoModelForSeq2SeqLM.from_pretrained(name, revision=meta["revision"])
        .to(device)
        .eval()
    )
    for row in rows:
        if row["id"] in cached:
            continue
        result = dict(row)
        for field in ("premise", "hypothesis"):
            inputs = tokenizer(row[field], return_tensors="pt").to(device)
            if inputs["input_ids"].shape[-1] > 512:
                raise ValueError(
                    "Translation source exceeds 512 tokens; review explicitly"
                )
            with torch.inference_mode():
                generated = model.generate(
                    **inputs,
                    forced_bos_token_id=tokenizer.convert_tokens_to_ids("eng_Latn"),
                    num_beams=4,
                    max_new_tokens=512
                )
            if generated.shape[-1] >= 513:
                raise ValueError("Translation hit output cap; review explicitly")
            result["original_" + field] = row[field]
            result[field] = tokenizer.decode(generated[0], skip_special_tokens=True)
            if not result[field].strip():
                raise ValueError("Empty translation")
        result["input_language"] = "en"
        cached[row["id"]] = result
        write_jsonl(a.output, [cached[r["id"]] for r in rows if r["id"] in cached])


if __name__ == "__main__":
    main()
