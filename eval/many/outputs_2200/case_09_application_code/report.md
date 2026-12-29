# TRACE AI Incident Report — `nova_sessions_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `application_code`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=9987.62, z=42.32, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
A ZeroDivisionError exception in worker_parser.py line 142 caused the nova_sessions_transform job to fail and process zero rows after a code release.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. Deployed v2.4.1 worker parser. *(Evidence: E-011)*
2. ZeroDivisionError occurred in worker_parser.py line 142. *(Evidence: E-004)*
3. nova_sessions_transform rows_processed dropped to 0. *(Evidence: E-001, E-010)*

## What would disprove this
- [holds] The code deployment occurred before the ZeroDivisionError was logged. *(Evidence: E-011, E-004)*
- [holds] The ZeroDivisionError occurred in the nova_sessions_transform service. *(Evidence: E-004)*
- [holds] Rows processed dropped to zero concurrently with the error. *(Evidence: E-001, E-004, E-010)*

## Hypotheses
- **[supported]** A bug in the newly deployed worker parser caused a ZeroDivisionError, leading to zero rows processed. (supporting: E-004, E-011, E-010; contradicting: none)
- **[rejected]** Upstream service failure caused nova_sessions_transform to receive no data. (supporting: E-002, E-003; contradicting: E-004, E-011)

## Why Not the Other Causes?
- Upstream service failure caused nova_sessions_transform to receive no data. — contradicted by: E-004, E-011

## Missing Evidence
- None

## Downstream Impact
- `nova_sessions_mart`
- `nova_sessions_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-005** | `nova_sessions_transform` | `metrics.csv:2` | rows_processed=9828.9
- `2026-12-23T10:00:00+00:00` | **E-006** | `nova_sessions_transform` | `metrics.csv:3` | rows_processed=10273.54
- `2026-12-24T10:00:00+00:00` | **E-007** | `nova_sessions_transform` | `metrics.csv:4` | rows_processed=9734.26
- `2026-12-25T10:00:00+00:00` | **E-008** | `nova_sessions_transform` | `metrics.csv:5` | rows_processed=10273.67
- `2026-12-26T10:00:00+00:00` | **E-009** | `nova_sessions_transform` | `metrics.csv:6` | rows_processed=9827.71
- `2026-12-27T09:40:00+00:00` | **E-002** | `nova_sessions_ingest` | `logs.jsonl:2` | [INFO] Heartbeat ok for nova_sessions_ingest batch=1001
- `2026-12-27T09:40:00+00:00` | **E-011** | `nova_sessions_transform` | `changes.json:1` | [code_release] Deployed v2.4.1 worker parser
- `2026-12-27T09:45:00+00:00` | **E-003** | `nova_sessions_ingest` | `logs.jsonl:3` | [INFO] Heartbeat ok for nova_sessions_ingest batch=1002
- `2026-12-27T09:57:00+00:00` | **E-004** | `nova_sessions_transform` | `logs.jsonl:5` | [ERROR] ZeroDivisionError in worker_parser.py line 142
- `2026-12-27T10:00:00+00:00` | **E-001** | `nova_sessions_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=nova_sessions_transform metric=rows_processed value=0.0 historical_mean=9987.62 deviation_percent=-100.00% severity=critical. message=nova_sessions_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-010** | `nova_sessions_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `nova_sessions_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=nova_sessions_transform metric=rows_processed value=0.0 historical_mean=9987.62 deviation_percent=-100.00% severity=critical. message=nova_sessions_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:2`, `nova_sessions_ingest`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for nova_sessions_ingest batch=1001
- **E-003** (`logs.jsonl:3`, `nova_sessions_ingest`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for nova_sessions_ingest batch=1002
- **E-004** (`logs.jsonl:5`, `nova_sessions_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] ZeroDivisionError in worker_parser.py line 142
- **E-005** (`metrics.csv:2`, `nova_sessions_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=9828.9
- **E-006** (`metrics.csv:3`, `nova_sessions_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=10273.54
- **E-007** (`metrics.csv:4`, `nova_sessions_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=9734.26
- **E-008** (`metrics.csv:5`, `nova_sessions_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=10273.67
- **E-009** (`metrics.csv:6`, `nova_sessions_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=9827.71
- **E-010** (`metrics.csv:7`, `nova_sessions_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-011** (`changes.json:1`, `nova_sessions_transform`, `2026-12-27T09:40:00+00:00`): [code_release] Deployed v2.4.1 worker parser
