---
name: develop-task
description: Develop a GitHub Issue (WP) into a PR end-to-end — worktree + branch, TDD per slice, pre-PR review pipeline, PR with the standard template. Triggers when asked to develop an issue into a PR, e.g. "let's develop #N".
---

# develop-task — Process C

Take an issue from Backlog or Ready, develop it slice by slice (test-first),
run the pre-PR review pipeline, and open a PR ready for the user's review and
squash merge. The user keeps manual verification, PR review, and merge.

## Step 0 — Load bindings

Read the bindings file — `.agents/workflow-bindings.md`, falling back to
legacy `.claude/workflow-bindings.md` (STOP + suggest the init-workflow skill
if neither exists). Take: owner/repo, project IDs + column option IDs,
testing-protocols
document path, review answer keys, tool registry. Global rules (branch/commit
format, PR template, worktree, slice=commit): `${KIMI_SKILL_DIR}/../docs/defaults.md`
(Kimi) / `${CLAUDE_PLUGIN_ROOT}/docs/defaults.md` (Claude Code).

## Phase 1 — Setup

1. **Verify the issue**: open; has one `type:*` + ≥1 `area:*`; on the board in
   Backlog/Ready (or In Progress if resuming); body contains `## Slices` with
   checkboxes AND the full inline context per defaults.md — if the body only
   points at external files, STOP and offer to re-refine.
2. **Kanban → In Progress** (option ID from bindings).
3. **Branch**: `<type>/issue-<N>-<slug>` (type mapping in defaults.md).
4. **Context** — invoke `context-engineering` (agent-skills guidance): root +
   relevant app instruction files (CLAUDE.md in Claude Code, AGENTS.md in
   Kimi), related ADRs/standards (answer keys), related code, adjacent PRs.
5. **Worktree**: `git worktree add -b <branch> ../<repo>-issue-<N> main`; install
   deps; copy `.env` if the repo uses one.
6. **Comment on the issue**: started + branch + worktree.

## Phase 2 — Slice loop (test-first)

For each unchecked slice, in order:

1. Announce `Starting S<n>`.
2. **Red** — invoke `test-driven-development` (agent-skills guidance): for
   user-observable behavior, write the smallest failing test at the lowest
   level per the repo's testing document; confirm RED. Internal refactors lean
   on the existing suite.
3. **Green** — invoke `incremental-implementation` (agent-skills guidance):
   minimal implementation; run the app's **per-commit protocol** (testing
   document) — all green before continuing. Unrelated breakage → pause and
   consult the user.
4. **Refactor** only the code just written, if obviously beneficial.
5. **Commit** per defaults.md format (`<type>(issue-<N>): S<n> ...`).
6. **Flip the checkbox** in the issue body (`gh issue edit --body-file`).

**Pause and surface** when: a test can't fail after 2 attempts; green is
unreachable with unclear cause; unrelated suite breakage; the slice needs
splitting (propose `S<n>a/b`, update body); an external blocker; merge conflict.
Comment the blocker on the issue and halt.

## Phase 3 — Pre-PR review pipeline

Invoke the **`review-pipeline`** skill in integrated mode over `main...HEAD`.
It runs the mode proposal (full / docs-only / gate-only), Round A (mechanical
gate → code panel → verifier table → your decisions → fixes → re-gate +
per-fix lens recheck) and Round B (documentation panel over the post-fix
state, same flow). Accepted code fixes → `<type>(issue-<N>): review fixes`
commit; accepted docs fixes → `docs(issue-<N>): ...` commit; accepted
`pattern` findings → record per the repo's standards growth rule.

Then, still before the PR:

1. **AC verification**: list each AC with concrete evidence (commit, test,
   file:line, executed command). An AC without evidence → halt and discuss.
2. **Manual checklist**: reformulate ACs + key flows as user actions; include it
   in the PR body for the human.

## Phase 4 — PR

1. Push the branch.
2. `gh pr create` with the defaults.md PR template (Closes #N, Summary, Slices,
   AC+evidence, Tests, Reviews run — pipeline rounds + findings counts +
   verifier table reference —, Manual verification, Notes).
3. **Metrics emission** (when the pipeline handed over a metrics record —
   bindings `Metrics` enabled): develop-task is the SOLE emitter in
   integrated mode. First complete the record — set `pr` and rebuild
   `run_id` from the new PR number — then emit per the sink contract in
   `${KIMI_SKILL_DIR}/../docs/metrics-schema.md` (Kimi) /
   `${CLAUDE_PLUGIN_ROOT}/docs/metrics-schema.md` (Claude Code): the marker
   block as a PR
   comment first, then the central `github-sink` monthly-issue comment (with
   `--repo`). Best-effort: sink failures never block the PR; report the sink
   status in the hand-back.
4. Kanban → Review.
5. Comment on the issue: PR opened.
6. Hand back: PR URL + issue URL + "your turn: review, manual checks, squash
   merge".

## Phase 5 — Post-merge cleanup

On merge confirmation: verify PR merged + issue closed (auto via `Closes #N`;
else move kanban → Done manually), remove the worktree.

## Edge cases

- **Resume**: issue In Progress + worktree exists → continue at the next
  unchecked slice; never recreate.
- **Parallel WPs**: allowed, one worktree each; operate on one at a time.
- **Empty diff at PR time**: abort, report "nothing to ship".
- **gh failures**: auth → re-auth; rate limit → pause, retry once, surface.
