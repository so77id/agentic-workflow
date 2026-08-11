# Improvement Backlog

Everything this project intends to absorb, improve, or build — documented at
extraction time (2026-08-06) so nothing lives only in conversation memory. Items
graduate into GitHub issues when the design (see `docs/design/`) closes the
relevant section.

## Extraction & parameterization (v0 — DONE)

- [x] **Process vs bindings config** — `workflow-bindings.template.md` +
      `defaults.md` + `init-workflow` (WP-A #1).
- [x] **Migrate the skills** genericized against bindings (WP-B #2). Note: the
      `review`/`tdd` doctrine skills were deliberately NOT carried — P23
      division of labor (learning L1).
- [x] **Plugin + marketplace skeleton** with release flow — P19 lived through
      0.1.1/0.2.0/0.2.1; consumers declare `autoUpdate: true` so bumps
      propagate on startup.
- [x] **Dogfooding** — this repo runs its own workflow (self-bootstrap P22,
      bindings committed in #13); the pipeline reviewed both consumer
      migrations.

## Review pipeline (v0 — DONE, WP-C #3)

- [x] Type A code-review panel (4 lenses, performance conditional).
- [x] Type B documentation-review panel (4 lenses).
- [x] Type C adversarial verifier as ADVISOR (P4 vindicated twice: deflated a
      critical in L2, found root cause + systemic spread in L3).
- [x] Extensible per-repo tool registry (zero-tools default works — both
      consumers run empty registries today).
- [x] First full dogfood: Nalanda PR #67 (learning L2); second: DocumentBuddy
      PR #247 (learning L3).

## Later / captured ideas

- [ ] **Independent PR reviewer** (Miguel, 2026-08-06): a separate review process —
      an agent with REPO context only (standards, ADRs, conventions), zero
      involvement in the development or fixes, that runs against an open PR and
      **comments directly on the PR in GitHub** (potentially with blocking
      status), so the human sees it in the PR UI and decides whether to loop back
      into corrections. Complements the in-development pipeline: this one audits
      from outside. **Next step for this repo after the pipeline v0.**
- [ ] **Periodic repo audit**: run the review pipeline over main (not a diff) as a scheduled health check — future use case of /review-pipeline.
- [ ] **Type D spec review**: panel reviewing refine-idea output (verifiable ACs,
      well-cut slices, self-contained body) before an issue enters Backlog.
- [ ] **Per-language protocol packs**: reusable per-commit/pre-PR protocol
      templates (TS/Vitest, Go, ...) consumers instantiate (born from Nalanda's
      two-protocol rule in `testing-strategy.md`).
- [x] **Learnings log**: established as `docs/learnings.md` (L1–L3); every
      dogfood/real run feeds it, and entries have already changed the plugin
      (P23, spawn note, init-workflow's plugin-enablement step — Step 10 since 0.3.0).
- [ ] **Upstream sync**: periodically review addyosmani/agent-skills updates for
      ideas worth absorbing (that set stays as generic guidance; this plugin is
      the executable process).
- [ ] Evaluate extracting DocumentBuddy-only conveniences (e.g., stub-mode parity
      checklist) as optional binding-driven PR-template sections. (Interim: they
      live as Overrides in DocumentBuddy's bindings.)
- [ ] **Metrics series — in flight** (#22 ✓ → #23 ✓ aggregation/alerts/dashboard
      → #24 ✓ interpretation (`/metrics-report`) ∥ #25 shadow mode; follow-ups
      #30 authenticated-author attribution, #33 ✓ record self-consistency check):
      every pipeline run emits a schema-v1 record (P25–P29); weekly Action +
      public dashboard live; the series exists to resolve P7 with data.
- [ ] **Model tiering** (design P7): lenses on a mid-tier model, verifier on the
      strong one — revisit when cost data from real runs exists.
- [ ] **Version pinning decision**: consumers run the plugin unpinned (recorded
      as a negative in DocumentBuddy ADR-026); revisit if an unpinned release
      ever bites.

## Consumer migrations (DONE)

- [x] Nalanda (nalanda#62, PR nalanda#67 + #68). Outcome correction: the
      admission rule deleted `test-analyzer` too — nothing repo-local survived
      except bindings, settings, hooks (learning L2).
- [x] DocumentBuddy (DocumentBuddy#246, PR DocumentBuddy#247), closing WP-E #5
      and the v0 milestone (learning L3: agent-skills declaration).
