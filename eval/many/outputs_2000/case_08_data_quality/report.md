# TRACE AI Incident Report — `vertex_sessions_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `data_quality`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=10068.19, z=100.29, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
98% of incoming rows had NULL primary keys and were quarantined, leaving zero valid rows after the null-key filter.

## Confidence
- **Level**: `medium`
- **Reason**: Medium confidence (2/4): evidence from 2+ files, cited change or upstream service.

## Causal Chain
1. 98% of incoming rows have NULL primary key and are quarantined by vertex_sessions_ingest. *(Evidence: E-004)*
2. vertex_sessions_transform encountered zero valid rows after null-key filter. *(Evidence: E-006)*
3. vertex_sessions_transform rows_processed dropped to 0. *(Evidence: E-001, E-012)*

## What would disprove this
- [holds] vertex_sessions_ingest quarantined records due to null primary keys *(Evidence: E-004)*
- [holds] vertex_sessions_transform failed to find any valid rows following the filter *(Evidence: E-006)*
- [holds] The number of processed rows dropped to zero *(Evidence: E-001, E-012)*

## Hypotheses
- **[supported]** Source data quality degraded, causing incoming rows to have NULL primary keys which were quarantined, resulting in zero rows processed by the transform job. (supporting: E-004, E-006, E-001, E-012; contradicting: none)
- **[unknown]** An upstream schema change or bug caused the primary key generation to fail and populate NULLs. (supporting: E-004; contradicting: none)

## Missing Evidence
- Upstream source application logs or details on why primary keys were NULL.

## Downstream Impact
- `vertex_sessions_mart`
- `vertex_sessions_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-007** | `vertex_sessions_transform` | `metrics.csv:2` | rows_processed=10213.84
- `2026-12-23T10:00:00+00:00` | **E-008** | `vertex_sessions_transform` | `metrics.csv:3` | rows_processed=10066.93
- `2026-12-24T10:00:00+00:00` | **E-009** | `vertex_sessions_transform` | `metrics.csv:4` | rows_processed=10120.85
- `2026-12-25T10:00:00+00:00` | **E-010** | `vertex_sessions_transform` | `metrics.csv:5` | rows_processed=9910.56
- `2026-12-26T10:00:00+00:00` | **E-011** | `vertex_sessions_transform` | `metrics.csv:6` | rows_processed=10028.76
- `2026-12-27T09:35:00+00:00` | **E-002** | `vertex_sessions_ingest` | `logs.jsonl:1` | [INFO] Heartbeat ok for vertex_sessions_ingest batch=1000
- `2026-12-27T09:45:00+00:00` | **E-003** | `vertex_sessions_transform` | `logs.jsonl:3` | [INFO] Heartbeat ok for vertex_sessions_transform batch=1002
- `2026-12-27T09:50:00+00:00` | **E-004** | `vertex_sessions_ingest` | `logs.jsonl:4` | [WARN] 98% of incoming rows have NULL primary key; quarantined
- `2026-12-27T09:50:00+00:00` | **E-005** | `vertex_sessions_transform` | `logs.jsonl:5` | [INFO] Heartbeat ok for vertex_sessions_transform batch=1003
- `2026-12-27T09:57:00+00:00` | **E-006** | `vertex_sessions_transform` | `logs.jsonl:6` | [ERROR] Zero valid rows after null-key filter
- `2026-12-27T10:00:00+00:00` | **E-001** | `vertex_sessions_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=vertex_sessions_transform metric=rows_processed value=0.0 historical_mean=10068.19 deviation_percent=-100.00% severity=critical. message=vertex_sessions_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-012** | `vertex_sessions_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `vertex_sessions_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=vertex_sessions_transform metric=rows_processed value=0.0 historical_mean=10068.19 deviation_percent=-100.00% severity=critical. message=vertex_sessions_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `vertex_sessions_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for vertex_sessions_ingest batch=1000
- **E-003** (`logs.jsonl:3`, `vertex_sessions_transform`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for vertex_sessions_transform batch=1002
- **E-004** (`logs.jsonl:4`, `vertex_sessions_ingest`, `2026-12-27T09:50:00+00:00`): [WARN] 98% of incoming rows have NULL primary key; quarantined
- **E-005** (`logs.jsonl:5`, `vertex_sessions_transform`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for vertex_sessions_transform batch=1003
- **E-006** (`logs.jsonl:6`, `vertex_sessions_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Zero valid rows after null-key filter
- **E-007** (`metrics.csv:2`, `vertex_sessions_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=10213.84
- **E-008** (`metrics.csv:3`, `vertex_sessions_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=10066.93
- **E-009** (`metrics.csv:4`, `vertex_sessions_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=10120.85
- **E-010** (`metrics.csv:5`, `vertex_sessions_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=9910.56
- **E-011** (`metrics.csv:6`, `vertex_sessions_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=10028.76
- **E-012** (`metrics.csv:7`, `vertex_sessions_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
