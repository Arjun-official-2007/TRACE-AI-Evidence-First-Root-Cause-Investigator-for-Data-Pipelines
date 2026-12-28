# Approval Package `pkg-a4ca41e7bdf7`

- **Created**: `2026-12-28T04:34:43.597812+00:00`
- **Service**: `crm_sync`
- **Severity**: `high`
- **Confidence**: `high`
- **SHA-256**: `4801c5d029336de797b53808e0a4a778734ec45931cecb4125ec9e9645dc8fda`

## Root Cause
A concurrency configuration change increased worker concurrency, spiking request rates and triggering rate limiting (HTTP 429) from the partner API, leading to a partial batch ingestion of 180 rows.

## Proposed Actions
1. **Decrease worker_concurrency for partner_api_gateway back to its previous setting of 2 as recorded in the config change.** — The increased concurrency configuration change from 2 to 20 caused request rates to spike to 960 req/min, triggering HTTP 429 errors from the partner API and failing the crm_sync batch ingestion. *(Evidence: E-014, E-003, E-004, E-005)*
   - Suggested command (not executed): `Update worker_concurrency to 2 for partner_api_gateway`

## Risks
- **[low]** Reverting worker concurrency may slow down the ongoing backfill process.

## Impact
- Downstream services: `analytics_rollup`

## Validation
- Verify that the request rate on partner_api_gateway drops below the rate limit threshold.
- Confirm that partner_api_gateway no longer returns HTTP 429 errors.
- Check that crm_sync successfully resumes full batch ingests.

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
