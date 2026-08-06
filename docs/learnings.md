# Learnings Log

Real-run findings that changed the plugin. Each entry: what happened, what it
taught, what changed. (This log is itself a designed practice — see the
improvement backlog "Learnings log" item.)

## L1 — 2026-08-06 · WP-B migration severed agent-skills connections

**What happened**: while genericizing the six skills, six references to the
addy agent-skills set were severed or rewired (develop-task lost
`context-engineering`, `test-driven-development` — rewired to the manual `tdd`
command, which is `disable-model-invocation` and therefore uninvocable by the
process — and `incremental-implementation`; refine-idea lost
`context-engineering`, `spec`, `plan`). Caught by Miguel reviewing the skill
inventory, before any agent lens existed to catch it.

**What it taught**: (1) the division of labor needed to be an explicit hard
rule, not an implicit understanding → now P23. (2) A migration is exactly the
kind of diff the `agent-readability` lens exists for — instruction surfaces
that contradict each other (a process invoking a skill its executor cannot
invoke). The dogfood should include instruction files, not only app code.

**What changed**: references restored verbatim-in-spirit; P23 recorded in the
design doc; division-of-labor principle added to the README; this log created.

## L2 — 2026-08-06 · First full dogfood (Nalanda PR #67) — WP-D

**What happened**: the complete pipeline ran on a real PR using the installed
plugin 0.1.1 with native lens agents. Round A (code): 3 lenses (+1 conditional
skipped, announced) → 11 raw / 10 deduped findings → verifier confirmed 2/2
importants → 12 fixes → re-gate + 13/13 per-fix lens rechecks. Round B (docs):
4 lenses → 14 raw / 9 deduped verifiables incl. 1 critical → verifier: 6 act /
3 die-with-migration, the critical DEFLATED with reproduced evidence → fixes
incl. a new consumer ADR → 16/16 rechecks. Total: 26 raw → 21 unique findings,
29/29 rechecks resolved, zero silent drops.

**What it taught**:
- **Narrow lenses out-hunt generalists**: one finding was independently caught
  by THREE lenses (triple confirmation); the docs panel caught defects in the
  Round-A fixes themselves (an orphaned new doc violating the consumer's own
  growth rule) — the pipeline reviews its own fixer.
- **The verifier-as-advisor design paid for itself**: it deflated a critical
  ("guaranteed CI failure" was overstated), refuted a false aggravation with
  ADR evidence, and split one finding into a dies-with-migration half and a
  survives-migration half. Recommendation quality > filter behavior (P4
  vindicated).
- **The accuracy lens must audit newly-written fix artifacts** (it checked the
  fresh ADR-0011's factual claims — found none wrong, but the check itself is
  now standard practice).
- **P19 lived**: pushing fixes without a version bump delivered NOTHING to
  consumers (cache keyed by version) — forced the 0.1.1 release. Bump on every
  behavior change, immediately.
- **Consumer .claude admission rule** (Miguel): *"if the workflow doesn't use
  it, we don't keep it"* — Nalanda's migration deleted every vendored skill AND
  both repo agents (incl. one initially kept as "repo-specific"); final state:
  bindings + settings + hooks only. Recorded in defaults.md.
- **Operational**: spawning lens agents with a `name` parameter turns them into
  teammates requiring terminal panes (iTerm2 setup) — spawn lenses WITHOUT
  names. Recorded in the review-pipeline skill.

**What changed**: this entry; defaults.md consumer-migration rule;
review-pipeline spawn note; release 0.2.0 closing WP-D (#4).
