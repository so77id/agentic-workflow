# agentic-workflow

Reusable agentic development workflow for Claude Code, packaged as a plugin and
distributed through this repo's own marketplace. One process, many repos: the
skills that run the idea → issue → develop → review → PR lifecycle live here,
versioned; each consumer repo provides only its own bindings (board IDs, labels,
test protocols, tools).

**Status: design phase.** See [`docs/design/2026-08-review-pipeline.md`](docs/design/2026-08-review-pipeline.md)
for the active design conversation and [`docs/improvement-backlog.md`](docs/improvement-backlog.md)
for everything this project intends to absorb.

## Why this exists

The workflow was born in [DocumentBuddy], was copied and adapted into [Nalanda],
and diverged immediately: improvements in one repo never reach the other. Two
consumers is the admission ticket for extraction — this repo is the single source
of the process, released by version, auto-updatable in every consumer.

## Consumers

| Repo | Status |
|---|---|
| `so77id/nalanda` | to migrate (currently vendored skills in `.claude/skills/`) |
| `so77id/DocumentBuddy` | to migrate (original source of the methodology) |

## Install (consumer repos)

```bash
# requires gh auth (private repo)
/plugin marketplace add so77id/agentic-workflow
/plugin install agentic-workflow@agentic-workflow
```

Updates propagate when `version` is bumped in `plugin.json` + `marketplace.json`
(kept in sync). Consumers with auto-update enabled for this marketplace receive
them automatically; otherwise `/plugin marketplace update agentic-workflow` +
reinstall.

## Core design principle

**Process vs bindings.** The plugin ships the process (skills, review pipeline,
agent definitions, conventions templates). Each consumer repo declares its
bindings in a config file the skills read at start: GitHub project/board IDs,
labels, per-app testing protocols, and the **tool registry** (repo-specific
analysis tools pluggable into review lenses).
