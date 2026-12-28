# TRACE AI Incident Report — `cobalt_orders_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `api_dependency`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=9994.74, z=84.82, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
The external upstream API api.cobalt-orders.internal returned HTTP 429 Too Many Requests, causing upstream ingest to produce 0 rows and cobalt_orders_transform rows_processed to drop to 0.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. cobalt_orders_ingest received HTTP 429 Too Many Requests from api.cobalt-orders.internal. *(Evidence: E-004)*
2. Upstream ingest produced 0 rows due to external API rate limit. *(Evidence: E-006)*
3. cobalt_orders_transform rows_processed dropped to 0. *(Evidence: E-001, E-012)*

## What would disprove this
- [holds] E-004 timestamp precedes E-006 timestamp, indicating the 429 error occurred before the upstream ingest produced 0 rows *(Evidence: E-004, E-006)*
- [holds] Rows_processed metric dropped to 0 after upstream ingest produced 0 rows, linking the two events *(Evidence: E-001, E-006)*
- [unknown] No evidence of other internal errors that could explain the zero rows besides the API rate limit *(Evidence: none)*

## Hypotheses
- **[supported]** The external API api.cobalt-orders.internal rate-limited the ingest service with HTTP 429, leading to zero rows processed by the transform job. (supporting: E-004, E-006, E-012; contradicting: none)
- **[rejected]** An internal code bug in cobalt_orders_transform caused rows_processed to drop to 0 independently of the upstream API. (supporting: none; contradicting: E-006)

## Why Not the Other Causes?
- An internal code bug in cobalt_orders_transform caused rows_processed to drop to 0 independently of the upstream API. — contradicted by: E-006

## Missing Evidence
- None

## Downstream Impact
- `cobalt_orders_mart`
- `cobalt_orders_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-007** | `cobalt_orders_transform` | `metrics.csv:2` | rows_processed=10091.66
- `2026-12-23T10:00:00+00:00` | **E-008** | `cobalt_orders_transform` | `metrics.csv:3` | rows_processed=10090.73
- `2026-12-24T10:00:00+00:00` | **E-009** | `cobalt_orders_transform` | `metrics.csv:4` | rows_processed=10088.17
- `2026-12-25T10:00:00+00:00` | **E-010** | `cobalt_orders_transform` | `metrics.csv:5` | rows_processed=9828.31
- `2026-12-26T10:00:00+00:00` | **E-011** | `cobalt_orders_transform` | `metrics.csv:6` | rows_processed=9874.81
- `2026-12-27T09:35:00+00:00` | **E-002** | `cobalt_orders_ingest` | `logs.jsonl:1` | [INFO] Heartbeat ok for cobalt_orders_ingest batch=1000
- `2026-12-27T09:40:00+00:00` | **E-003** | `cobalt_orders_transform` | `logs.jsonl:2` | [INFO] Heartbeat ok for cobalt_orders_transform batch=1001
- `2026-12-27T09:50:00+00:00` | **E-004** | `cobalt_orders_ingest` | `logs.jsonl:4` | [ERROR] HTTP 429 Too Many Requests from api.cobalt-orders.internal
- `2026-12-27T09:50:00+00:00` | **E-005** | `cobalt_orders_transform` | `logs.jsonl:5` | [INFO] Heartbeat ok for cobalt_orders_transform batch=1003
- `2026-12-27T09:57:00+00:00` | **E-006** | `cobalt_orders_transform` | `logs.jsonl:6` | [ERROR] Upstream ingest produced 0 rows due to external API rate limit
- `2026-12-27T10:00:00+00:00` | **E-001** | `cobalt_orders_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=cobalt_orders_transform metric=rows_processed value=0.0 historical_mean=9994.74 deviation_percent=-100.00% severity=critical. message=cobalt_orders_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-012** | `cobalt_orders_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `cobalt_orders_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=cobalt_orders_transform metric=rows_processed value=0.0 historical_mean=9994.74 deviation_percent=-100.00% severity=critical. message=cobalt_orders_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `cobalt_orders_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for cobalt_orders_ingest batch=1000
- **E-003** (`logs.jsonl:2`, `cobalt_orders_transform`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for cobalt_orders_transform batch=1001
- **E-004** (`logs.jsonl:4`, `cobalt_orders_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] HTTP 429 Too Many Requests from api.cobalt-orders.internal
- **E-005** (`logs.jsonl:5`, `cobalt_orders_transform`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for cobalt_orders_transform batch=1003
- **E-006** (`logs.jsonl:6`, `cobalt_orders_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Upstream ingest produced 0 rows due to external API rate limit
- **E-007** (`metrics.csv:2`, `cobalt_orders_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=10091.66
- **E-008** (`metrics.csv:3`, `cobalt_orders_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=10090.73
- **E-009** (`metrics.csv:4`, `cobalt_orders_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=10088.17
- **E-010** (`metrics.csv:5`, `cobalt_orders_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=9828.31
- **E-011** (`metrics.csv:6`, `cobalt_orders_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=9874.81
- **E-012** (`metrics.csv:7`, `cobalt_orders_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
