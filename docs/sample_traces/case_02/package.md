# Approval Package `pkg-4c7ee7ed8969`

- **Created**: `2026-12-28T02:55:47.312068+00:00`
- **Service**: `crm_sync`
- **Severity**: `high`
- **Confidence**: `medium`
- **SHA-256**: `d27c24135204b6bee0f726089f3274b3bf57f0c8fe67b9cd1df64328dae90a23`

## Root Cause
Increased worker_concurrency caused a request rate spike that triggered partner API rate limiting, resulting in only 180 rows being ingested

## Proposed Actions
1. **Revert worker_concurrency for partner_api_gateway back to 2 (original value) to stop request rate spike.** — The increased concurrency (20) caused request rate to jump to 960 req/min, triggering partner API rate limiting (429) and resulting in only 180 rows ingested. *(Evidence: E-014)*
   - Suggested command (not executed): `Update the partner_api_gateway configuration (e.g., in config.yaml) setting worker_concurrency: 2 and redeploy/reload the service.`

## Risks
- **[low]** Backfill may take longer to complete due to lower concurrency.
- **[medium]** If concurrency is set too low, the system might not keep up with data volume, potentially causing backlog.
- **[medium]** Values not found in evidence, confirm before use: 5, 10, 500

## Impact
- Downstream services: `analytics_rollup`

## Validation
- Confirm that request rate reported by partner_api_gateway drops below 500 req/min within 5 minutes after config change.
- Verify that no HTTP 429 errors appear in partner_api_gateway logs for the next hour.
- Check that crm_sync rows_ingested metric returns to within 10% of historical mean (≈5000 rows) for the next backfill run.

## Rollback
Re-apply the previous configuration setting worker_concurrency: 20 for partner_api_gateway if the reduced concurrency causes unacceptable processing delays.

## Cited Evidence
- **E-001** (`signal.json + detection`, `crm_sync`, `2026-12-23T14:30:00+00:00`): Alert detected at time=2026-12-23T14:30:00+00:00 service=crm_sync metric=rows_ingested value=180.0 historical_mean=5025.00 deviation_percent=-96.42% severity=high. message=crm_sync row count dropped sharply
- **E-003** (`logs.jsonl:3`, `partner_api_gateway`, `2026-12-23T14:20:00+00:00`): [WARN] Request rate spiked to 960 req/min after concurrency config change
- **E-004** (`logs.jsonl:4`, `partner_api_gateway`, `2026-12-23T14:22:10+00:00`): [ERROR] Partner API returned HTTP 429 Too Many Requests (Retry-After: 300s)
- **E-005** (`logs.jsonl:5`, `crm_sync`, `2026-12-23T14:25:00+00:00`): [ERROR] Upstream partner_api_gateway failed with HTTP 429; aborting remaining pages
- **E-006** (`logs.jsonl:6`, `crm_sync`, `2026-12-23T14:28:00+00:00`): [WARN] Partial batch committed: only 180 rows ingested
- **E-014** (`changes.json:2`, `partner_api_gateway`, `2026-12-23T14:17:00+00:00`): [config_change] Increased worker_concurrency from 2 to 20 for backfill
