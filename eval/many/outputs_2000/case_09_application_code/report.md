# TRACE AI Incident Report — `pulse_inventory_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `application_code`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=10047.52, z=52.70, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
A ZeroDivisionError exception occurred in worker_parser.py line 142 following a code release, causing rows processed to drop to 0.

## Confidence
- **Level**: `medium`
- **Reason**: Medium confidence (3/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected.

## Causal Chain
1. Deployed v2.4.1 worker parser. *(Evidence: E-011)*
2. ZeroDivisionError in worker_parser.py line 142. *(Evidence: E-004)*
3. pulse_inventory_transform rows_processed dropped to 0. *(Evidence: E-001, E-010)*

## What would disprove this
- [holds] A code release occurred prior to the ZeroDivisionError. *(Evidence: E-011, E-004)*
- [holds] The ZeroDivisionError occurred in the pulse_inventory_transform service. *(Evidence: E-004)*
- [holds] The rows processed metric dropped to zero concurrently with the error. *(Evidence: E-001, E-010)*

## Hypotheses
- **[supported]** A bug in the newly deployed worker parser code caused a ZeroDivisionError, halting processing and dropping rows to zero. (supporting: E-004, E-011, E-010; contradicting: none)
- **[rejected]** An upstream API dependency failure or empty input data caused the zero rows processed. (supporting: none; contradicting: E-004, E-011)

## Why Not the Other Causes?
- An upstream API dependency failure or empty input data caused the zero rows processed. — contradicted by: E-004, E-011

## Missing Evidence
- Missing data: no logs for service pulse_inventory_ingest.

## Downstream Impact
- `pulse_inventory_mart`
- `pulse_inventory_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-005** | `pulse_inventory_transform` | `metrics.csv:2` | rows_processed=9730.34
- `2026-12-23T10:00:00+00:00` | **E-006** | `pulse_inventory_transform` | `metrics.csv:3` | rows_processed=10149.06
- `2026-12-24T10:00:00+00:00` | **E-007** | `pulse_inventory_transform` | `metrics.csv:4` | rows_processed=9931.42
- `2026-12-25T10:00:00+00:00` | **E-008** | `pulse_inventory_transform` | `metrics.csv:5` | rows_processed=10247.3
- `2026-12-26T10:00:00+00:00` | **E-009** | `pulse_inventory_transform` | `metrics.csv:6` | rows_processed=10179.46
- `2026-12-27T09:35:00+00:00` | **E-002** | `pulse_inventory_transform` | `logs.jsonl:1` | [INFO] Heartbeat ok for pulse_inventory_transform batch=1000
- `2026-12-27T09:40:00+00:00` | **E-003** | `pulse_inventory_transform` | `logs.jsonl:2` | [INFO] Heartbeat ok for pulse_inventory_transform batch=1001
- `2026-12-27T09:40:00+00:00` | **E-011** | `pulse_inventory_transform` | `changes.json:1` | [code_release] Deployed v2.4.1 worker parser
- `2026-12-27T09:57:00+00:00` | **E-004** | `pulse_inventory_transform` | `logs.jsonl:5` | [ERROR] ZeroDivisionError in worker_parser.py line 142
- `2026-12-27T10:00:00+00:00` | **E-001** | `pulse_inventory_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=pulse_inventory_transform metric=rows_processed value=0.0 historical_mean=10047.52 deviation_percent=-100.00% severity=critical. message=pulse_inventory_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-010** | `pulse_inventory_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `pulse_inventory_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=pulse_inventory_transform metric=rows_processed value=0.0 historical_mean=10047.52 deviation_percent=-100.00% severity=critical. message=pulse_inventory_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `pulse_inventory_transform`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for pulse_inventory_transform batch=1000
- **E-003** (`logs.jsonl:2`, `pulse_inventory_transform`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for pulse_inventory_transform batch=1001
- **E-004** (`logs.jsonl:5`, `pulse_inventory_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] ZeroDivisionError in worker_parser.py line 142
- **E-005** (`metrics.csv:2`, `pulse_inventory_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=9730.34
- **E-006** (`metrics.csv:3`, `pulse_inventory_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=10149.06
- **E-007** (`metrics.csv:4`, `pulse_inventory_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=9931.42
- **E-008** (`metrics.csv:5`, `pulse_inventory_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=10247.3
- **E-009** (`metrics.csv:6`, `pulse_inventory_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=10179.46
- **E-010** (`metrics.csv:7`, `pulse_inventory_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-011** (`changes.json:1`, `pulse_inventory_transform`, `2026-12-27T09:40:00+00:00`): [code_release] Deployed v2.4.1 worker parser
