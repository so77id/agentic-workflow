# Tool Adapters — per-tool enablement matrix

The plugin core (skills, agents, docs, templates) is tool-neutral. Each tool
gets a thin adapter: a manifest at the repo root plus one column here. Adding a
tool = adding its manifest + its column — never duplicated skill/agent content.
Rows cite the doctrine they rest on (P23, L2, L3) rather than restating it.

| Aspect | Claude Code | Kimi Code CLI |
|---|---|---|
| Install | `/plugin marketplace add so77id/agentic-workflow` + `/plugin install agentic-workflow@agentic-workflow` (repo README) | Three ways — see the repo's `docs/kimi-setup.md` (native per-user plugin, committed `.agents/skills/`, or `extra_skill_dirs`/`extra_agent_dirs`) |
| Consumer enablement | `.claude/settings.json` declares BOTH `agentic-workflow` AND `agent-skills` (doctrine — P23/L3) | `.agents/skills/` + `.agents/agents/` committed, plus the agent-skills set (`npx skills add addyosmani/agent-skills --copy -a kimi-code-cli`) |
| Invocation | skill auto-invoke + slash commands | `/skill:<name>` or model auto-invocation |
| Sub-agent dispatch | parallel Task dispatches, no `name` parameter (named agents become teammates — L2) | parallel Agent dispatches by type |
| Plugin root | `${CLAUDE_PLUGIN_ROOT}` — resolves to the plugin dir; skills reach `docs/`/`templates/` | **no skill-visible plugin-root var** — see "Kimi plugin-root resolution" below |
| Bindings | `.agents/workflow-bindings.md` (new) or `.claude/workflow-bindings.md` (legacy) | `.agents/workflow-bindings.md` (new) or `.claude/workflow-bindings.md` (legacy) |

## Kimi plugin-root resolution (known limitation)

Kimi Code CLI exposes **no skill-visible plugin-root environment variable**
(`KIMI_PLUGIN_ROOT` exists but is passed to hook processes only, not to skills),
and Kimi skills reference files by relative paths **inside their own directory**.
A skill therefore cannot reach the plugin's sibling `docs/` or `templates/` at
runtime under Kimi. Consequences:

- `init-workflow` cannot load the bindings template from the plugin.
- Skills cannot load `docs/defaults.md` / `docs/metrics-schema.md` — they fall
  back to their built-in summaries (existing graceful-degradation behavior).
- The consumer-repo bindings file (`.agents/workflow-bindings.md`) is
  **unaffected** — it lives in the consumer repo, not the plugin, so it stays
  reachable.

Do **not** rely on `${KIMI_SKILL_DIR}/..`: that variable does not exist in Kimi
Code CLI. A first-class fix (bundling the needed docs into each skill's own
directory, or another Kimi-native mechanism) is pending validation on a live
Kimi run — tracked with WP-G (#43).
