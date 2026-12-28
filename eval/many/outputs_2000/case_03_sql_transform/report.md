# TRACE AI Incident Report — `atlas_inventory_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `sql_transform`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=10015.92, z=48.13, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
A SQL error occurred due to an ambiguous column in an INNER JOIN within daily_rollup.sql, following a recent update to the join predicate.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. An update was made to the daily_rollup.sql join predicate. *(Evidence: E-012)*
2. A SQL error occurred in daily_rollup.sql due to an ambiguous column in an INNER JOIN. *(Evidence: E-005)*
3. The rows_processed metric for atlas_inventory_transform dropped to 0. *(Evidence: E-001, E-011)*

## What would disprove this
- [holds] An SQL error occurred in daily_rollup.sql *(Evidence: E-005)*
- [holds] A deployment or update occurred for daily_rollup.sql before the error *(Evidence: E-012)*
- [holds] The rows_processed metric dropped to zero for atlas_inventory_transform *(Evidence: E-001, E-011)*

## Hypotheses
- **[supported]** The SQL transformation failed due to an ambiguous column in the updated daily_rollup.sql file, causing rows processed to drop to zero. (supporting: E-005, E-011, E-012; contradicting: none)
- **[rejected]** An upstream ingestion failure in atlas_inventory_ingest caused the transform job to process zero rows. (supporting: E-002, E-004; contradicting: E-005)

## Why Not the Other Causes?
- An upstream ingestion failure in atlas_inventory_ingest caused the transform job to process zero rows. — contradicted by: E-005

## Missing Evidence
- None

## Downstream Impact
- `atlas_inventory_mart`
- `atlas_inventory_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-006** | `atlas_inventory_transform` | `metrics.csv:2` | rows_processed=10228.3
- `2026-12-23T10:00:00+00:00` | **E-007** | `atlas_inventory_transform` | `metrics.csv:3` | rows_processed=10230.93
- `2026-12-24T10:00:00+00:00` | **E-008** | `atlas_inventory_transform` | `metrics.csv:4` | rows_processed=10059.02
- `2026-12-25T10:00:00+00:00` | **E-009** | `atlas_inventory_transform` | `metrics.csv:5` | rows_processed=9701.01
- `2026-12-26T10:00:00+00:00` | **E-010** | `atlas_inventory_transform` | `metrics.csv:6` | rows_processed=9860.33
- `2026-12-27T09:40:00+00:00` | **E-002** | `atlas_inventory_ingest` | `logs.jsonl:2` | [INFO] Heartbeat ok for atlas_inventory_ingest batch=1001
- `2026-12-27T09:40:00+00:00` | **E-012** | `atlas_inventory_transform` | `changes.json:1` | [sql_deploy] Updated daily_rollup.sql join predicate
- `2026-12-27T09:45:00+00:00` | **E-003** | `atlas_inventory_transform` | `logs.jsonl:3` | [INFO] Heartbeat ok for atlas_inventory_transform batch=1002
- `2026-12-27T09:50:00+00:00` | **E-004** | `atlas_inventory_ingest` | `logs.jsonl:4` | [INFO] Heartbeat ok for atlas_inventory_ingest batch=1003
- `2026-12-27T09:57:00+00:00` | **E-005** | `atlas_inventory_transform` | `logs.jsonl:5` | [ERROR] SQL error: column ambiguous in INNER JOIN daily_rollup.sql
- `2026-12-27T10:00:00+00:00` | **E-001** | `atlas_inventory_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_inventory_transform metric=rows_processed value=0.0 historical_mean=10015.92 deviation_percent=-100.00% severity=critical. message=atlas_inventory_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-011** | `atlas_inventory_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `atlas_inventory_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_inventory_transform metric=rows_processed value=0.0 historical_mean=10015.92 deviation_percent=-100.00% severity=critical. message=atlas_inventory_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:2`, `atlas_inventory_ingest`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for atlas_inventory_ingest batch=1001
- **E-003** (`logs.jsonl:3`, `atlas_inventory_transform`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for atlas_inventory_transform batch=1002
- **E-004** (`logs.jsonl:4`, `atlas_inventory_ingest`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for atlas_inventory_ingest batch=1003
- **E-005** (`logs.jsonl:5`, `atlas_inventory_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] SQL error: column ambiguous in INNER JOIN daily_rollup.sql
- **E-006** (`metrics.csv:2`, `atlas_inventory_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=10228.3
- **E-007** (`metrics.csv:3`, `atlas_inventory_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=10230.93
- **E-008** (`metrics.csv:4`, `atlas_inventory_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=10059.02
- **E-009** (`metrics.csv:5`, `atlas_inventory_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=9701.01
- **E-010** (`metrics.csv:6`, `atlas_inventory_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=9860.33
- **E-011** (`metrics.csv:7`, `atlas_inventory_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-012** (`changes.json:1`, `atlas_inventory_transform`, `2026-12-27T09:40:00+00:00`): [sql_deploy] Updated daily_rollup.sql join predicate
