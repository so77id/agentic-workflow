"""Unit tests for the metrics sweep + aggregation (WP-M2 #23, S1).

Fixtures: comment1.md is the REAL first emitted record (agentic-workflow-26);
comment2.md a synthetic full-mode DocumentBuddy run; malformed.md an invalid
payload that must be skipped, not crash the sweep.
Run: python3 -m unittest discover scripts/metrics
"""
import json
import unittest

from aggregate import parse_marker_comments, aggregate
from testutil import load_fixture_bodies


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

    def test_multiple_fences_in_one_body(self):  # COR-2
        r1 = json.dumps({"schema": 1, "run_id": "a"})
        r2 = json.dumps({"schema": 1, "run_id": "b"})
        body = f"<!-- review-pipeline-metrics v1 -->\n```json\n{r1}\n```\ntext\n```json\n{r2}\n```\n"
        records, skipped = parse_marker_comments([body])
        self.assertEqual({r["run_id"] for r in records}, {"a", "b"})
        self.assertEqual(skipped, 0)

    def test_decoy_fence_before_record(self):  # COR-2
        rec = json.dumps({"schema": 1, "run_id": "real"})
        body = f'<!-- review-pipeline-metrics v1 -->\n```json\n{{"note":"context"}}\n```\n```json\n{rec}\n```\n'
        records, skipped = parse_marker_comments([body])
        self.assertEqual([r["run_id"] for r in records], ["real"])

    def test_hostile_numeric_type_confusion_does_not_crash(self):  # SEC-2
        rec = {"schema": 1, "run_id": "evil", "totals": {"tokens": "<img src=x>"},
               "rounds": [{"round": "A", "lenses": [{"lens": "x", "tokens": "NaN"}],
                           "verifier": {"in": "?"}}]}
        body = "<!-- review-pipeline-metrics v1 -->\n```json\n" + json.dumps(rec) + "\n```\n"
        records, _ = parse_marker_comments([body])
        agg = aggregate(records, generated_at="t")  # must not raise
        self.assertEqual(agg["totals"]["tokens"], 0)
        self.assertEqual(agg["lenses"]["x"]["tokens"], 0)

    def test_gate_only_truncated_record(self):  # COR-6 / schema "Runs that stop early"
        rec = {"schema": 1, "run_id": "gated", "date": "2026-09-01", "repo": "so77id/x",
               "pr": None, "mode": "gate-only",
               "rounds": [{"round": "A", "gate": "fail", "lenses": [],
                           "verifier": {"in": 0}}],
               "findings": [], "totals": {"tokens": 1200}}
        agg = aggregate([rec], generated_at="t")
        self.assertEqual(agg["totals"]["runs"], 1)
        self.assertEqual(agg["lenses"], {})
        self.assertEqual(agg["modes"], {"gate-only": 1})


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
        # docs-accuracy appears in one round of each run: tokens 30982 + 22000
        lens = self.agg["lenses"]["docs-accuracy"]
        self.assertEqual(lens["rounds"], 2)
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

    def test_users_grouping(self):  # issue #31
        users = self.agg["users"]
        self.assertEqual(set(users), {"so77id"})  # both fixtures run by so77id
        self.assertEqual(users["so77id"]["runs"], 2)
        self.assertEqual(users["so77id"]["tokens"], 206776 + 251000)
        self.assertEqual(users["so77id"]["findings"], 16 + 9)  # unique findings both runs
        self.assertEqual(users["so77id"]["last_date"], "2026-08-14")

    def test_series_carries_gh_login(self):  # issue #31
        self.assertEqual({s["gh_login"] for s in self.agg["series"]}, {"so77id"})

    def test_models_map(self):  # issue #24 — symmetric with modes/plugin_versions
        self.assertEqual(self.agg["models"], {"claude-fable-5": 2})

    def test_models_unknown_fallback(self):  # issue #24
        rec = {"schema": 1, "run_id": "x", "date": "2026-09-01",
               "findings": [], "totals": {"tokens": 1}}  # no session_model
        agg = aggregate([rec], generated_at="t")
        self.assertEqual(agg["models"], {"unknown": 1})

    def test_users_unknown_fallback(self):  # issue #31
        rec = {"schema": 1, "run_id": "x", "date": "2026-09-01",
               "findings": [], "totals": {"tokens": 5}}  # no gh_login
        agg = aggregate([rec], generated_at="t")
        self.assertEqual(agg["users"]["unknown"]["runs"], 1)

    def test_users_blank_gh_login_collapses_to_unknown(self):  # issue #31, COR-1/COR-2
        for blank in ("", "   ", None):
            rec = {"schema": 1, "run_id": "x", "date": "2026-09-01",
                   "gh_login": blank, "findings": [], "totals": {"tokens": 1}}
            agg = aggregate([rec], generated_at="t")
            self.assertEqual(list(agg["users"]), ["unknown"], f"blank={blank!r}")


