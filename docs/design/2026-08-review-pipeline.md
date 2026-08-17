# Design — Multi-agent review pipeline & plugin extraction (August 2026)

> Living design document, same method as Nalanda's 2026-08 redesign: sections
> discussed in order, decisions recorded per section, nothing final until Miguel
> signs off. Origin: conversation of 2026-08-06 during Nalanda WP1 (issue
> nalanda#62, PR nalanda#67 — the future dogfood target).

## Agenda

1. **Ejes por tipo de revisión** — `closed`
2. **Forma de los agentes** — `in discussion`
3. **Pipeline** — `pending`
4. **Puntos de invocación** — `pending`
5. **Plugin & marketplace mechanics** (schemas, config/bindings format, release flow) — `pending`
6. **Migración de consumidores** (Nalanda, DocumentBuddy) — `pending`

## Decisions

| # | Decision | Date |
|---|---|---|
| P1 | Project exists: extract the workflow (skills + review pipeline) into this repo as a Claude Code plugin + own marketplace. Private for now; marketplace in the same repo. | 2026-08-06 |
| P2 | **Process vs bindings separation**: plugin ships generic process; each consumer repo declares bindings (board IDs, labels, per-app test protocols, tool registry) in a config file skills read at start. Nothing repo-specific is hardcoded in plugin skills. | 2026-08-06 |
| P3 | **Three review types** (section 1): A code review (multi-lens panel), B documentation review (multi-lens panel), C adversarial verification. | 2026-08-06 |
| P4 | **Type C is an advisor, not a filter**: the verifier examines findings from A/B and produces a final table — per finding: recommendation (act / don't act) + why. It never silently drops findings; Miguel decides. | 2026-08-06 |
| P5 | **Extensible tool registry**: a consumer repo may configure tools per review lens (e.g., race detector `go test -race` for correctness, memory analyzers, linters) in its bindings; lenses run the registered tools and fold their output into findings. The pipeline works with zero tools configured. | 2026-08-06 |

## Section 1 — Ejes por tipo de revisión (CLOSED)

### Type A — Code review (panel; replaces single-agent Tier 2)

| Lens | Looks for | Inherits from |
|---|---|---|
| Correctness & Tests | Bugs, edge cases, race conditions, tests verifying the right things | code-reviewer + test-engineer (addy set) |
| Architecture & Simplicity | Module boundaries, import direction, over-engineering, dead code | code-reviewer + code-simplification |
| Security | Input handling, secrets, authz, vulnerable deps | security-auditor |
| Performance *(conditional: only when the diff touches hot paths or perf goals exist)* | N+1, unbounded loops, re-renders | code-reviewer |

Each lens consults the repo's tool registry (P5) for tools bound to it.

### Type B — Documentation review (panel; replaces "mentally invoke documentation-and-adrs")

| Lens | Question | Answer key |
|---|---|---|
| Completeness | Did the diff obligate docs that are missing? (incl. catalog entries when components change) | Consumer repo's documentation standard (e.g., Nalanda `docs/standards/documentation.md` table) |
| Accuracy | Do docs claim things the code contradicts? Do documented paths exist and commands run? | The diff + EXECUTING documented read-only commands |
| ADR-hunter | Are architectural decisions hidden in the diff without an ADR? | ADR criteria in consumer conventions |
| Agent-readability | Could a future agent operate from the resulting CLAUDE.md/standards alone? Stale instructions? | Root + app CLAUDE.md + standards |

### Type C — Adversarial verification (advisor)

A fresh agent (or agents) receives every Critical/Important finding from A and B
and tries to refute or deflate it. Output: the final findings table presented to
the user — per finding: severity, source lens, verifier verdict
(confirmed / disputed / deflated), **recommendation (act / don't act) and why**.
The human decides; nothing is auto-dropped (P4).

### Possible Type D — Spec review (issue quality at refine time)

Not designed yet — captured in the improvement backlog.

## Section 2 — Forma de los agentes

| # | Decision | Date |
|---|---|---|
| P6 | **Agents are plugin-shipped agent files** (`agents/`, one per lens + verifier), each with frontmatter restricting tools (reviewers read + run verification commands; they NEVER edit). Skills orchestrate them by name; each lens is also invocable standalone. **Meta-rule**: these agents are themselves improved with AI assistance over time — the workflow applies its own design patterns to itself. | 2026-08-06 |
| P7 | **Model tiering documented for later** (not implemented now): the idea — lenses on a mid-tier model (bounded tasks with answer keys), verifier on the strong session model (fine judgment). For now all agents inherit the session model. Revisit when cost data from real runs exists. | 2026-08-06 |
| P8 | **Shared finding contract**: every lens emits findings as structured JSON — `{id, severity: critical\|important\|suggestion, lens, file, line, claim, evidence, suggested_fix}`. `evidence` is mandatory (quote or executed command); findings without evidence reach the verifier downgraded. JSON is the inter-agent channel; the human-readable report still exists. | 2026-08-06 |

| P9 | **`pattern` finding type — both panels (A and B)**: any lens may emit `{severity: "pattern"}` findings ONLY when it sees something genuinely reusable, with the same evidence requirement. Destination: a learnings lane in the final table ("candidate for standard/catalog: yes/no"), never the fix list. Filler praise is forbidden — praise becomes actionable knowledge or doesn't exist. Feeds the consumers' standards growth-rule. | 2026-08-06 |
| P10 | **Dependency on addy-agent-skills accepted for now**: consumer repos install both plugins; our skills may keep referencing its guidance skills (spec, incremental-implementation, context-engineering...). The new pipeline naturally replaces the review-related references (code-review-and-quality, documentation-and-adrs, Tier-3 conditionals → lenses). Full self-containment stays in the improvement backlog for later. | 2026-08-06 |

**Section 2 status: CLOSED.**

## Section 3 — Pipeline

| # | Decision | Date |
|---|---|---|
| P11 | **Two-round pipeline — code first, docs last** (Miguel's call over simultaneous panels): the documentation panel reviews the FINAL state, not one that's about to change. Round A: mechanical gate → Type A panel (parallel lenses + tool registry) → merge/dedup → verifier → human decision → code fixes. Round B: same flow with the Type B panel over the post-fix state → docs fixes. Final re-gate. | 2026-08-06 |
| P12 | **Verifier sees only critical/important** findings. `suggestion` and `pattern` go straight to the final table (cheap lane — fine judgment is spent where being wrong is expensive). | 2026-08-06 |
| P13 | **Re-verification by originating lens**: after fixes, the mechanical gate ALWAYS re-runs, and **each accepted-and-fixed finding is re-checked by the lens agent that reported it**, confirming the fix actually resolves it. Full panels are not re-run unless the human asks (big fixes). | 2026-08-06 |

```
ROUND A (code)                          ROUND B (docs)
gate → panel A (∥ lenses+tools)         panel B (∥ lenses) over post-fix state
     → merge/dedup → verifier                → merge/dedup → verifier
     → human table → fixes                   → human table → docs fixes
     → re-gate + per-fix lens recheck        → re-gate + per-fix lens recheck
```

**Section 3 status: CLOSED.**

## Section 4 — Puntos de invocación

| # | Decision | Date |
|---|---|---|
| P14 | **Invocation points**: (1) integrated in develop-task — the pipeline IS the pre-PR phase (replaces old Tiers 2/3/4.1; AC-evidence + manual checklist stay after Round B); (2) standalone command **`/review-pipeline [range\|PR]`** — report + final table, fix-loop optional; (3) old Tier-3 conditionals become conditional lenses inside panel A. Periodic full-repo audit noted in backlog as future use case. | 2026-08-06 |
| P15 | **Mode selection = skill proposes, human decides (option 3)**: the skill inspects the diff mechanically (paths/extensions) and announces its proposed mode with reasoning — full (A+B) / docs-only (B) / gate-only (yolo-class) — before running anything. Never silently skips; the human can always override. | 2026-08-06 |

**Section 4 status: CLOSED.**

## Section 5 — Plugin mechanics: bindings & releases

| # | Decision | Date |
|---|---|---|
| P16 | **Bindings file**: each consumer repo has `.claude/workflow-bindings.md` — the machine-readable contract plugin skills read as their FIRST step. Fixed sections: repo identity, project board IDs, discussions category, labels, testing-protocol pointers, review answer-key paths, tool registry (per lens: name, command, when), optional overrides. `conventions.md` stays as human narrative and may reference it. | 2026-08-06 |
| P17 | **What matters is global — defaults live in the plugin** (Miguel): the workflow owns everything that should be uniform across repos (commit format, branch naming, PR template, squash rule, yolo rule, kanban semantics). The consumer repo declares only its irreducible particulars and explicit overrides in its bindings. Small bindings = low friction for the next repo. | 2026-08-06 |
| P18 | **`init-workflow` bootstrap skill — in v0 scope**: shows/proposes the whole setup for a new consumer repo, fetches board IDs via `gh`, creates labels, configures the plugin for the repo, and writes the initial `workflow-bindings.md`. Consumer migrations are its first real test. | 2026-08-06 |
| P19 | **Release flow**: changes enter by PR (squash); a release = commit bumping `version` in both JSONs + `CHANGELOG.md` line; bump on behavior change, not per typo. | 2026-08-06 |

**Section 5 status: CLOSED.**

## Section 6 — Migración de consumidores

| # | Decision | Date |
|---|---|---|
| P20 | **Migration order**: build v0 → Nalanda first (freshest skills, active dev, PR nalanda#67 as dogfood) → learnings → release 0.2 → DocumentBuddy. Repo-local things STAY local (Nalanda's `test-analyzer` agent, future content skills like `create-class`). Each consumer's `conventions.md` slims down: IDs → bindings; global rules → referenced from plugin defaults. | 2026-08-06 |
| P21 | **v0 build cut**: WP-A contract+bootstrap (bindings template, plugin defaults doc, init-workflow skill) → WP-B migrate the 6 skills genericized → WP-C review pipeline (9 agents, /review-pipeline, develop-task integration) [A blocks B and C; B∥C partial] → WP-D Nalanda migration + dogfood → WP-E DocumentBuddy migration. | 2026-08-06 |
| P22 | **Self-bootstrap**: v0 is built with plain issues + a milestone in this repo (all changes via PR + squash, Miguel's universal rule). Once `init-workflow` exists, this repo applies it to itself and adopts the full workflow for its own evolution. | 2026-08-06 |

**Section 6 status: CLOSED. — DESIGN PHASE COMPLETE (6/6).**

## Post-design amendments

| # | Decision | Date |
|---|---|---|
| P23 | **Division of labor (hard rule, Miguel)**: this plugin owns WORKFLOW mechanics only (board, issues, slices, PRs, review orchestration, bindings). Engineering-practice doctrine — TDD guidance, incremental implementation, context engineering, spec/planning, domain conditionals — is ALWAYS invoked from the addy agent-skills set; connections to it are never severed or absorbed. Sole exception: review EXECUTION, replaced by our pipeline per approved P3/P14 (doctrine references may remain). Consequence: the plugin ships NO engineering-doctrine skills — the migrated `tdd` and `review` were removed (develop-task does TDD via agent-skills guidance inline; manual TDD/review runs use addy's `test`/`review` commands). Origin: WP-B migration wrongly rewired/severed six references and carried two doctrine skills; caught by Miguel (learning #1). | 2026-08-06 |
| P24 | **Lenses: machinery ours, doctrine from agent-skills.** Each lens file declares its doctrine source in the addy set (security → security-and-hardening; correctness → code-review-and-quality + test-driven-development; arch → +code-simplification; performance → performance-optimization; docs lenses → documentation-and-adrs; agent-readability → context-engineering). The orchestrator injects the doctrine content into each lens prompt when the set is installed; lens files keep only scope, output contract, evidence rules, and a fallback summary. Addy improves doctrine → our lenses review better for free; we control the contract → nothing breaks. | 2026-08-06 |
| P25 | **Metrics record + central sink (WP-M1 #22, session S1–S6 of 2026-08-07)**: every pipeline run emits one schema-v1 record (spec: plugin `docs/metrics-schema.md`); central sink = monthly-rotated issues (`📊 metrics YYYY-MM`) in THIS repo — an accepted operational constraint (consumers write here; repo rename/privatization breaks every sink). Alternatives rejected: HTTP endpoint now (no external consumers → unjustified infra; documented as the NEXT STEP with trigger "first external consumer without write access"), per-repo-only records (no cross-repo aggregation). **Extends P16**: the bindings contract gains a fixed `Metrics` section (enabled/sinks/anonymize). | 2026-08-07 |
| P26 | **Metrics consent + privacy invariant**: emission is opt-in per consumer via the bindings `Metrics` section, proposed explicitly by init-workflow (Step 8) — never silent telemetry; and records NEVER contain diff/code content (hunks, snippets, claim/evidence text) — file paths and derived areas are the only repo references. The invariant is what makes sinks publishable; downstream WPs (#23 dashboard) depend on it. | 2026-08-07 |
| P27 | **S4b — public dashboard shows real repo names** (Miguel): the WP-M2 (#23) Pages dashboard publishes aggregates with real repo names; exposure of private-repo names + activity volumes accepted. `anonymize` stays RESERVED in bindings for future external consumers. | 2026-08-07 |
| P28 | **Dashboard host = separate public companion repo + cross-repo PAT (WP-M2 #23)**: the source repo is private but GitHub Pages URLs are always public, so the dashboard is hosted in a standing separate public repo `so77id/agentic-workflow-metrics` (front-end + `data/aggregate.json`); the weekly Action pushes only the data. Alternatives rejected: Pages on a private repo (paid), Actions-native artifact (no public URL). Accepted operational + security constraint: a second public surface to maintain, and a cross-repo fine-grained PAT `METRICS_DASHBOARD_TOKEN` (Contents:R/W, single repo) that must be rotated — expiry silently stalls the dashboard (publish is best-effort, so it never fails the run). Same class of standing constraint P25 records for the sink. | 2026-08-10 |
| P29 | **Interpret/compute seam (WP-M3 #24)**: metrics has two layers that NEVER mix. The aggregation Action (WP-M2) is deterministic and LLM-free — it emits numbers. Interpretation is a separate LLM step, the `/metrics-report` skill, the sole writer of committed judgment artifacts (`docs/metrics/reports/<date>.md`); it reads only the committed aggregate/digest and never aggregates, recomputes, or sweeps the sink. Rationale: determinism keeps the numbers auditable and protects the P7 tiering decision from an LLM inventing trends; a sample-size rule in the skill enforces "too early to tell" until the series is large/diverse enough. The report ADVISES only — it proposes candidate learnings and never mutates `learnings.md` (P4 applied to introspection). Alternatives rejected: an LLM inside the aggregation Action; mixing compute + judgment in one step. Consequence: WP-M4 (#25, shadow-model tiering) is built ON this seam. (Propose-never-write is P4; the dated-report location is a convention below the row bar.) | 2026-08-10 |
| P30 | **Multi-tool support via a tool-neutral core + thin per-tool adapters (WP-F #42, design C, step 1 of 2)**: the plugin core (`skills/`, `agents/`, `docs/`, `templates/`) carries no tool-specific mechanics; each tool gets a thin adapter at the repo root (Claude Code: `.claude-plugin/` + marketplace, shipped; Kimi Code CLI: `kimi.plugin.json` + setup docs, WP-G #43). Alternatives rejected: duplicate skill/agent content per tool (diverges immediately — the exact failure that motivated extraction, P1); issue-only documentation of the direction (below this log's precedent bar for cross-module structure). Consequence: onboarding a new tool is a new adapter, not a core fork. | 2026-08-17 |
| P31 | **Bindings resolution order `.agents/` first, legacy `.claude/` fallback (WP-F #42). Amends P16**: skills read `.agents/workflow-bindings.md` first, falling back to `.claude/workflow-bindings.md`; new consumer repos write the `.agents/` path, existing repos keep working unchanged (no migration required). Supersedes P16's "each consumer repo has `.claude/workflow-bindings.md`" as the canonical FIRST-read path while preserving it as the legacy fallback. This repo's own bindings stay at `.claude/` until a later migration (non-goal of #42). | 2026-08-17 |
| P32 | **Plugin-root paths via a `<plugin-root>` placeholder owned by `defaults.md` (WP-F #42 + review fix ARQ-1)**: skills cite `<plugin-root>/docs|templates/…`; `defaults.md` "Plugin-root paths" resolves it per tool (Claude Code `${CLAUDE_PLUGIN_ROOT}`; Kimi `${KIMI_SKILL_DIR}/..`). Alternatives rejected: per-skill inline dual-form (10-site duplication contradicting P17 single-source — caught in review as ARQ-1). Each skill keeps one self-resolving bootstrap anchor at its first placeholder use (review finding AGR-1: the placeholder is otherwise defined only inside the file it points to). **Open risk / hard gate for #43**: Moonshot's Kimi docs document no `KIMI_SKILL_DIR` variable nor out-of-skill-dir references (review finding COR-1); the Kimi branch must be validated on a live Kimi run before WP-G merges. | 2026-08-17 |
| P33 | **Tool-neutral triggers + agent-instruction wording (WP-F #42)**: skill `description` fields drop Claude-only `/slash` trigger forms for natural-language triggers + "explicit invocation"; agent-instruction references generalize `CLAUDE.md` → `CLAUDE.md` (Claude Code) / `AGENTS.md` (Kimi). Slash commands still function in Claude Code (dropping the description mention does not de-register them). | 2026-08-17 |
| P34 | **Tool-neutral sub-agent dispatch in the review pipeline (WP-F #42)**: lenses dispatch as plain parallel sub-agents, no named/persistent teammates; per-tool note kept inline (Claude Code: omit the `name` parameter — named agents become teammates needing terminal panes, L2; Kimi: dispatch each lens by type via the Agent tool). Core review content unchanged (WP-F's non-goal boundary vs. WP-G). | 2026-08-17 |

*(sections 3–6 open)*
