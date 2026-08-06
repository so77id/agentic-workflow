# Extending — Add a review lens

How to add a new lens to the review pipeline (e.g., an accessibility lens, a
licensing lens, an i18n lens). Worked example throughout: `lens-a11y`.

## When to add a lens (and when not to)

Add a lens when a review concern is (1) **single-focus** — one question, one
kind of finding; (2) **recurrent** — it applies to a class of diffs, not one PR;
(3) **evidence-able** — its findings can carry quotes/executed commands.

Do NOT add a lens for: a one-off concern (ask in the PR), a repo-specific tool
(that's a **tool-registry entry** in the repo's bindings, plugged into an
existing lens), or a broad "review everything better" wish (that's doctrine —
contribute it upstream to agent-skills).

## Anatomy (all lenses follow this — P24)

Create `agents/lens-a11y.md` with the four blocks:

```markdown
---
name: lens-a11y
description: <one line: concern + read-only + never edits>
tools: Read, Grep, Glob, Bash
---

# Lens — Accessibility                     ← 1. SCOPE
"You are one lens... Your ONLY concern is X. Do not drift."

## Doctrine                                ← 2. DOCTRINE (addy source)
"Criteria come from agent-skills: **`<skill>`**. The orchestrator includes its
content when available; the summary below is the fallback — provided doctrine
prevails. This file owns only scope, contract, and evidence rules."

## Review (fallback summary)               ← 3. FALLBACK CRITERIA
4–8 bullets: the essential checks if doctrine injection is unavailable.

## Output                                  ← 4. CONTRACT (identical in every lens)
The shared JSON block: {id: "A11-1", severity, lens: "a11y", file, line,
claim, evidence (MANDATORY), suggested_fix}. severity includes `pattern`.
Rules: evidence or self-downgrade; pattern only for reusable practices;
no findings → [] + one line of what was checked.
```

**Invariants you may not change**: read-only + verification commands only;
mandatory evidence; the JSON contract shape; `pattern` semantics; empty-array
behavior.

## Register it in the orchestrator

Edit `skills/review-pipeline/SKILL.md`:

1. Add the lens to its panel — Round A (code) or Round B (docs).
2. **Always-on or conditional?** If conditional, define the mechanical
   heuristic (paths/extensions/issue keywords) and remember P15: the decision
   is announced, never silent.
3. Confirm the doctrine skill named in the lens exists in the agent-skills set
   (or accept fallback-only and say so in the lens file).

## Checklist before the PR

- [ ] Single-focus scope stated; no overlap unhandled (if it borders another
      lens, write the tiebreak rule in both, like docs-completeness ↔ adr-hunter).
- [ ] Doctrine block present with a real agent-skills source (or explicit
      fallback-only note).
- [ ] Output block byte-compatible with the shared contract (the orchestrator's
      merge/dedup must parse it untouched).
- [ ] Orchestrator updated (panel + conditional heuristic if any).
- [ ] This guide's list below updated. Design doc gets a P-decision if the lens
      changes pipeline semantics.
- [ ] CHANGELOG entry; version bump on release (P19).

## Current lenses

Round A: correctness-tests · arch-simplicity · security · performance (conditional)
Round B: docs-completeness · docs-accuracy · adr-hunter · agent-readability
