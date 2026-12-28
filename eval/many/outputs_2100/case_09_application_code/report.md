# TRACE AI Incident Report — `orbit_billing_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `application_code`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=0.0, mean=10073.58, z=53.49, deviation=-100.0%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
A ZeroDivisionError exception occurred in worker_parser.py line 142 of the orbit_billing_transform service, halting row processing after a recent code release.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. Deploys v2.4.1 worker parser to orbit_billing_transform. *(Evidence: E-011)*
2. A ZeroDivisionError occurred in worker_parser.py line 142 in orbit_billing_transform. *(Evidence: E-004)*
3. orbit_billing_transform rows_processed dropped to 0. *(Evidence: E-001, E-010)*

## What would disprove this
- [holds] A code release occurred prior to the ZeroDivisionError. *(Evidence: E-011, E-004)*
- [holds] A ZeroDivisionError was logged in orbit_billing_transform. *(Evidence: E-004)*
- [holds] The rows_processed metric for orbit_billing_transform dropped to zero. *(Evidence: E-001, E-010)*

## Hypotheses
- **[supported]** A bug in the newly deployed worker parser code (v2.4.1) caused a ZeroDivisionError, which resulted in 0 rows being processed. (supporting: E-004, E-011, E-010; contradicting: none)
- **[rejected]** Upstream data ingest failure caused rows_processed to drop to 0. (supporting: E-003; contradicting: E-003, E-004)

## Why Not the Other Causes?
- Upstream data ingest failure caused rows_processed to drop to 0. — contradicted by: E-003, E-004

## Missing Evidence
- None

## Downstream Impact
- `orbit_billing_mart`
- `orbit_billing_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-005** | `orbit_billing_transform` | `metrics.csv:2` | rows_processed=9839.04
- `2026-12-23T10:00:00+00:00` | **E-006** | `orbit_billing_transform` | `metrics.csv:3` | rows_processed=9860.54
- `2026-12-24T10:00:00+00:00` | **E-007** | `orbit_billing_transform` | `metrics.csv:4` | rows_processed=10267.75
- `2026-12-25T10:00:00+00:00` | **E-008** | `orbit_billing_transform` | `metrics.csv:5` | rows_processed=10260.11
- `2026-12-26T10:00:00+00:00` | **E-009** | `orbit_billing_transform` | `metrics.csv:6` | rows_processed=10140.48
- `2026-12-27T09:40:00+00:00` | **E-002** | `orbit_billing_transform` | `logs.jsonl:2` | [INFO] Heartbeat ok for orbit_billing_transform batch=1001
- `2026-12-27T09:40:00+00:00` | **E-011** | `orbit_billing_transform` | `changes.json:1` | [code_release] Deployed v2.4.1 worker parser
- `2026-12-27T09:45:00+00:00` | **E-003** | `orbit_billing_ingest` | `logs.jsonl:3` | [INFO] Heartbeat ok for orbit_billing_ingest batch=1002
- `2026-12-27T09:57:00+00:00` | **E-004** | `orbit_billing_transform` | `logs.jsonl:5` | [ERROR] ZeroDivisionError in worker_parser.py line 142
- `2026-12-27T10:00:00+00:00` | **E-001** | `orbit_billing_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=orbit_billing_transform metric=rows_processed value=0.0 historical_mean=10073.58 deviation_percent=-100.00% severity=critical. message=orbit_billing_transform rows_processed dropped to 0
- `2026-12-27T10:00:00+00:00` | **E-010** | `orbit_billing_transform` | `metrics.csv:7` | rows_processed=0

## Evidence
- **E-001** (`signal.json + detection`, `orbit_billing_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=orbit_billing_transform metric=rows_processed value=0.0 historical_mean=10073.58 deviation_percent=-100.00% severity=critical. message=orbit_billing_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:2`, `orbit_billing_transform`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for orbit_billing_transform batch=1001
- **E-003** (`logs.jsonl:3`, `orbit_billing_ingest`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for orbit_billing_ingest batch=1002
- **E-004** (`logs.jsonl:5`, `orbit_billing_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] ZeroDivisionError in worker_parser.py line 142
- **E-005** (`metrics.csv:2`, `orbit_billing_transform`, `2026-12-22T10:00:00+00:00`): rows_processed=9839.04
- **E-006** (`metrics.csv:3`, `orbit_billing_transform`, `2026-12-23T10:00:00+00:00`): rows_processed=9860.54
- **E-007** (`metrics.csv:4`, `orbit_billing_transform`, `2026-12-24T10:00:00+00:00`): rows_processed=10267.75
- **E-008** (`metrics.csv:5`, `orbit_billing_transform`, `2026-12-25T10:00:00+00:00`): rows_processed=10260.11
- **E-009** (`metrics.csv:6`, `orbit_billing_transform`, `2026-12-26T10:00:00+00:00`): rows_processed=10140.48
- **E-010** (`metrics.csv:7`, `orbit_billing_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-011** (`changes.json:1`, `orbit_billing_transform`, `2026-12-27T09:40:00+00:00`): [code_release] Deployed v2.4.1 worker parser
