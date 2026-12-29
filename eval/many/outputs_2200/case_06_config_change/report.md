# TRACE AI Incident Report — `nova_inventory_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `config_change`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=9969.85, z=75.62, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
The configuration value MAX_BATCH_SIZE was set to 0 in the production environment, causing the nova_inventory_transform service to skip batches and process zero rows.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. The configuration MAX_BATCH_SIZE was set to 0 in the production environment. *(Evidence: E-012)*
2. The nova_inventory_transform service logged an error stating 'Invalid config MAX_BATCH_SIZE=0; skipping batch'. *(Evidence: E-005)*
3. The rows_processed metric for nova_inventory_transform dropped to 0. *(Evidence: E-001, E-011)*

## What would disprove this
- [holds] nova_inventory_transform logged an error about MAX_BATCH_SIZE=0 *(Evidence: E-005)*
- [holds] A configuration change set MAX_BATCH_SIZE=0 in production *(Evidence: E-012)*
- [holds] The rows_processed metric dropped to zero for nova_inventory_transform *(Evidence: E-001, E-011)*

## Hypotheses
- **[supported]** An invalid configuration update set MAX_BATCH_SIZE=0, causing batches to be skipped and zero rows to be processed. (supporting: E-005, E-011, E-012; contradicting: none)
- **[rejected]** An upstream ingestion failure caused nova_inventory_transform to receive no data and process zero rows. (supporting: E-002, E-003; contradicting: E-005, E-012)

## Why Not the Other Causes?
- An upstream ingestion failure caused nova_inventory_transform to receive no data and process zero rows. — contradicted by: E-005, E-012

## Missing Evidence
- None

## Downstream Impact
- `nova_inventory_mart`
- `nova_inventory_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-006** | `nova_inventory_transform` | `metrics.csv:2` | rows_processed=9976.56
- `2026-12-23T10:00:00+00:00` | **E-007** | `nova_inventory_transform` | `metrics.csv:3` | rows_processed=10103.89
- `2026-12-24T10:00:00+00:00` | **E-008** | `nova_inventory_transform` | `metrics.csv:4` | rows_processed=9759.94
- `2026-12-25T10:00:00+00:00` | **E-009** | `nova_inventory_transform` | `metrics.csv:5` | rows_processed=9898.47
- `2026-12-26T10:00:00+00:00` | **E-010** | `nova_inventory_transform` | `metrics.csv:6` | rows_processed=10110.37
- `2026-12-27T09:35:00+00:00` | **E-002** | `nova_inventory_ingest` | `logs.jsonl:1` | [INFO] Heartbeat ok for nova_inventory_ingest batch=1000
- `2026-12-27T09:40:00+00:00` | **E-003** | `nova_inventory_ingest` | `logs.jsonl:2` | [INFO] Heartbeat ok for nova_inventory_ingest batch=1001
- `2026-12-27T09:40:00+00:00` | **E-012** | `nova_inventory_transform` | `changes.json:1` | [config_update] Set MAX_BATCH_SIZE=0 in production env
- `2026-12-27T09:50:00+00:00` | **E-004** | `nova_inventory_transform` | `logs.jsonl:4` | [INFO] Heartbeat ok for nova_inventory_transform batch=1003
- `2026-12-27T09:57:00+00:00` | **E-005** | `nova_inventory_transform` | `logs.jsonl:5` | [ERROR] Invalid config MAX_BATCH_SIZE=0; skipping batch
- `2026-12-27T10:00:00+00:00` | **E-001** | `nova_inventory_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=nova_inventory_transform metric=rows_processed value=0.0 historical_mean=9969.85 deviation_percent=-100.00% severity=critical. message=nova_inventory_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-011** | `nova_inventory_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `nova_inventory_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=nova_inventory_transform metric=rows_processed value=0.0 historical_mean=9969.85 deviation_percent=-100.00% severity=critical. message=nova_inventory_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `nova_inventory_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for nova_inventory_ingest batch=1000
- **E-003** (`logs.jsonl:2`, `nova_inventory_ingest`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for nova_inventory_ingest batch=1001
- **E-004** (`logs.jsonl:4`, `nova_inventory_transform`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for nova_inventory_transform batch=1003
- **E-005** (`logs.jsonl:5`, `nova_inventory_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Invalid config MAX_BATCH_SIZE=0; skipping batch
- **E-006** (`metrics.csv:2`, `nova_inventory_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=9976.56
- **E-007** (`metrics.csv:3`, `nova_inventory_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=10103.89
- **E-008** (`metrics.csv:4`, `nova_inventory_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=9759.94
- **E-009** (`metrics.csv:5`, `nova_inventory_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=9898.47
- **E-010** (`metrics.csv:6`, `nova_inventory_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=10110.37
- **E-011** (`metrics.csv:7`, `nova_inventory_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-012** (`changes.json:1`, `nova_inventory_transform`, `2026-12-27T09:40:00+00:00`): [config_update] Set MAX_BATCH_SIZE=0 in production env
