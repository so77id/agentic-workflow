"""Metrics sweep + aggregation for the review pipeline (WP-M2 #23).

Pure stdlib. Consumes marker comments per the plugin's docs/metrics-schema.md
(schema v1) and produces the aggregate consumed by the digest, the alerts
evaluation, and the public dashboard. Deterministic — no LLM anywhere.

CLI:
  python3 aggregate.py --input-dir <dir-of-comment-bodies> --out aggregate.json
  python3 aggregate.py --fetch --repo so77id/agentic-workflow --out aggregate.json
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

MARKER = "<!-- review-pipeline-metrics v1 -->"
FENCE_RE = re.compile(r"```json\s*\n(.*?)\n```", re.S)


def parse_marker_comments(bodies):
    """Return (records, skipped): schema-1 records from marker comments.

    Non-marker bodies are ignored. A marker body may contain more than one
    ```json fence — every fence that parses to a schema-1 record with a
    run_id is accepted; a marker body that yields no valid record counts as
    one skip. The sweep must never crash on one bad comment.
    """
    records, skipped = [], 0
    for body in bodies:
        if MARKER not in (body or ""):
            continue
        found = 0
        for m in FENCE_RE.finditer(body):
            try:
                rec = json.loads(m.group(1))
            except json.JSONDecodeError:
                continue
            if rec.get("schema") != 1 or "run_id" not in rec:
                continue
            records.append(rec)
            found += 1
        if not found:
            skipped += 1
    return records, skipped


def _int(x):
    """Best-effort non-negative int; hostile/malformed values become 0."""
    try:
        v = int(x)
        return v if v >= 0 else 0
    except (TypeError, ValueError):
        return 0


def reconcile_verifier_counts(records):
    """Flag records whose PER-ROUND verifier tallies don't match their
    per-finding verdicts (issue #33). Reconciliation is per round (findings and
    verifier blocks both carry a `round`): whole-record summing would let a
    mismatch in one round cancel against another (#33 review COR-1). For each
    round: (a) the verifier triple {confirmed,disputed,deflated} must equal that
    round's finding-verdict tally, and (b) `in` (findings sent to the verifier)
    must equal that triple's sum, else a verdict-eligible finding silently lost
    its verdict (COR-2). Only critical/important findings carry a verdict
    (suggestions/patterns skip the verifier, P12). Never raises — surfaces, not
    fatal.
    """
    verdicts = ("confirmed", "disputed", "deflated")
    warnings = []
    for rec in records:
        finding_by_round = {}
        for f in rec.get("findings", []):
            fv = f.get("verifier_verdict")
            if fv in verdicts:
                rl = f.get("round")
                finding_by_round.setdefault(rl, {v: 0 for v in verdicts})[fv] += 1
        verifier_by_round = {}
        for rnd in rec.get("rounds", []):
            vr = rnd.get("verifier", {})
            b = {v: _int(vr.get(v)) for v in verdicts}
            b["in"] = _int(vr.get("in"))
            verifier_by_round[rnd.get("round")] = b
        for rl in set(finding_by_round) | set(verifier_by_round):
            rc = verifier_by_round.get(rl, {v: 0 for v in verdicts} | {"in": 0})
            fc = finding_by_round.get(rl, {v: 0 for v in verdicts})
            triple = {v: rc[v] for v in verdicts}
            if triple != fc or rc["in"] != sum(triple.values()):
                warnings.append({
                    "run_id": rec.get("run_id", "unknown"),
                    "round": rl,
                    "kind": "verifier-count-mismatch",
                    "round_counts": {**triple, "in": rc["in"]},
                    "finding_counts": fc,
                })
    return warnings


def _lens_bucket(table, name):
    return table.setdefault(name, {
        "rounds": 0, "tokens": 0, "tool_uses": 0, "duration_ms": 0,
        "findings": {"critical": 0, "important": 0, "suggestion": 0, "pattern": 0},
        "findings_reported": 0, "acted": 0, "deferred": 0, "dismissed": 0,
        "deflated": 0, "with_evidence": 0, "cross_lens_credits": 0,
        "rechecks_resolved": 0, "rechecks_total": 0,
    })


def aggregate(records, generated_at):
    totals = {"runs": len(records), "tokens": 0, "duration_ms": 0, "date_range": None}
    repos, users, modes, versions, models, areas = {}, {}, {}, {}, {}, {}
    lenses = {}
    verifier = {"in": 0, "confirmed": 0, "disputed": 0, "deflated": 0, "tokens": 0,
                "agree": 0, "judged": 0}
    series = []

    for rec in sorted(records, key=lambda r: (r.get("date", ""), r.get("run_id", ""))):
        t = rec.get("totals", {})
        totals["tokens"] += _int(t.get("tokens"))
        totals["duration_ms"] += _int(t.get("duration_ms"))

        repo = rec.get("repo", "unknown")
        r = repos.setdefault(repo, {"runs": 0, "tokens": 0, "last_date": None,
                                    "last_plugin_version": None})
        r["runs"] += 1
        r["tokens"] += _int(t.get("tokens"))
        r["last_date"] = rec.get("date")
        r["last_plugin_version"] = rec.get("plugin_version")

        # Per-user grouping keyed by the record's self-reported gh_login (#31);
        # authenticated-author attribution is the follow-up (#30). Normalize:
        # blank/whitespace-only (attacker-influenceable, #30) collapses to unknown.
        gh_login = (rec.get("gh_login") or "").strip() or "unknown"
        u = users.setdefault(gh_login, {"runs": 0, "tokens": 0, "findings": 0,
                                        "last_date": None})
        u["runs"] += 1
        u["tokens"] += _int(t.get("tokens"))
        u["findings"] += len(rec.get("findings", []))
        u["last_date"] = rec.get("date")

        modes[rec.get("mode", "unknown")] = modes.get(rec.get("mode", "unknown"), 0) + 1
        v = rec.get("plugin_version", "unknown")
        versions[v] = versions.get(v, 0) + 1
        # Distinct session models — symmetric with modes/plugin_versions so the
        # interpret layer (metrics-report, dashboard) cites it instead of
        # recomputing from series (#24 review, division-of-labor S3). A single
        # model means model tiering (P7) is not yet assessable.
        m = rec.get("session_model") or "unknown"
        models[m] = models.get(m, 0) + 1

        series.append({
            # gh_login is consumed by the public dashboard (per-run labelling)
            # and by follow-up #30; the in-repo digest groups via the users map.
            "run_id": rec.get("run_id"), "date": rec.get("date"), "repo": repo,
            "gh_login": gh_login, "pr": rec.get("pr"), "mode": rec.get("mode"),
            "tokens": _int(t.get("tokens")),
            "findings_unique": len(rec.get("findings", [])),
            "plugin_version": v, "session_model": rec.get("session_model"),
        })

        for rnd in rec.get("rounds", []):
            for lens in rnd.get("lenses", []):
                b = _lens_bucket(lenses, lens.get("lens", "unknown"))
                b["rounds"] += 1
                b["tokens"] += _int(lens.get("tokens"))
                b["tool_uses"] += _int(lens.get("tool_uses"))
                b["duration_ms"] += _int(lens.get("duration_ms"))
                for sev, n in lens.get("findings", {}).items():
                    if sev in b["findings"]:
                        b["findings"][sev] += _int(n)
            vr = rnd.get("verifier", {})
            for k in ("in", "confirmed", "disputed", "deflated"):
                verifier[k] += _int(vr.get(k))
            verifier["tokens"] += _int(vr.get("tokens"))

        for f in rec.get("findings", []):
            b = _lens_bucket(lenses, f.get("lens", "unknown"))
            b["findings_reported"] += 1
            decision = f.get("human_decision")
            if decision == "act":
                b["acted"] += 1
            elif decision == "defer":
                b["deferred"] += 1
            elif decision == "dismiss":
                b["dismissed"] += 1
            if f.get("verifier_verdict") == "deflated":
                b["deflated"] += 1
            if f.get("has_evidence"):
                b["with_evidence"] += 1
            b["cross_lens_credits"] += len(f.get("cross_lens", []))
            if "recheck_resolved" in f:
                b["rechecks_total"] += 1
                if f["recheck_resolved"]:
                    b["rechecks_resolved"] += 1
            area = f.get("area", "unknown")
            areas[area] = areas.get(area, 0) + 1
            rec_v = f.get("verifier_recommendation")
            if rec_v is not None and decision is not None:
                verifier["judged"] += 1
                if (rec_v == "act" and decision == "act") or \
                   (rec_v != "act" and decision in ("defer", "dismiss")):
                    verifier["agree"] += 1

    dates = [s["date"] for s in series if s["date"]]
    totals["date_range"] = [min(dates), max(dates)] if dates else None

    for b in lenses.values():
        reported = b["findings_reported"]
        b["precision"] = round(b["acted"] / reported, 4) if reported else None
        b["evidence_rate"] = round(b["with_evidence"] / reported, 4) if reported else None
        b["tokens_per_accepted"] = round(b["tokens"] / b["acted"], 1) if b["acted"] else None
        b["recheck_resolution"] = (round(b["rechecks_resolved"] / b["rechecks_total"], 4)
                                   if b["rechecks_total"] else None)

    verifier["agreement"] = (round(verifier["agree"] / verifier["judged"], 4)
                             if verifier["judged"] else None)

    return {
        "schema": 1,
        "generated_at": generated_at,
        "totals": totals,
        "repos": repos,
        "users": users,
        "modes": modes,
        "plugin_versions": versions,
        "models": models,
        "lenses": lenses,
        "verifier": verifier,
        "areas": areas,
        "series": series,
        "warnings": reconcile_verifier_counts(records),
    }


def fetch_sink_bodies(repo):
    """Fetch every comment body from the monthly sink issues via gh (read-only)."""
    out = subprocess.run(
        ["gh", "issue", "list", "--repo", repo, "--state", "all", "--limit", "100",
         "--search", 'in:title "📊 metrics"', "--json", "number,title"],
        capture_output=True, text=True, check=True).stdout
    bodies = []
    for issue in json.loads(out):
        if not re.match(r"📊 metrics \d{4}-\d{2}$", issue["title"]):
            continue
        comments = subprocess.run(
            ["gh", "issue", "view", str(issue["number"]), "--repo", repo,
             "--json", "comments", "-q", "[.comments[].body]"],
            capture_output=True, text=True, check=True).stdout
        bodies.extend(json.loads(comments))
    return bodies


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--input-dir", help="directory of files, each one comment body")
    ap.add_argument("--fetch", action="store_true", help="sweep the sink issues via gh")
    ap.add_argument("--repo", default="so77id/agentic-workflow")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.input_dir:
        bodies = []
        for name in sorted(os.listdir(args.input_dir)):
            with open(os.path.join(args.input_dir, name), encoding="utf-8") as f:
                bodies.append(f.read())
    elif args.fetch:
        bodies = fetch_sink_bodies(args.repo)
    else:
        ap.error("one of --input-dir / --fetch is required")

    records, skipped = parse_marker_comments(bodies)
    agg = aggregate(records, generated_at=datetime.datetime.now(
        datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    agg["skipped_comments"] = skipped
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(agg, f, indent=2, sort_keys=True)
        f.write("\n")
    print(f"aggregate: {len(records)} records ({skipped} skipped) -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
