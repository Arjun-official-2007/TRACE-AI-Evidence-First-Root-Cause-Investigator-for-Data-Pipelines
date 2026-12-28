# TRACE AI Incident Report — `pulse_inventory_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `auth_connectivity`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=10164.50, z=103.32, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
An expired OAuth token caused the upstream pulse_inventory_ingest service to return a 401 Unauthorized error following a secret rotation, preventing data flow to pulse_inventory_transform.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. The service account token for the upstream connector was rotated. *(Evidence: E-012)*
2. The pulse_inventory_ingest service encountered a 401 Unauthorized error due to an expired OAuth token. *(Evidence: E-004)*
3. The rows_processed metric for pulse_inventory_transform dropped to 0. *(Evidence: E-001, E-011)*

## What would disprove this
- [holds] The service account token rotation preceded the 401 Unauthorized errors in pulse_inventory_ingest. *(Evidence: E-012, E-004)*
- [holds] The 401 error in pulse_inventory_ingest coincided with the drop in rows_processed for pulse_inventory_transform. *(Evidence: E-004, E-001)*

## Hypotheses
- **[supported]** An expired OAuth token and recent secret rotation caused authentication failure in the upstream ingestion service, stopping data downstream. (supporting: E-004, E-012; contradicting: none)
- **[rejected]** The transform service failed due to a SQL transformation logic error or schema mismatch. (supporting: none; contradicting: E-004, E-012)

## Why Not the Other Causes?
- The transform service failed due to a SQL transformation logic error or schema mismatch. — contradicted by: E-004, E-012

## Missing Evidence
- None

## Downstream Impact
- `pulse_inventory_mart`
- `pulse_inventory_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-006** | `pulse_inventory_transform` | `metrics.csv:2` | rows_processed=10148.89
- `2026-12-23T10:00:00+00:00` | **E-007** | `pulse_inventory_transform` | `metrics.csv:3` | rows_processed=10086.47
- `2026-12-24T10:00:00+00:00` | **E-008** | `pulse_inventory_transform` | `metrics.csv:4` | rows_processed=10297.54
- `2026-12-25T10:00:00+00:00` | **E-009** | `pulse_inventory_transform` | `metrics.csv:5` | rows_processed=10036.22
- `2026-12-26T10:00:00+00:00` | **E-010** | `pulse_inventory_transform` | `metrics.csv:6` | rows_processed=10253.4
- `2026-12-27T09:35:00+00:00` | **E-002** | `pulse_inventory_transform` | `logs.jsonl:1` | [INFO] Heartbeat ok for pulse_inventory_transform batch=1000
- `2026-12-27T09:40:00+00:00` | **E-003** | `pulse_inventory_transform` | `logs.jsonl:2` | [INFO] Heartbeat ok for pulse_inventory_transform batch=1001
- `2026-12-27T09:40:00+00:00` | **E-012** | `pulse_inventory_ingest` | `changes.json:1` | [secret_rotation] Rotated service account token for upstream connector
- `2026-12-27T09:50:00+00:00` | **E-004** | `pulse_inventory_ingest` | `logs.jsonl:4` | [ERROR] 401 Unauthorized: expired OAuth token
- `2026-12-27T09:50:00+00:00` | **E-005** | `pulse_inventory_ingest` | `logs.jsonl:5` | [INFO] Heartbeat ok for pulse_inventory_ingest batch=1003
- `2026-12-27T10:00:00+00:00` | **E-001** | `pulse_inventory_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=pulse_inventory_transform metric=rows_processed value=0.0 historical_mean=10164.50 deviation_percent=-100.00% severity=critical. message=pulse_inventory_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-011** | `pulse_inventory_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `pulse_inventory_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=pulse_inventory_transform metric=rows_processed value=0.0 historical_mean=10164.50 deviation_percent=-100.00% severity=critical. message=pulse_inventory_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `pulse_inventory_transform`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for pulse_inventory_transform batch=1000
- **E-003** (`logs.jsonl:2`, `pulse_inventory_transform`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for pulse_inventory_transform batch=1001
- **E-004** (`logs.jsonl:4`, `pulse_inventory_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] 401 Unauthorized: expired OAuth token
- **E-005** (`logs.jsonl:5`, `pulse_inventory_ingest`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for pulse_inventory_ingest batch=1003
- **E-006** (`metrics.csv:2`, `pulse_inventory_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=10148.89
- **E-007** (`metrics.csv:3`, `pulse_inventory_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=10086.47
- **E-008** (`metrics.csv:4`, `pulse_inventory_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=10297.54
- **E-009** (`metrics.csv:5`, `pulse_inventory_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=10036.22
- **E-010** (`metrics.csv:6`, `pulse_inventory_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=10253.4
- **E-011** (`metrics.csv:7`, `pulse_inventory_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-012** (`changes.json:1`, `pulse_inventory_ingest`, `2026-12-27T09:40:00+00:00`): [secret_rotation] Rotated service account token for upstream connector
