# TRACE AI Incident Report — `beacon_orders_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `data_pipeline`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=9964.23, z=61.70, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
The DAG scheduler missed the trigger window and the upstream job never ran, causing the upstream partition not to be scheduled and rows processed to drop to 0.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. The DAG scheduler missed the trigger window and the upstream job never ran. *(Evidence: E-004)*
2. The upstream partition was not scheduled. *(Evidence: E-005)*
3. The beacon_orders_transform rows_processed dropped to 0. *(Evidence: E-001, E-011)*

## What would disprove this
- [holds] The DAG scheduler for beacon_orders_ingest logged a missed trigger window error before the drop in rows. *(Evidence: E-004)*
- [holds] The beacon_orders_transform service logged that the upstream partition was not scheduled. *(Evidence: E-005)*
- [holds] The rows_processed metric for beacon_orders_transform recorded a value of 0 at the time of the alert. *(Evidence: E-001, E-011)*

## Hypotheses
- **[supported]** The DAG scheduler missed the trigger window causing the upstream job to not run, which led to 0 rows processed. (supporting: E-004, E-005, E-011; contradicting: none)
- **[rejected]** An application code error in the transform job caused rows_processed to drop to 0. (supporting: none; contradicting: E-005)

## Why Not the Other Causes?
- An application code error in the transform job caused rows_processed to drop to 0. — contradicted by: E-005

## Missing Evidence
- None

## Downstream Impact
- `beacon_orders_mart`
- `beacon_orders_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-006** | `beacon_orders_transform` | `metrics.csv:2` | rows_processed=10174.82
- `2026-12-23T10:00:00+00:00` | **E-007** | `beacon_orders_transform` | `metrics.csv:3` | rows_processed=9837.48
- `2026-12-24T10:00:00+00:00` | **E-008** | `beacon_orders_transform` | `metrics.csv:4` | rows_processed=9898.19
- `2026-12-25T10:00:00+00:00` | **E-009** | `beacon_orders_transform` | `metrics.csv:5` | rows_processed=9774.38
- `2026-12-26T10:00:00+00:00` | **E-010** | `beacon_orders_transform` | `metrics.csv:6` | rows_processed=10136.27
- `2026-12-27T09:35:00+00:00` | **E-002** | `beacon_orders_ingest` | `logs.jsonl:1` | [INFO] Heartbeat ok for beacon_orders_ingest batch=1000
- `2026-12-27T09:45:00+00:00` | **E-003** | `beacon_orders_transform` | `logs.jsonl:3` | [INFO] Heartbeat ok for beacon_orders_transform batch=1002
- `2026-12-27T09:50:00+00:00` | **E-004** | `beacon_orders_ingest` | `logs.jsonl:4` | [ERROR] DAG scheduler missed trigger window; upstream job never ran
- `2026-12-27T09:57:00+00:00` | **E-005** | `beacon_orders_transform` | `logs.jsonl:6` | [ERROR] Upstream partition not scheduled
- `2026-12-27T10:00:00+00:00` | **E-001** | `beacon_orders_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=beacon_orders_transform metric=rows_processed value=0.0 historical_mean=9964.23 deviation_percent=-100.00% severity=critical. message=beacon_orders_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-011** | `beacon_orders_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `beacon_orders_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=beacon_orders_transform metric=rows_processed value=0.0 historical_mean=9964.23 deviation_percent=-100.00% severity=critical. message=beacon_orders_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `beacon_orders_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for beacon_orders_ingest batch=1000
- **E-003** (`logs.jsonl:3`, `beacon_orders_transform`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for beacon_orders_transform batch=1002
- **E-004** (`logs.jsonl:4`, `beacon_orders_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] DAG scheduler missed trigger window; upstream job never ran
- **E-005** (`logs.jsonl:6`, `beacon_orders_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Upstream partition not scheduled
- **E-006** (`metrics.csv:2`, `beacon_orders_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=10174.82
- **E-007** (`metrics.csv:3`, `beacon_orders_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=9837.48
- **E-008** (`metrics.csv:4`, `beacon_orders_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=9898.19
- **E-009** (`metrics.csv:5`, `beacon_orders_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=9774.38
- **E-010** (`metrics.csv:6`, `beacon_orders_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=10136.27
- **E-011** (`metrics.csv:7`, `beacon_orders_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
