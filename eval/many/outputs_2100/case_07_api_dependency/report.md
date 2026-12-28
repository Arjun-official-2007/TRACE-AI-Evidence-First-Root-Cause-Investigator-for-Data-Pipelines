# TRACE AI Incident Report — `cobalt_ledger_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `api_dependency`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=9970.09, z=50.26, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
The external upstream API api.cobalt-ledger.internal returned HTTP 429 Too Many Requests, causing the ingest service to produce 0 rows and the transform job to drop rows_processed to 0.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. cobalt_ledger_ingest received HTTP 429 Too Many Requests from api.cobalt-ledger.internal. *(Evidence: E-003)*
2. cobalt_ledger_transform reported that upstream ingest produced 0 rows due to external API rate limit. *(Evidence: E-005)*
3. cobalt_ledger_transform rows_processed dropped to 0. *(Evidence: E-001, E-011)*

## What would disprove this
- [holds] cobalt_ledger_ingest logged an HTTP 429 error from api.cobalt-ledger.internal *(Evidence: E-003)*
- [holds] cobalt_ledger_transform logged that upstream ingest produced 0 rows due to rate limit *(Evidence: E-005)*
- [holds] cobalt_ledger_transform metric rows_processed equals 0 *(Evidence: E-001, E-011)*

## Hypotheses
- **[supported]** The external API api.cobalt-ledger.internal rate-limited the ingest service with HTTP 429, resulting in zero rows processed downstream. (supporting: E-003, E-005, E-011; contradicting: none)
- **[rejected]** A downstream schema change or database connection failure caused the transform service to fail. (supporting: none; contradicting: E-005)

## Why Not the Other Causes?
- A downstream schema change or database connection failure caused the transform service to fail. — contradicted by: E-005

## Missing Evidence
- None

## Downstream Impact
- `cobalt_ledger_mart`
- `cobalt_ledger_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-006** | `cobalt_ledger_transform` | `metrics.csv:2` | rows_processed=10232.48
- `2026-12-23T10:00:00+00:00` | **E-007** | `cobalt_ledger_transform` | `metrics.csv:3` | rows_processed=9715.65
- `2026-12-24T10:00:00+00:00` | **E-008** | `cobalt_ledger_transform` | `metrics.csv:4` | rows_processed=10010.53
- `2026-12-25T10:00:00+00:00` | **E-009** | `cobalt_ledger_transform` | `metrics.csv:5` | rows_processed=9772.2
- `2026-12-26T10:00:00+00:00` | **E-010** | `cobalt_ledger_transform` | `metrics.csv:6` | rows_processed=10119.58
- `2026-12-27T09:35:00+00:00` | **E-002** | `cobalt_ledger_ingest` | `logs.jsonl:1` | [INFO] Heartbeat ok for cobalt_ledger_ingest batch=1000
- `2026-12-27T09:50:00+00:00` | **E-003** | `cobalt_ledger_ingest` | `logs.jsonl:4` | [ERROR] HTTP 429 Too Many Requests from api.cobalt-ledger.internal
- `2026-12-27T09:50:00+00:00` | **E-004** | `cobalt_ledger_ingest` | `logs.jsonl:5` | [INFO] Heartbeat ok for cobalt_ledger_ingest batch=1003
- `2026-12-27T09:57:00+00:00` | **E-005** | `cobalt_ledger_transform` | `logs.jsonl:6` | [ERROR] Upstream ingest produced 0 rows due to external API rate limit
- `2026-12-27T10:00:00+00:00` | **E-001** | `cobalt_ledger_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=cobalt_ledger_transform metric=rows_processed value=0.0 historical_mean=9970.09 deviation_percent=-100.00% severity=critical. message=cobalt_ledger_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-011** | `cobalt_ledger_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `cobalt_ledger_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=cobalt_ledger_transform metric=rows_processed value=0.0 historical_mean=9970.09 deviation_percent=-100.00% severity=critical. message=cobalt_ledger_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `cobalt_ledger_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for cobalt_ledger_ingest batch=1000
- **E-003** (`logs.jsonl:4`, `cobalt_ledger_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] HTTP 429 Too Many Requests from api.cobalt-ledger.internal
- **E-004** (`logs.jsonl:5`, `cobalt_ledger_ingest`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for cobalt_ledger_ingest batch=1003
- **E-005** (`logs.jsonl:6`, `cobalt_ledger_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Upstream ingest produced 0 rows due to external API rate limit
- **E-006** (`metrics.csv:2`, `cobalt_ledger_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=10232.48
- **E-007** (`metrics.csv:3`, `cobalt_ledger_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=9715.65
- **E-008** (`metrics.csv:4`, `cobalt_ledger_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=10010.53
- **E-009** (`metrics.csv:5`, `cobalt_ledger_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=9772.2
- **E-010** (`metrics.csv:6`, `cobalt_ledger_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=10119.58
- **E-011** (`metrics.csv:7`, `cobalt_ledger_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
