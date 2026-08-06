# Changelog

## [Unreleased]

### Added
- WP-A (#1): bindings contract template (`workflow-bindings.template.md`), plugin
  defaults document (`docs/defaults.md`), `init-workflow` bootstrap skill.
- WP-B (#2): the six workflow skills (capture-idea, refine-idea, groom-backlog,
  develop-task, review, tdd) migrated and genericized against bindings;
  develop-task pre-PR phase targets the review pipeline.
- WP-C (#3): nine review agents (8 lenses + adversarial verifier-advisor) and the
  `review-pipeline` orchestrator skill (two rounds code→docs, mode
  auto-propose, JSON finding contract with `pattern` lane, per-fix lens
  recheck, tool-registry support).

## [0.1.0] — 2026-08-06

### Added
- Plugin + marketplace skeleton.
- Design phase complete: review pipeline (P1–P22), improvement backlog.
