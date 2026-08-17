# Tool Adapters — per-tool enablement matrix

The plugin core (skills, agents, docs, templates) is tool-neutral. Each tool
gets a thin adapter: a manifest at the repo root plus one row here. Adding a
tool = adding its manifest + its row — never duplicated skill/agent content.

## Claude Code

- **Install**: `/plugin marketplace add so77id/agentic-workflow` +
  `/plugin install agentic-workflow@agentic-workflow` (see repo README).
- **Consumer enablement**: `.claude/settings.json` declares BOTH marketplaces
  and plugins — `agentic-workflow` AND `agent-skills` (engineering doctrine,
  P23). A repo declaring only the workflow loses doctrine on fresh clones
  (learning L3).
- **Invocation**: skills auto-invoke + slash commands.
- **Sub-agent dispatch**: parallel Task dispatches, no `name` parameter
  (named agents become teammates — learning L2).
- **Plugin root**: `${CLAUDE_PLUGIN_ROOT}`.
- **Bindings**: `.agents/workflow-bindings.md` (new) or
  `.claude/workflow-bindings.md` (legacy).

## Kimi Code CLI

- **Install**: three ways — see `docs/kimi-setup.md` (native plugin per-user,
  committed `.agents/skills/`, or `extra_skill_dirs` / `extra_agent_dirs`).
- **Consumer enablement**: `.agents/skills/` + `.agents/agents/` committed to
  the repo, plus the agent-skills set
  (`npx skills add addyosmani/agent-skills --copy -a kimi-code-cli`).
- **Invocation**: `/skill:<name>` or model auto-invocation.
- **Sub-agent dispatch**: parallel Agent dispatches by type.
- **Plugin root**: `${KIMI_SKILL_DIR}/..`.
- **Bindings**: `.agents/workflow-bindings.md`.
