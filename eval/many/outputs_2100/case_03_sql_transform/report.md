# TRACE AI Incident Report — `orbit_ledger_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `sql_transform`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=10050.99, z=72.31, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
A SQL error caused by an ambiguous column in an INNER JOIN within daily_rollup.sql led to transformation failure and zero rows processed.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. Updated daily_rollup.sql join predicate was deployed for orbit_ledger_transform. *(Evidence: E-012)*
2. A SQL error occurred due to an ambiguous column in INNER JOIN daily_rollup.sql. *(Evidence: E-005)*
3. orbit_ledger_transform rows_processed dropped to 0. *(Evidence: E-001, E-011)*

## What would disprove this
- [holds] The deployment of the updated daily_rollup.sql occurred before the SQL error timestamp. *(Evidence: E-012, E-005)*
- [unknown] The SQL error caused rows_processed to drop to zero. *(Evidence: E-005, E-001, E-011)*
- [holds] No other service reported errors at the time of the incident. *(Evidence: E-002, E-003)*

## Hypotheses
- **[supported]** An ambiguous column in the updated daily_rollup.sql join predicate caused a SQL error, preventing rows from being processed. (supporting: E-005, E-012; contradicting: none)
- **[rejected]** Upstream service orbit_ledger_ingest failed to provide data, causing orbit_ledger_transform to process zero rows. (supporting: none; contradicting: E-002, E-003, E-005)

## Why Not the Other Causes?
- Upstream service orbit_ledger_ingest failed to provide data, causing orbit_ledger_transform to process zero rows. — contradicted by: E-002, E-003, E-005

## Missing Evidence
- None

## Downstream Impact
- `orbit_ledger_mart`
- `orbit_ledger_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-006** | `orbit_ledger_transform` | `metrics.csv:2` | rows_processed=9884.51
- `2026-12-23T10:00:00+00:00` | **E-007** | `orbit_ledger_transform` | `metrics.csv:3` | rows_processed=10015.28
- `2026-12-24T10:00:00+00:00` | **E-008** | `orbit_ledger_transform` | `metrics.csv:4` | rows_processed=10283.39
- `2026-12-25T10:00:00+00:00` | **E-009** | `orbit_ledger_transform` | `metrics.csv:5` | rows_processed=10116.98
- `2026-12-26T10:00:00+00:00` | **E-010** | `orbit_ledger_transform` | `metrics.csv:6` | rows_processed=9954.79
- `2026-12-27T09:35:00+00:00` | **E-002** | `orbit_ledger_ingest` | `logs.jsonl:1` | [INFO] Heartbeat ok for orbit_ledger_ingest batch=1000
- `2026-12-27T09:40:00+00:00` | **E-012** | `orbit_ledger_transform` | `changes.json:1` | [sql_deploy] Updated daily_rollup.sql join predicate
- `2026-12-27T09:45:00+00:00` | **E-003** | `orbit_ledger_ingest` | `logs.jsonl:3` | [INFO] Heartbeat ok for orbit_ledger_ingest batch=1002
- `2026-12-27T09:50:00+00:00` | **E-004** | `orbit_ledger_transform` | `logs.jsonl:4` | [INFO] Heartbeat ok for orbit_ledger_transform batch=1003
- `2026-12-27T09:57:00+00:00` | **E-005** | `orbit_ledger_transform` | `logs.jsonl:5` | [ERROR] SQL error: column ambiguous in INNER JOIN daily_rollup.sql
- `2026-12-27T10:00:00+00:00` | **E-001** | `orbit_ledger_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=orbit_ledger_transform metric=rows_processed value=0.0 historical_mean=10050.99 deviation_percent=-100.00% severity=critical. message=orbit_ledger_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-011** | `orbit_ledger_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `orbit_ledger_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=orbit_ledger_transform metric=rows_processed value=0.0 historical_mean=10050.99 deviation_percent=-100.00% severity=critical. message=orbit_ledger_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `orbit_ledger_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for orbit_ledger_ingest batch=1000
- **E-003** (`logs.jsonl:3`, `orbit_ledger_ingest`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for orbit_ledger_ingest batch=1002
- **E-004** (`logs.jsonl:4`, `orbit_ledger_transform`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for orbit_ledger_transform batch=1003
- **E-005** (`logs.jsonl:5`, `orbit_ledger_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] SQL error: column ambiguous in INNER JOIN daily_rollup.sql
- **E-006** (`metrics.csv:2`, `orbit_ledger_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=9884.51
- **E-007** (`metrics.csv:3`, `orbit_ledger_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=10015.28
- **E-008** (`metrics.csv:4`, `orbit_ledger_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=10283.39
- **E-009** (`metrics.csv:5`, `orbit_ledger_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=10116.98
- **E-010** (`metrics.csv:6`, `orbit_ledger_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=9954.79
- **E-011** (`metrics.csv:7`, `orbit_ledger_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-012** (`changes.json:1`, `orbit_ledger_transform`, `2026-12-27T09:40:00+00:00`): [sql_deploy] Updated daily_rollup.sql join predicate
