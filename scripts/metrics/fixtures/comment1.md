<!-- review-pipeline-metrics v1 -->
<details><summary>📊 pipeline metrics — agentic-workflow-26-2026-08-07</summary>

```json
{
  "schema": 1,
  "run_id": "agentic-workflow-26-2026-08-07",
  "repo": "so77id/agentic-workflow",
  "gh_login": "so77id",
  "pr": 26,
  "issue": 22,
  "date": "2026-08-07",
  "mode": "docs-only",
  "invocation": "integrated",
  "plugin_version": "0.3.0",
  "session_model": "claude-fable-5",
  "rounds": [
    {
      "round": "B",
      "gate": "n/a",
      "lenses": [
        { "lens": "docs-completeness", "model": "claude-fable-5", "shadow": false, "tokens": 32938, "tool_uses": 12, "duration_ms": 132408, "findings": { "critical": 0, "important": 3, "suggestion": 1, "pattern": 0 } },
        { "lens": "docs-accuracy", "model": "claude-fable-5", "shadow": false, "tokens": 30982, "tool_uses": 13, "duration_ms": 179634, "findings": { "critical": 0, "important": 2, "suggestion": 3, "pattern": 0 } },
        { "lens": "adr-hunter", "model": "claude-fable-5", "shadow": false, "tokens": 26311, "tool_uses": 7, "duration_ms": 106647, "findings": { "critical": 0, "important": 1, "suggestion": 1, "pattern": 0 } },
        { "lens": "agent-readability", "model": "claude-fable-5", "shadow": false, "tokens": 34876, "tool_uses": 10, "duration_ms": 176535, "findings": { "critical": 1, "important": 4, "suggestion": 3, "pattern": 0 } }
      ],
      "dedup": { "raw": 19, "unique": 16, "cross_lens_confirmed": 3 },
      "verifier": { "tokens": 29307, "duration_ms": 225264, "in": 8, "confirmed": 8, "disputed": 0, "deflated": 0 },
      "human": { "act": 15, "defer": 1, "dismiss": 0 },
      "rechecks": { "count": 14, "resolved": 14, "tokens": 52362 }
    }
  ],
  "findings": [
    { "id": "F4", "round": "B", "lens": "agent-readability", "severity": "critical", "file": "plugins/agentic-workflow/skills/review-pipeline/SKILL.md", "area": "skills", "has_evidence": true, "dedup_group": "F4", "cross_lens": [], "verifier_verdict": "confirmed", "verifier_recommendation": "act", "human_decision": "act", "recheck_resolved": true },
    { "id": "F1", "round": "B", "lens": "adr-hunter", "severity": "important", "file": "plugins/agentic-workflow/docs/metrics-schema.md", "area": "docs", "has_evidence": true, "dedup_group": "F1", "cross_lens": ["docs-completeness"], "verifier_verdict": "confirmed", "verifier_recommendation": "act", "human_decision": "act", "recheck_resolved": true },
    { "id": "F2", "round": "B", "lens": "docs-completeness", "severity": "important", "file": "docs/learnings.md", "area": "docs", "has_evidence": true, "dedup_group": "F2", "cross_lens": ["agent-readability"], "verifier_verdict": "confirmed", "verifier_recommendation": "act", "human_decision": "act", "recheck_resolved": true },
    { "id": "F3", "round": "B", "lens": "agent-readability", "severity": "important", "file": "plugins/agentic-workflow/docs/metrics-schema.md", "area": "docs", "has_evidence": true, "dedup_group": "F3", "cross_lens": ["docs-accuracy"], "verifier_verdict": "confirmed", "verifier_recommendation": "act", "human_decision": "act", "recheck_resolved": true },
    { "id": "F5", "round": "B", "lens": "agent-readability", "severity": "important", "file": "plugins/agentic-workflow/skills/review-pipeline/SKILL.md", "area": "skills", "has_evidence": true, "dedup_group": "F5", "cross_lens": [], "verifier_verdict": "confirmed", "verifier_recommendation": "act", "human_decision": "act", "recheck_resolved": true },
    { "id": "F6", "round": "B", "lens": "agent-readability", "severity": "important", "file": "plugins/agentic-workflow/skills/develop-task/SKILL.md", "area": "skills", "has_evidence": true, "dedup_group": "F6", "cross_lens": [], "verifier_verdict": "confirmed", "verifier_recommendation": "act", "human_decision": "act", "recheck_resolved": true },
    { "id": "F7", "round": "B", "lens": "docs-completeness", "severity": "important", "file": "README.md", "area": "docs", "has_evidence": true, "dedup_group": "F7", "cross_lens": [], "verifier_verdict": "confirmed", "verifier_recommendation": "act", "human_decision": "act", "recheck_resolved": true },
    { "id": "F8", "round": "B", "lens": "docs-accuracy", "severity": "important", "file": "plugins/agentic-workflow/docs/metrics-schema.md", "area": "docs", "has_evidence": true, "dedup_group": "F8", "cross_lens": [], "verifier_verdict": "confirmed", "verifier_recommendation": "act", "human_decision": "act", "recheck_resolved": true },
    { "id": "S-a", "round": "B", "lens": "adr-hunter", "severity": "suggestion", "file": "plugins/agentic-workflow/templates/workflow-bindings.template.md", "area": "templates", "has_evidence": true, "dedup_group": "S-a", "cross_lens": [], "human_decision": "act", "recheck_resolved": true },
    { "id": "S-b", "round": "B", "lens": "docs-completeness", "severity": "suggestion", "file": "docs/improvement-backlog.md", "area": "docs", "has_evidence": true, "dedup_group": "S-b", "cross_lens": [], "human_decision": "defer" },
    { "id": "S-c", "round": "B", "lens": "agent-readability", "severity": "suggestion", "file": "plugins/agentic-workflow/docs/metrics-schema.md", "area": "docs", "has_evidence": true, "dedup_group": "S-c", "cross_lens": [], "human_decision": "act", "recheck_resolved": true },
    { "id": "S-d", "round": "B", "lens": "agent-readability", "severity": "suggestion", "file": "plugins/agentic-workflow/docs/metrics-schema.md", "area": "docs", "has_evidence": true, "dedup_group": "S-d", "cross_lens": [], "human_decision": "act", "recheck_resolved": true },
    { "id": "S-e", "round": "B", "lens": "agent-readability", "severity": "suggestion", "file": "plugins/agentic-workflow/docs/metrics-schema.md", "area": "docs", "has_evidence": true, "dedup_group": "S-e", "cross_lens": [], "human_decision": "act", "recheck_resolved": true },
    { "id": "S-f", "round": "B", "lens": "docs-accuracy", "severity": "suggestion", "file": "CHANGELOG.md", "area": "infra", "has_evidence": true, "dedup_group": "S-f", "cross_lens": [], "human_decision": "act", "recheck_resolved": true },
    { "id": "S-g", "round": "B", "lens": "docs-accuracy", "severity": "suggestion", "file": "plugins/agentic-workflow/docs/metrics-schema.md", "area": "docs", "has_evidence": true, "dedup_group": "S-g", "cross_lens": [], "human_decision": "act", "recheck_resolved": true },
    { "id": "S-h", "round": "B", "lens": "docs-accuracy", "severity": "suggestion", "file": "plugins/agentic-workflow/docs/metrics-schema.md", "area": "docs", "has_evidence": true, "dedup_group": "S-h", "cross_lens": [], "human_decision": "act", "recheck_resolved": true }
  ],
  "totals": { "tokens": 206776, "duration_ms": 1004973, "sinks": ["pr-comment", "github-sink"] }
}
```

</details>
