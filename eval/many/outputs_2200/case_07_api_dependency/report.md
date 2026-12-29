# TRACE AI Incident Report — `meridian_ledger_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `api_dependency`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=9991.83, z=63.76, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
The external upstream API api.meridian-ledger.internal returned HTTP 429 Too Many Requests, causing the upstream ingest service to produce 0 rows, which subsequently led to meridian_ledger_transform processing 0 rows.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. meridian_ledger_ingest received HTTP 429 Too Many Requests from api.meridian-ledger.internal. *(Evidence: E-004)*
2. Upstream ingest produced 0 rows due to external API rate limit. *(Evidence: E-006)*
3. meridian_ledger_transform rows_processed dropped to 0. *(Evidence: E-001, E-012)*

## What would disprove this
- [holds] The external upstream API returned HTTP 429 Too Many Requests. *(Evidence: E-004)*
- [holds] Upstream ingest produced zero rows due to the API rate limit. *(Evidence: E-006)*
- [holds] meridian_ledger_transform rows_processed metric dropped to zero. *(Evidence: E-001, E-012)*

## Hypotheses
- **[supported]** The upstream API returned HTTP 429 rate limit errors, preventing the ingest service from fetching data and causing the transform service to process zero rows. (supporting: E-004, E-006, E-012; contradicting: none)
- **[rejected]** The transform service failed internally due to an application code bug causing rows_processed to drop to 0. (supporting: none; contradicting: E-006)

## Why Not the Other Causes?
- The transform service failed internally due to an application code bug causing rows_processed to drop to 0. — contradicted by: E-006

## Missing Evidence
- None

## Downstream Impact
- `meridian_ledger_mart`
- `meridian_ledger_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-007** | `meridian_ledger_transform` | `metrics.csv:2` | rows_processed=10271.69
- `2026-12-23T10:00:00+00:00` | **E-008** | `meridian_ledger_transform` | `metrics.csv:3` | rows_processed=9845.12
- `2026-12-24T10:00:00+00:00` | **E-009** | `meridian_ledger_transform` | `metrics.csv:4` | rows_processed=10020.46
- `2026-12-25T10:00:00+00:00` | **E-010** | `meridian_ledger_transform` | `metrics.csv:5` | rows_processed=9978.11
- `2026-12-26T10:00:00+00:00` | **E-011** | `meridian_ledger_transform` | `metrics.csv:6` | rows_processed=9843.78
- `2026-12-27T09:35:00+00:00` | **E-002** | `meridian_ledger_transform` | `logs.jsonl:1` | [INFO] Heartbeat ok for meridian_ledger_transform batch=1000
- `2026-12-27T09:40:00+00:00` | **E-003** | `meridian_ledger_ingest` | `logs.jsonl:2` | [INFO] Heartbeat ok for meridian_ledger_ingest batch=1001
- `2026-12-27T09:50:00+00:00` | **E-004** | `meridian_ledger_ingest` | `logs.jsonl:4` | [ERROR] HTTP 429 Too Many Requests from api.meridian-ledger.internal
- `2026-12-27T09:50:00+00:00` | **E-005** | `meridian_ledger_transform` | `logs.jsonl:5` | [INFO] Heartbeat ok for meridian_ledger_transform batch=1003
- `2026-12-27T09:57:00+00:00` | **E-006** | `meridian_ledger_transform` | `logs.jsonl:6` | [ERROR] Upstream ingest produced 0 rows due to external API rate limit
- `2026-12-27T10:00:00+00:00` | **E-001** | `meridian_ledger_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=meridian_ledger_transform metric=rows_processed value=0.0 historical_mean=9991.83 deviation_percent=-100.00% severity=critical. message=meridian_ledger_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-012** | `meridian_ledger_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `meridian_ledger_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=meridian_ledger_transform metric=rows_processed value=0.0 historical_mean=9991.83 deviation_percent=-100.00% severity=critical. message=meridian_ledger_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `meridian_ledger_transform`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for meridian_ledger_transform batch=1000
- **E-003** (`logs.jsonl:2`, `meridian_ledger_ingest`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for meridian_ledger_ingest batch=1001
- **E-004** (`logs.jsonl:4`, `meridian_ledger_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] HTTP 429 Too Many Requests from api.meridian-ledger.internal
- **E-005** (`logs.jsonl:5`, `meridian_ledger_transform`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for meridian_ledger_transform batch=1003
- **E-006** (`logs.jsonl:6`, `meridian_ledger_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Upstream ingest produced 0 rows due to external API rate limit
- **E-007** (`metrics.csv:2`, `meridian_ledger_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=10271.69
- **E-008** (`metrics.csv:3`, `meridian_ledger_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=9845.12
- **E-009** (`metrics.csv:4`, `meridian_ledger_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=10020.46
- **E-010** (`metrics.csv:5`, `meridian_ledger_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=9978.11
- **E-011** (`metrics.csv:6`, `meridian_ledger_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=9843.78
- **E-012** (`metrics.csv:7`, `meridian_ledger_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
