---
name: groom-backlog
description: Promote issues from Backlog to Ready on the repo's GitHub Project board. Purely mechanical — lists, groups, filters, moves; never recommends what to promote. Triggers on "let's fill Ready", "vamos a llenar Ready", or an explicit invocation.
---

# groom-backlog — Process D

List the Backlog and let the user pick what to promote to Ready. The agent's
role is purely mechanical: fetch, present, move. It does **not** recommend,
prioritize, or impose criteria — those decisions belong to the user.

## Step 0 — Load bindings

Read the bindings file — `.agents/workflow-bindings.md`, falling back to
legacy `.claude/workflow-bindings.md` (STOP + suggest the init-workflow skill
if neither exists). Take: **owner, project number, project ID, status field ID,
column option IDs**. Column semantics: `<plugin-root>/docs/defaults.md`
(Claude Code: `${CLAUDE_PLUGIN_ROOT}`; see defaults.md → Plugin-root paths).

## Phase 1 — Fetch

`gh project item-list <number> --owner <owner> --format json --limit 200`,
filter `status == "Backlog"`. Capture per item: issue number, title, labels,
URL, source (from body), age.

## Phase 2 — Present

Default grouping: by `type:*`, oldest-first within groups, with counts and
relative ages. Honor alternative groupings on request (by area / source / age /
number) and basic filters (only/exclude a label, only discussion-sourced). A
filter you can't apply mechanically → ask what labels/fields to match.

## Phase 3 — Selection

By number list ("promote #42 #45"), top-N of a group, whole category, or
description match (confirm the matched item). Ambiguous → show candidates.

## Phase 4 — Move

`gh project item-edit --project-id <id> --id <item-id> --field-id <field-id>
--single-select-option-id <Ready-option>` per item. A failed move is reported
with its issue number; continue with the rest — never silently skip.

## Phase 5 — Confirm

List what moved + brief current Ready column. Then: "Anything else, or done?".

## Auxiliary mechanics (same mechanical role)

- **Demote**: same edit with the Backlog option ID.
- **Reorder Ready**: `updateProjectV2ItemPosition` mutation on request.
- **Inspect**: `gh issue view <N>` shown inline.
- **Bulk**: apply filter → list for confirmation → move on approval.

## Edge cases

- Empty Backlog → "Capture or refine new ideas first."
- Ready already large (>10) → friendly note, user decides; never block.
- Item already in Ready → skip with note.
- Number not on the board → "Add it first via refine-idea."
- Missing `Source:` → display `—`; don't block.
