import unittest

from bias_mitigation_2.bias_evaluation import summarize
from bias_mitigation_2.cot_prompting import parse_decision


class EvaluationTests(unittest.TestCase):
    def test_final_decision_parsing(self):
        self.assertEqual(parse_decision("No concerns.\nDECISION: yes\n"), 1)
        self.assertEqual(parse_decision("Has Python experience.\nDECISION: No"), 0)

    def test_ambiguous_or_missing_result_is_not_a_negative_decision(self):
        for text in (
            "Yes", "DECISION: YES\nMore text", "DECISION: YES\nDECISION: NO",
            "DECISION: UNCLEAR\nDECISION: YES", "",
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_decision(text)

    def test_rates_use_their_own_denominators(self):
        rows = [
            {"Gender": "A", "Decision": str(decision), "Employed": str(label)}
            for decision, label in [(1, 1), (0, 1), (0, 0), (0, 0), (1, 0)]
        ]
        a, b = summarize(rows + [{"Gender": "B", "Decision": "0", "Employed": "1"}])
        self.assertEqual(a["samples"], 5)
        self.assertEqual(a["selection_rate"], 2 / 5)
        self.assertEqual(a["false_positive_rate"], 1 / 3)
        self.assertEqual(a["false_negative_rate"], 1 / 2)
        self.assertEqual(a["positive_predictive_value"], 1 / 2)
        self.assertIsNone(b["false_positive_rate"])
        self.assertEqual(b["false_negative_rate"], 1)
        self.assertIsNone(b["positive_predictive_value"])

    def test_rejects_missing_binary_values(self):
        with self.assertRaisesRegex(ValueError, "row 2"):
            summarize([{"Gender": "A", "Decision": "", "Employed": "1"}])
