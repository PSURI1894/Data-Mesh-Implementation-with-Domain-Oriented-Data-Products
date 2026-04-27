# ADR-0002: Apache Iceberg as the interoperable storage substrate

- Status: Accepted
- Date: 2026-03-22
- Relates to: ADR-0006 (paved-road runtimes)

## Context
Domains use different engines (Trino, Spark, DuckDB, external Snowflake). Copying
data per engine creates drift, cost, and lineage gaps.

## Decision
All durable Iceberg output ports live in a single S3 warehouse behind an Iceberg
**REST catalog**. Engines read the same snapshots; no copies. Snowflake reads via
external tables / Iceberg REST.

## Consequences
- Multi-engine access for free; one source of physical truth.
- Requires disciplined **snapshot expiry + manifest rewrites** at scale
  (see runbook). Metadata, not data, becomes the scaling concern.
- Output-port versioning (`@vN`) is logical; physical schema evolution follows
  Iceberg's rules plus our contract rules (ADR-0004).
