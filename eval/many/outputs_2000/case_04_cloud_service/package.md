# Approval Package `pkg-a573b30e7dd5`

- **Created**: `2026-12-28T08:33:37.098662+00:00`
- **Service**: `nova_ledger_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `985ac65504704b2c7ae0afa40aa67686fea1861737d6e9e0557039cc50c1816b`

## Root Cause
Cloud storage quota exceeded (503 SlowDown), causing PutObject failures in nova_ledger_ingest and subsequent failure to read input partitions in nova_ledger_transform, reducing rows_processed to 0.

## Proposed Actions
1. **Increase the cloud storage quota for the service nova_ledger_ingest to resolve the PutObject 503 SlowDown errors.** — nova_ledger_ingest encountered a cloud storage PutObject failure due to quota exceeded. *(Evidence: E-005)*
   - Suggested command (not executed): `aws s3api put-bucket-quota --bucket nova_ledger_ingest --quota confirm_with_operator`

## Risks
- **[low]** Increasing cloud storage quotas may incur additional cloud infrastructure costs.

## Impact
- Downstream services: `nova_ledger_mart`, `nova_ledger_dashboard`

## Validation
- Verify that PutObject errors in nova_ledger_ingest have ceased.
- Verify that nova_ledger_transform successfully reads input partitions and rows_processed returns to normal levels.

## Rollback
No safe rollback known

## Cited Evidence
- **E-001** (`signal.json + detection`, `nova_ledger_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=nova_ledger_transform metric=rows_processed value=0.0 historical_mean=10080.98 deviation_percent=-100.00% severity=critical. message=nova_ledger_transform rows_processed dropped to 0
- **E-005** (`logs.jsonl:4`, `nova_ledger_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] Cloud storage PutObject failed: 503 SlowDown quota exceeded
- **E-007** (`logs.jsonl:6`, `nova_ledger_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Failed to read input partition from cloud bucket
- **E-013** (`metrics.csv:7`, `nova_ledger_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
