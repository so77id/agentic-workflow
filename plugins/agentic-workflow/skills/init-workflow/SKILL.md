---
name: init-workflow
description: Bootstrap the agentic-workflow plugin in a consumer repo — fetch board IDs, create labels, propose the full setup, and write the bindings file. Use when a repo adopts the workflow for the first time or its bindings need regeneration. Triggers on "configura el workflow en este repo" or an explicit invocation.
disable-model-invocation: true
---

# init-workflow — consumer repo bootstrap

Configure the current repo as an `agentic-workflow` consumer: gather every
binding, create what's missing, and write the bindings file
(`.agents/workflow-bindings.md`) from the plugin template. Conversational —
propose everything, the human confirms.

Template: `<plugin-root>/templates/workflow-bindings.template.md`
(Claude Code: `${CLAUDE_PLUGIN_ROOT}`; see defaults.md → Plugin-root paths)
Globals reference: `<plugin-root>/docs/defaults.md`

## Step 0 — Preconditions

- `gh auth status` OK; current directory is a git repo with a GitHub remote.
- If a bindings file already exists (`.agents/workflow-bindings.md`, or legacy
  `.claude/workflow-bindings.md`): ask — regenerate (keeping overrides + tool
  registry unless told otherwise) or abort.

## Step 1 — Repo identity

```bash
gh repo view --json nameWithOwner,id,defaultBranchRef
```

## Step 2 — Project board

1. `gh project list --owner <owner>` — ask which project to use, or offer to
   create one (`gh project create --owner <owner> --title "<repo>"`).
2. Verify the Status field has the five kanban columns (defaults.md). If the
   board is new or columns are missing, instruct the human to add them in the UI
   (single-select options are not creatable via CLI), then re-fetch.
3. Fetch project ID, Status field ID, and the five option IDs (GraphQL query in
   the template).

## Step 3 — Discussions

Check Discussions is enabled and an "💡 Ideas" category exists; fetch its ID.
If missing: ask the human to enable Discussions / create the category (UI-only),
or record `(disabled)` — capture-idea will then refuse gracefully.

## Step 4 — Labels

- Create the five global `type:*` labels if absent (idempotent
  `gh label create ... || true`).
- Propose an `area:*` set by inspecting the repo's top-level structure; iterate
  with the human; create the agreed labels.

## Step 5 — Testing protocols pointer

Locate the repo's testing document (look for `docs/standards/testing-strategy.md`
or equivalent; ask if none). If the repo lacks the two-protocol rule, flag it:
the mechanical gate needs per-commit and pre-PR protocols defined per app.
Record the path.

## Step 6 — Review answer keys

Propose paths by inspection (documentation standard, code style docs, ADR dir +
criteria, agent instruction files — CLAUDE.md/AGENTS.md). Confirm each with the
human; record. Missing pieces
are recorded as `(none — lens degrades gracefully)` and reported.

## Step 7 — Tool registry

Ask: any repo-specific analysis tools to plug into review lenses? (race
detectors, memory analyzers, extra linters). Default: empty — valid.

## Step 8 — Metrics consent

Propose the `Metrics` section (template default: enabled, `pr-comment` +
central `github-sink`). Explain in one line what is emitted (usage numbers +
finding lifecycle, never diff/code content — see plugin `docs/metrics-schema.md`)
and that `enabled: false` opts out entirely. Record the human's choice.

## Step 9 — Write bindings

Fill the template with everything gathered → write
`.agents/workflow-bindings.md`. Show the full file to the human before saving.

## Step 10 — Plugin enablement & verification

1. Enable the plugins for the ACTIVE tool, per the per-tool enablement rows in
   the plugin's `docs/tool-adapters.md` (the matrix lands with the Kimi adapter,
   WP-G #43; until then use the Claude Code steps below). Claude Code: the repo's
   `.claude/settings.json` declares BOTH marketplaces and plugins
   (`extraKnownMarketplaces` / `enabledPlugins`): `agentic-workflow` (this
   workflow) AND `agent-skills` from `addyosmani/agent-skills` (the
   engineering doctrine the workflow invokes — P10/P23; a repo declaring only
   the workflow loses doctrine on fresh clones, learning L3). Show the diff
   before writing (settings changes require confirmation).
2. Verify end-to-end: re-read the bindings file and dry-run one skill's first
   step (e.g., groom-backlog listing the board) to prove the IDs work.
3. Report a final checklist: what was created, what was found, what was left
   `(none)`, and suggested next step (usually migrating vendored skills out).

## Failure rules

- Never guess an ID — every value is fetched or confirmed.
- Anything UI-only (board columns, Discussions) → precise instruction to the
  human, wait, re-verify.
- The skill writes ONLY `.agents/workflow-bindings.md` and (with confirmation)
  the active tool's enablement file(s) + labels/board via gh. Nothing else.
