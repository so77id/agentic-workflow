# Kimi Code CLI — Setup

Install the `agentic-workflow` plugin in Kimi Code CLI. Three ways, in order
of fit; all expose the same 7 skills + 9 agents. The core is tool-neutral —
per-tool mechanics live in the plugin's `docs/tool-adapters.md`.

## Option 1 — Native plugin (per-user)

```bash
# in Kimi Code CLI:
/plugins install https://github.com/so77id/agentic-workflow
/reload
```

The repo is private, so the install needs GitHub credentials available to git
(credential helper or `gh auth`). Kimi plugins install per-user and apply to
all projects — there is no project-level plugin scope yet.

Browse via marketplace instead:

```bash
/plugins marketplace https://raw.githubusercontent.com/so77id/agentic-workflow/main/kimi-marketplace.json
```

## Option 2 — Committed to the consumer repo (shared with the team)

Skills via the vercel-labs skills CLI — it installs into `.agents/skills/`,
which Kimi scans natively; the agents are copied next to them:

```bash
# in the consumer repo root:
npx skills add so77id/agentic-workflow --copy -a kimi-code-cli
cp -r <path-to-clone>/plugins/agentic-workflow/agents .agents/agents
# engineering doctrine (P23 — the review pipeline invokes it):
npx skills add addyosmani/agent-skills --copy -a kimi-code-cli
```

Commit `.agents/` — the whole team gets the workflow with the repo.

## Option 3 — Local clone + config.toml

```toml
# ~/.kimi-code/config.toml
extra_skill_dirs = ["~/code/agentic-workflow/plugins/agentic-workflow/skills"]
extra_agent_dirs = ["~/code/agentic-workflow/plugins/agentic-workflow/agents"]
```

This is the robust option for cross-skill paths: skills resolve the plugin's
`docs/` and `templates/` via `${KIMI_SKILL_DIR}/../…`, which only exists when
the whole plugin directory is present (plugin install or a clone). A flat
`.agents/skills/` copy does NOT carry `docs/`/`templates/` — the skills
degrade gracefully but lose those references.

## Bindings

`init-workflow` writes `.agents/workflow-bindings.md`; every skill reads
`.agents/` first and falls back to the legacy `.claude/workflow-bindings.md`.

## Verify

1. `/skill:groom-backlog` (or any skill) — bindings resolve and the skill runs.
2. Ask the agent to dispatch `lens-security` as a sub-agent — the 9 agents are
   discoverable for delegation.
3. `/skill:review-pipeline` over a small diff — mode proposal + parallel panel
   dispatch.
4. `/plugins info agentic-workflow` — no diagnostics (plugin installs only).
