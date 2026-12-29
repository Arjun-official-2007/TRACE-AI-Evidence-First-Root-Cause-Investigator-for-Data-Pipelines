# Approval Package `pkg-7448dbf7862b`

- **Created**: `2026-12-28T09:04:05.792329+00:00`
- **Service**: `pulse_users_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `c2b362e4eca809e0b16cb18016e072d3c055e683bc1dc43231e07585d40f4140`

## Root Cause
An upstream schema migration renamed column user_ref to member_id, causing a KeyError when the transform service expected user_ref in the upstream payload.

## Proposed Actions
1. **Update the pulse_users_transform service configuration and code to expect the renamed column member_id instead of user_ref in the upstream payload.** — An upstream schema migration in pulse_users_ingest renamed column user_ref to member_id, causing a KeyError in pulse_users_transform. *(Evidence: E-004, E-011)*
   - Suggested command (not executed): `Update pulse_users_transform mapping to use member_id`

## Risks
- **[medium]** Modifying the transform service payload mapping incorrectly could lead to further data processing failures or data corruption.

## Impact
- Downstream services: `pulse_users_mart`, `pulse_users_dashboard`

## Validation
- Confirm that the pulse_users_transform service successfully processes incoming records and rows_processed returns to historical levels.

## Rollback
WARNING: confirm this is safe first.
Undo E-011 on pulse_users_ingest: [schema_migration] Renamed column user_ref to member_id

## Cited Evidence
- **E-001** (`signal.json + detection`, `pulse_users_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=pulse_users_transform metric=rows_processed value=0.0 historical_mean=9969.06 deviation_percent=-100.00% severity=critical. message=pulse_users_transform rows_processed dropped to 0
- **E-004** (`logs.jsonl:5`, `pulse_users_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] KeyError: expected column 'user_ref' not found in upstream payload
- **E-010** (`metrics.csv:7`, `pulse_users_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-011** (`changes.json:1`, `pulse_users_ingest`, `2026-12-27T09:40:00+00:00`): [schema_migration] Renamed column user_ref to member_id
