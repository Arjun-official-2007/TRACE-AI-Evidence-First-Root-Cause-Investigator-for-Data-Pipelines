# TRACE AI Incident Report — `atlas_events_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `schema_contract`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=10121.11, z=121.89, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
The schema migration renamed column "account_id" to "customer_uid", causing the transform job to raise a KeyError and process zero rows.

## Confidence
- **Level**: `medium`
- **Reason**: Medium confidence (2/4): evidence from 2+ files, cited change or upstream service.

## Causal Chain
1. Schema migration renamed column 'account_id' to 'customer_uid'. *(Evidence: E-012)*
2. atlas_events_transform raised KeyError: expected column 'account_id' not found in upstream payload. *(Evidence: E-005)*
3. rows_processed metric for atlas_events_transform recorded as 0. *(Evidence: E-011)*
4. Alert triggered indicating rows_processed dropped to 0. *(Evidence: E-001)*

## What would disprove this
- [holds] The schema migration occurred prior to the transformation error. *(Evidence: E-005, E-012)*
- [holds] The transformation job dropped rows processed to zero after raising the KeyError. *(Evidence: E-001, E-005, E-011)*

## Hypotheses
- **[supported]** The recent schema migration that renamed 'account_id' to 'customer_uid' caused the KeyError in atlas_events_transform, leading to zero rows processed. (supporting: E-012, E-005, E-011, E-001; contradicting: none)
- **[unknown]** The zero rows_processed was caused by an upstream payload missing the 'account_id' column unrelated to the schema change. (supporting: E-005, E-011; contradicting: E-012)

## Missing Evidence
- Upstream payload schema after rename
- Ingest job logs showing column usage

## Downstream Impact
- `atlas_events_mart`
- `atlas_events_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-006** | `atlas_events_transform` | `metrics.csv:2` | rows_processed=10090.69
- `2026-12-23T10:00:00+00:00` | **E-007** | `atlas_events_transform` | `metrics.csv:3` | rows_processed=10270.27
- `2026-12-24T10:00:00+00:00` | **E-008** | `atlas_events_transform` | `metrics.csv:4` | rows_processed=10055.91
- `2026-12-25T10:00:00+00:00` | **E-009** | `atlas_events_transform` | `metrics.csv:5` | rows_processed=10041.34
- `2026-12-26T10:00:00+00:00` | **E-010** | `atlas_events_transform` | `metrics.csv:6` | rows_processed=10147.32
- `2026-12-27T09:40:00+00:00` | **E-002** | `atlas_events_ingest` | `logs.jsonl:2` | [INFO] Heartbeat ok for atlas_events_ingest batch=1001
- `2026-12-27T09:40:00+00:00` | **E-012** | `atlas_events_ingest` | `changes.json:1` | [schema_migration] Renamed column account_id to customer_uid
- `2026-12-27T09:45:00+00:00` | **E-003** | `atlas_events_ingest` | `logs.jsonl:3` | [INFO] Heartbeat ok for atlas_events_ingest batch=1002
- `2026-12-27T09:50:00+00:00` | **E-004** | `atlas_events_transform` | `logs.jsonl:4` | [INFO] Heartbeat ok for atlas_events_transform batch=1003
- `2026-12-27T09:57:00+00:00` | **E-005** | `atlas_events_transform` | `logs.jsonl:5` | [ERROR] KeyError: expected column 'account_id' not found in upstream payload
- `2026-12-27T10:00:00+00:00` | **E-001** | `atlas_events_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_events_transform metric=rows_processed value=0.0 historical_mean=10121.11 deviation_percent=-100.00% severity=critical. message=atlas_events_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-011** | `atlas_events_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `atlas_events_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_events_transform metric=rows_processed value=0.0 historical_mean=10121.11 deviation_percent=-100.00% severity=critical. message=atlas_events_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:2`, `atlas_events_ingest`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for atlas_events_ingest batch=1001
- **E-003** (`logs.jsonl:3`, `atlas_events_ingest`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for atlas_events_ingest batch=1002
- **E-004** (`logs.jsonl:4`, `atlas_events_transform`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for atlas_events_transform batch=1003
- **E-005** (`logs.jsonl:5`, `atlas_events_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] KeyError: expected column 'account_id' not found in upstream payload
- **E-006** (`metrics.csv:2`, `atlas_events_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=10090.69
- **E-007** (`metrics.csv:3`, `atlas_events_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=10270.27
- **E-008** (`metrics.csv:4`, `atlas_events_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=10055.91
- **E-009** (`metrics.csv:5`, `atlas_events_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=10041.34
- **E-010** (`metrics.csv:6`, `atlas_events_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=10147.32
- **E-011** (`metrics.csv:7`, `atlas_events_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-012** (`changes.json:1`, `atlas_events_ingest`, `2026-12-27T09:40:00+00:00`): [schema_migration] Renamed column account_id to customer_uid
