# Approval Package `pkg-f8338b11f081`

- **Created**: `2026-12-28T09:09:10.650166+00:00`
- **Service**: `nova_inventory_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `ac76700e5602a27acfd355131cf5d7932e53495194f30c4930125cac6f2cdcde`

## Root Cause
The configuration value MAX_BATCH_SIZE was set to 0 in the production environment, causing the nova_inventory_transform service to skip batches and process zero rows.

## Proposed Actions
1. **Update the configuration MAX_BATCH_SIZE to a valid non-zero value for the nova_inventory_transform service in the production environment.** — The configuration value MAX_BATCH_SIZE was set to 0, causing the nova_inventory_transform service to skip batches and process zero rows. *(Evidence: E-005, E-012)*
   - Suggested command (not executed): `Update MAX_BATCH_SIZE configuration for nova_inventory_transform to confirmed operating value.`

## Risks
- **[low]** Setting an improper batch size could impact memory utilization or throughput if not aligned with historical baselines.

## Impact
- Downstream services: `nova_inventory_mart`, `nova_inventory_dashboard`

## Validation
- Verify that the nova_inventory_transform logs no longer show the error 'Invalid config MAX_BATCH_SIZE=0'.
- Confirm that the rows_processed metric for nova_inventory_transform returns to expected historical levels.

## Rollback
WARNING: confirm this is safe first.
Undo E-012 on nova_inventory_transform: [config_update] Set MAX_BATCH_SIZE=0 in production env

## Cited Evidence
- **E-001** (`signal.json + detection`, `nova_inventory_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=nova_inventory_transform metric=rows_processed value=0.0 historical_mean=9969.85 deviation_percent=-100.00% severity=critical. message=nova_inventory_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `nova_inventory_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for nova_inventory_ingest batch=1000
- **E-003** (`logs.jsonl:2`, `nova_inventory_ingest`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for nova_inventory_ingest batch=1001
- **E-005** (`logs.jsonl:5`, `nova_inventory_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Invalid config MAX_BATCH_SIZE=0; skipping batch
- **E-011** (`metrics.csv:7`, `nova_inventory_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-012** (`changes.json:1`, `nova_inventory_transform`, `2026-12-27T09:40:00+00:00`): [config_update] Set MAX_BATCH_SIZE=0 in production env
