---
name: tdd
description: Execute a strict TDD cycle (Red-Green-Refactor) for a specific feature or behavior.
disable-model-invocation: true
argument-hint: "<description of what to implement>"
---

# TDD Cycle

Implement `$ARGUMENTS` following strict Test-Driven Development. Follow this
exact order — no skipping steps.

## Step 0 — Load testing context

Read `.claude/workflow-bindings.md` → the **testing protocols document** path.
That document defines the repo's test levels, tools, and the per-commit
protocol. Pick the **smallest level that can assert the behavior** (prefer a
unit/component test over a browser/e2e test whenever possible).

## Step 1 — Red (failing test)

1. Understand the requirement.
2. Write the smallest test asserting the new behavior, at the lowest applicable
   level, following the repo's test conventions (colocation, naming).
3. Run it — confirm it FAILS.
4. **STOP.** Do not write implementation yet. Show the user the failing test.

## Step 2 — Green (minimum implementation)

1. Write the MINIMUM code to make the failing test pass — no extra features, no
   "while I'm here" improvements.
2. Run the affected tests — confirm green.
3. Run the app's **per-commit protocol** (from the testing document) — confirm
   clean.
4. Show the user the implementation.

## Step 3 — Refactor

1. Look for duplication, unclear names, unnecessary complexity — in the code you
   just wrote only.
2. Refactor keeping tests green; re-run after each step.

## Rules

- NEVER write implementation before the failing test exists.
- NEVER write more code than needed to pass the test.
- New scenarios and edge cases → NEW tests (new Red cycle each).
- Tests assert contract/behavior, not implementation details.
- In browser tests keep selectors stable (`data-testid` or semantic queries).
