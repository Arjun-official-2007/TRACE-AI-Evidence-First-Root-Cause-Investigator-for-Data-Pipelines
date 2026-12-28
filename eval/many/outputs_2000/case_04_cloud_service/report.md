# TRACE AI Incident Report — `nova_ledger_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `cloud_service`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=10080.98, z=70.55, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
Cloud storage quota exceeded (503 SlowDown), causing PutObject failures in nova_ledger_ingest and subsequent failure to read input partitions in nova_ledger_transform, reducing rows_processed to 0.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. nova_ledger_ingest encountered a cloud storage PutObject failure with error 503 SlowDown quota exceeded. *(Evidence: E-005)*
2. nova_ledger_transform failed to read input partition from cloud bucket. *(Evidence: E-007)*
3. nova_ledger_transform rows_processed dropped to 0. *(Evidence: E-001, E-013)*

## What would disprove this
- [holds] nova_ledger_ingest experienced a 503 SlowDown quota exceeded error during PutObject operations. *(Evidence: E-005)*
- [holds] nova_ledger_transform encountered a failure while trying to read input partitions. *(Evidence: E-007)*
- [holds] nova_ledger_transform processed zero rows. *(Evidence: E-001, E-013)*

## Hypotheses
- **[supported]** Cloud infrastructure quota exceeded or rate-limited storage requests, preventing data ingestion and downstream transformation. (supporting: E-005, E-007, E-001, E-013; contradicting: none)
- **[rejected]** A schema contract change caused the transform job to fail to parse incoming data partitions. (supporting: none; contradicting: E-005, E-007)

## Why Not the Other Causes?
- A schema contract change caused the transform job to fail to parse incoming data partitions. — contradicted by: E-005, E-007

## Missing Evidence
- None

## Downstream Impact
- `nova_ledger_mart`
- `nova_ledger_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-008** | `nova_ledger_transform` | `metrics.csv:2` | rows_processed=9884.1
- `2026-12-23T10:00:00+00:00` | **E-009** | `nova_ledger_transform` | `metrics.csv:3` | rows_processed=9939.47
- `2026-12-24T10:00:00+00:00` | **E-010** | `nova_ledger_transform` | `metrics.csv:4` | rows_processed=10139.06
- `2026-12-25T10:00:00+00:00` | **E-011** | `nova_ledger_transform` | `metrics.csv:5` | rows_processed=10239.08
- `2026-12-26T10:00:00+00:00` | **E-012** | `nova_ledger_transform` | `metrics.csv:6` | rows_processed=10203.19
- `2026-12-27T09:35:00+00:00` | **E-002** | `nova_ledger_ingest` | `logs.jsonl:1` | [INFO] Heartbeat ok for nova_ledger_ingest batch=1000
- `2026-12-27T09:40:00+00:00` | **E-003** | `nova_ledger_transform` | `logs.jsonl:2` | [INFO] Heartbeat ok for nova_ledger_transform batch=1001
- `2026-12-27T09:45:00+00:00` | **E-004** | `nova_ledger_transform` | `logs.jsonl:3` | [INFO] Heartbeat ok for nova_ledger_transform batch=1002
- `2026-12-27T09:50:00+00:00` | **E-005** | `nova_ledger_ingest` | `logs.jsonl:4` | [ERROR] Cloud storage PutObject failed: 503 SlowDown quota exceeded
- `2026-12-27T09:50:00+00:00` | **E-006** | `nova_ledger_ingest` | `logs.jsonl:5` | [INFO] Heartbeat ok for nova_ledger_ingest batch=1003
- `2026-12-27T09:57:00+00:00` | **E-007** | `nova_ledger_transform` | `logs.jsonl:6` | [ERROR] Failed to read input partition from cloud bucket
- `2026-12-27T10:00:00+00:00` | **E-001** | `nova_ledger_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=nova_ledger_transform metric=rows_processed value=0.0 historical_mean=10080.98 deviation_percent=-100.00% severity=critical. message=nova_ledger_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-013** | `nova_ledger_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `nova_ledger_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=nova_ledger_transform metric=rows_processed value=0.0 historical_mean=10080.98 deviation_percent=-100.00% severity=critical. message=nova_ledger_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `nova_ledger_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for nova_ledger_ingest batch=1000
- **E-003** (`logs.jsonl:2`, `nova_ledger_transform`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for nova_ledger_transform batch=1001
- **E-004** (`logs.jsonl:3`, `nova_ledger_transform`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for nova_ledger_transform batch=1002
- **E-005** (`logs.jsonl:4`, `nova_ledger_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] Cloud storage PutObject failed: 503 SlowDown quota exceeded
- **E-006** (`logs.jsonl:5`, `nova_ledger_ingest`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for nova_ledger_ingest batch=1003
- **E-007** (`logs.jsonl:6`, `nova_ledger_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Failed to read input partition from cloud bucket
- **E-008** (`metrics.csv:2`, `nova_ledger_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=9884.1
- **E-009** (`metrics.csv:3`, `nova_ledger_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=9939.47
- **E-010** (`metrics.csv:4`, `nova_ledger_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=10139.06
- **E-011** (`metrics.csv:5`, `nova_ledger_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=10239.08
- **E-012** (`metrics.csv:6`, `nova_ledger_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=10203.19
- **E-013** (`metrics.csv:7`, `nova_ledger_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
