import unittest
from src.data import aligned, balanced, partition
from src.metrics import classification, paired_difference
from src.utils import index_rows


class CoreTests(unittest.TestCase):
    def test_alignment_uses_language_codes(self):
        row = {
            "premise": {"en": "English", "es": "Spanish"},
            "hypothesis": {
                "language": ["es", "en"],
                "translation": ["Hipotesis", "Hypothesis"],
            },
            "label": 2,
        }
        r = aligned(row, "test", 9)
        self.assertEqual(r["en"]["hypothesis"], "Hypothesis")
        self.assertEqual(r["es"]["hypothesis"], "Hipotesis")
        self.assertEqual(r["en"]["id"], r["es"]["id"])
        row["hypothesis"]["language"] = ["en", "en"]
        with self.assertRaises(ValueError):
            aligned(row, "test", 9)

    def test_partition(self):
        def records(split, n):
            return [
                aligned(
                    {
                        "premise": {
                            "en": f"{split} premise {i}",
                            "es": f"{split} premisa {i}",
                        },
                        "hypothesis": {
                            "language": ["en", "es"],
                            "translation": ["h", "s"],
                        },
                        "label": i % 3,
                    },
                    split,
                    i,
                )
                for i in range(n)
            ]

        data = {
            "train": records("train", 11000),
            "validation": records("validation", 2490),
            "test": records("test", 5010),
        }
        parts = partition(data)
        self.assertEqual(parts, partition(data))
        self.assertEqual(len(parts["train_en"]), 10000)
        self.assertEqual(len(parts["adapt_es"]), 200)
        self.assertEqual(
            [r["id"] for r in parts["test_en"]], [r["id"] for r in parts["test_es"]]
        )
        self.assertEqual(
            [sum(r["label"] == i for r in parts["test_en"]) for i in range(3)],
            [100] * 3,
        )
        self.assertFalse(
            {r["id"] for r in parts["adapt_es"]}
            & {r["id"] for r in parts["validation_es"]}
        )

    def test_metrics(self):
        self.assertEqual(classification([0, 1, 2], [0, 1, 2])["macro_f1"], 1)
        self.assertEqual(classification([0, 1, 2], [1, 2, 0])["accuracy"], 0)
        self.assertEqual(
            paired_difference([False] * 3, [True] * 3, repetitions=100)["ci95_pp"],
            [100, 100],
        )
        with self.assertRaises(ValueError):
            classification([], [])
        with self.assertRaises(ValueError):
            index_rows([{"id": "a"}, {"id": "a"}])


if __name__ == "__main__":
    unittest.main()
