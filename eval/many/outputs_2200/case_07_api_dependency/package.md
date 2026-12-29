# Approval Package `pkg-51437c5c6b54`

- **Created**: `2026-12-28T09:10:42.664925+00:00`
- **Service**: `meridian_ledger_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `de7fe068ffeb57c769efcf27054e5ab1ca1c8c40e63bdcebe4bee1debfa84077`

## Root Cause
The external upstream API api.meridian-ledger.internal returned HTTP 429 Too Many Requests, causing the upstream ingest service to produce 0 rows, which subsequently led to meridian_ledger_transform processing 0 rows.

## Proposed Actions
1. **Check and resolve the external API rate limit issue for api.meridian-ledger.internal affecting the meridian_ledger_ingest service.** — The external upstream API api.meridian-ledger.internal returned HTTP 429 Too Many Requests, causing the service to produce 0 rows. *(Evidence: E-004, E-006)*
   - Suggested command (not executed): `Check status and rate limit headers for api.meridian-ledger.internal on meridian_ledger_ingest.`

## Risks
- **[low]** Waiting for the rate limit to reset may delay downstream data processing.

## Impact
- Downstream services: `meridian_ledger_mart`, `meridian_ledger_dashboard`

## Validation
- Verify that the meridian_ledger_ingest service no longer logs HTTP 429 errors.
- Confirm that meridian_ledger_transform rows_processed returns to historical levels.

## Rollback
No safe rollback known

## Cited Evidence
- **E-001** (`signal.json + detection`, `meridian_ledger_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=meridian_ledger_transform metric=rows_processed value=0.0 historical_mean=9991.83 deviation_percent=-100.00% severity=critical. message=meridian_ledger_transform rows_processed dropped to 0
- **E-004** (`logs.jsonl:4`, `meridian_ledger_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] HTTP 429 Too Many Requests from api.meridian-ledger.internal
- **E-006** (`logs.jsonl:6`, `meridian_ledger_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Upstream ingest produced 0 rows due to external API rate limit
- **E-012** (`metrics.csv:7`, `meridian_ledger_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
