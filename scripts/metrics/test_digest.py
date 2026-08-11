"""Tests for the digest renderer (WP-M2 #23, S2)."""
import unittest

from aggregate import aggregate
from digest import render_digest, _cell
from testutil import build_agg


class TestDigestEdge(unittest.TestCase):
    def test_empty_aggregate_renders(self):  # COR-6
        md = render_digest(aggregate([], generated_at="t"))
        self.assertIn("**0 runs**", md)
        self.assertNotIn("None", md)

    def test_untrusted_cell_escaped(self):  # SEC-3
        rec = {"schema": 1, "run_id": "a|b\nc", "date": "d", "repo": "so77id/x",
               "mode": "full", "findings": [{"lens": "l|x", "area": "a"}],
               "rounds": [{"round": "A", "lenses": [{"lens": "l|x"}], "verifier": {}}],
               "totals": {"tokens": 1}}
        md = render_digest(aggregate([rec], generated_at="t"))
        self.assertIn(r"a\|b", md)         # run_id pipe escaped
        self.assertNotIn("a|b\nc", md)     # raw newline never in a cell
        self.assertEqual(_cell("x|y\nz"), r"x\|y z")

    def test_no_warnings_section_when_clean(self):  # issue #33
        rec = {"schema": 1, "run_id": "ok", "date": "d", "totals": {"tokens": 1},
               "rounds": [{"round": "A", "verifier": {}, "lenses": []}], "findings": []}
        self.assertNotIn("Data-quality warnings", render_digest(aggregate([rec], generated_at="t")))

    def test_warnings_section_renders_mismatch(self):  # issue #33
        rec = {"schema": 1, "run_id": "bad|x", "date": "d", "totals": {"tokens": 1},
               "rounds": [{"round": "A", "verifier": {"in": 2, "confirmed": 2, "deflated": 0}, "lenses": []}],
               "findings": [{"id": "A", "severity": "critical", "round": "A", "verifier_verdict": "confirmed"},
                            {"id": "B", "severity": "important", "round": "A", "verifier_verdict": "deflated"}]}
        md = render_digest(aggregate([rec], generated_at="t"))
        self.assertIn("Data-quality warnings", md)
        self.assertIn("verifier-count-mismatch", md)
        self.assertIn(r"bad\|x", md)          # run_id escaped in the cell
        self.assertIn("deflated 0", md)       # compact scalar counts, not a dict repr
        self.assertNotIn("{'confirmed'", md)  # no raw Python dict leaked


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

    def test_contributors_table(self):  # issue #31
        self.assertIn("## Contributors", self.md)
        # so77id ran both fixtures: 2 runs, summed tokens
        self.assertIn("so77id", self.md)
        self.assertIn("457,776", self.md)

    def test_contributors_tie_broken_by_name(self):  # issue #31, COR-3
        recs = [{"schema": 1, "run_id": "r", "date": "2026-09-02", "gh_login": "zed",
                 "findings": [], "totals": {"tokens": 1}},
                {"schema": 1, "run_id": "r2", "date": "2026-09-01", "gh_login": "amy",
                 "findings": [], "totals": {"tokens": 1}}]
        md = render_digest(aggregate(recs, generated_at="t"))
        self.assertLess(md.index("| amy |"), md.index("| zed |"))  # equal runs → name order

    def test_series_tail_present(self):
        self.assertIn("agentic-workflow-26-2026-08-07", self.md)
        self.assertIn("DocumentBuddy-250-2026-08-14", self.md)

    def test_no_raw_none(self):
        self.assertNotIn("None", self.md)


if __name__ == "__main__":
    unittest.main()
