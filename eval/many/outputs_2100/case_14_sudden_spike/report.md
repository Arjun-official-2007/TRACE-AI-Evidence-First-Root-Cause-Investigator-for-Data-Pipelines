# TRACE AI Incident Report — `atlas_events_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `api_dependency`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=85.0, mean=1.00, z=5170.09, deviation=8434.1%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
The upstream Partner API api.atlas-events.internal returned HTTP 500 errors, leading to transform failures.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. Partner API api.atlas-events.internal returned HTTP 500 errors. *(Evidence: E-003)*
2. atlas_events_transform error_rate spiked to 85%. *(Evidence: E-001, E-009)*

## What would disprove this
- [holds] The error rate spike occurred around or after the Partner API started returning HTTP 500 errors. *(Evidence: E-001, E-003)*
- [holds] The service experiencing transform failures is atlas_events_transform. *(Evidence: E-001, E-009)*

## Hypotheses
- **[supported]** The Partner API api.atlas-events.internal encountered internal failures returning HTTP 500 errors. (supporting: E-003; contradicting: none)
- **[rejected]** The error rate spike was caused by an internal code bug in atlas_events_transform. (supporting: none; contradicting: E-003)

## Why Not the Other Causes?
- The error rate spike was caused by an internal code bug in atlas_events_transform. — contradicted by: E-003

## Missing Evidence
- None

## Downstream Impact
- `atlas_events_mart`
- `atlas_events_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-004** | `atlas_events_transform` | `metrics.csv:2` | error_rate=0.98
- `2026-12-23T10:00:00+00:00` | **E-005** | `atlas_events_transform` | `metrics.csv:3` | error_rate=1.01
- `2026-12-24T10:00:00+00:00` | **E-006** | `atlas_events_transform` | `metrics.csv:4` | error_rate=0.99
- `2026-12-25T10:00:00+00:00` | **E-007** | `atlas_events_transform` | `metrics.csv:5` | error_rate=1.02
- `2026-12-26T10:00:00+00:00` | **E-008** | `atlas_events_transform` | `metrics.csv:6` | error_rate=0.98
- `2026-12-27T09:40:00+00:00` | **E-002** | `atlas_events_transform` | `logs.jsonl:2` | [INFO] Heartbeat ok for atlas_events_transform batch=1001
- `2026-12-27T09:50:00+00:00` | **E-003** | `atlas_events_ingest` | `logs.jsonl:4` | [ERROR] Partner API api.atlas-events.internal returning HTTP 500
- `2026-12-27T10:00:00+00:00` | **E-001** | `atlas_events_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_events_transform metric=error_rate value=85.0 historical_mean=1.00 deviation_percent=8434.14% severity=critical. message=atlas_events_transform error_rate spiked to 85%
- `2026-12-27T10:00:00+00:00` | **E-009** | `atlas_events_transform` | `metrics.csv:7` | error_rate=85.0

## Evidence
- **E-001** (`signal.json + detection`, `atlas_events_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=atlas_events_transform metric=error_rate value=85.0 historical_mean=1.00 deviation_percent=8434.14% severity=critical. message=atlas_events_transform error_rate spiked to 85%
- **E-002** (`logs.jsonl:2`, `atlas_events_transform`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for atlas_events_transform batch=1001
- **E-003** (`logs.jsonl:4`, `atlas_events_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] Partner API api.atlas-events.internal returning HTTP 500
- **E-004** (`metrics.csv:2`, `atlas_events_transform`, `2026-12-22T10:00:00+00:00`): error_rate=0.98
- **E-005** (`metrics.csv:3`, `atlas_events_transform`, `2026-12-23T10:00:00+00:00`): error_rate=1.01
- **E-006** (`metrics.csv:4`, `atlas_events_transform`, `2026-12-24T10:00:00+00:00`): error_rate=0.99
- **E-007** (`metrics.csv:5`, `atlas_events_transform`, `2026-12-25T10:00:00+00:00`): error_rate=1.02
- **E-008** (`metrics.csv:6`, `atlas_events_transform`, `2026-12-26T10:00:00+00:00`): error_rate=0.98
- **E-009** (`metrics.csv:7`, `atlas_events_transform`, `2026-12-27T10:00:00+00:00`): error_rate=85.0
