# Metrics aggregation — runbook (WP-M2 #23)

Weekly deterministic pipeline: sink → aggregate → digest → alerts → dashboard.
No LLM anywhere in this path (division of labor, S3): Actions compute numbers;
interpretation is WP-M3 (#24).

## Moving parts

| Piece | Where | What |
|---|---|---|
| Sink | monthly issues `📊 metrics YYYY-MM` in this repo | one comment per pipeline run (schema: plugin `docs/metrics-schema.md`) |
| Action | `.github/workflows/metrics-aggregate.yml` | Mondays 09:00 UTC + manual `workflow_dispatch` |
| Scripts | `scripts/metrics/{aggregate,digest,alerts}.py` | stdlib-only; unit tests gate the run (`python3 -m unittest discover scripts/metrics`) |
| Outputs | `docs/metrics/aggregate.json` + `latest.md` | committed only on change |
| Alerts | `metrics/alerts.yaml` → rolling issue `alert: metrics` | breaches comment mentioning @so77id; never fail the run |
| Dashboard | [so77id/agentic-workflow-metrics](https://github.com/so77id/agentic-workflow-metrics) → [Pages](https://so77id.github.io/agentic-workflow-metrics/) | public, real repo names (S4b/P27); `data/aggregate.json` pushed by the Action |

## One-time setup (manual)

The dashboard push needs a secret this repo's `GITHUB_TOKEN` cannot provide
(cross-repo write):

1. Create a **fine-grained PAT**: repo `so77id/agentic-workflow-metrics` only,
   permission `Contents: Read and write`, long expiry.
2. Save it as the Action secret **`METRICS_DASHBOARD_TOKEN`** in
   `so77id/agentic-workflow` (Settings → Secrets → Actions).

Until it exists the publish step warns and skips — everything else still runs.

## Tuning alert thresholds

Edit `metrics/alerts.yaml` (flat yaml subset — scalars + one-level lists).
Current rules start permissive on purpose; tighten as the series grows:

- `lens_precision_min` / `lens_precision_min_reported` — raise the floor once
  lenses have tens of findings; the min-reported guard avoids small-sample noise.
- `cost_per_run_max_tokens` — calibrate against the tokens-per-run chart.
- `silent_consumer_days` / `expected_consumers` — consumers that never emitted
  alert immediately ("since never"): that is deliberate adoption pressure.
- `version_behind_releases` — release order comes from CHANGELOG headings.

## Troubleshooting

- **`skipped_comments` > 0 in the aggregate** — someone posted an unparseable
  marker comment; find it in the monthly issue and fix/delete it.
- **Dashboard stale** — check the publish step log; usually the missing/expired
  `METRICS_DASHBOARD_TOKEN`.
- **Force a refresh now** — Actions → metrics-aggregate → Run workflow.
- **Silent-consumer alert firing weekly** — that consumer's pipeline runs are
  not emitting; check its bindings `Metrics` section and plugin version.
