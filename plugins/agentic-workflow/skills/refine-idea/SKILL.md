---
name: refine-idea
description: Refine an idea into a well-formed GitHub Issue (WP) in the Backlog column of the repo's project board. Use to convert a Discussion, an audit finding, or a fresh idea into actionable work with spec, AC, and slices. Triggers on "refine #N", "turn this into a WP", or an explicit invocation.
---

# refine-idea — Process B

Convert a raw idea (Discussion / audit finding / fresh thought) into a
well-formed GitHub Issue with spec, acceptance criteria, slices, and labels —
placed in the Backlog column. **The issue is the single source of truth for the
WP** (see defaults.md "Issue body structure").

## Step 0 — Load bindings

Read the bindings file — `.agents/workflow-bindings.md`, falling back to
legacy `.claude/workflow-bindings.md` (STOP + suggest the init-workflow skill
if neither exists). Take: owner/repo, project number/ID, status field + Backlog
option ID, Ideas category ID, area label set. Global rules (issue body
structure, title format, label taxonomy): `<plugin-root>/docs/defaults.md`
(Claude Code: `${CLAUDE_PLUGIN_ROOT}`; see defaults.md → Plugin-root paths).

## Step 1 — Determine source

- **Discussion**: user references `#N` in Ideas — fetch title/body/labels via
  GraphQL.
- **Audit finding**: read the audit doc the user points to.
- **Fresh idea**: the user's chat description is the seed.
- Ambiguous → ask which of the three.

## Step 2 — Load context

Invoke `context-engineering` (agent-skills guidance):

- Root + app/subdir agent instruction files (CLAUDE.md in Claude Code,
  AGENTS.md in Kimi) matching the idea's area.
- Related ADRs (dir per bindings answer keys) and standards docs.
- Related code areas mentioned by the idea.
- Adjacent work: `gh issue list --state all --search '<keyword>' --limit 10`.

## Step 3 — idea-refine (conditional)

Only if the idea is vague (no clear problem, no scope boundary, or competing
approaches). Be transparent about invoking it; the user can skip.

## Step 4 — Spec (always)

Invoke the `spec` skill (agent-skills / spec-driven-development) at standard
depth, conversationally (draft → user edits):
**Problem** (one paragraph, why now) · **Goals** · **Non-goals** · **Design**
(components touched, key decisions, tradeoffs). ≤300 lines. Deeper needs → flag
for an ADR during develop.

## Step 5 — Conditional skills (agent-skills set)

Judge from the spec content and justify each invocation ("I'll also run <skill>
because <reason>" — user can skip): api-and-interface-design (public contracts),
source-driven-development (library correctness), security-and-hardening
(untrusted input/execution), performance-optimization (perf goals/hot paths),
deprecation-and-migration (removals), frontend-ui-engineering (significant UI).

## Step 6 — Plan (always)

Invoke the `plan` skill (agent-skills / planning-and-task-breakdown).
Slices: each = one commit, one checkbox-able outcome, dependency-ordered,
`S<n>: <verb-led description>`. Show the user before finalizing.

## Step 7 — Draft the issue

Body per defaults.md structure — header (Type/Area/Source), structured summary
(Problem/Goals/Non-goals/Design/AC/Slices/Notes), and **full artefacts appended
verbatim** (`## Original specification / plan / todo`) when they exist. The
issue must be executable without opening any other file. Title:
`<verb>: <object>`, imperative, English, ≤80 chars. Labels: one `type:*` +
`area:*` from the bindings set.

## Step 8 — Confirm with user

Present the full draft. Accept / edit / cancel.

## Step 9 — Create

Check near-duplicates first (`gh issue list --search`). Then
`gh issue create --repo <owner/repo> --title ... --body-file ... --label ...`.

## Step 10 — Add to Backlog

`gh project item-add <number> --owner <owner> --url <issue-url>` → then
`gh project item-edit` with the Backlog option ID.

## Step 11 — Close source Discussion (if any)

Comment "Promoted to issue #N" + `closeDiscussion(reason: RESOLVED)`. Audit
docs are never modified.

## Step 12 — Confirm

`Created → #N: <title> · Project: Backlog · URL`. Ask: refine another or back.

## Edge cases

- **Too small** (yolo-class): suggest yolo mode instead (defaults.md); don't refine.
- **Too big** (≥10 weakly-cohesive slices or >300-line spec): propose splitting
  into sibling issues cross-referenced in Notes.
- **User says "skip the spec"**: minimal issue (Problem + AC + Slices). Honor it.
- **gh failures**: auth → re-auth; project add failed after creation → surface
  and offer retry (issue exists but isn't on the board).
