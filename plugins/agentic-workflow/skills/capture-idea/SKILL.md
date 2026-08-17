---
name: capture-idea
description: Capture a raw idea as a GitHub Discussion in the repo's 💡 Ideas category. Use when the user wants to save an idea for later without working on it now. Triggers on `/capture-idea` or phrases like "I have an idea", "save this idea", "tengo una idea", "anótame esto".
---

# capture-idea — Process A

Capture a raw idea as a GitHub Discussion in the `💡 Ideas` category, preserving
the **context surrounding the idea** — not producing a refined spec (that is
Process B / refine-idea).

## Step 0 — Load bindings

Read the bindings file — `.agents/workflow-bindings.md`, falling back to
legacy `.claude/workflow-bindings.md`. If neither exists, STOP: tell the user
to run the init-workflow skill first. From it take: **owner/repo, repo node ID,
Ideas category ID, area label set**. If the bindings record Discussions as
`(disabled)`, refuse gracefully and suggest enabling Discussions or capturing in
an issue draft instead. Global rules: `${KIMI_SKILL_DIR}/../docs/defaults.md`
(Kimi) / `${CLAUDE_PLUGIN_ROOT}/docs/defaults.md` (Claude Code).

## When to invoke

- `/capture-idea`, or natural-language triggers ("I have an idea", "tengo una
  idea", "guárdame esto"). On natural language, ask once: "Want me to save this
  as an idea?".
- NOT when the user wants to refine or develop — those are Processes B and C.

## Flow

### Step 1 — Listen and gather context

Identify **what** (core proposition), **why now** (trigger), **where** (module /
scenario). If any is missing, ask 1–3 focused questions about context only — do
NOT deepen the idea (no AC, no implementation, no priority: that's Process B).

### Step 2 — Detect duplicates

List open Discussions in the Ideas category (GraphQL, `categoryId` from
bindings) and rank by keyword overlap with the proposed title/body. On a strong
match, show the top candidates and ask: (a) create new anyway, (b) comment on
existing (prefix `> Added on YYYY-MM-DD:`), (c) consolidate into existing
(append an `## Update YYYY-MM-DD` section — never overwrite). No match →
continue silently.

### Step 3 — Draft

- **Title**: `<verb>: <object>`, imperative, English, ≤80 chars.
- **Body**: `## Idea` (one paragraph, user's words cleaned up), `## Context`
  (why-now), `## Notes` (optional — constraints, code references verbatim; omit
  if empty).
- **Labels**: one `type:*` (global set, defaults.md) + one or more `area:*`
  (repo set, bindings). Unsure → propose once; confident → don't ask.

### Step 4 — Confirm

Show title + body + labels inline. "Save it like this?" → yes / edit / cancel.

### Step 5 — Save

`createDiscussion` mutation with the bindings' repo node ID + category ID; then
fetch label IDs and `addLabelsToLabelable`. On failure (auth/network/rate
limit): surface the error with the draft preserved for retry.

### Step 6 — Confirm and return

Report `Saved → #N: <title>` + URL. Ask "Another idea, or back to what we were
doing?" — on "back", return to prior context WITHOUT restating it.

## Edge cases

- **Trivial idea**: capture anyway; `Idea` + `Context` alone is acceptable.
- **Multiple ideas in one message**: ask "capture separately or combine?" —
  default separate.
- **Code references**: preserve verbatim in Notes; do not verify them.
- **Cancel mid-flow**: confirm "not saving", return to prior context.
- **gh failures**: auth → `gh auth login`; network → retry once; rate limit →
  report and stop.
