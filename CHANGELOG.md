# Changelog

## [Unreleased]

### Added
- WP-A (#1): bindings contract template (`workflow-bindings.template.md`), plugin
  defaults document (`docs/defaults.md`), `init-workflow` bootstrap skill.
- WP-B (#2): the workflow skills (capture-idea, refine-idea, groom-backlog,
  develop-task, tdd) migrated and genericized against bindings; develop-task
  pre-PR phase targets the review pipeline.

### Removed
- The lightweight single-agent `review` skill — superseded by `review-pipeline`
  (Miguel, 2026-08-06); quick mid-development looks are ad-hoc requests.

### Fixed
- Restored the six agent-skills references severed in the WP-B migration; `tdd`
  back to manual-only (P23, learning L1).
- WP-C (#3): nine review agents (8 lenses + adversarial verifier-advisor) and the
  `review-pipeline` orchestrator skill (two rounds code→docs, mode
  auto-propose, JSON finding contract with `pattern` lane, per-fix lens
  recheck, tool-registry support).

## [0.1.0] — 2026-08-06

### Added
- Plugin + marketplace skeleton.
- Design phase complete: review pipeline (P1–P22), improvement backlog.
