# agentic-workflow

Reusable agentic development workflow, packaged as a plugin and distributed
through this repo's own marketplace. One process, many repos, multiple tools
(Claude Code today; Kimi Code CLI from 0.6.0): the
skills that run the idea → issue → develop → review → PR lifecycle live here,
versioned; each consumer repo provides only its own bindings (board IDs, labels,
test protocols, tools).

**Status: v0 shipped and in production** (release 0.2.1, milestone "v0 — plugin
funcional" closed 2026-08-06): both consumers run on the plugin, and the full
pipeline has dogfooded real PRs in both. See
[`docs/design/2026-08-review-pipeline.md`](docs/design/2026-08-review-pipeline.md)
for the closed design (P1–P24), [`docs/learnings.md`](docs/learnings.md) for
what real runs taught (L1–L3), and
[`docs/improvement-backlog.md`](docs/improvement-backlog.md) for what comes
next.

## Why this exists

The workflow was born in [DocumentBuddy], was copied and adapted into [Nalanda],
and diverged immediately: improvements in one repo never reach the other. Two
consumers is the admission ticket for extraction — this repo is the single source
of the process, released by version, auto-updatable in every consumer.

## Consumers

| Repo | Status |
|---|---|
| `so77id/nalanda` | migrated (nalanda#62, PR nalanda#67) — first consumer + first full dogfood |
| `so77id/DocumentBuddy` | migrated (DocumentBuddy#246, PR DocumentBuddy#247) — original source of the methodology |

Consumer settings declare both marketplaces with `autoUpdate: true`, so
releases (version bumps, P19) propagate on startup without manual updates.

## Install (consumer repos)

```bash
# requires gh auth (private repo)
/plugin marketplace add so77id/agentic-workflow
/plugin install agentic-workflow@agentic-workflow
```

Alternatively, the vercel-labs skills CLI can discover and add the skills
directly (no marketplace):

```bash
npx skills add so77id/agentic-workflow --list   # discover the 7 skills
npx skills add so77id/agentic-workflow          # add them
```

Updates propagate when `version` is bumped in `plugin.json` + `marketplace.json`
(kept in sync). Consumers with auto-update enabled for this marketplace receive
them automatically; otherwise `/plugin marketplace update agentic-workflow` +
reinstall.

## Multi-tool support (0.6.0)

The plugin core — `skills/`, `agents/`, `docs/`, `templates/` — is
tool-neutral; each tool gets a thin adapter (manifests + setup docs) at the
repo root:

| Tool | Adapter | Status |
|---|---|---|
| Claude Code | `.claude-plugin/` + marketplace | shipped (v0) |
| Kimi Code CLI | `kimi.plugin.json` + `docs/kimi-setup.md` | in flight (WP-G #43) |

Core rules: skills carry no tool-specific mechanics; plugin-root paths use a
`<plugin-root>` placeholder resolved per tool in `docs/defaults.md`; bindings
live in `.agents/workflow-bindings.md` for new
consumer repos (the legacy `.claude/workflow-bindings.md` path keeps working).
The per-tool enablement matrix (plugin `docs/tool-adapters.md`) lands with the
Kimi adapter (WP-G #43).

## Core design principles

**Process vs bindings.** The plugin ships the process (skills, review pipeline,
agent definitions, conventions templates). Each consumer repo declares its
bindings in a config file the skills read at start: GitHub project/board IDs,
labels, per-app testing protocols, and the **tool registry** (repo-specific
analysis tools pluggable into review lenses).

**Pipeline metrics (P25–P27).** Every review-pipeline run emits one
structured record — per-lens usage and the finding lifecycle, NEVER diff or
code content — to the reviewed PR and to a central monthly issue in this repo
(schema + sink contract: plugin `docs/metrics-schema.md`). Consent is per
consumer: the bindings `Metrics` section, proposed explicitly by
`init-workflow`; `enabled: false` opts out entirely. The series feeds
a weekly deterministic aggregation ([digest](docs/metrics/latest.md), alerts,
[public dashboard](https://so77id.github.io/agentic-workflow-metrics/) — real
repo names, P27), and ultimately the model-tiering decision (#24–#25).
Operations: [docs/metrics/README.md](docs/metrics/README.md).

**Workflow here, engineering doctrine from agent-skills (P23).** This plugin
owns only workflow mechanics. Engineering-practice guidance (TDD,
incremental implementation, context engineering, spec/planning, domain
conditionals) is always invoked from the
[addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) plugin —
consumer repos install BOTH. The sole exception is review *execution*, which our
multi-agent pipeline implements (design P3/P14).
