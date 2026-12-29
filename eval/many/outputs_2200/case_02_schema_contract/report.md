# TRACE AI Incident Report — `pulse_users_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `schema_contract`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=9969.06, z=59.64, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
An upstream schema migration renamed column user_ref to member_id, causing a KeyError when the transform service expected user_ref in the upstream payload.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. pulse_users_ingest performed a schema migration and renamed column user_ref to member_id. *(Evidence: E-011)*
2. pulse_users_transform encountered a KeyError because the expected column 'user_ref' was not found in the upstream payload. *(Evidence: E-004)*
3. pulse_users_transform rows_processed dropped to 0. *(Evidence: E-001, E-010)*

## What would disprove this
- [holds] The upstream service pulse_users_ingest executed a schema change altering user_ref to member_id. *(Evidence: E-011)*
- [holds] pulse_users_transform logged a KeyError due to a missing column in the payload. *(Evidence: E-004)*
- [holds] Metric rows_processed for pulse_users_transform dropped to zero. *(Evidence: E-001, E-010)*

## Hypotheses
- **[supported]** An upstream schema change renamed a required column, causing the transform job to fail due to a missing column. (supporting: E-004, E-011; contradicting: none)
- **[rejected]** The drop in rows processed was caused by an outage in the cloud infrastructure storage layer. (supporting: none; contradicting: E-004, E-011)

## Why Not the Other Causes?
- The drop in rows processed was caused by an outage in the cloud infrastructure storage layer. — contradicted by: E-004, E-011

## Missing Evidence
- None

## Downstream Impact
- `pulse_users_mart`
- `pulse_users_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-005** | `pulse_users_transform` | `metrics.csv:2` | rows_processed=10265.02
- `2026-12-23T10:00:00+00:00` | **E-006** | `pulse_users_transform` | `metrics.csv:3` | rows_processed=9960.3
- `2026-12-24T10:00:00+00:00` | **E-007** | `pulse_users_transform` | `metrics.csv:4` | rows_processed=9774.32
- `2026-12-25T10:00:00+00:00` | **E-008** | `pulse_users_transform` | `metrics.csv:5` | rows_processed=9992.98
- `2026-12-26T10:00:00+00:00` | **E-009** | `pulse_users_transform` | `metrics.csv:6` | rows_processed=9852.7
- `2026-12-27T09:40:00+00:00` | **E-011** | `pulse_users_ingest` | `changes.json:1` | [schema_migration] Renamed column user_ref to member_id
- `2026-12-27T09:45:00+00:00` | **E-002** | `pulse_users_transform` | `logs.jsonl:3` | [INFO] Heartbeat ok for pulse_users_transform batch=1002
- `2026-12-27T09:50:00+00:00` | **E-003** | `pulse_users_ingest` | `logs.jsonl:4` | [INFO] Heartbeat ok for pulse_users_ingest batch=1003
- `2026-12-27T09:57:00+00:00` | **E-004** | `pulse_users_transform` | `logs.jsonl:5` | [ERROR] KeyError: expected column 'user_ref' not found in upstream payload
- `2026-12-27T10:00:00+00:00` | **E-001** | `pulse_users_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=pulse_users_transform metric=rows_processed value=0.0 historical_mean=9969.06 deviation_percent=-100.00% severity=critical. message=pulse_users_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-010** | `pulse_users_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `pulse_users_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=pulse_users_transform metric=rows_processed value=0.0 historical_mean=9969.06 deviation_percent=-100.00% severity=critical. message=pulse_users_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:3`, `pulse_users_transform`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for pulse_users_transform batch=1002
- **E-003** (`logs.jsonl:4`, `pulse_users_ingest`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for pulse_users_ingest batch=1003
- **E-004** (`logs.jsonl:5`, `pulse_users_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] KeyError: expected column 'user_ref' not found in upstream payload
- **E-005** (`metrics.csv:2`, `pulse_users_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=10265.02
- **E-006** (`metrics.csv:3`, `pulse_users_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=9960.3
- **E-007** (`metrics.csv:4`, `pulse_users_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=9774.32
- **E-008** (`metrics.csv:5`, `pulse_users_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=9992.98
- **E-009** (`metrics.csv:6`, `pulse_users_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=9852.7
- **E-010** (`metrics.csv:7`, `pulse_users_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-011** (`changes.json:1`, `pulse_users_ingest`, `2026-12-27T09:40:00+00:00`): [schema_migration] Renamed column user_ref to member_id
