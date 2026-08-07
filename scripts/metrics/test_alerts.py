"""Tests for alert evaluation (WP-M2 #23, S3)."""
import os
import unittest

from aggregate import parse_marker_comments, aggregate
from alerts import evaluate_alerts, parse_rules, releases_from_changelog

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "fixtures")

CHANGELOG = """# Changelog

## [0.3.0] — 2026-08-07
x
## [0.2.1] — 2026-08-06
x
## [0.2.0] — 2026-08-06
x
## [0.1.1] — 2026-08-06
x
## [0.1.0] — 2026-08-06
x
"""

RULES_YAML = """# alert rules (v1)
lens_precision_min: 0.8
lens_precision_min_reported: 3
cost_per_run_max_tokens: 250000
silent_consumer_days: 21
expected_consumers:
  - so77id/agentic-workflow
  - so77id/nalanda
  - so77id/DocumentBuddy
version_behind_releases: 1
"""


def build_agg():
    bodies = []
    for name in sorted(os.listdir(FIXTURES)):
        with open(os.path.join(FIXTURES, name), encoding="utf-8") as f:
            bodies.append(f.read())
    records, _ = parse_marker_comments(bodies)
    return aggregate(records, generated_at="2026-08-15T00:00:00Z")


class TestRulesParsing(unittest.TestCase):
    def test_parse_rules(self):
        r = parse_rules(RULES_YAML)
        self.assertEqual(r["lens_precision_min"], 0.8)
        self.assertEqual(r["silent_consumer_days"], 21)
        self.assertEqual(len(r["expected_consumers"]), 3)

    def test_releases_from_changelog(self):
        rel = releases_from_changelog(CHANGELOG)
        self.assertEqual(rel[0], "0.3.0")
        self.assertEqual(rel[-1], "0.1.0")


class TestEvaluate(unittest.TestCase):
    def setUp(self):
        self.agg = build_agg()
        self.rules = parse_rules(RULES_YAML)
        self.releases = releases_from_changelog(CHANGELOG)

    def run_eval(self, **over):
        kw = dict(agg=self.agg, rules=self.rules, current_version="0.3.0",
                  releases=self.releases, as_of="2026-08-15")
        kw.update(over)
        return evaluate_alerts(**kw)

    def test_precision_alert_fires_for_low_precision_lens(self):
        alerts = self.run_eval()
        self.assertTrue(any("docs-completeness" in a and "precision" in a for a in alerts))
        # docs-accuracy at 100% must NOT alert
        self.assertFalse(any("docs-accuracy" in a and "precision" in a for a in alerts))

    def test_precision_respects_min_reported(self):
        # correctness-tests has 4 reported at 75% -> fires; arch-simplicity has
        # only 1 reported -> sample too small, must NOT fire
        alerts = self.run_eval()
        self.assertTrue(any("correctness-tests" in a for a in alerts))
        self.assertFalse(any("arch-simplicity" in a for a in alerts))

    def test_cost_per_run_alert(self):
        alerts = self.run_eval()
        self.assertTrue(any("DocumentBuddy-250" in a and "tokens" in a for a in alerts))

    def test_silent_consumer(self):
        alerts = self.run_eval()
        self.assertTrue(any("so77id/nalanda" in a and "no metrics" in a for a in alerts))

    def test_version_behind(self):
        # DocumentBuddy ran 0.3.0 → no alert; simulate an old consumer at 0.2.0 (2 behind)
        self.agg["repos"]["so77id/old"] = {"runs": 1, "tokens": 1,
                                           "last_date": "2026-08-14",
                                           "last_plugin_version": "0.2.0"}
        alerts = self.run_eval()
        self.assertTrue(any("so77id/old" in a and "0.2.0" in a for a in alerts))
        self.assertFalse(any("so77id/DocumentBuddy" in a and "behind" in a for a in alerts))

    def test_one_release_behind_is_fine(self):
        self.agg["repos"]["so77id/okish"] = {"runs": 1, "tokens": 1,
                                             "last_date": "2026-08-14",
                                             "last_plugin_version": "0.2.1"}
        alerts = self.run_eval()
        self.assertFalse(any("so77id/okish" in a for a in alerts))

    def test_no_unresolved_recheck_alert_when_all_resolved(self):
        alerts = self.run_eval()
        self.assertFalse(any("recheck" in a for a in alerts))

    def test_unresolved_recheck_alert(self):
        self.agg["lenses"]["docs-accuracy"]["rechecks_resolved"] = 3  # of 5
        alerts = self.run_eval()
        self.assertTrue(any("docs-accuracy" in a and "recheck" in a for a in alerts))


if __name__ == "__main__":
    unittest.main()
