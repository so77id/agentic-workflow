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

## Section 2 — Forma de los agentes (open)

To decide: plugin-shipped agent definitions vs prompts inline in skills; shared
finding format contract; how lenses receive bindings/tools; model/effort per lens.

*(sections 3–6 open)*
