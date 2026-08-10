<!-- review-pipeline-metrics v1 -->
<details><summary>📊 pipeline metrics — DocumentBuddy-250-2026-08-14</summary>

```json
{
  "schema": 1,
  "run_id": "DocumentBuddy-250-2026-08-14",
  "repo": "so77id/DocumentBuddy",
  "gh_login": "so77id",
  "pr": 250,
  "issue": 248,
  "date": "2026-08-14",
  "mode": "full",
  "invocation": "integrated",
  "plugin_version": "0.3.0",
  "session_model": "claude-fable-5",
  "rounds": [
    {
      "round": "A",
      "gate": "pass",
      "lenses": [
        { "lens": "correctness-tests", "model": "claude-fable-5", "shadow": false, "tokens": 41000, "tool_uses": 20, "duration_ms": 200000, "findings": { "critical": 0, "important": 2, "suggestion": 1, "pattern": 1 } },
        { "lens": "arch-simplicity", "model": "claude-fable-5", "shadow": false, "tokens": 28000, "tool_uses": 9, "duration_ms": 120000, "findings": { "critical": 0, "important": 0, "suggestion": 2, "pattern": 0 } },
        { "lens": "security", "model": "claude-fable-5", "shadow": false, "tokens": 30000, "tool_uses": 11, "duration_ms": 140000, "findings": { "critical": 0, "important": 1, "suggestion": 0, "pattern": 0 } }
      ],
      "dedup": { "raw": 7, "unique": 6, "cross_lens_confirmed": 1 },
      "verifier": { "tokens": 20000, "duration_ms": 150000, "in": 3, "confirmed": 2, "disputed": 0, "deflated": 1 },
      "human": { "act": 4, "defer": 1, "dismiss": 1 },
      "rechecks": { "count": 4, "resolved": 4, "tokens": 15000 }
    },
    {
      "round": "B",
      "gate": "n/a",
      "lenses": [
        { "lens": "docs-accuracy", "model": "claude-fable-5", "shadow": false, "tokens": 22000, "tool_uses": 8, "duration_ms": 100000, "findings": { "critical": 0, "important": 1, "suggestion": 0, "pattern": 0 } },
        { "lens": "docs-completeness", "model": "claude-fable-5", "shadow": false, "tokens": 21000, "tool_uses": 7, "duration_ms": 95000, "findings": { "critical": 0, "important": 0, "suggestion": 1, "pattern": 0 } },
        { "lens": "adr-hunter", "model": "claude-fable-5", "shadow": false, "tokens": 18000, "tool_uses": 5, "duration_ms": 80000, "findings": { "critical": 0, "important": 0, "suggestion": 0, "pattern": 0 } },
        { "lens": "agent-readability", "model": "claude-fable-5", "shadow": false, "tokens": 19000, "tool_uses": 6, "duration_ms": 90000, "findings": { "critical": 0, "important": 0, "suggestion": 1, "pattern": 0 } }
      ],
      "dedup": { "raw": 3, "unique": 3, "cross_lens_confirmed": 0 },
      "verifier": { "tokens": 9000, "duration_ms": 60000, "in": 1, "confirmed": 1, "disputed": 0, "deflated": 0 },
      "human": { "act": 3, "defer": 0, "dismiss": 0 },
      "rechecks": { "count": 3, "resolved": 3, "tokens": 8000 }
    }
  ],
  "findings": [
    { "id": "A1", "round": "A", "lens": "correctness-tests", "severity": "important", "file": "src/bot/internal/app/web/handler/docs.go", "area": "web", "has_evidence": true, "dedup_group": "A1", "cross_lens": ["security"], "verifier_verdict": "confirmed", "verifier_recommendation": "act", "human_decision": "act", "recheck_resolved": true },
    { "id": "A2", "round": "A", "lens": "correctness-tests", "severity": "important", "file": "src/bot/internal/infra/storage/store.go", "area": "storage", "has_evidence": true, "dedup_group": "A2", "cross_lens": [], "verifier_verdict": "deflated", "verifier_recommendation": "don't act", "human_decision": "dismiss" },
    { "id": "A3", "round": "A", "lens": "security", "severity": "important", "file": "src/bot/internal/app/web/handler/auth.go", "area": "auth", "has_evidence": true, "dedup_group": "A3", "cross_lens": [], "verifier_verdict": "confirmed", "verifier_recommendation": "act", "human_decision": "act", "recheck_resolved": true },
    { "id": "A4", "round": "A", "lens": "correctness-tests", "severity": "suggestion", "file": "src/bot/internal/app/telegram/router.go", "area": "bot", "has_evidence": true, "dedup_group": "A4", "cross_lens": [], "human_decision": "act", "recheck_resolved": true },
    { "id": "A5", "round": "A", "lens": "arch-simplicity", "severity": "suggestion", "file": "src/bot/internal/infra/consalud/client.go", "area": "scraper", "has_evidence": false, "dedup_group": "A5", "cross_lens": [], "human_decision": "defer" },
    { "id": "A6", "round": "A", "lens": "correctness-tests", "severity": "pattern", "file": "src/bot/internal/architecture_test.go", "area": "infra", "has_evidence": true, "dedup_group": "A6", "cross_lens": [], "human_decision": "act", "recheck_resolved": true },
    { "id": "B1", "round": "B", "lens": "docs-accuracy", "severity": "important", "file": "docs/testing-strategy.md", "area": "agentic", "has_evidence": true, "dedup_group": "B1", "cross_lens": [], "verifier_verdict": "confirmed", "verifier_recommendation": "act", "human_decision": "act", "recheck_resolved": true },
    { "id": "B2", "round": "B", "lens": "docs-completeness", "severity": "suggestion", "file": "README.md", "area": "agentic", "has_evidence": true, "dedup_group": "B2", "cross_lens": [], "human_decision": "act", "recheck_resolved": true },
    { "id": "B3", "round": "B", "lens": "agent-readability", "severity": "suggestion", "file": "CLAUDE.md", "area": "agentic", "has_evidence": true, "dedup_group": "B3", "cross_lens": [], "human_decision": "act", "recheck_resolved": true }
  ],
  "totals": { "tokens": 251000, "duration_ms": 1358000, "sinks": ["pr-comment", "github-sink"] }
}
```

</details>
