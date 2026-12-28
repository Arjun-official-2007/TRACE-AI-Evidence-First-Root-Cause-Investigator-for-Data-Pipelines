# TRACE AI Incident Report — `atlas_ledger_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `data_quality`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=10042.66, z=117.48, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)

## Root Cause
98% of incoming rows have NULL primary key and were quarantined, causing zero valid rows after the null-key filter and resulting in zero rows processed.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. 98% of incoming rows have NULL primary key and were quarantined. *(Evidence: E-005)*
2. There are zero valid rows after the null-key filter in atlas_ledger_transform. *(Evidence: E-006)*
3. atlas_ledger_transform rows_processed dropped to 0. *(Evidence: E-001, E-012)*

## What would disprove this
- [holds] atlas_ledger_ingest logs show quarantine warning due to null primary keys *(Evidence: E-005)*
- [holds] atlas_ledger_transform logs indicate zero valid rows after the filter *(Evidence: E-006)*
- [holds] metrics show rows_processed equals 0 for atlas_ledger_transform *(Evidence: E-001, E-012)*

## Hypotheses
- **[supported]** Source data quality issue where incoming rows have NULL primary keys, leading to zero rows processed after filtering. (supporting: E-005, E-006, E-012; contradicting: none)
- **[rejected]** An upstream database connectivity failure caused no data to be ingested. (supporting: none; contradicting: E-005, E-006)

## Why Not the Other Causes?
- An upstream database connectivity failure caused no data to be ingested. — contradicted by: E-005, E-006

## Missing Evidence
- None

## Downstream Impact
- `atlas_ledger_mart`
- `atlas_ledger_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-007** | `atlas_ledger_transform` | `metrics.csv:2` | rows_processed=9929.39
- `2026-12-23T10:00:00+00:00` | **E-008** | `atlas_ledger_transform` | `metrics.csv:3` | rows_processed=10084.3
- `2026-12-24T10:00:00+00:00` | **E-009** | `atlas_ledger_transform` | `metrics.csv:4` | rows_processed=10001.88
- `2026-12-25T10:00:00+00:00` | **E-010** | `atlas_ledger_transform` | `metrics.csv:5` | rows_processed=10015.22
- `2026-12-26T10:00:00+00:00` | **E-011** | `atlas_ledger_transform` | `metrics.csv:6` | rows_processed=10182.5
- `2026-12-27T09:35:00+00:00` | **E-002** | `atlas_ledger_ingest` | `logs.jsonl:1` | [INFO] Heartbeat ok for atlas_ledger_ingest batch=1000
- `2026-12-27T09:40:00+00:00` | **E-003** | `atlas_ledger_ingest` | `logs.jsonl:2` | [INFO] Heartbeat ok for atlas_ledger_ingest batch=1001
- `2026-12-27T09:45:00+00:00` | **E-004** | `atlas_ledger_ingest` | `logs.jsonl:3` | [INFO] Heartbeat ok for atlas_ledger_ingest batch=1002
- `2026-12-27T09:50:00+00:00` | **E-005** | `atlas_ledger_ingest` | `logs.jsonl:4` | [WARN] 98% of incoming rows have NULL primary key; quarantined
- `2026-12-27T09:57:00+00:00` | **E-006** | `atlas_ledger_transform` | `logs.jsonl:6` | [ERROR] Zero valid rows after null-key filter
- `2026-12-27T10:00:00+00:00` | **E-001** | `atlas_ledger_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_ledger_transform metric=rows_processed value=0.0 historical_mean=10042.66 deviation_percent=-100.00% severity=critical. message=atlas_ledger_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-012** | `atlas_ledger_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `atlas_ledger_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_ledger_transform metric=rows_processed value=0.0 historical_mean=10042.66 deviation_percent=-100.00% severity=critical. message=atlas_ledger_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `atlas_ledger_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for atlas_ledger_ingest batch=1000
- **E-003** (`logs.jsonl:2`, `atlas_ledger_ingest`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for atlas_ledger_ingest batch=1001
- **E-004** (`logs.jsonl:3`, `atlas_ledger_ingest`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for atlas_ledger_ingest batch=1002
- **E-005** (`logs.jsonl:4`, `atlas_ledger_ingest`, `2026-12-27T09:50:00+00:00`): [WARN] 98% of incoming rows have NULL primary key; quarantined
- **E-006** (`logs.jsonl:6`, `atlas_ledger_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Zero valid rows after null-key filter
- **E-007** (`metrics.csv:2`, `atlas_ledger_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=9929.39
- **E-008** (`metrics.csv:3`, `atlas_ledger_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=10084.3
- **E-009** (`metrics.csv:4`, `atlas_ledger_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=10001.88
- **E-010** (`metrics.csv:5`, `atlas_ledger_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=10015.22
- **E-011** (`metrics.csv:6`, `atlas_ledger_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=10182.5
- **E-012** (`metrics.csv:7`, `atlas_ledger_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
