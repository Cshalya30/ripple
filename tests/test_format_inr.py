"""The Python rupee formatter passes the same table as frontend/src/lib/money.ts (fixtures/inr_cases.json)."""
import json
import unittest
from pathlib import Path

from backend.app.format_inr import MINUS, format_lakh_words, format_paise, group_indian

CASES = json.loads((Path(__file__).resolve().parents[1] / "fixtures" / "inr_cases.json").read_text(encoding="utf-8"))


class FormatInrTests(unittest.TestCase):
    def test_format_paise_table(self):
        for case in CASES["format_paise"]:
            with self.subTest(case=case):
                self.assertEqual(format_paise(case["paise"], sign=case.get("sign", False)), case["text"])

    def test_lakh_words_table(self):
        for case in CASES["lakh_words"]:
            with self.subTest(case=case):
                self.assertEqual(format_lakh_words(case["paise"], case["lang"]), case["text"])

    def test_true_minus_and_no_k(self):
        for paise in (-1, -150_000, -13_955_000, 999_00, 50_000_00, 7_25_000_00):
            for text in (format_paise(paise), format_lakh_words(paise)):
                self.assertNotIn("-", text)
                self.assertNotRegex(text, r"\d(\.\d)?k\b")
        self.assertTrue(format_paise(-100).startswith(MINUS))

    def test_grouping(self):
        self.assertEqual(group_indian(0), "0")
        self.assertEqual(group_indian(1000), "1,000")
        self.assertEqual(group_indian(100000), "1,00,000")
        self.assertEqual(group_indian(123456789), "12,34,56,789")

    def test_rejects_non_integers(self):
        for bad in (1.5, "100", None, True):
            with self.subTest(bad=bad), self.assertRaises(TypeError):
                format_paise(bad)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
