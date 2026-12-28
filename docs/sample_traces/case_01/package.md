# Approval Package `pkg-bbcfb35091ca`

- **Created**: `2026-12-28T04:34:19.838284+00:00`
- **Service**: `orders_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `91342f6bf0c6bf346e722d261d915989c5117b62a097518bab50e421890c3580`

## Root Cause
Schema version v42 renamed output column user_id to customer_id in raw_orders, causing the downstream orders_transform job to fail due to a missing user_id column.

## Proposed Actions
1. **Update the orders_transform service configuration to reference customer_id instead of user_id when reading from raw_orders.** — Schema v42 renamed the output column user_id to customer_id in raw_orders, causing orders_transform to fail due to a missing column. *(Evidence: E-003, E-008, E-016)*
   - Suggested command (not executed): `Update orders_transform code to query customer_id from raw_orders`

## Risks
- **[medium]** Modifying orders_transform to use customer_id may require downstream jobs expecting user_id to also be updated.

## Impact
- Downstream services: `warehouse_loader`, `bi_dashboard`

## Validation
- Verify that the rows_processed metric for orders_transform returns to historical mean values.
- Check that orders_transform logs no longer report KeyError for user_id.

## Rollback
WARNING: confirm this is safe first.
Undo E-016 on orders_ingest: [schema_migration] Deployed schema v42 renaming column user_id to customer_id in raw_orders

## Cited Evidence
- **E-001** (`signal.json + detection`, `orders_transform`, `2026-12-23T09:15:00+00:00`): Alert detected at time=2026-12-23T09:15:00+00:00 service=orders_transform metric=rows_processed value=0.0 historical_mean=12027.50 deviation_percent=-100.00% severity=critical. message=orders_transform failed: missing column user_id
- **E-003** (`logs.jsonl:2`, `orders_ingest`, `2026-12-23T08:50:10+00:00`): [INFO] Applied schema v42: renamed output column user_id to customer_id in raw_orders
- **E-006** (`logs.jsonl:6`, `orders_transform`, `2026-12-23T09:10:00+00:00`): [INFO] Reading upstream table raw_orders from orders_ingest
- **E-008** (`logs.jsonl:8`, `orders_transform`, `2026-12-23T09:12:30+00:00`): [ERROR] KeyError: column 'user_id' not found in raw_orders; available columns: ['order_id', 'customer_id', 'amount', 'created_at']
- **E-009** (`logs.jsonl:9`, `orders_transform`, `2026-12-23T09:12:35+00:00`): [ERROR] Transform job aborted with 0 rows written
- **E-015** (`metrics.csv:7`, `orders_transform`, `2026-12-23T09:15:00+00:00`): rows_processed=0
- **E-016** (`changes.json:2`, `orders_ingest`, `2026-12-23T08:50:00+00:00`): [schema_migration] Deployed schema v42 renaming column user_id to customer_id in raw_orders
