# TRACE AI Incident Report — `atlas_orders_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `auth_connectivity`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=9998.34, z=58.14, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)

## Root Cause
An expired OAuth token and a recent secret rotation caused authentication failures in atlas_orders_ingest, stopping upstream data ingestion and causing rows_processed to drop to 0 in atlas_orders_transform.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. A secret rotation for the upstream connector occurred for atlas_orders_ingest. *(Evidence: E-013)*
2. atlas_orders_ingest encountered a 401 Unauthorized error due to an expired OAuth token. *(Evidence: E-005)*
3. atlas_orders_transform rows_processed dropped to 0. *(Evidence: E-001, E-012)*

## What would disprove this
- [holds] atlas_orders_ingest experienced authentication failures before transform rows dropped *(Evidence: E-005, E-012)*
- [holds] secret rotation occurred prior to the ingest error *(Evidence: E-013, E-005)*

## Hypotheses
- **[supported]** An expired OAuth token and secret rotation caused authentication failures in upstream data ingestion, preventing downstream processing. (supporting: E-005, E-013; contradicting: none)
- **[rejected]** The drop in rows processed is due to a scheduled maintenance or bug in the transformation logic of atlas_orders_transform. (supporting: none; contradicting: E-005, E-013)

## Why Not the Other Causes?
- The drop in rows processed is due to a scheduled maintenance or bug in the transformation logic of atlas_orders_transform. — contradicted by: E-005, E-013

## Missing Evidence
- None

## Downstream Impact
- `atlas_orders_mart`
- `atlas_orders_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-007** | `atlas_orders_transform` | `metrics.csv:2` | rows_processed=9898.76
- `2026-12-23T10:00:00+00:00` | **E-008** | `atlas_orders_transform` | `metrics.csv:3` | rows_processed=9776.35
- `2026-12-24T10:00:00+00:00` | **E-009** | `atlas_orders_transform` | `metrics.csv:4` | rows_processed=9919.1
- `2026-12-25T10:00:00+00:00` | **E-010** | `atlas_orders_transform` | `metrics.csv:5` | rows_processed=10231.11
- `2026-12-26T10:00:00+00:00` | **E-011** | `atlas_orders_transform` | `metrics.csv:6` | rows_processed=10166.36
- `2026-12-27T09:35:00+00:00` | **E-002** | `atlas_orders_ingest` | `logs.jsonl:1` | [INFO] Heartbeat ok for atlas_orders_ingest batch=1000
- `2026-12-27T09:40:00+00:00` | **E-003** | `atlas_orders_transform` | `logs.jsonl:2` | [INFO] Heartbeat ok for atlas_orders_transform batch=1001
- `2026-12-27T09:40:00+00:00` | **E-013** | `atlas_orders_ingest` | `changes.json:1` | [secret_rotation] Rotated service account token for upstream connector
- `2026-12-27T09:45:00+00:00` | **E-004** | `atlas_orders_ingest` | `logs.jsonl:3` | [INFO] Heartbeat ok for atlas_orders_ingest batch=1002
- `2026-12-27T09:50:00+00:00` | **E-005** | `atlas_orders_ingest` | `logs.jsonl:4` | [ERROR] 401 Unauthorized: expired OAuth token
- `2026-12-27T09:50:00+00:00` | **E-006** | `atlas_orders_ingest` | `logs.jsonl:5` | [INFO] Heartbeat ok for atlas_orders_ingest batch=1003
- `2026-12-27T10:00:00+00:00` | **E-001** | `atlas_orders_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_orders_transform metric=rows_processed value=0.0 historical_mean=9998.34 deviation_percent=-100.00% severity=critical. message=atlas_orders_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-012** | `atlas_orders_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `atlas_orders_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_orders_transform metric=rows_processed value=0.0 historical_mean=9998.34 deviation_percent=-100.00% severity=critical. message=atlas_orders_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `atlas_orders_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for atlas_orders_ingest batch=1000
- **E-003** (`logs.jsonl:2`, `atlas_orders_transform`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for atlas_orders_transform batch=1001
- **E-004** (`logs.jsonl:3`, `atlas_orders_ingest`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for atlas_orders_ingest batch=1002
- **E-005** (`logs.jsonl:4`, `atlas_orders_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] 401 Unauthorized: expired OAuth token
- **E-006** (`logs.jsonl:5`, `atlas_orders_ingest`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for atlas_orders_ingest batch=1003
- **E-007** (`metrics.csv:2`, `atlas_orders_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=9898.76
- **E-008** (`metrics.csv:3`, `atlas_orders_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=9776.35
- **E-009** (`metrics.csv:4`, `atlas_orders_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=9919.1
- **E-010** (`metrics.csv:5`, `atlas_orders_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=10231.11
- **E-011** (`metrics.csv:6`, `atlas_orders_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=10166.36
- **E-012** (`metrics.csv:7`, `atlas_orders_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-013** (`changes.json:1`, `atlas_orders_ingest`, `2026-12-27T09:40:00+00:00`): [secret_rotation] Rotated service account token for upstream connector
