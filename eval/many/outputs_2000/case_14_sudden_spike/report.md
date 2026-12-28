# TRACE AI Incident Report — `cobalt_sessions_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `api_dependency`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=85.0, mean=1.01, z=6330.83, deviation=8299.2%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
The Partner API api.cobalt-sessions.internal returned HTTP 500 errors, causing downstream failures in the cobalt sessions processing pipeline.

## Confidence
- **Level**: `medium`
- **Reason**: Medium confidence (3/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected.

## Causal Chain
1. Partner API api.cobalt-sessions.internal returned HTTP 500. *(Evidence: E-005)*
2. cobalt_sessions_transform error_rate spiked to 85.0. *(Evidence: E-001, E-011)*

## What would disprove this
- [holds] Partner API api.cobalt-sessions.internal returns HTTP 500 errors *(Evidence: E-005)*
- [holds] cobalt_sessions_transform error_rate spikes *(Evidence: E-001, E-011)*

## Hypotheses
- **[supported]** The error rate spike in cobalt_sessions_transform was caused by the Partner API returning HTTP 500 errors. (supporting: E-005, E-001, E-011; contradicting: none)
- **[rejected]** The error rate spike in cobalt_sessions_transform was caused by an internal SQL transformation bug. (supporting: none; contradicting: E-005)

## Why Not the Other Causes?
- The error rate spike in cobalt_sessions_transform was caused by an internal SQL transformation bug. — contradicted by: E-005

## Missing Evidence
- Missing data: no logs for service cobalt_sessions_transform.

## Downstream Impact
- `cobalt_sessions_mart`
- `cobalt_sessions_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-006** | `cobalt_sessions_transform` | `metrics.csv:2` | error_rate=1.02
- `2026-12-23T10:00:00+00:00` | **E-007** | `cobalt_sessions_transform` | `metrics.csv:3` | error_rate=1.01
- `2026-12-24T10:00:00+00:00` | **E-008** | `cobalt_sessions_transform` | `metrics.csv:4` | error_rate=1.03
- `2026-12-25T10:00:00+00:00` | **E-009** | `cobalt_sessions_transform` | `metrics.csv:5` | error_rate=0.99
- `2026-12-26T10:00:00+00:00` | **E-010** | `cobalt_sessions_transform` | `metrics.csv:6` | error_rate=1.01
- `2026-12-27T09:35:00+00:00` | **E-002** | `cobalt_sessions_ingest` | `logs.jsonl:1` | [INFO] Heartbeat ok for cobalt_sessions_ingest batch=1000
- `2026-12-27T09:40:00+00:00` | **E-003** | `cobalt_sessions_ingest` | `logs.jsonl:2` | [INFO] Heartbeat ok for cobalt_sessions_ingest batch=1001
- `2026-12-27T09:45:00+00:00` | **E-004** | `cobalt_sessions_ingest` | `logs.jsonl:3` | [INFO] Heartbeat ok for cobalt_sessions_ingest batch=1002
- `2026-12-27T09:50:00+00:00` | **E-005** | `cobalt_sessions_ingest` | `logs.jsonl:4` | [ERROR] Partner API api.cobalt-sessions.internal returning HTTP 500
- `2026-12-27T10:00:00+00:00` | **E-001** | `cobalt_sessions_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=cobalt_sessions_transform metric=error_rate value=85.0 historical_mean=1.01 deviation_percent=8299.21% severity=critical. message=cobalt_sessions_transform error_rate spiked to 85%
- `2026-12-27T10:00:00+00:00` | **E-011** | `cobalt_sessions_transform` | `metrics.csv:7` | error_rate=85.0

## Evidence
- **E-001** (`signal.json + detection`, `cobalt_sessions_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=cobalt_sessions_transform metric=error_rate value=85.0 historical_mean=1.01 deviation_percent=8299.21% severity=critical. message=cobalt_sessions_transform error_rate spiked to 85%
- **E-002** (`logs.jsonl:1`, `cobalt_sessions_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for cobalt_sessions_ingest batch=1000
- **E-003** (`logs.jsonl:2`, `cobalt_sessions_ingest`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for cobalt_sessions_ingest batch=1001
- **E-004** (`logs.jsonl:3`, `cobalt_sessions_ingest`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for cobalt_sessions_ingest batch=1002
- **E-005** (`logs.jsonl:4`, `cobalt_sessions_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] Partner API api.cobalt-sessions.internal returning HTTP 500
- **E-006** (`metrics.csv:2`, `cobalt_sessions_transform`, `2026-12-22T10:00:00+00:00`): error_rate=1.02
- **E-007** (`metrics.csv:3`, `cobalt_sessions_transform`, `2026-12-23T10:00:00+00:00`): error_rate=1.01
- **E-008** (`metrics.csv:4`, `cobalt_sessions_transform`, `2026-12-24T10:00:00+00:00`): error_rate=1.03
- **E-009** (`metrics.csv:5`, `cobalt_sessions_transform`, `2026-12-25T10:00:00+00:00`): error_rate=0.99
- **E-010** (`metrics.csv:6`, `cobalt_sessions_transform`, `2026-12-26T10:00:00+00:00`): error_rate=1.01
- **E-011** (`metrics.csv:7`, `cobalt_sessions_transform`, `2026-12-27T10:00:00+00:00`): error_rate=85.0
