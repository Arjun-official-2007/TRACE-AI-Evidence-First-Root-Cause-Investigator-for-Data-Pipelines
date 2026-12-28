# Approval Package `pkg-ed72a4cef8a0`

- **Created**: `2026-12-28T08:34:51.862510+00:00`
- **Service**: `atlas_sessions_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `b311252acc58173f4cc063302d53f7141095d2846e65366658df6042c0a71337`

## Root Cause
The upstream connector token was rotated, causing an expired OAuth token error (401 Unauthorized) during ingestion, which prevented data from being ingested and led to 0 rows processed in the transform job.

## Proposed Actions
1. **Update the service account token configuration in atlas_sessions_ingest to match the newly rotated upstream connector token.** — The upstream connector token was rotated, causing an expired OAuth token error (401 Unauthorized) during ingestion. *(Evidence: E-004, E-012)*
   - Suggested command (not executed): `Update service account token configuration for atlas_sessions_ingest`

## Risks
- **[medium]** Updating the token incorrectly could cause continued 401 Unauthorized errors during ingestion.

## Impact
- Downstream services: `atlas_sessions_mart`, `atlas_sessions_dashboard`

## Validation
- Verify that atlas_sessions_ingest logs no longer report 401 Unauthorized errors.
- Verify that rows_processed for atlas_sessions_transform returns to historical levels.

## Rollback
WARNING: confirm this is safe first.
Undo E-012 on atlas_sessions_ingest: [secret_rotation] Rotated service account token for upstream connector

## Cited Evidence
- **E-001** (`signal.json + detection`, `atlas_sessions_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_sessions_transform metric=rows_processed value=0.0 historical_mean=9946.27 deviation_percent=-100.00% severity=critical. message=atlas_sessions_transform rows_processed dropped to 0
- **E-003** (`logs.jsonl:2`, `atlas_sessions_transform`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for atlas_sessions_transform batch=1001
- **E-004** (`logs.jsonl:4`, `atlas_sessions_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] 401 Unauthorized: expired OAuth token
- **E-005** (`logs.jsonl:5`, `atlas_sessions_transform`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for atlas_sessions_transform batch=1003
- **E-011** (`metrics.csv:7`, `atlas_sessions_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-012** (`changes.json:1`, `atlas_sessions_ingest`, `2026-12-27T09:40:00+00:00`): [secret_rotation] Rotated service account token for upstream connector
