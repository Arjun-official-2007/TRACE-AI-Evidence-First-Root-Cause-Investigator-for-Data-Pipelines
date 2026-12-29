# TRACE AI Incident Report — `atlas_sessions_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `sql_transform`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=9999.54, z=50.73, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
A recent update to daily_rollup.sql introduced an ambiguous column in an INNER JOIN, causing a SQL error and resulting in 0 rows processed.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. The daily_rollup.sql join predicate was updated in a SQL deploy. *(Evidence: E-011)*
2. A SQL error occurred due to an ambiguous column in the INNER JOIN within daily_rollup.sql. *(Evidence: E-004)*
3. The rows processed metric for atlas_sessions_transform dropped to 0. *(Evidence: E-001, E-010)*

## What would disprove this
- [holds] The service atlas_sessions_transform logged an error prior to or at the detection time. *(Evidence: E-004)*
- [holds] A SQL deploy was made modifying daily_rollup.sql before the error occurred. *(Evidence: E-011)*
- [holds] The rows processed metric for atlas_sessions_transform was 0 at the time of the alert. *(Evidence: E-001, E-010)*

## Hypotheses
- **[supported]** An update to daily_rollup.sql introduced an ambiguous column in an INNER JOIN causing the transformation failure and 0 rows processed. (supporting: E-004, E-011, E-010; contradicting: none)
- **[rejected]** An upstream ingestion failure in atlas_sessions_ingest caused the zero rows processed. (supporting: E-003; contradicting: E-004)

## Why Not the Other Causes?
- An upstream ingestion failure in atlas_sessions_ingest caused the zero rows processed. — contradicted by: E-004

## Missing Evidence
- None

## Downstream Impact
- `atlas_sessions_mart`
- `atlas_sessions_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-005** | `atlas_sessions_transform` | `metrics.csv:2` | rows_processed=10276.19
- `2026-12-23T10:00:00+00:00` | **E-006** | `atlas_sessions_transform` | `metrics.csv:3` | rows_processed=9777.83
- `2026-12-24T10:00:00+00:00` | **E-007** | `atlas_sessions_transform` | `metrics.csv:4` | rows_processed=9776.31
- `2026-12-25T10:00:00+00:00` | **E-008** | `atlas_sessions_transform` | `metrics.csv:5` | rows_processed=10131.4
- `2026-12-26T10:00:00+00:00` | **E-009** | `atlas_sessions_transform` | `metrics.csv:6` | rows_processed=10035.98
- `2026-12-27T09:35:00+00:00` | **E-002** | `atlas_sessions_transform` | `logs.jsonl:1` | [INFO] Heartbeat ok for atlas_sessions_transform batch=1000
- `2026-12-27T09:40:00+00:00` | **E-011** | `atlas_sessions_transform` | `changes.json:1` | [sql_deploy] Updated daily_rollup.sql join predicate
- `2026-12-27T09:45:00+00:00` | **E-003** | `atlas_sessions_ingest` | `logs.jsonl:3` | [INFO] Heartbeat ok for atlas_sessions_ingest batch=1002
- `2026-12-27T09:57:00+00:00` | **E-004** | `atlas_sessions_transform` | `logs.jsonl:5` | [ERROR] SQL error: column ambiguous in INNER JOIN daily_rollup.sql
- `2026-12-27T10:00:00+00:00` | **E-001** | `atlas_sessions_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_sessions_transform metric=rows_processed value=0.0 historical_mean=9999.54 deviation_percent=-100.00% severity=critical. message=atlas_sessions_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-010** | `atlas_sessions_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `atlas_sessions_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_sessions_transform metric=rows_processed value=0.0 historical_mean=9999.54 deviation_percent=-100.00% severity=critical. message=atlas_sessions_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `atlas_sessions_transform`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for atlas_sessions_transform batch=1000
- **E-003** (`logs.jsonl:3`, `atlas_sessions_ingest`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for atlas_sessions_ingest batch=1002
- **E-004** (`logs.jsonl:5`, `atlas_sessions_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] SQL error: column ambiguous in INNER JOIN daily_rollup.sql
- **E-005** (`metrics.csv:2`, `atlas_sessions_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=10276.19
- **E-006** (`metrics.csv:3`, `atlas_sessions_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=9777.83
- **E-007** (`metrics.csv:4`, `atlas_sessions_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=9776.31
- **E-008** (`metrics.csv:5`, `atlas_sessions_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=10131.4
- **E-009** (`metrics.csv:6`, `atlas_sessions_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=10035.98
- **E-010** (`metrics.csv:7`, `atlas_sessions_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-011** (`changes.json:1`, `atlas_sessions_transform`, `2026-12-27T09:40:00+00:00`): [sql_deploy] Updated daily_rollup.sql join predicate
