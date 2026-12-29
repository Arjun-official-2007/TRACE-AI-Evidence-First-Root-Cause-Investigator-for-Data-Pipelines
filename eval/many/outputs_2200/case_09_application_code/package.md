# Approval Package `pkg-0c01ae09c21f`

- **Created**: `2026-12-28T09:13:19.660848+00:00`
- **Service**: `nova_sessions_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `9073fc2cca7868c27df8d86e4bc7dcd5b7d9841552f481fe19d5763447d62b67`

## Root Cause
A ZeroDivisionError exception in worker_parser.py line 142 caused the nova_sessions_transform job to fail and process zero rows after a code release.

## Proposed Actions
1. **Rollback the code release of v2.4.1 worker parser for service nova_sessions_transform to resolve the ZeroDivisionError.** — A ZeroDivisionError was introduced by the v2.4.1 code release causing rows_processed to drop to 0. *(Evidence: E-004, E-011)*
   - Suggested command (not executed): `git checkout v2.4.0 worker_parser.py`

## Risks
- **[medium]** Rolling back the parser version may temporarily revert any intended bugfixes or feature changes included in v2.4.1.

## Impact
- Downstream services: `nova_sessions_mart`, `nova_sessions_dashboard`

## Validation
- Confirm that the ZeroDivisionError no longer appears in the logs for nova_sessions_transform.
- Verify that the rows_processed metric for nova_sessions_transform returns to historical levels.

## Rollback
WARNING: confirm this is safe first.
Undo E-011 on nova_sessions_transform: [code_release] Deployed v2.4.1 worker parser

## Cited Evidence
- **E-001** (`signal.json + detection`, `nova_sessions_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=nova_sessions_transform metric=rows_processed value=0.0 historical_mean=9987.62 deviation_percent=-100.00% severity=critical. message=nova_sessions_transform rows_processed dropped to 0
- **E-002** (`logs.jsonl:2`, `nova_sessions_ingest`, `2026-12-27T09:40:00+00:00`): [INFO] Heartbeat ok for nova_sessions_ingest batch=1001
- **E-003** (`logs.jsonl:3`, `nova_sessions_ingest`, `2026-12-27T09:45:00+00:00`): [INFO] Heartbeat ok for nova_sessions_ingest batch=1002
- **E-004** (`logs.jsonl:5`, `nova_sessions_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] ZeroDivisionError in worker_parser.py line 142
- **E-010** (`metrics.csv:7`, `nova_sessions_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
- **E-011** (`changes.json:1`, `nova_sessions_transform`, `2026-12-27T09:40:00+00:00`): [code_release] Deployed v2.4.1 worker parser
