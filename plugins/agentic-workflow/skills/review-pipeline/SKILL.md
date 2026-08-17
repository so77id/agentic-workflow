---
name: review-pipeline
description: Multi-agent review pipeline — two rounds (code first, docs last), parallel lens panels, adversarial verifier as advisor, human decision table. Invoked by develop-task pre-PR, or standalone on any diff (optional range/PR argument).
argument-hint: "[optional: diff range like main...HEAD, or a PR number]"
---

# review-pipeline

Run the full review pipeline over a diff. Design source: agentic-workflow
`docs/design/2026-08-review-pipeline.md` (P3–P5, P8–P9, P11–P15).

## Step 0 — Load bindings & scope

1. Read the bindings file — `.agents/workflow-bindings.md`, falling back to
   legacy `.claude/workflow-bindings.md` (STOP + suggest the init-workflow
   skill if neither exists). Take: testing document path, review answer keys,
   tool registry,
   and the `Metrics` section (`enabled`, `sinks`, `anonymize`; missing section
   = metrics disabled, announce it once).
2. Resolve the diff range: argument (`range` or PR number → fetch its branch),
   else `main...HEAD` of the current worktree. Empty diff → report and stop.
3. Note the invocation mode: **integrated** (called by develop-task — fix loop
   included) or **standalone** (report + table; ask whether to run the fix loop).

## Step 1 — Propose the mode (P15)

Inspect the changed files mechanically (paths/extensions) and ANNOUNCE the
proposal with reasoning — never run silently:

- Code (with or without docs) → **full** (Round A + Round B).
- Only documentation/markdown → **docs-only** (Round B alone).
- Yolo-class (≤3 lines, no logic) → **gate-only** (suggest yolo mode instead).

Wait for the human's confirmation or override.

## Round A — Code

1. **Mechanical gate (blocking)**: run the pre-PR protocol of every app the
   diff touches (from the testing document). Red → stop, report, nothing else
   runs.
