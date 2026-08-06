# Improvement Backlog

Everything this project intends to absorb, improve, or build — documented at
extraction time (2026-08-06) so nothing lives only in conversation memory. Items
graduate into GitHub issues when the design (see `docs/design/`) closes the
relevant section.

## Extraction & parameterization

- [ ] **Process vs bindings config**: define the consumer config file format
      (board/project IDs, labels, branch/commit conventions, per-app testing
      protocols, tool registry). Today those constants are HARDCODED inside
      `refine-idea`/`develop-task`/`groom-backlog`/`capture-idea` in each repo.
- [ ] **Migrate the 6 skills** (capture-idea, refine-idea, groom-backlog,
      develop-task, review, tdd) from Nalanda's adapted versions (most current)
      into the plugin, genericized against the bindings config.
- [ ] **Plugin + marketplace skeleton**: plugin.json (semver), marketplace.json,
      release flow (version bump = propagation), auto-update guidance for
      consumer repos.
- [ ] **Dogfooding**: this repo adopts its own plugin/workflow once v0 exists.

## Review pipeline (active design — see design doc)

- [ ] Type A code-review panel (4 lenses) replacing single-agent Tier 2.
- [ ] Type B documentation-review panel (4 lenses) replacing "mentally invoke
      documentation-and-adrs" in develop-task Tier 4.1.
- [ ] Type C adversarial verifier as ADVISOR (final table: recommendation + why;
      human decides — never a silent filter).
- [ ] Extensible per-repo tool registry consumed by lenses (race detectors,
      memory analyzers, extra linters...). Zero-tools default must work.
- [ ] First full dogfood: run the complete pipeline on Nalanda PR #67.

## Later / captured ideas

- [ ] **Independent PR reviewer** (Miguel, 2026-08-06): a separate review process —
      an agent with REPO context only (standards, ADRs, conventions), zero
      involvement in the development or fixes, that runs against an open PR and
      **comments directly on the PR in GitHub** (potentially with blocking
      status), so the human sees it in the PR UI and decides whether to loop back
      into corrections. Complements the in-development pipeline: this one audits
      from outside. Next step for this repo after the pipeline v0.
- [ ] **Periodic repo audit**: run the review pipeline over main (not a diff) as a scheduled health check — future use case of /review-pipeline.
- [ ] **Type D spec review**: panel reviewing refine-idea output (verifiable ACs,
      well-cut slices, self-contained body) before an issue enters Backlog.
- [ ] **Per-language protocol packs**: reusable per-commit/pre-PR protocol
      templates (TS/Vitest, Go, ...) consumers instantiate (born from Nalanda's
      two-protocol rule in `testing-strategy.md`).
- [ ] **Learnings log**: each dogfood/real run feeds a documented learning back
      into the skills (pattern proven by Nalanda's create-class skill idea).
- [ ] **Upstream sync**: periodically review addyosmani/agent-skills updates for
      ideas worth absorbing (that set stays as generic guidance; this plugin is
      the executable process).
- [ ] Evaluate extracting DocumentBuddy-only conveniences (e.g., stub-mode parity
      checklist) as optional binding-driven PR-template sections.

## Consumer migrations

- [ ] Nalanda: replace `.claude/skills/*` with the plugin + write its bindings
      config; keep repo-specific agents (`test-analyzer`) local.
- [ ] DocumentBuddy: same, replacing its older skill generation.
