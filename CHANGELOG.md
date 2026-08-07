# Changelog

## [0.2.1] — 2026-08-06

### Fixed
- init-workflow Step 9: consumer settings must declare BOTH plugins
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
