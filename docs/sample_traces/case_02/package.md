# Approval Package `pkg-accff744e58b`

- **Created**: `2026-12-29T03:04:02.231509+00:00`
- **Service**: `crm_sync`
- **Severity**: `high`
- **Confidence**: `medium`
- **SHA-256**: `89c1daf60de6cb0d505f11a59f8d6474ec029cde6298c0952b5fc12bfcf75497`

## Root Cause
Increased worker_concurrency on partner_api_gateway caused a request rate spike, triggering partner API rate limiting (HTTP 429) and leading to crm_sync aborting and ingesting only 180 rows.

## Proposed Actions
1. **Revert worker_concurrency for partner_api_gateway back to 2 (original value) to reduce request rate.** — The increased concurrency from 2 to 20 caused request rate to spike to 960 req/min, triggering partner API rate limiting (HTTP 429) and aborting crm_sync. *(Evidence: E-014)*
   - Suggested command (not executed): `Update the partner_api_gateway configuration (e.g., in config.yaml) setting worker_concurrency: 2 and reload/restart the service.`

## Risks
- **[low]** Backfill throughput will be lower, extending total processing time.
- **[low]** If concurrency is set too low, downstream pipelines may experience slight delays.
- **[medium]** Values not found in evidence, confirm before use: 500

## Impact
- Downstream services: `analytics_rollup`

## Validation
- Monitor partner_api_gateway request rate; it should drop below the partner API limit (e.g., < 500 req/min).
- Confirm no HTTP 429 errors appear in partner_api_gateway logs after the change.
- Run crm_sync backfill and verify rows_ingested matches the expected full batch (>180).

## Rollback
WARNING: confirm this is safe first.
Undo E-014 on partner_api_gateway: [config_change] Increased worker_concurrency from 2 to 20 for backfill

## Cited Evidence
- **E-003** (`logs.jsonl:3`, `partner_api_gateway`, `2026-12-23T14:20:00+00:00`): [WARN] Request rate spiked to 960 req/min after concurrency config change
- **E-004** (`logs.jsonl:4`, `partner_api_gateway`, `2026-12-23T14:22:10+00:00`): [ERROR] Partner API returned HTTP 429 Too Many Requests (Retry-After: 300s)
- **E-005** (`logs.jsonl:5`, `crm_sync`, `2026-12-23T14:25:00+00:00`): [ERROR] Upstream partner_api_gateway failed with HTTP 429; aborting remaining pages
- **E-006** (`logs.jsonl:6`, `crm_sync`, `2026-12-23T14:28:00+00:00`): [WARN] Partial batch committed: only 180 rows ingested
- **E-012** (`metrics.csv:7`, `partner_api_gateway`, `2026-12-23T14:20:00+00:00`): requests_per_min=960
- **E-013** (`metrics.csv:8`, `crm_sync`, `2026-12-23T14:30:00+00:00`): rows_ingested=180
- **E-014** (`changes.json:2`, `partner_api_gateway`, `2026-12-23T14:17:00+00:00`): [config_change] Increased worker_concurrency from 2 to 20 for backfill
