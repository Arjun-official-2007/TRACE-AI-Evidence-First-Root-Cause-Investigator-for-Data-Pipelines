# TRACE AI Incident Report — `atlas_sessions_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `auth_connectivity`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=9946.27, z=63.11, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
The upstream connector token was rotated, causing an expired OAuth token error (401 Unauthorized) during ingestion, which prevented data from being ingested and led to 0 rows processed in the transform job.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. The service account token for the upstream connector was rotated. *(Evidence: E-012)*
2. atlas_sessions_ingest encountered an expired OAuth token resulting in a 401 Unauthorized error. *(Evidence: E-004)*
3. atlas_sessions_transform rows_processed dropped to 0. *(Evidence: E-001, E-011)*

## What would disprove this
- [holds] The service account token rotation preceded the 401 Unauthorized ingestion error. *(Evidence: E-012, E-004)*
- [holds] The 401 Unauthorized error occurred on the atlas_sessions_ingest service. *(Evidence: E-004)*
- [holds] The drop to 0 rows processed occurred on the atlas_sessions_transform service. *(Evidence: E-001, E-011)*

## Hypotheses
- **[supported]** The upstream token rotation caused authentication failure during ingestion, stopping the data flow to the transform service. (supporting: E-004, E-012; contradicting: none)
- **[rejected]** The drop in rows processed is caused by a code bug in the transform service. (supporting: none; contradicting: E-003, E-005, E-004, E-012)

## Why Not the Other Causes?
- The drop in rows processed is caused by a code bug in the transform service. — contradicted by: E-003, E-005, E-004, E-012

## Missing Evidence
- None

## Downstream Impact
- `atlas_sessions_mart`
- `atlas_sessions_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-006** | `atlas_sessions_transform` | `metrics.csv:2` | rows_processed=9762.65
- `2026-12-23T10:00:00+00:00` | **E-007** | `atlas_sessions_transform` | `metrics.csv:3` | rows_processed=10194.63
- `2026-12-24T10:00:00+00:00` | **E-008** | `atlas_sessions_transform` | `metrics.csv:4` | rows_processed=10015.72
- `2026-12-25T10:00:00+00:00` | **E-009** | `atlas_sessions_transform` | `metrics.csv:5` | rows_processed=9792.72
- `2026-12-26T10:00:00+00:00` | **E-010** | `atlas_sessions_transform` | `metrics.csv:6` | rows_processed=9965.64
- `2026-12-27T09:35:00+00:00` | **E-002** | `atlas_sessions_ingest` | `logs.jsonl:1` | [INFO] Heartbeat ok for atlas_sessions_ingest batch=1000
- `2026-12-27T09:40:00+00:00` | **E-003** | `atlas_sessions_transform` | `logs.jsonl:2` | [INFO] Heartbeat ok for atlas_sessions_transform batch=1001
- `2026-12-27T09:40:00+00:00` | **E-012** | `atlas_sessions_ingest` | `changes.json:1` | [secret_rotation] Rotated service account token for upstream connector
- `2026-12-27T09:50:00+00:00` | **E-004** | `atlas_sessions_ingest` | `logs.jsonl:4` | [ERROR] 401 Unauthorized: expired OAuth token
- `2026-12-27T09:50:00+00:00` | **E-005** | `atlas_sessions_transform` | `logs.jsonl:5` | [INFO] Heartbeat ok for atlas_sessions_transform batch=1003
- `2026-12-27T10:00:00+00:00` | **E-001** | `atlas_sessions_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_sessions_transform metric=rows_processed value=0.0 historical_mean=9946.27 deviation_percent=-100.00% severity=critical. message=atlas_sessions_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-011** | `atlas_sessions_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `atlas_sessions_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_sessions_transform metric=rows_processed value=0.0 historical_mean=9946.27 deviation_percent=-100.00% severity=critical. message=atlas_sessions_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `atlas_sessions_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for atlas_sessions_ingest batch=1000
- **E-003** (`logs.jsonl:2`, `atlas_sessions_transform`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for atlas_sessions_transform batch=1001
- **E-004** (`logs.jsonl:4`, `atlas_sessions_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] 401 Unauthorized: expired OAuth token
- **E-005** (`logs.jsonl:5`, `atlas_sessions_transform`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for atlas_sessions_transform batch=1003
- **E-006** (`metrics.csv:2`, `atlas_sessions_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=9762.65
- **E-007** (`metrics.csv:3`, `atlas_sessions_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=10194.63
- **E-008** (`metrics.csv:4`, `atlas_sessions_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=10015.72
- **E-009** (`metrics.csv:5`, `atlas_sessions_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=9792.72
- **E-010** (`metrics.csv:6`, `atlas_sessions_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=9965.64
- **E-011** (`metrics.csv:7`, `atlas_sessions_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-012** (`changes.json:1`, `atlas_sessions_ingest`, `2026-12-27T09:40:00+00:00`): [secret_rotation] Rotated service account token for upstream connector
