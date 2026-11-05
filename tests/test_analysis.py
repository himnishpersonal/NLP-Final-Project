"""Regressions for paired joins, review selection and overwrite protection."""

import unittest
from src.analysis import align_predictions, prediction_metrics
from scripts.error_analysis import candidate_tags, select_cases


class AnalysisTests(unittest.TestCase):
    def test_alignment_orders_ids_and_rejects_invalid_conditions(self):
        rows = [{"id": str(i), "label": i, "prediction": i} for i in range(3)]
        ids, aligned = align_predictions({"a": rows, "b": rows[::-1]})
        self.assertEqual(ids, ["0", "1", "2"])
        self.assertEqual(prediction_metrics(rows)["accuracy"], 1)
        with self.assertRaises(ValueError):
            align_predictions({"a": rows, "b": rows[:2]})
        with self.assertRaises(ValueError):
            align_predictions({"a": rows, "b": [rows[0], rows[0], rows[2]]})
        with self.assertRaises(ValueError):
            align_predictions({"a": []})
        bad = [dict(r) for r in rows]
        bad[0]["prediction"] = 3
        with self.assertRaises(ValueError):
            align_predictions({"bad": bad})

    def test_missing_gold_agreement_is_rejected(self):
        first = [{"id": "x", "label": 0, "prediction": 1}]
        second = [{"id": "x", "label": 2, "prediction": 1}]
        with self.assertRaises(ValueError):
            align_predictions({"first": first, "second": second})

    def test_review_tags_describe_observed_changes(self):
        rows = {
            name: {"id": "test:0", "label": 1, "prediction": 2}
            for name in (
                "zero_shot",
                "adapt_50",
                "adapt_100",
                "adapt_200",
                "translate_test",
            )
        }
        rows["adapt_50"]["prediction"] = 1
        tags = candidate_tags(rows, {"prediction": 2})
        self.assertIn("50_improvement_lost_200", tags)
        self.assertIn("neutral_predicted_contradiction_200", tags)
        rows["zero_shot"]["prediction"] = 1
        self.assertNotIn(
            "50_improvement_lost_200", candidate_tags(rows, {"prediction": 2})
        )

    def test_review_selection_has_thirty_distinct_reproducible_cases(self):
        tags = {}
        groups = [
            "50_improvement_lost_200",
            "neutral_predicted_contradiction_200",
            "contradiction_corrected_200",
        ]
        for group in groups:
            for i in range(12):
                tags[f"{group}:{i}"] = [group]
        for i in [4623, 4853, 930, 903, 2106, 3720, 1649, 1821]:
            tags[f"test:{i}"] = ["translation_fidelity_candidate"]
        selected, assigned, _ = select_cases(tags)
        self.assertEqual(len(set(selected)), 30)
        self.assertEqual(selected, select_cases(tags)[0])
        self.assertEqual(
            sum(t == "translation_fidelity_candidate" for t in assigned.values()), 6
        )


if __name__ == "__main__":
    unittest.main()
