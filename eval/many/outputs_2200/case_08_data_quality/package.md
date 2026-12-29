# Approval Package `pkg-5d51214ebe54`

- **Created**: `2026-12-28T09:12:01.328377+00:00`
- **Service**: `orbit_events_transform`
- **Severity**: `critical`
- **Confidence**: `high`
- **SHA-256**: `146ed2a1d40163059da64183e26bc3831fe1ee0c9ef8f84cab59a2ff9d2513b3`

## Root Cause
98% of incoming rows have NULL primary key and were quarantined, causing zero valid rows after the null-key filter and resulting in 0 rows processed.

## Proposed Actions
1. **Investigate and coordinate with upstream producers for the orbit_events_ingest service to resolve the issue where 98% of incoming rows have a NULL primary key and are being quarantined.** — 98% of incoming rows are quarantined due to a NULL primary key, leading to zero valid rows processed. *(Evidence: E-004, E-005)*
   - Suggested command (not executed): `Check incoming payload generation for orbit_events_ingest to ensure primary keys are populated.`

## Risks
- **[medium]** Upstream source may take time to identify why primary keys are null, prolonging data downtime.

## Impact
- Downstream services: `orbit_events_mart`, `orbit_events_dashboard`

## Validation
- Verify that the number of incoming rows with NULL primary keys decreases in orbit_events_ingest.
- Confirm that orbit_events_transform resumes processing non-zero valid rows.

## Rollback
No safe rollback known

## Cited Evidence
- **E-001** (`signal.json + detection`, `orbit_events_transform`, `2026-12-27T10:00:00+00:00`): Alert detected at time=2026-12-27T10:00:00+00:00 service=orbit_events_transform metric=rows_processed value=0.0 historical_mean=9913.65 deviation_percent=-100.00% severity=critical. message=orbit_events_transform rows_processed dropped to 0
- **E-004** (`logs.jsonl:4`, `orbit_events_ingest`, `2026-12-27T09:50:00+00:00`): [WARN] 98% of incoming rows have NULL primary key; quarantined
- **E-005** (`logs.jsonl:6`, `orbit_events_transform`, `2026-12-27T09:57:00+00:00`): [ERROR] Zero valid rows after null-key filter
- **E-011** (`metrics.csv:7`, `orbit_events_transform`, `2026-12-27T10:00:00+00:00`): rows_processed=0
