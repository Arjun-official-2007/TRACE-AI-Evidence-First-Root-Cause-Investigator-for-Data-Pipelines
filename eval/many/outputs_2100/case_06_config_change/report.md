# TRACE AI Incident Report — `pulse_inventory_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `config_change`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=10020.34, z=54.64, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
The configuration value MAX_BATCH_SIZE was set to 0 in the production environment, causing the pulse_inventory_transform service to skip batches and process zero rows.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. MAX_BATCH_SIZE was set to 0 in the production environment. *(Evidence: E-011)*
2. The pulse_inventory_transform service logged an error stating Invalid config MAX_BATCH_SIZE=0 and skipped the batch. *(Evidence: E-004)*
3. The rows_processed metric for pulse_inventory_transform dropped to 0. *(Evidence: E-001, E-010)*

## What would disprove this
- [holds] A configuration change setting MAX_BATCH_SIZE to 0 was applied to the production environment. *(Evidence: E-011)*
- [holds] The pulse_inventory_transform service encountered the configuration error and skipped processing. *(Evidence: E-004)*
- [holds] The output metrics reflect zero rows processed following the configuration error. *(Evidence: E-001, E-010)*

## Hypotheses
- **[supported]** An invalid configuration update setting MAX_BATCH_SIZE to 0 caused the transform job to skip processing and drop rows_processed to 0. (supporting: E-004, E-011, E-010; contradicting: none)
- **[rejected]** An upstream ingestion failure in pulse_inventory_ingest caused the transform job to receive no data. (supporting: E-002, E-003; contradicting: E-004)

## Why Not the Other Causes?
- An upstream ingestion failure in pulse_inventory_ingest caused the transform job to receive no data. — contradicted by: E-004

## Missing Evidence
- None

## Downstream Impact
- `pulse_inventory_mart`
- `pulse_inventory_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-005** | `pulse_inventory_transform` | `metrics.csv:2` | rows_processed=9959.41
- `2026-12-23T10:00:00+00:00` | **E-006** | `pulse_inventory_transform` | `metrics.csv:3` | rows_processed=9966.95
- `2026-12-24T10:00:00+00:00` | **E-007** | `pulse_inventory_transform` | `metrics.csv:4` | rows_processed=9740.81
- `2026-12-25T10:00:00+00:00` | **E-008** | `pulse_inventory_transform` | `metrics.csv:5` | rows_processed=10162.99
- `2026-12-26T10:00:00+00:00` | **E-009** | `pulse_inventory_transform` | `metrics.csv:6` | rows_processed=10271.56
- `2026-12-27T09:35:00+00:00` | **E-002** | `pulse_inventory_ingest` | `logs.jsonl:1` | [INFO] Heartbeat ok for pulse_inventory_ingest batch=1000
- `2026-12-27T09:40:00+00:00` | **E-003** | `pulse_inventory_ingest` | `logs.jsonl:2` | [INFO] Heartbeat ok for pulse_inventory_ingest batch=1001
- `2026-12-27T09:40:00+00:00` | **E-011** | `pulse_inventory_transform` | `changes.json:1` | [config_update] Set MAX_BATCH_SIZE=0 in production env
- `2026-12-27T09:57:00+00:00` | **E-004** | `pulse_inventory_transform` | `logs.jsonl:5` | [ERROR] Invalid config MAX_BATCH_SIZE=0; skipping batch
- `2026-12-27T10:00:00+00:00` | **E-001** | `pulse_inventory_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=pulse_inventory_transform metric=rows_processed value=0.0 historical_mean=10020.34 deviation_percent=-100.00% severity=critical. message=pulse_inventory_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-010** | `pulse_inventory_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `pulse_inventory_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=pulse_inventory_transform metric=rows_processed value=0.0 historical_mean=10020.34 deviation_percent=-100.00% severity=critical. message=pulse_inventory_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `pulse_inventory_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for pulse_inventory_ingest batch=1000
- **E-003** (`logs.jsonl:2`, `pulse_inventory_ingest`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for pulse_inventory_ingest batch=1001
- **E-004** (`logs.jsonl:5`, `pulse_inventory_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Invalid config MAX_BATCH_SIZE=0; skipping batch
- **E-005** (`metrics.csv:2`, `pulse_inventory_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=9959.41
- **E-006** (`metrics.csv:3`, `pulse_inventory_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=9966.95
- **E-007** (`metrics.csv:4`, `pulse_inventory_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=9740.81
- **E-008** (`metrics.csv:5`, `pulse_inventory_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=10162.99
- **E-009** (`metrics.csv:6`, `pulse_inventory_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=10271.56
- **E-010** (`metrics.csv:7`, `pulse_inventory_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-011** (`changes.json:1`, `pulse_inventory_transform`, `2026-12-27T09:40:00+00:00`): [config_update] Set MAX_BATCH_SIZE=0 in production env
