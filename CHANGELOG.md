# Changelog

## [0.6.0] — unreleased (WP-F #42 merged; WP-G #43 pending)

### Changed
- Neutral core: the 7 skills, docs, and template carry no Claude-specific
  mechanics — bindings resolution is `.agents/workflow-bindings.md` first with
  a legacy `.claude/` fallback (existing repos unchanged), plugin-root
  references use a `<plugin-root>` placeholder resolved per tool in
  `docs/defaults.md` (`${CLAUDE_PLUGIN_ROOT}` for Claude Code), and
  trigger/spawn wording is tool-neutral.
- init-workflow: writes the neutral bindings path for new repos; Step 10
  delegates per-tool enablement to the adapter matrix.
- Consumer tool-dir admission rule generalized (`.claude/` → `.claude/`,
  `.agents/`).
- Marketplace declares `skills` — the vercel-labs skills CLI discovers the 7
  skills (`npx skills add so77id/agentic-workflow --list`).

### Added
- Kimi Code CLI adapter (WP-G #43): `kimi.plugin.json` +
  `kimi-marketplace.json`, `docs/kimi-setup.md` (three install paths: native
  plugin per-user / committed `.agents/` / `extra_skill_dirs`), and the
  per-tool adapter matrix (plugin `docs/tool-adapters.md`).


## [0.5.1] — 2026-08-11

### Added
- Record self-consistency check (#33): `aggregate.py` reconciles each record's
  round-level verifier counts against its per-finding `verifier_verdict` tally
  (suggestions/patterns excluded) and lists mismatches in a new aggregate
  `warnings` field; the digest renders a "Data-quality warnings" section when
  non-empty. Catches the run-28 class of silent inconsistency fixed by hand in
  #24. Best-effort — surfaces, never crashes the sweep.
- `docs/learnings.md` L5: a checker needs the same adversarial review as the
  code it checks (the self-consistency check had its own blind spots, caught
  reviewing its own diff).


## [0.5.0] — 2026-08-10

Closes WP-M3 (#24): metrics interpretation.

### Added
- `/metrics-report` skill: reads the committed aggregate + digest and writes a
  dated judgment report (`docs/metrics/reports/`) — header verdict, lens ROI
  (sample-floor gated), number-backed anomalies, tiering-readiness, and
  candidate learnings in L-format. Proposes only; never writes `learnings.md`
  (P4 advisor principle). Sample-size rule guards the P7 decision from
  small-sample overfitting.
- First real report (2026-08-10): 2 runs / 1 repo / 1 model → verdict "too
  early", tiering not assessable. Added a distinct-session-models (`models`) map
  to the aggregate so /metrics-report and the dashboard can show model diversity
  (the companion-repo dashboard gained a matching "models" tile).
- Runbook: interpretation section + optional monthly-routine scheduling.


## [0.4.1] — 2026-08-10

### Added
- Per-user (`gh_login`) grouping in the metrics aggregate, digest
  ("Contributors" table), and public dashboard; `gh_login` added to series
  rows (#31). Self-reported basis; authenticated-author attribution is the
  follow-up (#30).


## [0.4.0] — 2026-08-10

Closes WP-M2 (#23): weekly metrics aggregation, alerts, and day-1 dashboard.

### Added
- `scripts/metrics/` (stdlib): `aggregate.py` (sink sweep + aggregate),
  `digest.py` (markdown digest), `alerts.py` (rules + best-effort emission),
  `testutil.py`, and 40 unit tests seeded with the first real emitted record.
- `.github/workflows/metrics-aggregate.yml`: weekly cron + manual dispatch —
  test gate → sweep → digest → commit → best-effort alerts → best-effort
  dashboard publish (real repo names, P27/P28).
- `metrics/alerts.yaml`: versioned alert rules (precision floor, cost/run,
  silent-consumer, version-behind, always-on unresolved-recheck).
- `docs/metrics/`: runbook + seeded `aggregate.json` / `latest.md`.
- Public dashboard companion repo `so77id/agentic-workflow-metrics` (Pages).
- Design P28 (dashboard host + cross-repo PAT constraint); learnings L4
  (pipeline reviewed its own metrics code; canonical-fixture-from-production
  rule).

## [0.3.0] — 2026-08-07

Closes WP-M1 (#22): pipeline metrics v1.

### Added
- `docs/metrics-schema.md`: schema v1 (per-agent usage + finding lifecycle with
  area facet), sink contract (pr-comment + monthly-rotated central github-sink,
  best-effort), privacy invariant (no diff/code content), and the documented
  migration path to an HTTP sink with its trigger.
- review-pipeline: mechanical metrics collection + emission; develop-task posts
  the record once the PR exists.
- Bindings `Metrics` section (template + defaults) with explicit consent via
  init-workflow's new Step 8; all three consumer repos enabled.


## [0.2.1] — 2026-08-06

### Fixed
- init-workflow Step 9 (renumbered to Step 10 in 0.3.0): consumer settings must declare BOTH plugins
  (`agentic-workflow` + `agent-skills`) — declaring only the workflow loses
  doctrine on fresh clones (learning L3, found dogfooding the DocumentBuddy
  migration; both consumers patched).

### Added
- `docs/learnings.md` L3: user-scope plugin installs mask missing repo
  declarations; template errors replicate across consumers.

## [0.2.0] — 2026-08-06

Closes WP-D (#4): first full dogfood complete (Nalanda PR #67 — see
`docs/learnings.md` L2), Nalanda migrated as first consumer.

### Added
- `docs/learnings.md` L2: full dogfood record (26→21 findings, 29/29 rechecks,
  verifier deflations, cross-lens confirmations).
- defaults.md: consumer `.claude/` admission rule ("if the workflow doesn't use
  it, delete it").
- review-pipeline: spawn lenses without a `name` parameter (teammates/pane trap).

## [0.1.1] — 2026-08-06

First complete release of v0 content (WP-A/B/C + P23/P24 coherence fixes).

### Added
- WP-A (#1): bindings contract template (`workflow-bindings.template.md`), plugin
  defaults document (`docs/defaults.md`), `init-workflow` bootstrap skill.
- WP-B (#2): the workflow skills (capture-idea, refine-idea, groom-backlog,
  develop-task) migrated and genericized against bindings; develop-task pre-PR
  phase targets the review pipeline.

### Removed
- The `review` and `tdd` skills — engineering doctrine belongs to the
  agent-skills set (P23): review execution is `review-pipeline`; TDD lives
  inside develop-task via `test-driven-development` guidance; manual runs use
  addy's `test`/`review` commands (Miguel, 2026-08-06).

### Fixed
- Restored the six agent-skills references severed in the WP-B migration (P23,
  learning L1).

### Changed
- Review lenses now declare their doctrine source in the agent-skills set; the
  orchestrator injects doctrine content into lens prompts (P24) — lens files
  keep only scope, output contract, evidence rules, and a fallback summary.
- WP-C (#3): nine review agents (8 lenses + adversarial verifier-advisor) and the
  `review-pipeline` orchestrator skill (two rounds code→docs, mode
  auto-propose, JSON finding contract with `pattern` lane, per-fix lens
  recheck, tool-registry support).

## [0.1.0] — 2026-08-06

### Added
- Plugin + marketplace skeleton.
- Design phase complete: review pipeline (P1–P22), improvement backlog.
