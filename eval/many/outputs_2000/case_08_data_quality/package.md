# Approval Package `pkg-d77a147d701b`

- **Created**: `2026-12-28T08:38:26.727101+00:00`
- **Service**: `vertex_sessions_transform`
- **Severity**: `critical`
- **Confidence**: `medium`
- **SHA-256**: `1e208cb15fba957e62c779f689e1813070f8c4894a458c194be7fba3c937004f`

## Root Cause
98% of incoming rows had NULL primary keys and were quarantined, leaving zero valid rows after the null-key filter.

## Proposed Actions
1. **Investigate the upstream data source for vertex_sessions_ingest to determine why 98% of incoming rows have NULL primary keys.** — 98% of incoming rows had NULL primary keys and were quarantined, leading to zero valid rows for vertex_sessions_transform. *(Evidence: E-004, E-006)*
   - Suggested command (not executed): `Inspect incoming data payload or schema changes for vertex_sessions_ingest`

## Risks
- **[medium]** Upstream data corruption or schema mismatch may require coordination with the data producer.

## Impact
- Downstream services: `vertex_sessions_mart`, `vertex_sessions_dashboard`

## Validation
- Verify that incoming rows for vertex_sessions_ingest contain valid primary keys.
- Confirm that rows_processed on vertex_sessions_transform returns to historical levels.

## Rollback
No safe rollback known

## Cited Evidence
- **E-001** (`signal.json + detection`, `vertex_sessions_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=vertex_sessions_transform metric=rows_processed value=0.0 historical_mean=10068.19 deviation_percent=-100.00% severity=critical. message=vertex_sessions_transform rows_processed dropped to 0
- **E-004** (`logs.jsonl:4`, `vertex_sessions_ingest`, `2026-12-27T09:50:00+00:00`): [WARN] 98% of incoming rows have NULL primary key; quarantined
- **E-006** (`logs.jsonl:6`, `vertex_sessions_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Zero valid rows after null-key filter
- **E-012** (`metrics.csv:7`, `vertex_sessions_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
