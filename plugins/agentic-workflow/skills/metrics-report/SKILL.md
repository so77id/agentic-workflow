---
name: metrics-report
description: Interpret the review-pipeline metrics — read the committed aggregate + digest and produce a judgment report (anomalies, lens ROI, trends, candidate learnings). Proposes; never auto-writes learnings. Triggers on "interpreta las métricas" or an explicit invocation.
disable-model-invocation: true
argument-hint: "[optional: path to aggregate.json, defaults to docs/metrics/aggregate.json]"
---

# metrics-report — interpret the metrics (WP-M3 #24)

The aggregation Action (WP-M2 #23) produces NUMBERS. This skill produces
JUDGMENT over them. Hard division of labor (design P29): scripts compute,
Claude interprets — the two never mix. This skill runs no aggregation and
sweeps no sink; it reads only committed artifacts.

## Inputs (committed artifacts only)

- `docs/metrics/aggregate.json` — the structured aggregate (or the path in the
  argument). Fields: `totals`, `repos`, `users`, `modes`, `plugin_versions`,
  `models` (`{session_model: count}`), `lenses` (per-lens precision /
  evidence_rate / deflated / tokens_per_accepted / recheck_resolution),
  `verifier` (agreement), `areas`, `series`, `warnings` (per-round
  verifier-count reconciliation failures, #33 — records whose numbers may be
  unreliable). These aggregate-output fields are
  produced by `scripts/metrics/aggregate.py`; the per-run RECORD schema they are
  derived from (and metric-family meanings) is
  `${KIMI_SKILL_DIR}/../docs/metrics-schema.md` (Kimi) /
  `${CLAUDE_PLUGIN_ROOT}/docs/metrics-schema.md` (Claude Code).
- `docs/metrics/latest.md` — the rendered digest (human-readable numbers).
- The previous report in `docs/metrics/reports/` (newest by filename), if any —
  the baseline for "what changed". If none, this is the first report.

If `aggregate.json` is missing or has `totals.runs == 0`, STOP and report that
there is no data yet (the Action has not run, or no pipeline run has emitted).

## The sample-size rule (non-negotiable — read before writing a word)

The whole point of the metrics series (design P7) is to decide model tiering
from EVIDENCE, not vibes. A report that invents trends from a handful of runs
poisons that decision. Therefore:

- State `totals.runs` and the date range up front, in the first line.
- A per-lens claim about precision/ROI needs a **denominator you name**: a lens
  with fewer reported findings than `lens_precision_min_reported` in
  `metrics/alerts.yaml` (read the current value — 8 today) is NOT ranked or
  judged — list it under "insufficient data" with its count. Cite the source,
  don't hardcode the number (an operator may raise it, per the runbook's
  threshold-tuning section). Never call 2/2 "100% precision".
- Models: cite the aggregate's `models` map (`{model: count}`, symmetric with
  `modes`/`plugin_versions` — the aggregate computes it, you read it; never
  recompute from `series`). One entry means **tiering cannot be assessed yet**;
  say so in plain words. Shadow-model runs are not in the schema yet (WP-M4
  #25 adds `shadow` rows) — state their absence as "not exposed yet", not as a
  count you read.
- Diversity matters as much as count: note how many distinct repos, modes, and
  models are represented. Two runs of the same repo/model are one data point in
  the ways that matter.
- When in doubt, under-claim. "Too early to tell" is a valid, useful finding.

## Report structure

Write to `docs/metrics/reports/<YYYY-MM-DD>.md` (date from the argument or the
aggregate's `generated_at`; never fabricate a date). Sections:

1. **Header** — one line: `N runs · <date range> · R repos · M models` + a
   one-sentence verdict on whether the series can yet support any decision.
2. **What changed since last report** — diff against the baseline report's
   snapshot footer (below). First report: say so; skip the diff.
3. **Lens ROI** — for lenses that clear the denominator floor, a ranked read:
   precision, tokens-per-accepted, deflation rate, cross-lens confirmations,
   recheck resolution — with the numbers cited. Lenses under the floor go in an
   explicit "insufficient data (n=…)" list, unranked.
4. **Anomalies** — only claims backed by cited numbers: a lens whose precision
   dropped vs the baseline, cost drift, verifier agreement moving, unresolved
   rechecks, sink-failure or version-behind signals from the aggregate/alerts.
   No number → not an anomaly. **Any non-empty `warnings` entry MUST be
   surfaced**: a `verifier-count-mismatch` means that run/round's verifier
   metrics are internally inconsistent — flag it and caveat (or discount) any
   verifier-agreement claim for the affected run until it is reconciled.
5. **Candidate learnings** — zero or more entries in the EXACT `docs/learnings.md`
   L-format (`## L<n> — <date> · <title>` + What happened / What it taught /
   What changed), each citing the metric evidence that motivates it, ready to
   paste. These are PROPOSALS.
6. **Snapshot footer** — a fenced ```json block (JSON exactly, so the next
   report can diff it deterministically) with these keys: `runs`, `tokens`,
   `models`, `verifier` (`{confirmed, deflated, disputed, agreement}`),
   `plugin_versions`, and `lenses_reported_acted` (`{lens: [reported, acted]}`).
   Add `cost_breaches` when any run exceeded the cost threshold.

## Hard rules

- **Proposals only. NEVER write `docs/learnings.md`.** Candidate L-entries live
  in the report for the human to accept and paste. This is the P4 advisor
  principle applied to the pipeline's own introspection: the report advises;
  the human decides what becomes a durable learning.
- Cite numbers or stay silent — every claim traces to a field in the aggregate.
- No aggregation, no recomputation, no sink access. If a number you want is not
  in the aggregate/digest, note it as a gap for WP-M2, do not compute it here.
- The report is a committed artifact; write it, show the human the candidate
  learnings, and offer to open `docs/learnings.md` for them to paste accepted
  entries — never edit it yourself.

## Optional: scheduled monthly run

A monthly run is optional and cheap (one agent, bounded input). To arm it, the
human schedules a cloud routine invoking the metrics-report skill (see
`docs/metrics/README.md` → Scheduling the monthly report). The routine writes
the dated report and posts a comment linking it; it still writes nothing to
learnings.md. Un-armed is the default — the skill is fully usable on demand.
