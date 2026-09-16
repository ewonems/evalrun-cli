import json
import tempfile
import unittest
from pathlib import Path

from evalrun.cases import CaseError, parse_cases
from evalrun.cli import main
from evalrun.scoring import exact, normalize, score_cases

SAMPLE = """
[case:greeting]
prompt = greet the user
expected = Hello there
tags = smoke, text

[case:receipt]
prompt = summarise receipt
expected = Total: 12.00
"""


class ParseCasesTest(unittest.TestCase):
    def test_reads_two_cases(self):
        cases = parse_cases(SAMPLE)
        self.assertEqual([case.name for case in cases], ["greeting", "receipt"])
        self.assertEqual(cases[0].tags, ("smoke", "text"))

    def test_rejects_missing_expected(self):
        with self.assertRaises(CaseError):
            parse_cases("[case:broken]\nprompt = only prompt\n")

    def test_rejects_duplicate_names(self):
        text = "[case:a]\nprompt = p\nexpected = e\n[case:a]\nprompt = p\nexpected = e\n"
        with self.assertRaises(CaseError):
            parse_cases(text)


class ScoringTest(unittest.TestCase):
    def test_normalize_collapses_whitespace(self):
        self.assertEqual(normalize("  Hello   There "), "hello there")

    def test_exact_is_case_insensitive(self):
        self.assertTrue(exact("Hello there", "hello   THERE"))

    def test_report_counts(self):
        cases = parse_cases(SAMPLE)
        responses = {"greet the user": "hello there", "summarise receipt": "Total: 9.00"}
        report = score_cases(cases, responses)
        self.assertEqual(report.total, 2)
        self.assertEqual(report.passed, 1)
        self.assertAlmostEqual(report.accuracy, 0.5)


class CliTest(unittest.TestCase):
    def test_json_output_and_fail_under(self):
        with tempfile.TemporaryDirectory() as tmp:
            cases_path = Path(tmp) / "cases.ini"
            cases_path.write_text(SAMPLE, encoding="utf-8")
            stubs_path = Path(tmp) / "stubs.json"
            stubs_path.write_text(json.dumps({"greet the user": "hello there"}), encoding="utf-8")
            code = main([str(cases_path), "--stubs", str(stubs_path), "--fail-under", "0.9"])
            self.assertEqual(code, 1)

    def test_missing_file_is_usage_error(self):
        self.assertEqual(main(["does-not-exist.ini"]), 2)
