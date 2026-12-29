# TRACE AI Incident Report — `orbit_events_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `data_quality`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=9913.65, z=68.06, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
98% of incoming rows have NULL primary key and were quarantined, causing zero valid rows after the null-key filter and resulting in 0 rows processed.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. 98% of incoming rows have NULL primary key; quarantined. *(Evidence: E-004)*
2. Zero valid rows after null-key filter. *(Evidence: E-005)*
3. orbit_events_transform rows_processed dropped to 0. *(Evidence: E-001, E-011)*

## What would disprove this
- [holds] Incoming data has a high rate of null primary keys leading to quarantine in ingestion. *(Evidence: E-004)*
- [holds] Transform service encounters zero valid rows after filtering null primary keys. *(Evidence: E-005)*
- [holds] Metric rows_processed drops to 0 in orbit_events_transform. *(Evidence: E-001, E-011)*

## Hypotheses
- **[supported]** Source data quality issue caused incoming rows to contain null primary keys, leading to quarantine and zero rows processed. (supporting: E-004, E-005, E-011; contradicting: none)
- **[rejected]** Infrastructure failure or cloud service outage caused the transform service to fail. (supporting: none; contradicting: E-004, E-005)

## Why Not the Other Causes?
- Infrastructure failure or cloud service outage caused the transform service to fail. — contradicted by: E-004, E-005

## Missing Evidence
- None

## Downstream Impact
- `orbit_events_mart`
- `orbit_events_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-006** | `orbit_events_transform` | `metrics.csv:2` | rows_processed=9787.37
- `2026-12-23T10:00:00+00:00` | **E-007** | `orbit_events_transform` | `metrics.csv:3` | rows_processed=9739.52
- `2026-12-24T10:00:00+00:00` | **E-008** | `orbit_events_transform` | `metrics.csv:4` | rows_processed=10036.5
- `2026-12-25T10:00:00+00:00` | **E-009** | `orbit_events_transform` | `metrics.csv:5` | rows_processed=10122.74
- `2026-12-26T10:00:00+00:00` | **E-010** | `orbit_events_transform` | `metrics.csv:6` | rows_processed=9882.1
- `2026-12-27T09:40:00+00:00` | **E-002** | `orbit_events_ingest` | `logs.jsonl:2` | [INFO] Heartbeat ok for orbit_events_ingest batch=1001
- `2026-12-27T09:45:00+00:00` | **E-003** | `orbit_events_ingest` | `logs.jsonl:3` | [INFO] Heartbeat ok for orbit_events_ingest batch=1002
- `2026-12-27T09:50:00+00:00` | **E-004** | `orbit_events_ingest` | `logs.jsonl:4` | [WARN] 98% of incoming rows have NULL primary key; quarantined
- `2026-12-27T09:57:00+00:00` | **E-005** | `orbit_events_transform` | `logs.jsonl:6` | [ERROR] Zero valid rows after null-key filter
- `2026-12-27T10:00:00+00:00` | **E-001** | `orbit_events_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=orbit_events_transform metric=rows_processed value=0.0 historical_mean=9913.65 deviation_percent=-100.00% severity=critical. message=orbit_events_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-011** | `orbit_events_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `orbit_events_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=orbit_events_transform metric=rows_processed value=0.0 historical_mean=9913.65 deviation_percent=-100.00% severity=critical. message=orbit_events_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:2`, `orbit_events_ingest`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for orbit_events_ingest batch=1001
- **E-003** (`logs.jsonl:3`, `orbit_events_ingest`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for orbit_events_ingest batch=1002
- **E-004** (`logs.jsonl:4`, `orbit_events_ingest`, `2026-12-27T09:50:00+00:00`): [WARN] 98% of incoming rows have NULL primary key; quarantined
- **E-005** (`logs.jsonl:6`, `orbit_events_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Zero valid rows after null-key filter
- **E-006** (`metrics.csv:2`, `orbit_events_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=9787.37
- **E-007** (`metrics.csv:3`, `orbit_events_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=9739.52
- **E-008** (`metrics.csv:4`, `orbit_events_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=10036.5
- **E-009** (`metrics.csv:5`, `orbit_events_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=10122.74
- **E-010** (`metrics.csv:6`, `orbit_events_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=9882.1
- **E-011** (`metrics.csv:7`, `orbit_events_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
