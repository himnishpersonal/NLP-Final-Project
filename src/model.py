"""Shared model loading and sentence-pair tokenization."""


def load_classifier(checkpoint, revision=None):
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    from .data import LABELS

    tokenizer = AutoTokenizer.from_pretrained(checkpoint, revision=revision)
    model = AutoModelForSequenceClassification.from_pretrained(
        checkpoint,
        revision=revision,
        num_labels=3,
        id2label=dict(enumerate(LABELS)),
        label2id={v: i for i, v in enumerate(LABELS)},
    )
    return tokenizer, model


def tokenize(rows, tokenizer, max_length):
    from datasets import Dataset

    dataset = Dataset.from_list(rows)

    def encode(batch):
        encoded = tokenizer(
            batch["premise"],
            batch["hypothesis"],
            truncation="longest_first",
            max_length=max_length,
        )
        encoded["labels"] = batch["label"]
        return encoded

    return dataset.map(encode, batched=True, remove_columns=dataset.column_names)
