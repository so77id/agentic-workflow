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
