# Approval Package `pkg-fce48ed76427`

- **Created**: `2026-12-28T08:32:23.045639+00:00`
- **Service**: `atlas_inventory_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `71ab36be713acaf1a68db2d9c2ffe6f1d936834079688368a12f8e4eba1ed7a0`

## Root Cause
A SQL error occurred due to an ambiguous column in an INNER JOIN within daily_rollup.sql, following a recent update to the join predicate.

## Proposed Actions
1. **Fix the ambiguous column reference in the INNER JOIN within daily_rollup.sql for atlas_inventory_transform by qualifying the column name with its table alias.** — A SQL error occurred due to an ambiguous column in an INNER JOIN within daily_rollup.sql following a recent update to the join predicate, causing rows_processed to drop to 0. *(Evidence: E-005, E-012)*
   - Suggested command (not executed): `git checkout HEAD~1 daily_rollup.sql`

## Risks
- **[medium]** Reverting or modifying the join predicate in daily_rollup.sql may temporarily affect downstream dependencies if the schema expectations have changed.
- **[medium]** Values not found in evidence, confirm before use: 1

## Impact
- Downstream services: `atlas_inventory_mart`, `atlas_inventory_dashboard`

## Validation
- Verify that the atlas_inventory_transform service successfully processes rows and the rows_processed metric returns to its historical mean.
- Check service logs for atlas_inventory_transform to ensure no further SQL ambiguous column errors occur.

## Rollback
WARNING: confirm this is safe first.
Undo E-012 on atlas_inventory_transform: [sql_deploy] Updated daily_rollup.sql join predicate

## Cited Evidence
- **E-001** (`signal.json + detection`, `atlas_inventory_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_inventory_transform metric=rows_processed value=0.0 historical_mean=10015.92 deviation_percent=-100.00% severity=critical. message=atlas_inventory_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:2`, `atlas_inventory_ingest`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for atlas_inventory_ingest batch=1001
- **E-004** (`logs.jsonl:4`, `atlas_inventory_ingest`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for atlas_inventory_ingest batch=1003
- **E-005** (`logs.jsonl:5`, `atlas_inventory_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] SQL error: column ambiguous in INNER JOIN daily_rollup.sql
- **E-011** (`metrics.csv:7`, `atlas_inventory_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-012** (`changes.json:1`, `atlas_inventory_transform`, `2026-12-27T09:40:00+00:00`): [sql_deploy] Updated daily_rollup.sql join predicate
