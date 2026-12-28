# Approval Package `pkg-ac997a20d800`

- **Created**: `2026-12-28T08:48:44.304797+00:00`
- **Service**: `orbit_ledger_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `c96fabf760136cae8e2440cdac792843b6f151775dc0af4d8087a97ed9d90977`

## Root Cause
A SQL error caused by an ambiguous column in an INNER JOIN within daily_rollup.sql led to transformation failure and zero rows processed.

## Proposed Actions
1. **Review and fix the ambiguous column reference in the daily_rollup.sql join predicate for orbit_ledger_transform.** — A recent update to daily_rollup.sql introduced an ambiguous column in an INNER JOIN, causing transformation failure and zero rows processed. *(Evidence: E-005, E-012)*
   - Suggested command (not executed): `git diff daily_rollup.sql`

## Risks
- **[medium]** Incorrectly qualifying the column name may result in syntax errors or persistent transformation failures.

## Impact
- Downstream services: `orbit_ledger_mart`, `orbit_ledger_dashboard`

## Validation
- Verify that the orbit_ledger_transform service successfully processes rows without SQL errors.

## Rollback
WARNING: confirm this is safe first.
Undo E-012 on orbit_ledger_transform: [sql_deploy] Updated daily_rollup.sql join predicate

## Cited Evidence
- **E-001** (`signal.json + detection`, `orbit_ledger_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=orbit_ledger_transform metric=rows_processed value=0.0 historical_mean=10050.99 deviation_percent=-100.00% severity=critical. message=orbit_ledger_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `orbit_ledger_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for orbit_ledger_ingest batch=1000
- **E-003** (`logs.jsonl:3`, `orbit_ledger_ingest`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for orbit_ledger_ingest batch=1002
- **E-005** (`logs.jsonl:5`, `orbit_ledger_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] SQL error: column ambiguous in INNER JOIN daily_rollup.sql
- **E-011** (`metrics.csv:7`, `orbit_ledger_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-012** (`changes.json:1`, `orbit_ledger_transform`, `2026-12-27T09:40:00+00:00`): [sql_deploy] Updated daily_rollup.sql join predicate
