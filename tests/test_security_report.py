import unittest

from tools.security_report import summarize


class SecurityReportTests(unittest.TestCase):
    def test_scanner_errors_never_become_zero_findings(self):
        for errors, scanned in [(["parse failed"], ["app.py"]), ([], [])]:
            with self.assertRaises(ValueError):
                summarize("source", {"errors": errors, "paths": {"scanned": scanned}, "results": []})

    def test_skipped_dependency_is_incomplete(self):
        with self.assertRaises(ValueError):
            summarize("deps", {"dependencies": [{"name": "example", "skip_reason": "unavailable"}]})

    def test_alias_and_remediation_survive_rendering(self):
        vuln = {"id": "GHSA-example", "aliases": ["CVE-example"], "fix_versions": ["2"]}
        report = summarize("deps", {"dependencies": [{"name": "example", "version": "1", "vulns": [vuln]}]})
        self.assertIn("1 advisory", report)
        self.assertIn("CVE-example, GHSA-example (fix: 2)", report)
