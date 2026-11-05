#!/usr/bin/env python3
"""Training is only started by explicitly invoking this command."""

import argparse
import json
import hashlib
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.utils import read_jsonl, write_json
from src.metrics import classification
from src.model import load_classifier, tokenize


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--benchmark-steps", type=int, default=0)
    a = p.parse_args()
    import yaml, torch, numpy as np
    from transformers import (
        Trainer,
        TrainingArguments,
        DataCollatorWithPadding,
        set_seed,
    )
    from huggingface_hub import HfApi

    c = yaml.safe_load(Path(a.config).read_text())
    set_seed(a.seed)
    device = (
        "cuda"
        if torch.cuda.is_available()
        else "mps" if torch.backends.mps.is_available() else "cpu"
    )
    if device == "cpu":
        raise RuntimeError("No CUDA or Apple MPS GPU available")
    checkpoint = c["checkpoint"]
    revision = None
    if not Path(checkpoint).is_dir():
        revision = HfApi().model_info(checkpoint).sha
    elif not (Path(checkpoint) / "experiment.json").exists():
        raise ValueError(
            "Adaptation requires a completed English experiment checkpoint"
        )
    if Path(checkpoint).is_dir():
        parent = json.loads((Path(checkpoint) / "experiment.json").read_text())
        if parent.get("benchmark"):
            raise ValueError("Cannot adapt a benchmark checkpoint")
    out = Path(c["output"]) / f"seed_{a.seed}"
    if a.benchmark_steps:
        base = out / "benchmark"
        out = base
        attempt = 2
        while out.exists():
            out = base.with_name(f"benchmark_{attempt}")
            attempt += 1
    elif out.exists() and any(
        not (
            child.is_dir()
            and (child.name == "benchmark" or child.name.startswith("benchmark_"))
        )
        for child in out.iterdir()
    ):
        raise FileExistsError(f"Refusing to overwrite {out}")
    attention = c.get(
        "attention_implementation", "eager" if device == "mps" else "sdpa"
    )
    # Save model weights only: optimizer states roughly triple disk requirements.
    # Enough headroom for an old best, a new best, and the final exported model.
    storage_path = out.resolve()
    while not storage_path.exists():
        storage_path = storage_path.parent
    free_bytes = shutil.disk_usage(storage_path).free
    if not a.benchmark_steps and free_bytes < 4 * 1024**3:
        raise RuntimeError(
            f"Only {free_bytes / 1024**3:.1f} GiB free; free at least 4 GiB "
            "before training so checkpoint saving can complete."
        )
    tokenizer, model = load_classifier(checkpoint, revision, attention)
    print(f"Training on {device}; attention={attention}; output={out}", flush=True)
    train = tokenize(read_jsonl(c["train"]), tokenizer, c["max_length"])
    validation = tokenize(read_jsonl(c["validation"]), tokenizer, c["max_length"])
    args = TrainingArguments(
        output_dir=str(out / "checkpoints"),
        learning_rate=c["learning_rate"],
        per_device_train_batch_size=c["batch_size"],
        per_device_eval_batch_size=c["batch_size"],
        gradient_accumulation_steps=c.get("gradient_accumulation_steps", 1),
        gradient_checkpointing=c.get("gradient_checkpointing", False),
        num_train_epochs=c["epochs"],
        max_steps=a.benchmark_steps if a.benchmark_steps else -1,
        weight_decay=0.01,
        warmup_ratio=0.06,
        fp16=device == "cuda",
        optim="adamw_torch",
        dataloader_pin_memory=device == "cuda",
        eval_strategy="epoch",
        save_strategy="no" if a.benchmark_steps else "epoch",
        save_only_model=True,
        load_best_model_at_end=not bool(a.benchmark_steps),
        metric_for_best_model="accuracy",
        greater_is_better=True,
        save_total_limit=1,
        seed=a.seed,
        data_seed=a.seed,
        report_to="none",
        logging_steps=10,
    )
    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=train,
        eval_dataset=validation,
        processing_class=tokenizer,
        data_collator=DataCollatorWithPadding(tokenizer, pad_to_multiple_of=8),
        compute_metrics=lambda x: {
            k: v
            for k, v in classification(
                x.label_ids.tolist(), np.argmax(x.predictions, axis=-1).tolist()
            ).items()
            if k in ("accuracy", "macro_f1")
        },
    )
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    start = time.monotonic()
    trainer.train()
    elapsed = time.monotonic() - start
    if not a.benchmark_steps:
        trainer.save_model(str(out))
        tokenizer.save_pretrained(out)
    write_json(
        out / "experiment.json",
        {
            "config": c,
            "data_hashes": {
                k: hashlib.sha256(Path(c[k]).read_bytes()).hexdigest()
                for k in ("train", "validation")
            },
            "seed": a.seed,
            "source_revision": revision,
            "source_checkpoint": checkpoint,
            "benchmark": bool(a.benchmark_steps),
            "steps": trainer.state.global_step,
            "seconds": elapsed,
            "seconds_per_step": elapsed / trainer.state.global_step,
            "peak_allocated_bytes": (
                torch.cuda.max_memory_allocated() if device == "cuda" else None
            ),
            "gpu": torch.cuda.get_device_name() if device == "cuda" else "Apple MPS",
            "precision": "fp16" if device == "cuda" else "fp32",
            "attention_implementation": attention,
            "checkpoint_policy": "best validation accuracy; model weights only; no optimizer resume state",
            "mps_current_allocated_bytes": (
                torch.mps.current_allocated_memory() if device == "mps" else None
            ),
            "torch": torch.__version__,
            "cuda": torch.version.cuda,
            "best_checkpoint": trainer.state.best_model_checkpoint,
            "history": trainer.state.log_history,
        },
    )


if __name__ == "__main__":
    main()
