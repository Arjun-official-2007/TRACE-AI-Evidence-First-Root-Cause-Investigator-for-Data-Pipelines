# Approval Package `pkg-c55a89d4b501`

- **Created**: `2026-12-28T08:47:15.043000+00:00`
- **Service**: `beacon_ledger_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `3fa366689f05d7b93f26956177d6bd1e3bc1ef87a328b631324b3a93b49af1a7`

## Root Cause
A schema migration renamed the column user_ref to customer_uid in beacon_ledger_ingest, causing the beacon_ledger_transform service to raise a KeyError when expecting user_ref.

## Proposed Actions
1. **Update the beacon_ledger_transform service to expect the renamed column customer_uid instead of user_ref.** — A schema migration renamed the column user_ref to customer_uid in beacon_ledger_ingest, causing beacon_ledger_transform to raise a KeyError. *(Evidence: E-004, E-011)*
   - Suggested command (not executed): `Update service beacon_ledger_transform configuration to map customer_uid`

## Risks
- **[medium]** Updating the column mapping incorrectly may cause further data processing errors in beacon_ledger_transform.

## Impact
- Downstream services: `beacon_ledger_mart`, `beacon_ledger_dashboard`

## Validation
- Verify that the rows_processed metric for beacon_ledger_transform recovers from 0 to historical levels.

## Rollback
WARNING: confirm this is safe first.
Undo E-011 on beacon_ledger_ingest: [schema_migration] Renamed column user_ref to customer_uid

## Cited Evidence
- **E-001** (`signal.json + detection`, `beacon_ledger_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=beacon_ledger_transform metric=rows_processed value=0.0 historical_mean=9852.97 deviation_percent=-100.00% severity=critical. message=beacon_ledger_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:1`, `beacon_ledger_ingest`, `2026-12-27T09:35:00+00:00`): [INFO] Heartbeat ok for beacon_ledger_ingest batch=1000
- **E-003** (`logs.jsonl:4`, `beacon_ledger_ingest`, `2026-12-27T09:50:00+00:00`): [INFO] Heartbeat ok for beacon_ledger_ingest batch=1003
- **E-004** (`logs.jsonl:5`, `beacon_ledger_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] KeyError: expected column 'user_ref' not found in upstream payload
- **E-010** (`metrics.csv:7`, `beacon_ledger_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-011** (`changes.json:1`, `beacon_ledger_ingest`, `2026-12-27T09:40:00+00:00`): [schema_migration] Renamed column user_ref to customer_uid
