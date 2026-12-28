# Approval Package `pkg-0a5a7f3f41f3`

- **Created**: `2026-12-28T08:31:09.223768+00:00`
- **Service**: `atlas_events_transform`
- **Severity**: `critical`
- **Confidence**: `medium`
- **SHA-256**: `0cdd92ca3567a9114648dbdd776d753e6159055be428e4a942ce9411939eb294`

## Root Cause
The schema migration renamed column "account_id" to "customer_uid", causing the transform job to raise a KeyError and process zero rows.

## Proposed Actions
1. **Update the atlas_events_transform job configuration to reference the new column name 'customer_uid' instead of 'account_id' when extracting data from the upstream payload.** — The recent schema migration renamed 'account_id' to 'customer_uid', causing a KeyError in the transform job which now processes zero rows. *(Evidence: E-012, E-005)*
   - Suggested command (not executed): `In the atlas_events_transform service, modify the column mapping or query to use 'customer_uid' in place of 'account_id', then redeploy the job.`

## Risks
- **[medium]** If other downstream components still expect the 'account_id' field, changing the transform job may cause data mismatches.

## Impact
- Downstream services: `atlas_events_mart`, `atlas_events_dashboard`

## Validation
- Confirm that the atlas_events_transform logs no longer show KeyError for missing 'account_id'.
- Verify that the rows_processed metric for atlas_events_transform returns to a value near its historical mean.
- Check that the alert for rows_processed dropping to 0 is cleared.

## Rollback
WARNING: confirm this is safe first.
Undo E-012 on atlas_events_ingest: [schema_migration] Renamed column account_id to customer_uid

## Cited Evidence
- **E-001** (`signal.json + detection`, `atlas_events_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_events_transform metric=rows_processed value=0.0 historical_mean=10121.11 deviation_percent=-100.00% severity=critical. message=atlas_events_transform rows_processed dropped to 0
- **E-005** (`logs.jsonl:5`, `atlas_events_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] KeyError: expected column 'account_id' not found in upstream payload
- **E-011** (`metrics.csv:7`, `atlas_events_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-012** (`changes.json:1`, `atlas_events_ingest`, `2026-12-27T09:40:00+00:00`): [schema_migration] Renamed column account_id to customer_uid
