import unittest

from src.learning_curve import nested_subsets, score_run


class LearningCurveTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"id": f"validation:{label}-{i}", "label": label, "language": "es"}
            for label, n in enumerate((67, 67, 66))
            for i in range(n)
        ]

    def test_nested_reproducible_and_balanced(self):
        subsets = nested_subsets(self.rows)
        self.assertEqual(subsets, nested_subsets(self.rows))
        self.assertEqual(subsets[200], self.rows)
        ids = {n: {r["id"] for r in rows} for n, rows in subsets.items()}
        self.assertLess(ids[50], ids[100])
        self.assertLess(ids[100], ids[200])
        for n, counts in [(50, (17, 17, 16)), (100, (34, 33, 33))]:
            self.assertEqual(len(subsets[n]), n)
            self.assertEqual(
                tuple(
                    sum(r["label"] == label for r in subsets[n]) for label in range(3)
                ),
                counts,
            )

    def test_invalid_parent(self):
        with self.assertRaises(ValueError):
            nested_subsets(self.rows[:199])
        with self.assertRaises(ValueError):
            nested_subsets(self.rows[:-1] + [self.rows[0]])

    def test_paired_alignment(self):
        baseline = [{"id": str(i), "label": i, "prediction": i} for i in range(3)]
        result = score_run(baseline, list(reversed(baseline)))
        self.assertEqual(result["accuracy"], 1)
        self.assertEqual(result["gain_vs_zero_shot"]["difference_pp"], 0)
        with self.assertRaises(ValueError):
            score_run(baseline, baseline[:2])
        changed = [dict(r) for r in baseline]
        changed[0]["label"] = 1
        with self.assertRaises(ValueError):
            score_run(baseline, changed)


if __name__ == "__main__":
    unittest.main()
