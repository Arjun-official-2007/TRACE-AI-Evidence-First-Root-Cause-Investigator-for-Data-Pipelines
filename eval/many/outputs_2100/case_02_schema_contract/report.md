# TRACE AI Incident Report — `beacon_ledger_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `schema_contract`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=9852.97, z=100.97, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
A schema migration renamed the column user_ref to customer_uid in beacon_ledger_ingest, causing the beacon_ledger_transform service to raise a KeyError when expecting user_ref.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. A schema migration renamed the column user_ref to customer_uid in beacon_ledger_ingest. *(Evidence: E-011)*
2. The beacon_ledger_transform service raised a KeyError because the expected column 'user_ref' was not found in the upstream payload. *(Evidence: E-004)*
3. The rows_processed metric for beacon_ledger_transform dropped to 0. *(Evidence: E-001, E-010)*

## What would disprove this
- [holds] beacon_ledger_ingest experienced a schema migration renaming user_ref to customer_uid. *(Evidence: E-011)*
- [holds] beacon_ledger_transform logged a KeyError for 'user_ref'. *(Evidence: E-004)*
- [holds] rows_processed dropped to 0 for beacon_ledger_transform. *(Evidence: E-001, E-010)*

## Hypotheses
- **[supported]** The schema migration renaming user_ref to customer_uid broke the upstream payload format, causing a KeyError in beacon_ledger_transform and stopping processing. (supporting: E-004, E-011; contradicting: none)
- **[rejected]** The beacon_ledger_transform failure was caused by an outage or network disconnect of the ingest service. (supporting: E-002, E-003; contradicting: E-004)

## Why Not the Other Causes?
- The beacon_ledger_transform failure was caused by an outage or network disconnect of the ingest service. — contradicted by: E-004

## Missing Evidence
- None

## Downstream Impact
- `beacon_ledger_mart`
- `beacon_ledger_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-005** | `beacon_ledger_transform` | `metrics.csv:2` | rows_processed=9865.63
- `2026-12-23T10:00:00+00:00` | **E-006** | `beacon_ledger_transform` | `metrics.csv:3` | rows_processed=9782.3
- `2026-12-24T10:00:00+00:00` | **E-007** | `beacon_ledger_transform` | `metrics.csv:4` | rows_processed=10037.73
- `2026-12-25T10:00:00+00:00` | **E-008** | `beacon_ledger_transform` | `metrics.csv:5` | rows_processed=9777.58
- `2026-12-26T10:00:00+00:00` | **E-009** | `beacon_ledger_transform` | `metrics.csv:6` | rows_processed=9801.61
- `2026-12-27T09:35:00+00:00` | **E-002** | `beacon_ledger_ingest` | `logs.jsonl:1` | [INFO] Heartbeat ok for beacon_ledger_ingest batch=1000
- `2026-12-27T09:40:00+00:00` | **E-011** | `beacon_ledger_ingest` | `changes.json:1` | [schema_migration] Renamed column user_ref to customer_uid
- `2026-12-27T09:50:00+00:00` | **E-003** | `beacon_ledger_ingest` | `logs.jsonl:4` | [INFO] Heartbeat ok for beacon_ledger_ingest batch=1003
- `2026-12-27T09:57:00+00:00` | **E-004** | `beacon_ledger_transform` | `logs.jsonl:5` | [ERROR] KeyError: expected column 'user_ref' not found in upstream payload
- `2026-12-27T10:00:00+00:00` | **E-001** | `beacon_ledger_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=beacon_ledger_transform metric=rows_processed value=0.0 historical_mean=9852.97 deviation_percent=-100.00% severity=critical. message=beacon_ledger_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-010** | `beacon_ledger_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `beacon_ledger_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=beacon_ledger_transform metric=rows_processed value=0.0 historical_mean=9852.97 deviation_percent=-100.00% severity=critical. message=beacon_ledger_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `beacon_ledger_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for beacon_ledger_ingest batch=1000
- **E-003** (`logs.jsonl:4`, `beacon_ledger_ingest`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for beacon_ledger_ingest batch=1003
- **E-004** (`logs.jsonl:5`, `beacon_ledger_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] KeyError: expected column 'user_ref' not found in upstream payload
- **E-005** (`metrics.csv:2`, `beacon_ledger_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=9865.63
- **E-006** (`metrics.csv:3`, `beacon_ledger_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=9782.3
- **E-007** (`metrics.csv:4`, `beacon_ledger_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=10037.73
- **E-008** (`metrics.csv:5`, `beacon_ledger_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=9777.58
- **E-009** (`metrics.csv:6`, `beacon_ledger_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=9801.61
- **E-010** (`metrics.csv:7`, `beacon_ledger_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-011** (`changes.json:1`, `beacon_ledger_ingest`, `2026-12-27T09:40:00+00:00`): [schema_migration] Renamed column user_ref to customer_uid
