# Approval Package `pkg-1b2c88bc4ca5`

- **Created**: `2026-12-28T08:53:55.343662+00:00`
- **Service**: `cobalt_ledger_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `6c3ef4de86801e4d82ebefbf95d95fa5e734b8551e7248154a43069c0ca00e7e`

## Root Cause
The external upstream API api.cobalt-ledger.internal returned HTTP 429 Too Many Requests, causing the ingest service to produce 0 rows and the transform job to drop rows_processed to 0.

## Proposed Actions
1. **Coordinate with the owner of api.cobalt-ledger.internal or adjust the request rate for cobalt_ledger_ingest to mitigate HTTP 429 Too Many Requests.** — The cobalt_ledger_ingest service is encountering rate limits from the external upstream API api.cobalt-ledger.internal, causing the ingest to produce 0 rows. *(Evidence: E-003, E-005)*

## Risks
- **[low]** Adjusting rate limits or request frequency on the upstream API might require coordination with external teams.

## Impact
- Downstream services: `cobalt_ledger_mart`, `cobalt_ledger_dashboard`

## Validation
- Verify that cobalt_ledger_ingest successfully receives non-error responses from api.cobalt-ledger.internal.
- Confirm that cobalt_ledger_transform rows_processed returns to normal historical mean levels.

## Rollback
No safe rollback known

## Cited Evidence
- **E-001** (`signal.json + detection`, `cobalt_ledger_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=cobalt_ledger_transform metric=rows_processed value=0.0 historical_mean=9970.09 deviation_percent=-100.00% severity=critical. message=cobalt_ledger_transform rows_processed dropped to 0
- **E-003** (`logs.jsonl:4`, `cobalt_ledger_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] HTTP 429 Too Many Requests from api.cobalt-ledger.internal
- **E-005** (`logs.jsonl:6`, `cobalt_ledger_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Upstream ingest produced 0 rows due to external API rate limit
- **E-011** (`metrics.csv:7`, `cobalt_ledger_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
