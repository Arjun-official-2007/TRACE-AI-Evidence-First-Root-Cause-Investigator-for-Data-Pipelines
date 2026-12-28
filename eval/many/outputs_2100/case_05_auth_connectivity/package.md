# Approval Package `pkg-d5a5d8f275f8`

- **Created**: `2026-12-28T08:51:20.530027+00:00`
- **Service**: `pulse_inventory_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `43893feb13337110594428394e5dc845002d218b313cfdb548063181440e1062`

## Root Cause
An expired OAuth token caused the upstream pulse_inventory_ingest service to return a 401 Unauthorized error following a secret rotation, preventing data flow to pulse_inventory_transform.

## Proposed Actions
1. **Refresh or update the expired OAuth token for the pulse_inventory_ingest service following the recent secret rotation.** — The service encountered a 401 Unauthorized error due to an expired OAuth token after a secret rotation. *(Evidence: E-004, E-012)*
   - Suggested command (not executed): `Update the OAuth credentials configuration for pulse_inventory_ingest`

## Risks
- **[medium]** Updating credentials incorrectly could cause prolonged authentication failures.

## Impact
- Downstream services: `pulse_inventory_mart`, `pulse_inventory_dashboard`

## Validation
- Verify that the 401 Unauthorized errors in pulse_inventory_ingest have ceased
- Confirm that the rows_processed metric for pulse_inventory_transform returns to historical levels

## Rollback
WARNING: confirm this is safe first.
Undo E-012 on pulse_inventory_ingest: [secret_rotation] Rotated service account token for upstream connector

## Cited Evidence
- **E-001** (`signal.json + detection`, `pulse_inventory_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=pulse_inventory_transform metric=rows_processed value=0.0 historical_mean=10164.50 deviation_percent=-100.00% severity=critical. message=pulse_inventory_transform rows_processed dropped to 0
- **E-004** (`logs.jsonl:4`, `pulse_inventory_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] 401 Unauthorized: expired OAuth token
- **E-011** (`metrics.csv:7`, `pulse_inventory_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-012** (`changes.json:1`, `pulse_inventory_ingest`, `2026-12-27T09:40:00+00:00`): [secret_rotation] Rotated service account token for upstream connector
