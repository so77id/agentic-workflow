"""Digest renderer: aggregate.json -> docs/metrics/latest.md (WP-M2 #23).

Deterministic markdown. No LLM — interpretation belongs to WP-M3.

CLI: python3 digest.py --agg aggregate.json --out latest.md
"""
import argparse
import json
import sys


def _counts(d):
    """Compact scalar rendering of a verdict-count dict for a table cell —
    'confirmed N, disputed N, deflated N' (+ 'in N' when present)."""
    s = (f"confirmed {d.get('confirmed', 0)}, disputed {d.get('disputed', 0)}, "
         f"deflated {d.get('deflated', 0)}")
    if "in" in d:
        s += f", in {d['in']}"
    return s


def _cell(x):
    """Escape a value for a markdown table cell — untrusted strings (lens/repo/
    run_id/area) may contain `|` or newlines that would break table structure
    or spoof content (WP-M2 review finding SEC-3)."""
    return str(x).replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def _n(x):
    return f"{x:,}"


def _pct(x):
    return "—" if x is None else f"{round(x * 100)}%"


def _num(x):
    return "—" if x is None else _n(int(x))


def render_digest(agg):
    t = agg["totals"]
    lines = []
    lines.append("# Pipeline Metrics — digest")
    lines.append("")
    dr = t.get("date_range") or ["—", "—"]
    lines.append(f"Generated `{agg['generated_at']}` · **{t['runs']} runs** "
                 f"({dr[0]} → {dr[1]}) · {_n(t['tokens'])} tokens total")
    lines.append("")

    lines.append("## Lenses")
    lines.append("")
    lines.append("| lens | rounds | tokens | reported | acted | precision | evidence | deflated | cross-lens | rechecks | tokens/accepted |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for name in sorted(agg["lenses"]):
        b = agg["lenses"][name]
        rechecks = (f"{b['rechecks_resolved']}/{b['rechecks_total']}"
                    if b["rechecks_total"] else "—")
        lines.append(
            f"| {_cell(name)} | {b['rounds']} | {_n(b['tokens'])} | {b['findings_reported']} "
            f"| {b['acted']} | {_pct(b['precision'])} | {_pct(b['evidence_rate'])} "
            f"| {b['deflated']} | {b['cross_lens_credits']} | {rechecks} "
            f"| {_num(b['tokens_per_accepted'])} |")
    lines.append("")

    v = agg["verifier"]
    lines.append(f"**Verifier**: {v['in']} in · {v['confirmed']} confirmed · "
                 f"{v['disputed']} disputed · {v['deflated']} deflated · "
                 f"{_n(v['tokens'])} tokens · agreement {_pct(v['agreement'])}")
    lines.append("")

    lines.append("## Repos")
    lines.append("")
    lines.append("| repo | runs | tokens | last run | plugin |")
    lines.append("|---|---|---|---|---|")
    for name in sorted(agg["repos"]):
        r = agg["repos"][name]
        lines.append(f"| {_cell(name)} | {r['runs']} | {_n(r['tokens'])} "
                     f"| {r['last_date']} | {r['last_plugin_version']} |")
    lines.append("")

    lines.append("## Contributors")
    lines.append("")
    lines.append("| user | runs | tokens | findings | last run |")
    lines.append("|---|---|---|---|---|")
    for name in sorted(agg["users"], key=lambda k: (-agg["users"][k]["runs"], k)):
        u = agg["users"][name]
        lines.append(f"| {_cell(name)} | {u['runs']} | {_n(u['tokens'])} "
                     f"| {u['findings']} | {u['last_date']} |")
    lines.append("")

    modes = " · ".join(f"{_cell(k)}: {v}" for k, v in sorted(agg["modes"].items()))
    areas = " · ".join(f"{_cell(k)}: {v}" for k, v in
                       sorted(agg["areas"].items(), key=lambda kv: -kv[1]))
    lines.append(f"**Modes**: {modes}")
    lines.append(f"**Findings by area**: {areas}")
    lines.append("")

    lines.append("## Recent runs")
    lines.append("")
    lines.append("| run | date | mode | tokens | findings |")
    lines.append("|---|---|---|---|---|")
    for s in agg["series"][-10:]:
        lines.append(f"| {_cell(s['run_id'])} | {_cell(s['date'])} | {_cell(s['mode'])} "
                     f"| {_n(s['tokens'])} | {s['findings_unique']} |")
    lines.append("")
    warnings = agg.get("warnings") or []
    if warnings:
        lines.append("## Data-quality warnings")
        lines.append("")
        lines.append("| run | round | kind | verifier | findings |")
        lines.append("|---|---|---|---|---|")
        for w in warnings:
            lines.append(f"| {_cell(w['run_id'])} | {_cell(w.get('round'))} | {_cell(w['kind'])} "
                         f"| {_cell(_counts(w['round_counts']))} | {_cell(_counts(w['finding_counts']))} |")
        lines.append("")
    if agg.get("skipped_comments"):
        lines.append(f"⚠️ {agg['skipped_comments']} sink comment(s) skipped as unparseable.")
        lines.append("")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--agg", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    with open(args.agg, encoding="utf-8") as f:
        agg = json.load(f)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(render_digest(agg))
    print(f"digest -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
