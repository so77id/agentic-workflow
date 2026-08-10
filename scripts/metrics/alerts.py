"""Alert evaluation over the metrics aggregate (WP-M2 #23, S3).

Rules live in metrics/alerts.yaml — a deliberately FLAT yaml subset (scalars
and one-level string lists) parsed here with stdlib only, so the Action needs
no dependencies. Alerts are best-effort: emission failures never fail the
workflow.

CLI:
  python3 alerts.py --agg aggregate.json --rules metrics/alerts.yaml \
      --plugin-json plugins/agentic-workflow/.claude-plugin/plugin.json \
      --changelog CHANGELOG.md [--repo so77id/agentic-workflow --emit]
"""
import argparse
import datetime
import json
import re
import subprocess
import sys

ALERT_ISSUE_TITLE = "alert: metrics"


def parse_rules(text):
    """Parse the flat yaml subset: `key: scalar` and `key:\n  - item` lists.

    Loud by design: a non-blank line matching neither shape raises ValueError
    (unit tests gate the workflow, so a malformed rules file fails the run
    before the sweep instead of silently disabling an alert).
    """
    rules, current_list = {}, None
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        item = re.match(r"^\s+-\s+(.*)$", line)  # any indent, tolerant
        if item is not None and current_list is not None:
            rules[current_list].append(item.group(1).strip())
            continue
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$", line)
        if not m:
            raise ValueError(f"alerts.yaml: unparseable line: {line!r}")
        key, val = m.group(1), m.group(2).strip()
        if val == "":
            rules[key] = []
            current_list = key
        else:
            current_list = None
            if re.fullmatch(r"-?\d+", val):
                rules[key] = int(val)
            elif re.fullmatch(r"-?\d*\.\d+", val):
                rules[key] = float(val)
            else:
                rules[key] = val
    return rules


def releases_from_changelog(text):
    """Ordered release list, newest first, from `## [x.y.z]` headings."""
    return re.findall(r"^## \[(\d+\.\d+\.\d+)\]", text, re.M)


def evaluate_alerts(agg, rules, current_version, releases, as_of):
    alerts = []

    pmin = rules.get("lens_precision_min")
    pmin_n = rules.get("lens_precision_min_reported", 1)
    if pmin is not None:
        for name in sorted(agg.get("lenses", {})):
            b = agg["lenses"][name]
            if b.get("precision") is not None and b["findings_reported"] >= pmin_n \
                    and b["precision"] < pmin:
                alerts.append(
                    f"lens `{name}` precision {round(b['precision']*100)}% < "
                    f"{round(pmin*100)}% over {b['findings_reported']} reported findings")

    cmax = rules.get("cost_per_run_max_tokens")
    if cmax is not None:
        for s in agg.get("series", []):
            if s["tokens"] > cmax:
                alerts.append(f"run `{s['run_id']}` used {s['tokens']:,} tokens "
                              f"(> {cmax:,} per-run threshold)")

    for name in sorted(agg.get("lenses", {})):
        b = agg["lenses"][name]
        if b.get("rechecks_total") and b["rechecks_resolved"] < b["rechecks_total"]:
            alerts.append(f"lens `{name}` has unresolved rechecks "
                          f"({b['rechecks_resolved']}/{b['rechecks_total']})")

    silent_days = rules.get("silent_consumer_days")
    if silent_days is not None:
        cutoff = (datetime.date.fromisoformat(as_of)
                  - datetime.timedelta(days=silent_days)).isoformat()
        repos = agg.get("repos", {})
        for expected in rules.get("expected_consumers", []):
            r = repos.get(expected)
            if r is None or (r.get("last_date") or "") < cutoff:
                last = (r or {}).get("last_date") or "never"
                alerts.append(f"consumer `{expected}` has no metrics run since "
                              f"{last} (window {silent_days}d)")

    behind_max = rules.get("version_behind_releases")
    if behind_max is not None and releases and current_version in releases:
        for name in sorted(agg.get("repos", {})):
            v = agg["repos"][name].get("last_plugin_version")
            if v in (None, current_version) or v not in releases:
                continue
            behind = releases.index(v) - releases.index(current_version)
            if behind > behind_max:
                alerts.append(f"consumer `{name}` last ran plugin {v} — {behind} "
                              f"releases behind {current_version}")

    return alerts


def emit(alerts, repo):
    """Best-effort: comment the alert batch on the rolling alert issue."""
    body = "@so77id — metrics alert(s) from the weekly aggregation:\n\n" + \
        "\n".join(f"- 🚨 {a}" for a in alerts) + \
        "\n\nRules: `metrics/alerts.yaml` · Digest: `docs/metrics/latest.md`"
    try:
        out = subprocess.run(
            ["gh", "issue", "list", "--repo", repo, "--state", "open",
             "--search", f'in:title "{ALERT_ISSUE_TITLE}"', "--json", "number"],
            capture_output=True, text=True, check=True).stdout
        issues = json.loads(out)
        if issues:
            subprocess.run(["gh", "issue", "comment", str(issues[0]["number"]),
                            "--repo", repo, "--body", body], check=True,
                           capture_output=True, text=True)
        else:
            subprocess.run(["gh", "issue", "create", "--repo", repo,
                            "--title", ALERT_ISSUE_TITLE, "--label", "type:chore",
                            "--body", body], check=True, capture_output=True, text=True)
        return True
    except (subprocess.CalledProcessError, OSError) as e:
        print(f"::warning::alert emission failed (best-effort): {e}")
        return False


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--agg", required=True)
    ap.add_argument("--rules", required=True)
    ap.add_argument("--plugin-json", required=True)
    ap.add_argument("--changelog", default="CHANGELOG.md")
    ap.add_argument("--repo", default="so77id/agentic-workflow")
    ap.add_argument("--emit", action="store_true")
    args = ap.parse_args(argv)

    with open(args.agg, encoding="utf-8") as f:
        agg = json.load(f)
    with open(args.rules, encoding="utf-8") as f:
        rules = parse_rules(f.read())
    with open(args.plugin_json, encoding="utf-8") as f:
        current_version = json.load(f)["version"]
    with open(args.changelog, encoding="utf-8") as f:
        releases = releases_from_changelog(f.read())

    as_of = datetime.date.today().isoformat()
    alerts = evaluate_alerts(agg, rules, current_version, releases, as_of)
    if not alerts:
        print("alerts: none")
        return 0
    for a in alerts:
        print(f"ALERT: {a}")
    if args.emit:
        emit(alerts, args.repo)
    return 0  # alerts never fail the workflow


if __name__ == "__main__":
    sys.exit(main())
