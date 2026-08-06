---
name: review-pipeline
description: Multi-agent review pipeline — two rounds (code first, docs last), parallel lens panels, adversarial verifier as advisor, human decision table. Invoked by develop-task pre-PR, or standalone via /review-pipeline [range|PR] on any diff.
argument-hint: "[optional: diff range like main...HEAD, or a PR number]"
---

# review-pipeline

Run the full review pipeline over a diff. Design source: agentic-workflow
`docs/design/2026-08-review-pipeline.md` (P3–P5, P8–P9, P11–P15).

## Step 0 — Load bindings & scope

1. Read `.claude/workflow-bindings.md` (STOP + suggest `/init-workflow` if
   missing). Take: testing document path, review answer keys, tool registry.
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
2. **Panel A (parallel)**: spawn `lens-correctness-tests`,
   `lens-arch-simplicity`, `lens-security` — plus `lens-performance` ONLY if
   the diff touches hot paths (render/compute loops, WASM, data-volume code) or
   the issue declares perf goals; announce the conditional decision. Each agent
   prompt includes: the diff range, the issue/WP context, its answer-key paths,
   its tool-registry entries (bindings), and its **doctrine content** — read the
   agent-skills doctrine skill(s) each lens declares (from the installed
   agent-skills plugin; P23) and include them in the prompt; if the set is
   unavailable, say so and the lens falls back to its built-in summary. Spawn
   all in ONE message (concurrent), and **WITHOUT a `name` parameter** — named
   agents become teammates requiring terminal-pane setup (learning L2).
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

## Closing

1. **Patterns lane**: list accepted `pattern` findings and where each was
   recorded (standards growth-rule of the consumer repo). Offer to apply the
   recordings now.
2. **Summary**: rounds run, findings per severity, accepted/deferred/dismissed,
   commits produced, patterns recorded. In integrated mode this feeds the PR
   body ("Reviews run" section).

## Rules

- The verifier advises; the HUMAN decides. Nothing is auto-dropped, ever.
- Lenses and verifier are read-only + verification commands — all edits happen
  here in the orchestrator, after human acceptance.
- Works with an empty tool registry (tools are enrichment, not dependency).
- Every skipped thing (conditional lens not spawned, mode narrowing) is
  announced with its reason — no silent narrowing.
