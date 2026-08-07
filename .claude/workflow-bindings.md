# Workflow Bindings — so77id/agentic-workflow

> Machine-readable contract for the `agentic-workflow` plugin. Every plugin skill
> reads this file as its FIRST step. Fixed sections — do not rename headings.
> Generated/updated by the `init-workflow` skill; hand-editing is fine as long as
> the structure is preserved. Global rules live in the plugin
> (`docs/defaults.md`); this file holds only what is specific to this repo, plus
> explicit overrides.

## Repo

```
Owner/Repo:     so77id/agentic-workflow
Repo node ID:   R_kgDOTvPD3A
Default branch: main
```

## Project board

```
Project number:   4
Project ID:       PVT_kwHOAD5lg84BfiAh
Status field ID:  PVTSSF_lAHOAD5lg84BfiAhzhZ0QrI
  Backlog     → c2469e27
  Ready       → a37e9d8b
  In Progress → 007baa2a
  Review      → cf5acfd3
  Done        → fa7215f9
```

Fetch with:

```bash
gh api graphql -f query='query { user(login: "so77id") { projectV2(number: 4) {
  id field(name: "Status") { ... on ProjectV2SingleSelectField { id options { id name } } } } } }'
```

## Discussions

```
Ideas category ID: DIC_kwDOTvPD3M4DCxlf
```

```bash
gh api graphql -f query='query { repository(owner: "so77id", name: "agentic-workflow") {
  discussionCategories(first: 10) { nodes { id name } } } }'
```

## Labels

`type:*` values are global (see plugin defaults). `area:*` values are per-repo:

```
area:skills      # Workflow skills (plugins/agentic-workflow/skills)
area:agents      # Review lenses and verifier (plugins/agentic-workflow/agents)
area:docs        # Docs, learnings, design docs
area:templates   # Plugin templates
area:infra       # Plugin manifest / marketplace / repo infra
```

## Testing

```
Protocols document: (none — markdown-only repo; no per-commit/pre-PR protocols defined yet)
```

The document must define, per app/language, the **per-commit** and **pre-PR**
protocols (two-protocol rule). The mechanical gate of the review pipeline runs
the pre-PR protocol of every app touched by the diff.

## Review answer keys

Paths the review lenses use as ground truth in this repo:

```
Documentation standard: (none — lens degrades gracefully)
Code style docs:        (none — lens degrades gracefully)
ADR directory:          docs/design/  # design docs; no formal ADR dir yet
ADR criteria:           (none — plugin defaults.md criteria apply)
Agent instructions:     (none — no CLAUDE.md yet)
```

## Tool registry

Repo-specific tools the review lenses run and fold into findings. Empty is valid.

```
(empty)
```

## Metrics

```
enabled: true
sinks:
  - pr-comment
  - github-sink: so77id/agentic-workflow
anonymize: false
```

## Overrides

Optional deviations from plugin defaults (empty is the norm). Examples:
disabled lenses, extra PR-template checklist items, per-lens model overrides
(future), alternate branch naming.

```
(none)
```
