# TRACE AI Incident Report — `orbit_sessions_transform`

- **Signal Time**: `2026-12-27T10:00:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `api_dependency`
- **Severity**: `critical`
- **Detection**: Anomaly detected vs same-time history: value=85.0, mean=0.99, z=11226.58, deviation=8503.2%, downstream_count=2.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
The Partner API api.orbit-sessions.internal returned HTTP 500, causing upstream processing errors and an error rate spike in orbit_sessions_transform.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. Partner API api.orbit-sessions.internal returned HTTP 500. *(Evidence: E-005)*
2. orbit_sessions_transform error_rate spiked to 85.0. *(Evidence: E-001, E-012)*

## What would disprove this
- [holds] Partner API 500 error occurred before the error_rate spike *(Evidence: E-005, E-001)*
- [holds] The observed error_rate of 85.0 is significantly above the historical mean of 0.99 *(Evidence: E-001)*
- [holds] The error_rate spike is recorded by multiple independent sources *(Evidence: E-001, E-012)*

## Hypotheses
- **[supported]** The Partner API api.orbit-sessions.internal returning HTTP 500 caused the error rate spike in orbit_sessions_transform. (supporting: E-005, E-001, E-012; contradicting: none)
- **[rejected]** An internal code error in orbit_sessions_transform caused the error rate to spike independently of external dependencies. (supporting: none; contradicting: E-005)

## Why Not the Other Causes?
- An internal code error in orbit_sessions_transform caused the error rate to spike independently of external dependencies. — contradicted by: E-005

## Missing Evidence
- None

## Downstream Impact
- `orbit_sessions_mart`
- `orbit_sessions_dashboard`

## Timeline
- `2026-12-22T10:00:00+00:00` | **E-007** | `orbit_sessions_transform` | `metrics.csv:2` | error_rate=0.99
- `2026-12-23T10:00:00+00:00` | **E-008** | `orbit_sessions_transform` | `metrics.csv:3` | error_rate=0.98
- `2026-12-24T10:00:00+00:00` | **E-009** | `orbit_sessions_transform` | `metrics.csv:4` | error_rate=1.0
- `2026-12-25T10:00:00+00:00` | **E-010** | `orbit_sessions_transform` | `metrics.csv:5` | error_rate=0.98
- `2026-12-26T10:00:00+00:00` | **E-011** | `orbit_sessions_transform` | `metrics.csv:6` | error_rate=0.99
- `2026-12-27T09:35:00+00:00` | **E-002** | `orbit_sessions_ingest` | `logs.jsonl:1` | [INFO] Heartbeat ok for orbit_sessions_ingest batch=1000
- `2026-12-27T09:40:00+00:00` | **E-003** | `orbit_sessions_transform` | `logs.jsonl:2` | [INFO] Heartbeat ok for orbit_sessions_transform batch=1001
- `2026-12-27T09:45:00+00:00` | **E-004** | `orbit_sessions_transform` | `logs.jsonl:3` | [INFO] Heartbeat ok for orbit_sessions_transform batch=1002
- `2026-12-27T09:50:00+00:00` | **E-005** | `orbit_sessions_ingest` | `logs.jsonl:4` | [ERROR] Partner API api.orbit-sessions.internal returning HTTP 500
- `2026-12-27T09:50:00+00:00` | **E-006** | `orbit_sessions_ingest` | `logs.jsonl:5` | [INFO] Heartbeat ok for orbit_sessions_ingest batch=1003
- `2026-12-27T10:00:00+00:00` | **E-001** | `orbit_sessions_transform` | `signal.json + detection` | Alert detected at time=2026-12-27T10:00:00+00:00 service=orbit_sessions_transform metric=error_rate value=85.0 historical_mean=0.99 deviation_percent=8503.24% severity=critical. message=orbit_sessions_transform error_rate spiked to 85%
- `2026-12-27T10:00:00+00:00` | **E-012** | `orbit_sessions_transform` | `metrics.csv:7` | error_rate=85.0

## Evidence
- **E-001** (`signal.json + detection`, `orbit_sessions_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=orbit_sessions_transform metric=error_rate value=85.0 historical_mean=0.99 deviation_percent=8503.24% severity=critical. message=orbit_sessions_transform error_rate spiked to 85%
- **E-002** (`logs.jsonl:1`, `orbit_sessions_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for orbit_sessions_ingest batch=1000
- **E-003** (`logs.jsonl:2`, `orbit_sessions_transform`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for orbit_sessions_transform batch=1001
- **E-004** (`logs.jsonl:3`, `orbit_sessions_transform`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for orbit_sessions_transform batch=1002
- **E-005** (`logs.jsonl:4`, `orbit_sessions_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] Partner API api.orbit-sessions.internal returning HTTP 500
- **E-006** (`logs.jsonl:5`, `orbit_sessions_ingest`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for orbit_sessions_ingest batch=1003
- **E-007** (`metrics.csv:2`, `orbit_sessions_transform`, `2026-12-22T10:00:00+00:00`): error_rate=0.99
- **E-008** (`metrics.csv:3`, `orbit_sessions_transform`, `2026-12-23T10:00:00+00:00`): error_rate=0.98
- **E-009** (`metrics.csv:4`, `orbit_sessions_transform`, `2026-12-24T10:00:00+00:00`): error_rate=1.0
- **E-010** (`metrics.csv:5`, `orbit_sessions_transform`, `2026-12-25T10:00:00+00:00`): error_rate=0.98
- **E-011** (`metrics.csv:6`, `orbit_sessions_transform`, `2026-12-26T10:00:00+00:00`): error_rate=0.99
- **E-012** (`metrics.csv:7`, `orbit_sessions_transform`, `2026-12-27T10:00:00+00:00`): error_rate=85.0
