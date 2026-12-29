# Approval Package `pkg-f5d1ac417994`

- **Created**: `2026-12-29T03:03:21.933170+00:00`
- **Service**: `orders_transform`
- **Severity**: `critical`
- **Confidence**: `medium`
- **SHA-256**: `4ec42ea7b9aeb06f7db3a655f6325272080056f0837002366745a547e5f8a87a`

## Root Cause
Renaming of column user_id to customer_id in raw_orders schema (schema migration v42) caused orders_transform to fail due to missing column.

## Proposed Actions
1. **Update the orders_transform service to reference the renamed column 'customer_id' instead of 'user_id' when reading from raw_orders.** — The schema migration v42 renamed 'user_id' to 'customer_id', causing orders_transform to raise a KeyError and abort. *(Evidence: E-003, E-006, E-008)*
   - Suggested command (not executed): `In the orders_transform code or configuration, replace all references to 'user_id' with 'customer_id' and redeploy the service.`

## Risks
- **[medium]** If other downstream components still expect the column 'user_id', they may fail after this change.

## Impact
- Downstream services: `warehouse_loader`, `bi_dashboard`

## Validation
- Run orders_transform on a fresh batch and verify logs no longer show a KeyError for 'user_id'.
- Confirm the metric rows_processed is greater than 0 and aligns with the historical mean.
- Check that downstream services (warehouse_loader, bi_dashboard) receive the expected data without errors.

## Rollback
WARNING: confirm this is safe first.
Undo E-016 on orders_ingest: [schema_migration] Deployed schema v42 renaming column user_id to customer_id in raw_orders

## Cited Evidence
- **E-001** (`signal.json + detection`, `orders_transform`, `2026-12-23T09:15:00+00:00`): Alert detected at time=2026-12-23T09:15:00+00:00 service=orders_transform metric=rows_processed value=0.0 historical_mean=12027.50 deviation_percent=-100.00% severity=critical. message=orders_transform failed: missing column user_id
- **E-003** (`logs.jsonl:2`, `orders_ingest`, `2026-12-23T08:50:10+00:00`): [INFO] Applied schema v42: renamed output column user_id to customer_id in raw_orders
- **E-005** (`logs.jsonl:4`, `orders_ingest`, `2026-12-23T08:55:00+00:00`): [INFO] Wrote 12150 rows to raw_orders
- **E-006** (`logs.jsonl:6`, `orders_transform`, `2026-12-23T09:10:00+00:00`): [INFO] Reading upstream table raw_orders from orders_ingest
- **E-008** (`logs.jsonl:8`, `orders_transform`, `2026-12-23T09:12:30+00:00`): [ERROR] KeyError: column 'user_id' not found in raw_orders; available columns: ['order_id', 'customer_id', 'amount', 'created_at']
- **E-009** (`logs.jsonl:9`, `orders_transform`, `2026-12-23T09:12:35+00:00`): [ERROR] Transform job aborted with 0 rows written
- **E-014** (`metrics.csv:6`, `orders_ingest`, `2026-12-23T08:55:00+00:00`): rows_written=12150
- **E-015** (`metrics.csv:7`, `orders_transform`, `2026-12-23T09:15:00+00:00`): rows_processed=0
- **E-016** (`changes.json:2`, `orders_ingest`, `2026-12-23T08:50:00+00:00`): [schema_migration] Deployed schema v42 renaming column user_id to customer_id in raw_orders
- **E-017** (`commits.json:1`, `orders_ingest`, `2026-12-23T08:50:00+00:00`): [a1b2c3d] Simulated: rename customer_id to account_id in orders_ingest schema
