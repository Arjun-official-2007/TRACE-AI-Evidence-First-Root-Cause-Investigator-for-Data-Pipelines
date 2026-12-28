# Approval Package `pkg-5b96ffddd1e5`

- **Created**: `2026-12-28T08:52:38.861625+00:00`
- **Service**: `pulse_inventory_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `cae6e56330341b99df4968288f2edde57d0c6309aab80de13a29e35a44134602`

## Root Cause
The configuration value MAX_BATCH_SIZE was set to 0 in the production environment, causing the pulse_inventory_transform service to skip batches and process zero rows.

## Proposed Actions
1. **Update the configuration for the pulse_inventory_transform service to set MAX_BATCH_SIZE to a valid non-zero value confirmed by the operator.** — MAX_BATCH_SIZE was incorrectly set to 0, causing the pulse_inventory_transform service to skip batches and process zero rows. *(Evidence: E-004, E-011)*
   - Suggested command (not executed): `Update MAX_BATCH_SIZE for pulse_inventory_transform`

## Risks
- **[low]** Applying an incorrect batch size value could lead to performance issues or further processing errors.

## Impact
- Downstream services: `pulse_inventory_mart`, `pulse_inventory_dashboard`

## Validation
- Verify that the pulse_inventory_transform service starts successfully without configuration errors regarding MAX_BATCH_SIZE.
- Confirm that the rows_processed metric for pulse_inventory_transform returns to historical levels.

## Rollback
WARNING: confirm this is safe first.
Undo E-011 on pulse_inventory_transform: [config_update] Set MAX_BATCH_SIZE=0 in production env

## Cited Evidence
- **E-001** (`signal.json + detection`, `pulse_inventory_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=pulse_inventory_transform metric=rows_processed value=0.0 historical_mean=10020.34 deviation_percent=-100.00% severity=critical. message=pulse_inventory_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `pulse_inventory_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for pulse_inventory_ingest batch=1000
- **E-003** (`logs.jsonl:2`, `pulse_inventory_ingest`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for pulse_inventory_ingest batch=1001
- **E-004** (`logs.jsonl:5`, `pulse_inventory_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Invalid config MAX_BATCH_SIZE=0; skipping batch
- **E-010** (`metrics.csv:7`, `pulse_inventory_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-011** (`changes.json:1`, `pulse_inventory_transform`, `2026-12-27T09:40:00+00:00`): [config_update] Set MAX_BATCH_SIZE=0 in production env
