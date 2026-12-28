# TRACE AI Incident Report — `orbit_users_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `data_pipeline`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=10020.47, z=60.15, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
The DAG scheduler missed the trigger window for the upstream job, causing the upstream partition not to be scheduled and resulting in zero rows processed.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. The DAG scheduler missed the trigger window and the upstream job never ran. *(Evidence: E-005)*
2. The upstream partition was not scheduled. *(Evidence: E-006)*
3. orbit_users_transform rows_processed dropped to 0. *(Evidence: E-001, E-012)*

## What would disprove this
- [holds] The DAG scheduler log shows a missed trigger window for the upstream job. *(Evidence: E-005)*
- [holds] The transform service logs indicate the upstream partition was not scheduled. *(Evidence: E-006)*
- [holds] The rows processed metric for orbit_users_transform dropped to zero. *(Evidence: E-001, E-012)*

## Hypotheses
- **[supported]** The DAG scheduler missed the trigger window causing the upstream job to never run and the partition not to be scheduled. (supporting: E-005, E-006; contradicting: none)
- **[rejected]** A downstream schema change or SQL transform error caused rows_processed to drop to 0. (supporting: none; contradicting: E-005, E-006)

## Why Not the Other Causes?
- A downstream schema change or SQL transform error caused rows_processed to drop to 0. — contradicted by: E-005, E-006

## Missing Evidence
- None

## Downstream Impact
- `orbit_users_mart`
- `orbit_users_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-007** | `orbit_users_transform` | `metrics.csv:2` | rows_processed=9753.88
- `2026-12-23T10:00:00+00:00` | **E-008** | `orbit_users_transform` | `metrics.csv:3` | rows_processed=10033.72
- `2026-12-24T10:00:00+00:00` | **E-009** | `orbit_users_transform` | `metrics.csv:4` | rows_processed=9946.58
- `2026-12-25T10:00:00+00:00` | **E-010** | `orbit_users_transform` | `metrics.csv:5` | rows_processed=10118.76
- `2026-12-26T10:00:00+00:00` | **E-011** | `orbit_users_transform` | `metrics.csv:6` | rows_processed=10249.42
- `2026-12-27T09:35:00+00:00` | **E-002** | `orbit_users_ingest` | `logs.jsonl:1` | [INFO] Heartbeat ok for orbit_users_ingest batch=1000
- `2026-12-27T09:40:00+00:00` | **E-003** | `orbit_users_ingest` | `logs.jsonl:2` | [INFO] Heartbeat ok for orbit_users_ingest batch=1001
- `2026-12-27T09:45:00+00:00` | **E-004** | `orbit_users_transform` | `logs.jsonl:3` | [INFO] Heartbeat ok for orbit_users_transform batch=1002
- `2026-12-27T09:50:00+00:00` | **E-005** | `orbit_users_ingest` | `logs.jsonl:4` | [ERROR] DAG scheduler missed trigger window; upstream job never ran
- `2026-12-27T09:57:00+00:00` | **E-006** | `orbit_users_transform` | `logs.jsonl:6` | [ERROR] Upstream partition not scheduled
- `2026-12-27T10:00:00+00:00` | **E-001** | `orbit_users_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=orbit_users_transform metric=rows_processed value=0.0 historical_mean=10020.47 deviation_percent=-100.00% severity=critical. message=orbit_users_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-012** | `orbit_users_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `orbit_users_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=orbit_users_transform metric=rows_processed value=0.0 historical_mean=10020.47 deviation_percent=-100.00% severity=critical. message=orbit_users_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `orbit_users_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for orbit_users_ingest batch=1000
- **E-003** (`logs.jsonl:2`, `orbit_users_ingest`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for orbit_users_ingest batch=1001
- **E-004** (`logs.jsonl:3`, `orbit_users_transform`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for orbit_users_transform batch=1002
- **E-005** (`logs.jsonl:4`, `orbit_users_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] DAG scheduler missed trigger window; upstream job never ran
- **E-006** (`logs.jsonl:6`, `orbit_users_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Upstream partition not scheduled
- **E-007** (`metrics.csv:2`, `orbit_users_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=9753.88
- **E-008** (`metrics.csv:3`, `orbit_users_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=10033.72
- **E-009** (`metrics.csv:4`, `orbit_users_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=9946.58
- **E-010** (`metrics.csv:5`, `orbit_users_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=10118.76
- **E-011** (`metrics.csv:6`, `orbit_users_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=10249.42
- **E-012** (`metrics.csv:7`, `orbit_users_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
