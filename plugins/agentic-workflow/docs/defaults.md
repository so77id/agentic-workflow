# Plugin Defaults — the global workflow rules

These rules are owned by the plugin and are identical in every consumer repo
(P17). A repo deviates only through the `Overrides` section of its bindings
file (`workflow-bindings.md`). Skills cite this document instead of repeating
these rules per repo.

## Plugin-root paths

Skills reference shared plugin files (docs, templates) by a `<plugin-root>`
placeholder — resolve it for the active tool:

- Claude Code: `${CLAUDE_PLUGIN_ROOT}`
- Kimi Code CLI: `${KIMI_SKILL_DIR}/..` *(pending real-Kimi path validation —
  WP-G #43)*

So `<plugin-root>/docs/defaults.md` is this file, `<plugin-root>/docs/metrics-schema.md`
the metrics schema, and `<plugin-root>/templates/…` the templates. Skills cite
`<plugin-root>/…` instead of repeating the per-tool resolution inline.

## Kanban semantics

| Column | Meaning |
|---|---|
| Backlog | Refined issues (spec, AC, slices, labels), no pickup commitment |
| Ready | Prioritized short queue — agents pick from here |
| In Progress | Active WP, one worktree each; parallel WPs allowed |
| Review | PR open, awaiting human review + squash merge |
| Done | Merged and closed |

Raw ideas live in GitHub Discussions (💡 Ideas), never on the board.

## Label taxonomy

- `type:*` (global values): `type:bug`, `type:feature`, `type:refactor`,
  `type:docs`, `type:chore` — exactly one per issue.
- `area:*`: one or more per issue; **values are per-repo** (declared in bindings).

## Branch naming

```
<type>/issue-<N>-<slug>       # type:bug → fix; others pass through
```

## Commit format

One commit per slice:

```
<type>(issue-<N>): S<n> <imperative slice description ≤72 chars>

<optional body for non-obvious context>

Refs #<N>
```

Exceptions: final docs commit `docs(issue-<N>): <summary>`; review fixes commit
`<type>(issue-<N>): review fixes`.

## Slice = one commit

Each `[x]` slice maps to exactly one commit. Splitting a slice mid-flight →
update the issue body (`S3a`, `S3b`) and produce two commits.

## Green before commit

The app's **per-commit protocol** (defined in the repo's testing document, see
bindings) passes before every commit. The **pre-PR protocol** passes before any
PR is published. Nothing is committed in red.

## Issue body structure (single source of truth)

An issue is the complete operating context of its WP:

```
**Type:** / **Area:** / **Source:**
## Problem · ## Goals · ## Non-goals · ## Design
## Acceptance criteria · ## Slices · ## Notes
[optional appended verbatim artefacts: ## Original specification / plan / todo]
```

Full artefact content lives INLINE in the body — never "see file X" in lieu of
content. An agent must be able to execute the WP from the issue alone.

## PR rules

- All changes go through PRs. Never push to the default branch.
- **Squash merge, manual, by the human.** Main gets ~1 commit per WP; slice
  history lives in the closed PR.
- PR body template:

```
**Closes #<N>**
## Summary
## Slices completed
## Acceptance criteria      (each with evidence)
## Tests
## Reviews run              (pipeline rounds, findings counts, verifier table ref)
## Manual verification      (human checklist)
## Notes
```

## Worktree convention

Each WP develops in its own worktree: `git worktree add -b <branch>
../<repo>-issue-<N> main`, install deps, copy `.env` if the repo uses one;
remove the worktree after merge.

## Yolo mode (trivial changes)

≤3 lines, no logic, negligible risk, lint-clean, trivially verifiable → direct
commit to main, no issue. When in doubt, it's not yolo.

## ADR format

`<adr-dir>/<NNNN>-<kebab-title>.md` (dir per bindings), sequential numbering:

```
# ADR-NNNN: <title>
**Status:** Proposed | Accepted | Archived | Superseded by ADR-MMMM
**Date:** YYYY-MM-DD
## Context · ## Decision · ## Alternatives considered · ## Consequences
```

ADR-worthy: library/tool selection, cross-module structure, reversing a prior
ADR, accepted operational constraints. Not ADR-worthy: local changes, bug fixes,
boundary-free refactors.

## Review pipeline (summary — full spec in the pipeline skill)

Two rounds, code first, docs last. Round A: mechanical gate → Type A panel →
merge/dedup → verifier (advisor — recommends, never drops) → human table →
fixes → re-gate + per-fix lens recheck. Round B: same with the Type B panel over
the post-fix state. Mode (full / docs-only / gate-only) is proposed by the skill
from the diff and decided by the human. Findings use the JSON contract
(`{id, severity, lens, file, line, claim, evidence, suggested_fix}`; severity
includes `pattern` → learnings lane).

## Consumer tool-dir admission rule

A consumer repo's tool directories (`.claude/`, `.agents/`) keep ONLY what the
workflow actually uses or what is irreducibly repo-specific: the bindings file
(`workflow-bindings.md`), the tool's enablement file (`settings.json` for
Claude Code — plugin declarations, hooks, permissions), and repo-specific
hooks. **If the workflow doesn't use it, delete it** — vendored skills and
generic agents are heritage; their live versions belong to this plugin or the
agent-skills set. (Rule coined during the Nalanda migration, learning L2.)

## Pipeline metrics

Every review-pipeline run emits one structured record (schema + sinks:
`metrics-schema.md`). Global rules: emission is BEST-EFFORT and never blocks a
review; records never contain diff/code content; consent is explicit per repo
via the bindings `Metrics` section (init-workflow proposes it, never silently
enables telemetry for third parties).

## Language

All repo artifacts (code, comments, commits, issues, PRs, ADRs, docs) in
English. Spanish only in real-time conversation and consumer-defined
user-facing content (e.g., course material).
