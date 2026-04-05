# Architecture

This document expands the README's overview into the load-bearing decisions:
the data product as a unit, the self-serve platform, the contract/interop
layer, and federated governance.

## 1. The data product as the unit of architecture

A data product is an autonomous, independently deployable unit owned by one
domain team. It has:

- **Input ports** — versioned references to upstream products (or raw sources).
- **Transforms** — domain-chosen, paved-road runtime (dbt / Spark / Flink).
- **Output ports** — versioned URIs: an Iceberg table, a Kafka topic, an API.
- **A manifest** — `data_product.yaml`, the *source of truth*; everything else
  (infra, catalog entries, tests, CI) is derived from it.

```mermaid
flowchart LR
    subgraph DP["data product: marketing.customer_360"]
        direction LR
        I1[(iceberg://sales.orders@v3)] --> T{{Spark transform}}
        I2[(iceberg://sales.order_returns@v2)] --> T
        I3[/kafka://marketing.campaign_events@v5/] --> T
        T --> O1[(iceberg://marketing.customer_360@v2)]
        T --> O2{{https://api.mesh/marketing.customer_360@v2}}
    end
    T -. OpenLineage .-> L[(Marquez)]
    T -. DQ results .-> M[(Marketplace health)]
```

## 2. Self-serve platform

The platform team ships **abstractions, not pipelines**:

| Capability | Mechanism |
|------------|-----------|
| Provision infra | `platform/terraform/modules/{iceberg_table,kafka_topic,data_product}` |
| Author/validate | `dpctl` CLI (`scaffold`/`validate`/`plan`/`score`) |
| Discover | DataHub + Backstage, fed from manifests |
| Trust | DQ framework + marketplace health score |
| Observe | OpenLineage → Marquez, Prometheus/Grafana, SLOs |
| Govern | OPA bundle evaluated at CI + runtime |

The platform has **its own SLOs** (p95 time-to-provision < 15m), runs office
hours, and ships module updates with backward compatibility. Target ratio:
~1 platform engineer per 15–20 domain teams.

## 3. Interoperability substrate

- **Storage**: Apache Iceberg on S3. One copy, many engines — Trino, Spark,
  DuckDB, and external Snowflake tables read the same snapshots.
- **Events**: Kafka topics as streaming output ports; Protobuf value schemas in
  the Schema Registry with `BACKWARD_TRANSITIVE` compatibility.
- **Contracts**: Protobuf + Buf. The wire/JSON compatibility check is mechanical
  (Buf); the *organizational* rules (which bump, which sunset) are in
  [ADR-0004](adr/0004-contract-evolution.md).

## 4. Federated computational governance

Global rules are written **once** (OPA Rego) and enforced **twice** (CI on the
manifest; runtime on materialization + read). Tiers L0/L1/L2 trade strictness
for adoption. The council uses an [RFC process](rfc/0000-rfc-process.md) with
deadlines so standards don't stall. See the
[governance charter](governance-charter.md).

## 5. Scaling

- 100s–1000s of products: catalog + lineage scale horizontally; lineage event
  volume can exceed 1M/day (see [snapshot-expiry runbook](runbooks/snapshot-expiry.md)
  for Iceberg metadata maintenance).
- Trino: shared cluster per environment; isolation via session properties and
  per-product quotas.

## 6. Blast-radius analysis

`datamesh.registry.ProductRegistry.blast_radius()` computes the transitive set
of downstream products affected by a change, driving advance consumer notices
for breaking changes and SLA-breach paging.
