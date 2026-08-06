---
name: review
description: Single-agent code review of current changes against the repo's own standards. Lightweight standalone check; the full multi-agent pipeline is `/review-pipeline`.
disable-model-invocation: true
context: fork
---

# Code Review (lightweight, single-agent)

Review all uncommitted (or branch) changes in this repository. This is the
quick, one-head review; for the adversarial multi-lens pipeline use
`/review-pipeline`.

## Step 0 — Load context

Read `.claude/workflow-bindings.md` → take the **review answer keys** (code
style docs, documentation standard, ADR criteria) and review against THEM, not
against generic taste. If bindings are missing, review against
`${CLAUDE_PLUGIN_ROOT}/docs/defaults.md` and say so.

## Axes

1. **Correctness** — does the code do what it claims? Off-by-one, null/undefined
   risks, unhandled error paths, async cleanup, framework-rule violations
   (e.g., hooks rules where applicable).
2. **Clean code** — one thing per function/component, meaningful names, shallow
   nesting, no dead code, no premature abstractions.
3. **Test quality** — per the repo's testing document (bindings): new behavior
   has tests at the right level; edge cases covered; stable selectors;
   self-contained tests.
4. **Security** — no hardcoded secrets; no unsanitized user input reaching
   dangerous sinks; failure points handled; trusted sources only.
5. **Consistency** — follows the repo's code-style docs: naming, import order,
   folder placement, styling conventions.

## Output

Per issue: **File:Line** — description · **Severity** critical / warning /
suggestion · **Fix**. If everything looks good, say so briefly.
