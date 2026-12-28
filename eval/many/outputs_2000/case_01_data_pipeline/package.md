# Approval Package `pkg-13cc6721487a`

- **Created**: `2026-12-28T08:30:01.568443+00:00`
- **Service**: `meridian_orders_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `8587b8ca8f795e4c4918bceafe9028e09b1492722000d4fcddd37751d962ebcf`

## Root Cause
Upstream DAG scheduler missed its trigger window, causing the upstream ingest partition not to be scheduled, resulting in zero rows processed by meridian_orders_transform.

## Proposed Actions
1. **Manually trigger the missed meridian_orders_ingest DAG run for the partition that should have executed at the missed trigger window.** — The upstream DAG scheduler missed its trigger window (E-003), causing the ingest partition not to run (E-005), which resulted in zero rows processed by meridian_orders_transform (E-011). Triggering the DAG will generate the missing data for the transform step. *(Evidence: E-003, E-005)*
   - Suggested command (not executed): `airflow dags trigger meridian_orders_ingest -e 2026-12-27T09:00:00`

## Risks
- **[medium]** Re‑processing the same partition may create duplicate rows in downstream tables if the partition was partially processed earlier.
- **[low]** If required upstream dependencies are not satisfied, the manual run could fail or produce incomplete data.

## Impact
- Downstream services: `meridian_orders_mart`, `meridian_orders_dashboard`

## Validation
- Confirm rows_processed metric for meridian_orders_transform returns to a non‑zero value (>0) within the next scheduled run.
- Verify that alert E-001 is cleared in the monitoring system.
- Check that downstream services meridian_orders_mart and meridian_orders_dashboard display updated order data.

## Rollback
No safe rollback known

## Cited Evidence
- **E-001** (`signal.json + detection`, `meridian_orders_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=meridian_orders_transform metric=rows_processed value=0.0 historical_mean=10024.19 deviation_percent=-100.00% severity=critical. message=meridian_orders_transform rows_processed dropped to 0
- **E-003** (`logs.jsonl:4`, `meridian_orders_ingest`, `2026-12-27T09:50:00+00:00`): [ERROR] DAG scheduler missed trigger window; upstream job never ran
- **E-005** (`logs.jsonl:6`, `meridian_orders_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Upstream partition not scheduled
- **E-011** (`metrics.csv:7`, `meridian_orders_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
