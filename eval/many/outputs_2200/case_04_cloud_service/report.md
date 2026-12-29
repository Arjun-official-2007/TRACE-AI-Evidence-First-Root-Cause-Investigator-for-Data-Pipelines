# TRACE AI Incident Report — `orbit_ledger_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `cloud_service`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=10031.87, z=62.02, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
Cloud storage quota exceeded (503 SlowDown), causing PutObject failures in orbit_ledger_ingest and preventing input partition reads in orbit_ledger_transform, resulting in zero rows processed.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. orbit_ledger_ingest encountered a cloud storage PutObject failure due to a 503 SlowDown quota exceeded error. *(Evidence: E-003)*
2. orbit_ledger_transform failed to read the input partition from the cloud bucket. *(Evidence: E-005)*
3. orbit_ledger_transform rows_processed dropped to 0, triggering a critical alert. *(Evidence: E-001, E-011)*

## What would disprove this
- [holds] orbit_ledger_ingest experienced storage quota errors prior to the transform failure *(Evidence: E-003)*
- [holds] orbit_ledger_transform failed to read input data *(Evidence: E-005)*
- [holds] orbit_ledger_transform processed zero rows *(Evidence: E-001, E-011)*

## Hypotheses
- **[supported]** Cloud storage quota exceeded (503 SlowDown) caused data ingestion failures, preventing downstream transformation from reading input partitions and resulting in zero rows processed. (supporting: E-003, E-005, E-011; contradicting: none)
- **[rejected]** An application code bug in orbit_ledger_transform caused it to fail reading input partitions independently of storage issues. (supporting: E-005; contradicting: E-003)

## Why Not the Other Causes?
- An application code bug in orbit_ledger_transform caused it to fail reading input partitions independently of storage issues. — contradicted by: E-003

## Missing Evidence
- None

## Downstream Impact
- `orbit_ledger_mart`
- `orbit_ledger_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-006** | `orbit_ledger_transform` | `metrics.csv:2` | rows_processed=10167.72
- `2026-12-23T10:00:00+00:00` | **E-007** | `orbit_ledger_transform` | `metrics.csv:3` | rows_processed=10241.59
- `2026-12-24T10:00:00+00:00` | **E-008** | `orbit_ledger_transform` | `metrics.csv:4` | rows_processed=10031.8
- `2026-12-25T10:00:00+00:00` | **E-009** | `orbit_ledger_transform` | `metrics.csv:5` | rows_processed=9793.22
- `2026-12-26T10:00:00+00:00` | **E-010** | `orbit_ledger_transform` | `metrics.csv:6` | rows_processed=9925.02
- `2026-12-27T09:45:00+00:00` | **E-002** | `orbit_ledger_ingest` | `logs.jsonl:3` | [INFO] Heartbeat ok for orbit_ledger_ingest batch=1002
- `2026-12-27T09:50:00+00:00` | **E-003** | `orbit_ledger_ingest` | `logs.jsonl:4` | [ERROR] Cloud storage PutObject failed: 503 SlowDown quota exceeded
- `2026-12-27T09:50:00+00:00` | **E-004** | `orbit_ledger_transform` | `logs.jsonl:5` | [INFO] Heartbeat ok for orbit_ledger_transform batch=1003
- `2026-12-27T09:57:00+00:00` | **E-005** | `orbit_ledger_transform` | `logs.jsonl:6` | [ERROR] Failed to read input partition from cloud bucket
- `2026-12-27T10:00:00+00:00` | **E-001** | `orbit_ledger_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=orbit_ledger_transform metric=rows_processed value=0.0 historical_mean=10031.87 deviation_percent=-100.00% severity=critical. message=orbit_ledger_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-011** | `orbit_ledger_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `orbit_ledger_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=orbit_ledger_transform metric=rows_processed value=0.0 historical_mean=10031.87 deviation_percent=-100.00% severity=critical. message=orbit_ledger_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:3`, `orbit_ledger_ingest`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for orbit_ledger_ingest batch=1002
- **E-003** (`logs.jsonl:4`, `orbit_ledger_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] Cloud storage PutObject failed: 503 SlowDown quota exceeded
- **E-004** (`logs.jsonl:5`, `orbit_ledger_transform`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for orbit_ledger_transform batch=1003
- **E-005** (`logs.jsonl:6`, `orbit_ledger_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Failed to read input partition from cloud bucket
- **E-006** (`metrics.csv:2`, `orbit_ledger_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=10167.72
- **E-007** (`metrics.csv:3`, `orbit_ledger_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=10241.59
- **E-008** (`metrics.csv:4`, `orbit_ledger_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=10031.8
- **E-009** (`metrics.csv:5`, `orbit_ledger_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=9793.22
- **E-010** (`metrics.csv:6`, `orbit_ledger_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=9925.02
- **E-011** (`metrics.csv:7`, `orbit_ledger_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
