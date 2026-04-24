# Runbook: lineage event backlog

OpenLineage volume can exceed 1M events/day. The backend (Marquez/DataHub) must
scale horizontally; a backlog hides blast-radius and SLA signals.

## Detect
`rate(openlineage_events_total)` drops to zero at the sink while producers keep
emitting, or the Marquez ingestion queue depth climbs.

## Mitigate
1. Confirm producers still emit (offline buffer flush, network).
2. Scale the lineage backend ingestion workers; check Postgres connection pool.
3. Enable client-side **dedup** by `runId` (events are idempotent on `runId` +
   `eventType`) to shed duplicates from retried jobs.

## Prevention
Batch + compress emission; cap per-run event cardinality; alert on queue depth.
