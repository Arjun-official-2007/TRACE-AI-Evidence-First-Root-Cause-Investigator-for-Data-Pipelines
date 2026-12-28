# TRACE AI Incident Report — `meridian_orders_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `data_pipeline`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=10024.19, z=75.85, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
Upstream DAG scheduler missed its trigger window, causing the upstream ingest partition not to be scheduled, resulting in zero rows processed by meridian_orders_transform.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. [ERROR] DAG scheduler missed trigger window; upstream job never ran *(Evidence: E-003)*
2. [ERROR] Upstream partition not scheduled *(Evidence: E-005)*
3. rows_processed=0 *(Evidence: E-011)*
4. Alert detected at time=2026-12-27T10:00:00+00:00 service=meridian_orders_transform metric=rows_processed value=0.0 historical_mean=10024.19 deviation_percent=-100.00% severity=critical. message=meridian_orders_transform rows_processed dropped to 0 *(Evidence: E-001)*

## What would disprove this
- [holds] The upstream ingest job missed its run due to a scheduler issue before the transform job checked for the partition. *(Evidence: E-003, E-005)*
- [holds] The rows processed metric for meridian_orders_transform dropped to zero at the time of the incident. *(Evidence: E-001, E-011)*

## Hypotheses
- **[supported]** The DAG scheduler missed its trigger window, so the upstream ingest job never ran, resulting in no rows for meridian_orders_transform. (supporting: E-003, E-005, E-011; contradicting: none)
- **[rejected]** The meridian_orders_transform job failed internally, independent of upstream scheduling, causing zero rows processed. (supporting: none; contradicting: E-003, E-005)

## Why Not the Other Causes?
- The meridian_orders_transform job failed internally, independent of upstream scheduling, causing zero rows processed. — contradicted by: E-003, E-005

## Missing Evidence
- None

## Downstream Impact
- `meridian_orders_mart`
- `meridian_orders_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-006** | `meridian_orders_transform` | `metrics.csv:2` | rows_processed=10122.68
- `2026-12-23T10:00:00+00:00` | **E-007** | `meridian_orders_transform` | `metrics.csv:3` | rows_processed=9808.43
- `2026-12-24T10:00:00+00:00` | **E-008** | `meridian_orders_transform` | `metrics.csv:4` | rows_processed=10082.07
- `2026-12-25T10:00:00+00:00` | **E-009** | `meridian_orders_transform` | `metrics.csv:5` | rows_processed=10167.81
- `2026-12-26T10:00:00+00:00` | **E-010** | `meridian_orders_transform` | `metrics.csv:6` | rows_processed=9939.94
- `2026-12-27T09:45:00+00:00` | **E-002** | `meridian_orders_transform` | `logs.jsonl:3` | [INFO] Heartbeat ok for meridian_orders_transform batch=1002
- `2026-12-27T09:50:00+00:00` | **E-003** | `meridian_orders_ingest` | `logs.jsonl:4` | [ERROR] DAG scheduler missed trigger window; upstream job never ran
- `2026-12-27T09:50:00+00:00` | **E-004** | `meridian_orders_transform` | `logs.jsonl:5` | [INFO] Heartbeat ok for meridian_orders_transform batch=1003
- `2026-12-27T09:57:00+00:00` | **E-005** | `meridian_orders_transform` | `logs.jsonl:6` | [ERROR] Upstream partition not scheduled
- `2026-12-27T10:00:00+00:00` | **E-001** | `meridian_orders_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=meridian_orders_transform metric=rows_processed value=0.0 historical_mean=10024.19 deviation_percent=-100.00% severity=critical. message=meridian_orders_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-011** | `meridian_orders_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `meridian_orders_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=meridian_orders_transform metric=rows_processed value=0.0 historical_mean=10024.19 deviation_percent=-100.00% severity=critical. message=meridian_orders_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:3`, `meridian_orders_transform`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for meridian_orders_transform batch=1002
- **E-003** (`logs.jsonl:4`, `meridian_orders_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] DAG scheduler missed trigger window; upstream job never ran
- **E-004** (`logs.jsonl:5`, `meridian_orders_transform`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for meridian_orders_transform batch=1003
- **E-005** (`logs.jsonl:6`, `meridian_orders_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Upstream partition not scheduled
- **E-006** (`metrics.csv:2`, `meridian_orders_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=10122.68
- **E-007** (`metrics.csv:3`, `meridian_orders_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=9808.43
- **E-008** (`metrics.csv:4`, `meridian_orders_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=10082.07
- **E-009** (`metrics.csv:5`, `meridian_orders_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=10167.81
- **E-010** (`metrics.csv:6`, `meridian_orders_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=9939.94
- **E-011** (`metrics.csv:7`, `meridian_orders_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