class TestVerifierReconciliation(unittest.TestCase):  # issue #33
    def _rec(self, run_id, round_v, findings, rl="A"):
        for f in findings:
            f.setdefault("round", rl)  # findings carry their round (schema)
        return {"schema": 1, "run_id": run_id, "date": "2026-09-01",
                "rounds": [{"round": rl, "verifier": round_v, "lenses": []}],
                "findings": findings, "totals": {"tokens": 1}}

    def test_fixtures_are_consistent(self):
        agg = aggregate(*_fixture_records())
        self.assertEqual(agg["warnings"], [])

    def test_consistent_record_no_warning(self):
        rec = self._rec("ok", {"in": 2, "confirmed": 1, "disputed": 0, "deflated": 1},
                        [{"id": "A", "severity": "critical", "verifier_verdict": "confirmed"},
                         {"id": "B", "severity": "important", "verifier_verdict": "deflated"}])
        self.assertEqual(aggregate([rec], generated_at="t")["warnings"], [])

    def test_round_vs_finding_mismatch_flagged(self):
        # the run-28 class: round says 0 deflated, but a finding is deflated
        rec = self._rec("bad", {"in": 2, "confirmed": 2, "disputed": 0, "deflated": 0},
                        [{"id": "A", "severity": "critical", "verifier_verdict": "confirmed"},
                         {"id": "B", "severity": "important", "verifier_verdict": "deflated"}])
        w = aggregate([rec], generated_at="t")["warnings"]
        self.assertEqual(len(w), 1)
        self.assertEqual(w[0]["run_id"], "bad")
        self.assertEqual(w[0]["kind"], "verifier-count-mismatch")
        self.assertEqual(w[0]["round_counts"]["deflated"], 0)
        self.assertEqual(w[0]["finding_counts"]["deflated"], 1)

    def test_suggestions_and_patterns_excluded(self):
        # suggestion/pattern findings have no verifier_verdict (P12) — must not
        # count toward the finding tally, so this record reconciles.
        rec = self._rec("mix", {"in": 1, "confirmed": 1, "disputed": 0, "deflated": 0},
                        [{"id": "A", "severity": "important", "verifier_verdict": "confirmed"},
                         {"id": "S", "severity": "suggestion"},
                         {"id": "P", "severity": "pattern"}])
        self.assertEqual(aggregate([rec], generated_at="t")["warnings"], [])

    def test_missing_verifier_block_still_flags_findings(self):
        # a record with a verdict'd finding but no round verifier block
        rec = {"schema": 1, "run_id": "novblk", "date": "2026-09-01",
               "rounds": [{"round": "A", "lenses": []}],
               "findings": [{"id": "A", "severity": "critical", "round": "A",
                             "verifier_verdict": "confirmed"}],
               "totals": {"tokens": 1}}
        w = aggregate([rec], generated_at="t")["warnings"]
        self.assertEqual(len(w), 1)
        self.assertEqual(w[0]["finding_counts"]["confirmed"], 1)
        self.assertEqual(w[0]["round_counts"]["confirmed"], 0)

    def test_missing_verdict_flagged_via_in(self):  # COR-2
        # in=2 but only one finding carries a verdict — the triple still balances,
        # so only the `in` check catches the silently-dropped verdict.
        rec = self._rec("drop", {"in": 2, "confirmed": 1, "disputed": 0, "deflated": 0},
                        [{"id": "A", "severity": "critical", "verifier_verdict": "confirmed"},
                         {"id": "B", "severity": "critical"}])  # no verifier_verdict
        w = aggregate([rec], generated_at="t")["warnings"]
        self.assertEqual(len(w), 1)
        self.assertEqual(w[0]["round_counts"]["in"], 2)
        self.assertEqual(sum(w[0]["finding_counts"].values()), 1)

    def test_disputed_axis(self):  # COR-3
        ok = self._rec("d-ok", {"in": 1, "confirmed": 0, "disputed": 1, "deflated": 0},
                       [{"id": "A", "severity": "important", "verifier_verdict": "disputed"}])
        self.assertEqual(aggregate([ok], generated_at="t")["warnings"], [])
        bad = self._rec("d-bad", {"in": 1, "confirmed": 1, "disputed": 0, "deflated": 0},
                        [{"id": "A", "severity": "important", "verifier_verdict": "disputed"}])
        w = aggregate([bad], generated_at="t")["warnings"]
        self.assertEqual(len(w), 1)
        self.assertEqual(w[0]["finding_counts"]["disputed"], 1)

    def test_cross_round_mismatch_not_masked(self):  # COR-1
        # a deflated finding in A offset by a deflated verdict in B: whole-record
        # summing would cancel; per-round must flag BOTH rounds.
        rec = {"schema": 1, "run_id": "xround", "date": "2026-09-01", "totals": {"tokens": 1},
               "rounds": [
                   {"round": "A", "verifier": {"in": 1, "confirmed": 1, "disputed": 0, "deflated": 0}, "lenses": []},
                   {"round": "B", "verifier": {"in": 1, "confirmed": 0, "disputed": 0, "deflated": 1}, "lenses": []}],
               "findings": [
                   {"id": "A1", "severity": "critical", "round": "A", "verifier_verdict": "deflated"},
                   {"id": "B1", "severity": "critical", "round": "B", "verifier_verdict": "confirmed"}]}
        w = aggregate([rec], generated_at="t")["warnings"]
        self.assertEqual({x["round"] for x in w}, {"A", "B"})  # both rounds flagged


def _fixture_records():
    from aggregate import parse_marker_comments
    records, _ = parse_marker_comments(load_fixture_bodies())
    return records, "2026-08-15T00:00:00Z"


if __name__ == "__main__":
    unittest.main()
