# Approval Package `pkg-febf7266ce4c`

- **Created**: `2026-12-29T08:12:35.955793+00:00`
- **Service**: `orders_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `a9029a78be278343c7c63d8bf474c1538ac6fd635ab1b77eca9edb59ce0d81e9`

## Root Cause
Column user_id was renamed to customer_id in raw_orders schema (v42) without updating the orders_transform job, causing a missing column error.

## Proposed Actions
1. **Update the orders_transform job to reference the renamed column 'customer_id' instead of 'user_id' when reading from raw_orders.** — The schema migration v42 renamed 'user_id' to 'customer_id', but orders_transform still accesses 'user_id', causing a KeyError and zero rows processed. *(Evidence: E-016, E-008, E-006)*
   - Suggested command (not executed): `Edit the orders_transform job configuration or code to replace references to 'user_id' with 'customer_id', then redeploy the job.`

## Risks
- **[medium]** If other downstream jobs still expect a 'user_id' column, they may fail after this change.
- **[medium]** Values not found in evidence, confirm before use: 10000

## Impact
- Downstream services: `warehouse_loader`, `bi_dashboard`

## Validation
- Verify orders_transform logs no longer show KeyError for 'user_id'.
- Confirm metric rows_processed returns a value close to historical mean (>10,000).
- Check that warehouse_loader and bi_dashboard receive expected data without errors.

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
- **E-015** (`metrics.csv:7`, `orders_transform`, `2026-12-23T09:15:00+00:00`): rows_processed=0
- **E-016** (`changes.json:2`, `orders_ingest`, `2026-12-23T08:50:00+00:00`): [schema_migration] Deployed schema v42 renaming column user_id to customer_id in raw_orders
- **E-017** (`commits.json:1`, `orders_ingest`, `2026-12-23T08:50:00+00:00`): [a1b2c3d] Simulated: rename user_id to customer_id in orders_ingest schema
