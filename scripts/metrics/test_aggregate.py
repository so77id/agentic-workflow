"""Unit tests for the metrics sweep + aggregation (WP-M2 #23, S1).

Fixtures: comment1.md is the REAL first emitted record (agentic-workflow-26);
comment2.md a synthetic full-mode DocumentBuddy run; malformed.md an invalid
payload that must be skipped, not crash the sweep.
Run: python3 -m unittest discover scripts/metrics
"""
import json
import os
import unittest

from aggregate import parse_marker_comments, aggregate

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "fixtures")


def load_fixture_bodies():
    bodies = []
    for name in sorted(os.listdir(FIXTURES)):
        with open(os.path.join(FIXTURES, name), encoding="utf-8") as f:
            bodies.append(f.read())
    return bodies


class TestParse(unittest.TestCase):
    def test_parses_valid_records_and_skips_malformed(self):
        records, skipped = parse_marker_comments(load_fixture_bodies())
        self.assertEqual(len(records), 2)
        self.assertEqual(skipped, 1)
        ids = {r["run_id"] for r in records}
        self.assertEqual(ids, {"agentic-workflow-26-2026-08-07", "DocumentBuddy-250-2026-08-14"})

    def test_ignores_non_marker_bodies(self):
        records, skipped = parse_marker_comments(["just a normal comment", ""])
        self.assertEqual(records, [])
        self.assertEqual(skipped, 0)

    def test_rejects_wrong_schema_version(self):
        body = ('<!-- review-pipeline-metrics v1 -->\n```json\n'
                + json.dumps({"schema": 2, "run_id": "x"}) + "\n```\n")
        records, skipped = parse_marker_comments([body])
        self.assertEqual(records, [])
        self.assertEqual(skipped, 1)


class TestAggregate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        records, _ = parse_marker_comments(load_fixture_bodies())
        cls.agg = aggregate(records, generated_at="2026-08-15T00:00:00Z")

    def test_run_totals(self):
        t = self.agg["totals"]
        self.assertEqual(t["runs"], 2)
        self.assertEqual(t["tokens"], 206776 + 251000)
        self.assertEqual(t["date_range"], ["2026-08-07", "2026-08-14"])

    def test_per_repo(self):
        repos = self.agg["repos"]
        self.assertEqual(repos["so77id/agentic-workflow"]["runs"], 1)
        self.assertEqual(repos["so77id/DocumentBuddy"]["tokens"], 251000)

    def test_mode_and_version_distribution(self):
        self.assertEqual(self.agg["modes"], {"docs-only": 1, "full": 1})
        self.assertEqual(self.agg["plugin_versions"], {"0.3.0": 2})

    def test_series_rows(self):
        series = self.agg["series"]
        self.assertEqual(len(series), 2)
        self.assertEqual(series[0]["run_id"], "agentic-workflow-26-2026-08-07")  # date-sorted
        self.assertEqual(series[1]["findings_unique"], 9)

    def test_lens_table_docs_accuracy(self):
        # docs-accuracy appears in both runs: tokens 30982 + 22000
        lens = self.agg["lenses"]["docs-accuracy"]
        self.assertEqual(lens["runs"], 2)
        self.assertEqual(lens["tokens"], 30982 + 22000)
        # unique findings reported by docs-accuracy: run1 F8,S-f,S-g,S-h (4) + run2 B1 (1)
        self.assertEqual(lens["findings_reported"], 5)
        self.assertEqual(lens["acted"], 5)
        self.assertAlmostEqual(lens["precision"], 1.0)

    def test_lens_precision_counts_defer_and_dismiss(self):
        # correctness-tests (run2 only): A1 act, A2 dismiss, A4 act, A6 act → 3/4
        lens = self.agg["lenses"]["correctness-tests"]
        self.assertEqual(lens["findings_reported"], 4)
        self.assertEqual(lens["acted"], 3)
        self.assertEqual(lens["dismissed"], 1)
        self.assertAlmostEqual(lens["precision"], 0.75)

    def test_lens_deflation_and_evidence(self):
        lens = self.agg["lenses"]["correctness-tests"]
        self.assertEqual(lens["deflated"], 1)          # A2
        arch = self.agg["lenses"]["arch-simplicity"]
        self.assertAlmostEqual(arch["evidence_rate"], 0.0)  # A5 has_evidence false (its only row)

    def test_verifier_block(self):
        v = self.agg["verifier"]
        self.assertEqual(v["in"], 8 + 3 + 1)
        self.assertEqual(v["confirmed"], 8 + 2 + 1)
        self.assertEqual(v["deflated"], 1)
        # agreement: verifier said act → human acted (or don't act → not acted)
        # run1: 8/8 act-act; run2: A1,A3,B1 act-act + A2 don't-act→dismiss = agree
        self.assertAlmostEqual(v["agreement"], 1.0)

    def test_areas(self):
        areas = self.agg["areas"]
        self.assertEqual(areas["docs"], 11)     # run1 rows with area docs (5 F + 6 S)
        self.assertEqual(areas["agentic"], 3)   # run2 B1,B2,B3
        self.assertEqual(areas["skills"], 3)    # run1 F4,F5,F6

    def test_cost_per_accepted(self):
        # adr-hunter run1: 26311 tokens, 2 reported (F1,S-a), 2 acted
        lens = self.agg["lenses"]["adr-hunter"]
        self.assertEqual(lens["tokens"], 26311 + 18000)
        self.assertEqual(lens["acted"], 2)
        self.assertAlmostEqual(lens["tokens_per_accepted"], (26311 + 18000) / 2)

    def test_no_content_fields_leak(self):
        # aggregate must not carry claim/evidence text anywhere
        s = json.dumps(self.agg)
        self.assertNotIn("claim", s)
        self.assertNotIn("evidence_text", s)


if __name__ == "__main__":
    unittest.main()
