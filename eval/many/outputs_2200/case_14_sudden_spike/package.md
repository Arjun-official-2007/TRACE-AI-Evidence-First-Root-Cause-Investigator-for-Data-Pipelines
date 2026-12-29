# Approval Package `pkg-f5ed80afe54d`

- **Created**: `2026-12-28T09:20:33.567435+00:00`
- **Service**: `orbit_sessions_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `d131ed1079abd76518563a943d2036cf99afefb990f2dd5a66c9bd10a375aed0`

## Root Cause
The Partner API api.orbit-sessions.internal returned HTTP 500, causing upstream processing errors and an error rate spike in orbit_sessions_transform.

## Proposed Actions
1. **Contact the owner of the Partner API api.orbit-sessions.internal to investigate and resolve the HTTP 500 errors affecting the orbit_sessions_transform service.** — The root cause of the error rate spike in orbit_sessions_transform is the Partner API api.orbit-sessions.internal returning HTTP 500 errors. *(Evidence: E-001, E-005, E-012)*

## Risks
- **[medium]** Depending on external partner response time, resolution may be delayed.

## Impact
- Downstream services: `orbit_sessions_mart`, `orbit_sessions_dashboard`

## Validation
- Confirm error_rate for orbit_sessions_transform returns to the historical mean of 0.99.

## Rollback
No safe rollback known

## Cited Evidence
- **E-001** (`signal.json + detection`, `orbit_sessions_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=orbit_sessions_transform metric=error_rate value=85.0 historical_mean=0.99 deviation_percent=8503.24% severity=critical. message=orbit_sessions_transform error_rate spiked to 85%
- **E-005** (`logs.jsonl:4`, `orbit_sessions_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] Partner API api.orbit-sessions.internal returning HTTP 500
- **E-012** (`metrics.csv:7`, `orbit_sessions_transform`, `2026-12-27T10:00:00+00:00`): error_rate=85.0
