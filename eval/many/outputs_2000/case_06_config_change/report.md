# TRACE AI Incident Report — `meridian_orders_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `inconclusive`
- **Problem Type**: `unknown`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=9967.12, z=61.70, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)

## Root Cause
Investigation inconclusive because LLM providers were unavailable.

## Confidence
- **Level**: `low`
- **Reason**: LLM unavailable during investigation.

## Causal Chain
No verified causal chain established.

## What would disprove this
No disproof checks recorded.

## Hypotheses
No hypotheses recorded.

## Missing Evidence
- LLMUnavailable: groq: RateLimitError; groq: RateLimitError; gemini: ServerError; gemini: ServerError

## Downstream Impact
- `meridian_orders_mart`
- `meridian_orders_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-007** | `meridian_orders_transform` | `metrics.csv:2` | rows_processed=9825.68
- `2026-12-23T10:00:00+00:00` | **E-008** | `meridian_orders_transform` | `metrics.csv:3` | rows_processed=10088.98
- `2026-12-24T10:00:00+00:00` | **E-009** | `meridian_orders_transform` | `metrics.csv:4` | rows_processed=9758.21
- `2026-12-25T10:00:00+00:00` | **E-010** | `meridian_orders_transform` | `metrics.csv:5` | rows_processed=9967.57
- `2026-12-26T10:00:00+00:00` | **E-011** | `meridian_orders_transform` | `metrics.csv:6` | rows_processed=10195.14
- `2026-12-27T09:35:00+00:00` | **E-002** | `meridian_orders_transform` | `logs.jsonl:1` | [INFO] Heartbeat ok for meridian_orders_transform batch=1000
- `2026-12-27T09:40:00+00:00` | **E-003** | `meridian_orders_ingest` | `logs.jsonl:2` | [INFO] Heartbeat ok for meridian_orders_ingest batch=1001
- `2026-12-27T09:40:00+00:00` | **E-013** | `meridian_orders_transform` | `changes.json:1` | [config_update] Set MAX_BATCH_SIZE=0 in production env
- `2026-12-27T09:45:00+00:00` | **E-004** | `meridian_orders_ingest` | `logs.jsonl:3` | [INFO] Heartbeat ok for meridian_orders_ingest batch=1002
- `2026-12-27T09:50:00+00:00` | **E-005** | `meridian_orders_ingest` | `logs.jsonl:4` | [INFO] Heartbeat ok for meridian_orders_ingest batch=1003
- `2026-12-27T09:57:00+00:00` | **E-006** | `meridian_orders_transform` | `logs.jsonl:5` | [ERROR] Invalid config MAX_BATCH_SIZE=0; skipping batch
- `2026-12-27T10:00:00+00:00` | **E-001** | `meridian_orders_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=meridian_orders_transform metric=rows_processed value=0.0 historical_mean=9967.12 deviation_percent=-100.00% severity=critical. message=meridian_orders_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-012** | `meridian_orders_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `meridian_orders_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=meridian_orders_transform metric=rows_processed value=0.0 historical_mean=9967.12 deviation_percent=-100.00% severity=critical. message=meridian_orders_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `meridian_orders_transform`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for meridian_orders_transform batch=1000
- **E-003** (`logs.jsonl:2`, `meridian_orders_ingest`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for meridian_orders_ingest batch=1001
- **E-004** (`logs.jsonl:3`, `meridian_orders_ingest`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for meridian_orders_ingest batch=1002
- **E-005** (`logs.jsonl:4`, `meridian_orders_ingest`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for meridian_orders_ingest batch=1003
- **E-006** (`logs.jsonl:5`, `meridian_orders_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Invalid config MAX_BATCH_SIZE=0; skipping batch
- **E-007** (`metrics.csv:2`, `meridian_orders_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=9825.68
- **E-008** (`metrics.csv:3`, `meridian_orders_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=10088.98
- **E-009** (`metrics.csv:4`, `meridian_orders_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=9758.21
- **E-010** (`metrics.csv:5`, `meridian_orders_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=9967.57
- **E-011** (`metrics.csv:6`, `meridian_orders_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=10195.14
- **E-012** (`metrics.csv:7`, `meridian_orders_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-013** (`changes.json:1`, `meridian_orders_transform`, `2026-12-27T09:40:00+00:00`): [config_update] Set MAX_BATCH_SIZE=0 in production env
