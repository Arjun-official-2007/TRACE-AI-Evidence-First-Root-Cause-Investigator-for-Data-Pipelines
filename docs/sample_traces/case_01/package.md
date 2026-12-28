# Approval Package `pkg-07493bd1348b`

- **Created**: `2026-12-28T02:55:07.413578+00:00`
- **Service**: `orders_transform`
- **Severity**: `critical`
- **Confidence**: `medium`
- **SHA-256**: `f8c2ea7b57c47cc2cf4f8f754eaada1cf8351255da279beb4a43abdc3df5d9eb`

## Root Cause
Schema migration v42 renamed column user_id to customer_id in raw_orders, causing orders_transform to reference a missing column.

## Proposed Actions
1. **Update the orders_transform job to reference the renamed column 'customer_id' instead of the removed 'user_id' when processing raw_orders.** — The schema migration v42 renamed 'user_id' to 'customer_id', causing a KeyError in orders_transform (E-008). Updating the transform to use the new column resolves the missing column error. *(Evidence: E-008, E-003, E-016)*
   - Suggested command (not executed): `In the orders_transform code, replace all occurrences of raw_orders.user_id with raw_orders.customer_id and redeploy the job.`

## Risks
- **[medium]** If other downstream processes still expect a 'user_id' column, they may fail after this change.

## Impact
- Downstream services: `warehouse_loader`, `bi_dashboard`

## Validation
- Run the orders_transform job and confirm no KeyError appears in the logs.
- Check that the metric rows_processed is > 0 and comparable to historical mean (e.g., ~12000 rows).
- Verify that downstream services (warehouse_loader, bi_dashboard) receive the expected data without errors.

## Rollback
No safe rollback known

## Cited Evidence
- **E-001** (`signal.json + detection`, `orders_transform`, `2026-12-23T09:15:00+00:00`): Alert detected at time=2026-12-23T09:15:00+00:00 service=orders_transform metric=rows_processed value=0.0 historical_mean=12027.50 deviation_percent=-100.00% severity=critical. message=orders_transform failed: missing column user_id
- **E-002** (`logs.jsonl:1`, `orders_ingest`, `2026-12-23T08:45:00+00:00`): [INFO] Starting scheduled ingest job for raw_orders
- **E-003** (`logs.jsonl:2`, `orders_ingest`, `2026-12-23T08:50:10+00:00`): [INFO] Applied schema v42: renamed output column user_id to customer_id in raw_orders
- **E-005** (`logs.jsonl:4`, `orders_ingest`, `2026-12-23T08:55:00+00:00`): [INFO] Wrote 12150 rows to raw_orders
- **E-006** (`logs.jsonl:6`, `orders_transform`, `2026-12-23T09:10:00+00:00`): [INFO] Reading upstream table raw_orders from orders_ingest
- **E-008** (`logs.jsonl:8`, `orders_transform`, `2026-12-23T09:12:30+00:00`): [ERROR] KeyError: column 'user_id' not found in raw_orders; available columns: ['order_id', 'customer_id', 'amount', 'created_at']
- **E-009** (`logs.jsonl:9`, `orders_transform`, `2026-12-23T09:12:35+00:00`): [ERROR] Transform job aborted with 0 rows written
- **E-014** (`metrics.csv:6`, `orders_ingest`, `2026-12-23T08:55:00+00:00`): rows_written=12150
- **E-015** (`metrics.csv:7`, `orders_transform`, `2026-12-23T09:15:00+00:00`): rows_processed=0
- **E-016** (`changes.json:2`, `orders_ingest`, `2026-12-23T08:50:00+00:00`): [schema_migration] Deployed schema v42 renaming column user_id to customer_id in raw_orders