2. **Panel A (parallel)**: dispatch `lens-correctness-tests`,
   `lens-arch-simplicity`, `lens-security` — plus `lens-performance` ONLY if
   the diff touches hot paths (render/compute loops, WASM, data-volume code) or
   the issue declares perf goals; announce the conditional decision. Each agent
   prompt includes: the diff range, the issue/WP context, its answer-key paths,
   its tool-registry entries (bindings), and its **doctrine content** — read the
   agent-skills doctrine skill(s) each lens declares (from the installed
   agent-skills set, in the tool's skill locations; P23) and include them in
   the prompt; if the set is unavailable, say so and the lens falls back to its
   built-in summary. Dispatch all in ONE message (concurrent), as plain
   parallel sub-agents — no named/persistent teammates. Per-tool note: in
   Claude Code omit the `name` parameter (named agents become teammates
   requiring terminal-pane setup — learning L2); in Kimi dispatch each lens by
   type with the Agent tool.
3. **Merge + dedup (mechanical, no agents)**: collect the JSON arrays; drop
   exact duplicates; merge near-duplicates (same file±3 lines + same claim
   essence) keeping the strongest evidence; findings without evidence →
   downgrade one severity level and mark it.
4. **Verifier (P4, P12)**: send ONLY `critical` + `important` findings to
   `review-verifier` with the diff context. `suggestion` and `pattern` skip
   verification (cheap lane).
5. **Human table**: present ALL findings — verified ones with verdict +
   recommendation + why; suggestions raw; patterns in their own learnings
   section. One row per finding: `id · severity · lens · claim · verdict ·
   recommendation · why`. The human marks per row: **act / defer / dismiss**.
6. **Fixes** (integrated mode, or on request in standalone): apply accepted
   fixes; commit `<type>(issue-<N>): review fixes` (bullet per finding).
7. **Re-gate + per-fix recheck (P13)**: re-run the mechanical gate; then, for
   EACH accepted-and-fixed finding, re-spawn its originating lens with the
   finding + the fix diff asking one question: "does this fix resolve it?".
   Unresolved → back to the human. Full panels are NOT re-run unless the human
   asks.

## Round B — Documentation (over the post-fix state)

Same flow with the docs panel: `lens-docs-completeness`, `lens-docs-accuracy`,
`lens-adr-hunter`, `lens-agent-readability` (all four, parallel) → merge/dedup
→ verifier (critical/important only) → human table → accepted fixes as
`docs(issue-<N>): ...` commit (ADRs the human accepts get DRAFTED for approval,
then committed) → re-gate + per-fix recheck.

Skipped entirely in docs-only mode? No — docs-only mode IS Round B (the gate
still runs first if the repo defines protocols for doc files; otherwise it's a
no-op).

## Metrics collection (throughout the run — when enabled in bindings)

Collect mechanically as the pipeline advances; never spawn an agent for this:

- **Per agent completion** (every lens, verifier, recheck): copy `tokens`,
  `tool_uses`, `duration_ms` from the completion's usage block, plus the model
  it ran on. Failed/relaunched agents: count only the completed attempt.
- **Pipeline state**: mode + invocation; per round: gate result, raw/unique/
  cross-lens dedup counts, verifier in/confirmed/disputed/deflated, human
  act/defer/dismiss, recheck count/resolved.
- **Per unique finding**: lens, severity, file, `has_evidence`, cross-lens
  credits, verifier verdict+recommendation, human decision, recheck result.
  Derive `area` from the file path via the bindings area-label map
  (best-effort; `unknown` valid). NEVER copy claim or evidence text into the
  record — privacy invariant.

At Closing, assemble ONE record per
`${KIMI_SKILL_DIR}/../docs/metrics-schema.md` (Kimi) /
`${CLAUDE_PLUGIN_ROOT}/docs/metrics-schema.md` (Claude Code) (schema v1) and
validate it
parses as JSON before emission.

## Closing

1. **Patterns lane**: list accepted `pattern` findings and where each was
   recorded (standards growth-rule of the consumer repo). Offer to apply the
   recordings now.
2. **Summary**: rounds run, findings per severity, accepted/deferred/dismissed,
   commits produced, patterns recorded. In integrated mode this feeds the PR
   body ("Reviews run" section).
3. **Metrics emission** (when enabled): per the sink contract in
   `${KIMI_SKILL_DIR}/../docs/metrics-schema.md` (Kimi) /
   `${CLAUDE_PLUGIN_ROOT}/docs/metrics-schema.md` (Claude Code) —
   - **Integrated mode: emit NOTHING here.** Hand the assembled record to
     develop-task, the SOLE emitter of ALL sinks — it completes `pr` +
     `run_id` and posts right after `gh pr create` (local first, central
     last). The bullets below apply to standalone runs only.
   - `pr-comment`: post the marker block on the reviewed PR if one exists;
     no PR → print the record and offer to save it locally.
   - `github-sink: <owner/repo>`: comment the same marker block on the monthly
     issue `📊 metrics YYYY-MM` (UTC) IN THAT repo — every gh command carries
     `--repo <owner/repo>` (the emitter usually runs from a consumer
     worktree); create it idempotently (search-by-exact-title first, label
     `type:chore`).
   - **Best-effort, hard rule**: a sink failure never blocks the review — skip
     it, no more than one retry, and end the summary with the sink status
     (e.g., `metrics: pr-comment + github-sink` / `metrics: local only`).
   - **Early-stopped runs still emit**: a red gate or a gate-only run
     assembles and emits its truncated record (gate result, empty lens rows) —
     "nothing else runs" never includes skipping metrics.

## Rules

- The verifier advises; the HUMAN decides. Nothing is auto-dropped, ever.
- Lenses and verifier are read-only + verification commands — all edits happen
  here in the orchestrator, after human acceptance.
- Works with an empty tool registry (tools are enrichment, not dependency).
- Every skipped thing (conditional lens not spawned, mode narrowing) is
  announced with its reason — no silent narrowing.
