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

## L3 — 2026-08-06 · Both consumers shipped without the agent-skills declaration

**What happened**: during the DocumentBuddy migration (WP-E, DocumentBuddy#246)
the docs panel double-confirmed (agent-readability + accuracy, independently)
that CLAUDE.md claimed "both install from the settings declaration" while
`.claude/settings.json` declared only `agentic-workflow`. The verifier found
the root cause: `agent-skills` was installed at USER scope on the dev machine,
so everything worked locally and the false claim went undetected — a fresh
clone or CI agent would get no doctrine (P10/P23 require BOTH). Nalanda had the
identical gap and the identical sentence: a systemic, templated error, traced
to `init-workflow`'s plugin-enablement step (Step 9 at the time; Step 10
since 0.3.0) declaring only the workflow plugin.

**What it taught**: (1) "works on the author's machine" hides scope bugs in
plugin declarations — verification must ask what a FRESH clone gets, not what
the current session sees. (2) A finding confirmed independently by two lenses
with different methods (instruction-contradiction vs executed verification) is
a strong signal — same triple-confirmation effect as L2. (3) Consumer-repo
defects can be plugin defects: always ask "did the template/bootstrap produce
this?" before fixing only the instance.

**What changed**: init-workflow's plugin-enablement step (Step 10 since
0.3.0) now requires declaring BOTH plugins;
DocumentBuddy fixed in its migration PR (F3); Nalanda fixed by yolo commit
063b2f1; release 0.2.1.

## L4 — 2026-08-10 · WP-M2 (#23) — the pipeline reviewed its own metrics code

**What happened**: the review pipeline ran full mode (A+B) on WP-M2, the
aggregation/dashboard code, and found 19 unique defects in its own author's
work — a critical XSS in the public dashboard (untrusted sink comments →
`innerHTML`), a hostile-record crash that contradicted the parser's own
"never crash on one bad comment" contract, a version-index crash latent until
a release window, and a workflow that discarded computed outputs on any
best-effort failure. Verifier confirmed 8/8 (deflating the XSS to important
because the sink is private today) then 2/2 in the docs round; 15/15 rechecks
resolved across both rounds. First `pattern` finding in pipeline history
(COR-10).

**What it taught**:
- **Adversarial code review earns its cost on the author's own diff.** None of
  the four crash/XSS classes were visible to the person who wrote them; the
  security lens verified the XSS chain by executing a crafted payload, not by
  reasoning about it.
- **Canonical fixtures from real production records** (COR-10, the accepted
  pattern): `scripts/metrics/fixtures/comment1.md` is the actual first emitted
  record (agentic-workflow-26), not a hand-authored guess — it pins the parser
  to the real wire format. **Rule: every schema bump adds one real emitted
  record of the new version to the fixtures before the sweeper changes.**
- **"Best-effort" must be structural, not intentional.** Labeling a step
  best-effort in prose did nothing; the fix was ordering (commit before the
  optional steps) + `continue-on-error` — the machine enforces it, not the
  comment.
- **Loud-by-default beats silent-skip for safety configs.** The alert
  rules parser silently dropped bad lines — the safety net could be disabled
  by a whitespace edit; now it raises and a test loads the real file.

**What changed**: this entry; the fixture-provenance rule recorded here;
release 0.4.0 closing WP-M2 (#23).
