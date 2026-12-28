# TRACE AI Incident Report — `crm_sync`

- **Signal Time**: `2026-12-23T14:30:00+00:00`
- **Status**: `diagnosed`
- **Problem Type**: `config_change`
- **Severity**: `high`
- **Detection**: Anomaly detected vs same-time history: value=180.0, mean=5025.00, z=64.60, deviation=-96.4%, downstream_count=1.
- **Reasoning Trace**: [trace.json](trace.json)
- **Approval Package**: [package.md](package.md)

## Root Cause
A concurrency configuration change increased worker concurrency, spiking request rates and triggering rate limiting (HTTP 429) from the partner API, leading to a partial batch ingestion of 180 rows.

## Confidence
- **Level**: `high`
- **Reason**: High confidence (4/4): evidence from 2+ files, cited change or upstream service, all alternative hypotheses rejected, no missing evidence.

## Causal Chain
1. An increased worker concurrency configuration change was made for backfill. *(Evidence: E-014)*
2. The request rate spiked to 960 req/min after the concurrency config change. *(Evidence: E-003, E-012)*
3. The partner API returned HTTP 429 Too Many Requests. *(Evidence: E-004)*
4. crm_sync failed due to the upstream partner_api_gateway HTTP 429 error and aborted remaining pages, resulting in a partial batch of only 180 rows ingested. *(Evidence: E-005, E-006, E-013)*

## What would disprove this
- [holds] Worker concurrency was increased before the request rate spike. *(Evidence: E-014, E-003, E-012)*
- [holds] The partner API gateway returned HTTP 429 errors following the traffic spike. *(Evidence: E-004)*
- [holds] The crm_sync service aborted processing and ingested a reduced number of rows. *(Evidence: E-005, E-006, E-013)*

## Hypotheses
- **[supported]** An increase in worker concurrency caused a request rate spike that hit rate limits on the partner API, causing the crm_sync row count drop. (supporting: E-003, E-004, E-005, E-006, E-012, E-014; contradicting: none)
- **[rejected]** The drop in rows ingested was caused by a database failure or internal application code bug in crm_sync rather than an upstream rate limit. (supporting: none; contradicting: E-004, E-005)

## Why Not the Other Causes?
- The drop in rows ingested was caused by a database failure or internal application code bug in crm_sync rather than an upstream rate limit. — contradicted by: E-004, E-005

## Missing Evidence
- None

## Downstream Impact
- `analytics_rollup`

## Timeline
- `2026-12-19T14:30:00+00:00` | **E-007** | `crm_sync` | `metrics.csv:2` | rows_ingested=4920
- `2026-12-20T14:30:00+00:00` | **E-008** | `crm_sync` | `metrics.csv:3` | rows_ingested=5080
- `2026-12-21T14:30:00+00:00` | **E-009** | `crm_sync` | `metrics.csv:4` | rows_ingested=4990
- `2026-12-22T14:30:00+00:00` | **E-010** | `crm_sync` | `metrics.csv:5` | rows_ingested=5110
- `2026-12-23T14:15:00+00:00` | **E-002** | `partner_api_gateway` | `logs.jsonl:1` | [INFO] Normal traffic at 125 req/min
- `2026-12-23T14:15:00+00:00` | **E-011** | `partner_api_gateway` | `metrics.csv:6` | requests_per_min=125
- `2026-12-23T14:17:00+00:00` | **E-014** | `partner_api_gateway` | `changes.json:2` | [config_change] Increased worker_concurrency from 2 to 20 for backfill
- `2026-12-23T14:20:00+00:00` | **E-003** | `partner_api_gateway` | `logs.jsonl:3` | [WARN] Request rate spiked to 960 req/min after concurrency config change
- `2026-12-23T14:20:00+00:00` | **E-012** | `partner_api_gateway` | `metrics.csv:7` | requests_per_min=960
- `2026-12-23T14:22:10+00:00` | **E-004** | `partner_api_gateway` | `logs.jsonl:4` | [ERROR] Partner API returned HTTP 429 Too Many Requests (Retry-After: 300s)
- `2026-12-23T14:25:00+00:00` | **E-005** | `crm_sync` | `logs.jsonl:5` | [ERROR] Upstream partner_api_gateway failed with HTTP 429; aborting remaining pages
- `2026-12-23T14:28:00+00:00` | **E-006** | `crm_sync` | `logs.jsonl:6` | [WARN] Partial batch committed: only 180 rows ingested
- `2026-12-23T14:30:00+00:00` | **E-001** | `crm_sync` | `signal.json + detection` | Alert detected at time=2026-12-23T14:30:00+00:00 service=crm_sync metric=rows_ingested value=180.0 historical_mean=5025.00 deviation_percent=-96.42% severity=high. message=crm_sync row count dropped sharply
- `2026-12-23T14:30:00+00:00` | **E-013** | `crm_sync` | `metrics.csv:8` | rows_ingested=180

## Evidence
- **E-001** (`signal.json + detection`, `crm_sync`, `2026-12-23T14:30:00+00:00`): Alert detected at time=2026-12-23T14:30:00+00:00 service=crm_sync metric=rows_ingested value=180.0 historical_mean=5025.00 deviation_percent=-96.42% severity=high. message=crm_sync row count dropped sharply
- **E-002** (`logs.jsonl:1`, `partner_api_gateway`, `2026-12-23T14:15:00+00:00`): [INFO] Normal traffic at 125 req/min
- **E-003** (`logs.jsonl:3`, `partner_api_gateway`, `2026-12-23T14:20:00+00:00`): [WARN] Request rate spiked to 960 req/min after concurrency config change
- **E-004** (`logs.jsonl:4`, `partner_api_gateway`, `2026-12-23T14:22:10+00:00`): [ERROR] Partner API returned HTTP 429 Too Many Requests (Retry-After: 300s)
- **E-005** (`logs.jsonl:5`, `crm_sync`, `2026-12-23T14:25:00+00:00`): [ERROR] Upstream partner_api_gateway failed with HTTP 429; aborting remaining pages
- **E-006** (`logs.jsonl:6`, `crm_sync`, `2026-12-23T14:28:00+00:00`): [WARN] Partial batch committed: only 180 rows ingested
- **E-007** (`metrics.csv:2`, `crm_sync`, `2026-12-19T14:30:00+00:00`): rows_ingested=4920
- **E-008** (`metrics.csv:3`, `crm_sync`, `2026-12-20T14:30:00+00:00`): rows_ingested=5080
- **E-009** (`metrics.csv:4`, `crm_sync`, `2026-12-21T14:30:00+00:00`): rows_ingested=4990
- **E-010** (`metrics.csv:5`, `crm_sync`, `2026-12-22T14:30:00+00:00`): rows_ingested=5110
- **E-011** (`metrics.csv:6`, `partner_api_gateway`, `2026-12-23T14:15:00+00:00`): requests_per_min=125
- **E-012** (`metrics.csv:7`, `partner_api_gateway`, `2026-12-23T14:20:00+00:00`): requests_per_min=960
- **E-013** (`metrics.csv:8`, `crm_sync`, `2026-12-23T14:30:00+00:00`): rows_ingested=180
- **E-014** (`changes.json:2`, `partner_api_gateway`, `2026-12-23T14:17:00+00:00`): [config_change] Increased worker_concurrency from 2 to 20 for backfill
