"""Tests for the digest renderer (WP-M2 #23, S2)."""
import os
import unittest

from aggregate import parse_marker_comments, aggregate
from digest import render_digest

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "fixtures")


def build_agg():
    bodies = []
    for name in sorted(os.listdir(FIXTURES)):
        with open(os.path.join(FIXTURES, name), encoding="utf-8") as f:
            bodies.append(f.read())
    records, _ = parse_marker_comments(bodies)
    return aggregate(records, generated_at="2026-08-15T00:00:00Z")


class TestDigest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.md = render_digest(build_agg())

    def test_header_and_totals(self):
        self.assertIn("# Pipeline Metrics — digest", self.md)
        self.assertIn("2026-08-15", self.md)
        self.assertIn("**2 runs**", self.md)
        self.assertIn("457,776", self.md)  # total tokens formatted

    def test_lens_table_rows(self):
        # every lens present, with precision as percentage
        for lens in ("docs-accuracy", "correctness-tests", "agent-readability"):
            self.assertIn(lens, self.md)
        self.assertIn("75%", self.md)   # correctness-tests precision
        self.assertIn("100%", self.md)  # docs-accuracy precision

    def test_repo_table_and_modes(self):
        self.assertIn("so77id/DocumentBuddy", self.md)
        self.assertIn("docs-only: 1", self.md)
        self.assertIn("full: 1", self.md)

    def test_verifier_line(self):
        self.assertIn("12 in", self.md)
        self.assertIn("agreement 100%", self.md)

    def test_series_tail_present(self):
        self.assertIn("agentic-workflow-26-2026-08-07", self.md)
        self.assertIn("DocumentBuddy-250-2026-08-14", self.md)

    def test_no_raw_none(self):
        self.assertNotIn("None", self.md)


if __name__ == "__main__":
    unittest.main()
