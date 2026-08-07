# Pipeline Metrics — Schema v1 & Sink Contract

Every `review-pipeline` run emits ONE structured record. The orchestrator
assembles it mechanically from data it already sees (per-agent usage in
completions + its own pipeline state) — zero extra agents, zero analysis
tokens. Design source: WP-M1 (#22), decisions S1–S6 + S4b (2026-08-07).

**Privacy invariant (hard rule): a record never contains diff or code
content** — no hunks, no snippets, no claims text. File paths and derived
areas are the only repo-content references. This is what makes sinks
publishable.

## The record

Top-level object, versioned by `schema`:

```json
{
  "schema": 1,
  "run_id": "DocumentBuddy-247-2026-08-07",
  "repo": "so77id/DocumentBuddy",
  "gh_login": "so77id",
  "pr": 247,
  "issue": 246,
  "date": "2026-08-07",
  "mode": "docs-only",
  "invocation": "integrated",
  "plugin_version": "0.3.0",
  "session_model": "claude-fable-5",
  "rounds": [
    {
      "round": "B",
      "gate": "n/a",
      "lenses": [
        {
          "lens": "docs-accuracy",
          "model": "claude-fable-5",
          "shadow": false,
          "tokens": 37114,
          "tool_uses": 26,
          "duration_ms": 227468,
          "findings": { "critical": 0, "important": 1, "suggestion": 1, "pattern": 0 }
        }
      ],
      "dedup": { "raw": 8, "unique": 6, "cross_lens_confirmed": 2 },
      "verifier": {
        "tokens": 28113,
        "duration_ms": 167634,
        "in": 3,
        "confirmed": 3,
        "disputed": 0,
        "deflated": 0
      },
      "human": { "act": 6, "defer": 0, "dismiss": 0 },
      "rechecks": { "count": 6, "resolved": 6, "tokens": 32586 }
    }
  ],
  "findings": [
    {
      "id": "F3",
      "round": "B",
      "lens": "agent-readability",
      "severity": "important",
      "file": "CLAUDE.md",
      "area": "agentic",
      "has_evidence": true,
      "dedup_group": "F3",
      "cross_lens": ["docs-accuracy"],
      "verifier_verdict": "confirmed",
      "verifier_recommendation": "act",
      "human_decision": "act",
      "recheck_resolved": true
    }
  ],
  "totals": { "tokens": 178401, "duration_ms": 947000, "sinks": ["pr-comment", "github-sink"] }
}
```

## Field rules

- `run_id`: `<repo-name>-<pr|issue>-<date>` — stable, human-greppable.
- `mode`: `full` | `docs-only` | `gate-only`. `invocation`: `integrated` | `standalone`.
- `gate` (per round): `pass` | `fail` | `n/a` (no protocols or no app touched).
- `lenses[].model`: the model the agent ran on. `shadow`: reserved for WP-M4
  (#25); shadow rows never correspond to findings shown to the human.
- `lenses[].tokens` / `tool_uses` / `duration_ms`: copied verbatim from the
  agent-completion usage block. Token counts are comparable across runs, not an
  exact billing figure.
- `findings[]`: one row per UNIQUE (post-dedup) finding, plus one row per
  merged-away duplicate ONLY as `cross_lens` credit on the surviving row.
  - `area`: derived mechanically from `file` via the consumer bindings
    area-label map (`area:*` path descriptions). Best-effort; `"unknown"` valid.
  - `has_evidence`: false ⇒ the finding was downgraded per P8.
  - `verifier_*`: absent for `suggestion`/`pattern` rows (cheap lane, P12).
  - `human_decision`: `act` | `defer` | `dismiss`.
  - `recheck_resolved`: present only when `human_decision` = `act`.
  - Verifier-agreement metric is DERIVED downstream (recommendation vs
    decision), not stored.
- `pattern` findings count in `lenses[].findings` and get `findings[]` rows
  (severity `pattern`) — they are the learnings lane.
- `totals.sinks`: which sinks succeeded. A run whose central sink failed
  reports `["pr-comment"]` (or `["local"]` in standalone) — see best-effort.

## Metric families served (S1, closed)

Cost · lens quality (acceptance precision, deflation rate, evidence rate,
cross-lens confirmations, recheck resolution) · verifier quality
(recommendation-vs-decision agreement) · process health (findings/PR, mode
distribution, conditional-lens decisions, fix-loop size, sink failures) ·
adoption (runs per repo/week, `plugin_version`) · findings by `area`.
Human time is explicitly OUT.

## Sink contract

Declared per consumer in `workflow-bindings.md` → `Metrics`. Emission order:
local first, central last. Marker on every emitted comment (first line):

```
<!-- review-pipeline-metrics v1 -->
```

followed by the JSON inside a collapsed block:

```markdown
<!-- review-pipeline-metrics v1 -->
<details><summary>📊 pipeline metrics — <run_id></summary>

​```json
{ ...the record... }
​```

</details>
```

### `pr-comment` (always on)

One comment on the reviewed PR, posted when the PR exists (integrated mode:
right after `gh pr create`). Standalone runs with no PR: print the record and
offer to save it locally; nothing is posted.

### `github-sink` (central, monthly-rotated — S2 decision b)

- Target repo: `so77id/agentic-workflow`.
- Issue title, exact: `📊 metrics YYYY-MM` (UTC month of the run).
- Idempotent creation: search by exact title first
  (`gh issue list --search 'in:title "📊 metrics YYYY-MM"'`); create with label
  `type:chore` and a one-line body pointing at this doc if absent. Never
  create duplicates; on race, comment on the oldest.
- One comment per run (the marker block above).

### Best-effort rule (hard)

Sink emission NEVER blocks or fails a review. Any sink error (no permission,
offline, rate limit) → skip that sink, keep the rest, and report in the run
summary: `metrics: local only` (or the subset that succeeded). No retries
beyond one.

## Bindings `Metrics` section (consumed by the skills)

```
## Metrics

sinks:
  - pr-comment
  - github-sink: so77id/agentic-workflow
anonymize: false      # true → repo/gh_login replaced by stable hashes
enabled: true         # false → no emission at all
```

`init-workflow` proposes this section explicitly when bootstrapping a repo —
consent is per consumer, never silent. Published aggregates use real repo
names (decision S4b); `anonymize` exists for future external consumers.

## Next step — migration to an HTTP sink

Documented ahead of need (decision, 2026-08-07):

- **What**: a minimal endpoint (e.g., Cloudflare Worker + KV/R2) accepting
  `POST` of the same v1 record; a new bindings sink line
  (`http-sink: <url>`), same marker semantics, same best-effort rule.
- **Trigger**: the first external consumer who should not have write access to
  `so77id/agentic-workflow`. Not before — three first-party repos do not
  justify infrastructure.
- **Migration cost by design**: one sink line per consumer repo. Schema,
  aggregation (WP-M2 #23) and dashboards survive unchanged because they
  consume records, not transport.

## Consumers of this schema

- WP-M2 (#23): weekly aggregation Action sweeps marker comments from the
  monthly sink issues.
- WP-M3 (#24): interpretation reads only committed aggregates.
- WP-M4 (#25): adds `shadow: true` rows and per-model splits — same schema.
