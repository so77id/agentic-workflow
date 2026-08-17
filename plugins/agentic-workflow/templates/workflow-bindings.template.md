# Workflow Bindings — <OWNER>/<REPO>

> Machine-readable contract for the `agentic-workflow` plugin. Every plugin skill
> reads this file as its FIRST step. Fixed sections — do not rename headings.
> Generated/updated by the `init-workflow` skill; hand-editing is fine as long as
> the structure is preserved. Global rules live in the plugin
> (`docs/defaults.md`); this file holds only what is specific to this repo, plus
> explicit overrides.

## Repo

```
Owner/Repo:     <OWNER>/<REPO>
Repo node ID:   <R_...>            # gh repo view <OWNER>/<REPO> --json id -q .id
Default branch: main
```

## Project board

```
Project number:   <N>              # gh project list --owner <OWNER>
Project ID:       <PVT_...>
Status field ID:  <PVTSSF_...>
  Backlog     → <option-id>
  Ready       → <option-id>
  In Progress → <option-id>
  Review      → <option-id>
  Done        → <option-id>
```

Fetch with:

```bash
gh api graphql -f query='query { user(login: "<OWNER>") { projectV2(number: <N>) {
  id field(name: "Status") { ... on ProjectV2SingleSelectField { id options { id name } } } } } }'
```

## Discussions

```
Ideas category ID: <DIC_...>       # requires Discussions enabled; category "💡 Ideas"
```

```bash
gh api graphql -f query='query { repository(owner: "<OWNER>", name: "<REPO>") {
  discussionCategories(first: 10) { nodes { id name } } } }'
```

## Labels

`type:*` values are global (see plugin defaults). `area:*` values are per-repo:

```
area:<value>    # <what it covers>
area:<value>    # ...
```

## Testing

```
Protocols document: <path>         # e.g., docs/standards/testing-strategy.md
```

The document must define, per app/language, the **per-commit** and **pre-PR**
protocols (two-protocol rule). The mechanical gate of the review pipeline runs
the pre-PR protocol of every app touched by the diff.

## Review answer keys

Paths the review lenses use as ground truth in this repo:

```
Documentation standard: <path>     # completeness lens (where each knowledge lives)
Code style docs:        <path(s)>  # arch&simplicity lens
ADR directory:          <path>     # adr-hunter lens
ADR criteria:           <path>     # what deserves an ADR in this repo
Agent instructions:     <root + app instruction files — CLAUDE.md in Claude Code, AGENTS.md in Kimi>  # agent-readability lens
```

## Tool registry

Repo-specific tools the review lenses run and fold into findings. Empty is valid.

```
- lens: <correctness-tests|arch-simplicity|security|performance|completeness|accuracy|adr-hunter|agent-readability>
  name: <tool-name>
  cmd:  <exact command, read-only/verification only>
  when: <mechanical condition, e.g. "diff touches *.go">
```

## Metrics

Pipeline metrics emission (schema + sink contract:
plugin `docs/metrics-schema.md`). Consent is per repo — say no by setting
`enabled: false`.

```
enabled: true
sinks:
  - pr-comment                          # always local truth, on the reviewed PR
  - github-sink: so77id/agentic-workflow  # central monthly issue; remove if this repo shouldn't write there
anonymize: false                        # RESERVED (unimplemented): true → treat as enabled: false
```

## Overrides

Optional deviations from plugin defaults (empty is the norm). Examples:
disabled lenses, extra PR-template checklist items, per-lens model overrides
(future), alternate branch naming.

```
(none)
```
