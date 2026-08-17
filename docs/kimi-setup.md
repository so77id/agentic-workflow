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

Note: this URL is pinned to `main` (trust-on-first-use — the manifest can change
under `main`); prefer a tagged/release ref once one exists. A `raw.github...`
fetch also won't resolve for a private repo without auth — use Option 1's
`/plugins install` (which uses your git credentials) for the private-repo case.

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

`addyosmani/agent-skills` is a third-party repo whose skills run with tool
access; `npx skills add` copies its default branch unpinned. Review the copied
`.agents/skills/` before committing, and pin to a reviewed commit/tag (or vendor
it) if your team needs reproducible doctrine.

Commit `.agents/` — the whole team gets the workflow with the repo.

## Option 3 — Local clone + config.toml

```toml
# ~/.kimi-code/config.toml
extra_skill_dirs = ["~/code/agentic-workflow/plugins/agentic-workflow/skills"]
extra_agent_dirs = ["~/code/agentic-workflow/plugins/agentic-workflow/agents"]
```

This keeps the whole plugin directory present, so the plugin's `docs/` and
`templates/` sit on disk next to the skills (a flat `.agents/skills/` copy —
Option 2 — does not carry them at all). Point `extra_skill_dirs`/`extra_agent_dirs`
at a **user-owned** clone path, not a shared/world-writable one — Kimi executes
whatever skills/agents live there.

Caveat (known limitation): even with the full directory on disk, a Kimi skill
cannot address the plugin's sibling `docs/`/`templates/` at runtime — Kimi
exposes no skill-visible plugin-root variable, and `${KIMI_SKILL_DIR}/..` does
not exist. Skills fall back to their built-in summaries for `docs/defaults.md` /
`docs/metrics-schema.md`; the consumer-repo bindings file (`.agents/`) is
unaffected. See the plugin's `docs/tool-adapters.md` → "Kimi plugin-root
resolution". A first-class fix is pending validation on a live Kimi run (WP-G #43).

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
