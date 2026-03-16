# Data Mesh Implementation with Domain-Oriented Data Products

> A reference implementation of the four **Data Mesh** principles —
> domain-oriented decentralized ownership, **data as a product**, a
> **self-serve data platform**, and **federated computational governance** —
> built so that 8+ business domains can ship interoperable data products
> independently, on a paved road, without a central data-team bottleneck.

[![CI](https://github.com/PSURI1894/Data-Mesh-Implementation-with-Domain-Oriented-Data-Products/actions/workflows/ci.yml/badge.svg)](https://github.com/PSURI1894/Data-Mesh-Implementation-with-Domain-Oriented-Data-Products/actions)
[![Contracts](https://github.com/PSURI1894/Data-Mesh-Implementation-with-Domain-Oriented-Data-Products/actions/workflows/contracts.yml/badge.svg)](https://github.com/PSURI1894/Data-Mesh-Implementation-with-Domain-Oriented-Data-Products/actions)
[![Governance](https://github.com/PSURI1894/Data-Mesh-Implementation-with-Domain-Oriented-Data-Products/actions/workflows/governance.yml/badge.svg)](https://github.com/PSURI1894/Data-Mesh-Implementation-with-Domain-Oriented-Data-Products/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)

---

## Why this exists

An enterprise with sales, marketing, supply-chain, HR, finance and more has hit
the **scaling wall** on a centralized data team. Backlogs run months long. The
domain teams know their data best but lack the tooling to publish it safely.

This repo is *less about any single tool* and more about the **patterns and
abstractions** that let many teams ship data products independently while
staying interoperable:

- A **Data Product Specification** (`data_product.yaml`) is the single source of
  truth. CI turns the manifest into infrastructure, catalog entries, and tests.
- A **self-serve platform** (`dpctl` + Terraform modules) provisions an Iceberg
  table, a Kafka topic, and catalog registration from one manifest.
- **Federated governance** (OPA) enforces global rules at CI *and* runtime,
  tiered L0 (mandatory) / L1 (recommended) / L2 (optional).
- **Data contracts** (Protobuf + Buf) make schema evolution safe; breaking
  changes are blocked unless the producer bumps a major version and runs a
  sunset window.

## The four principles → how they map to this repo

| Principle | Implementation | Where |
|-----------|----------------|-------|
| Domain ownership | One folder per domain, `CODEOWNERS`-routed reviews, per-domain on-call | `data_products/<domain>/` |
| Data as a product | Versioned manifest with ports, SLAs, classification, discoverability | `platform/specs/`, `src/datamesh/spec/` |
| Self-serve platform | `dpctl` CLI + reusable Terraform modules + DQ/CI templates | `platform/`, `src/datamesh/` |
| Federated governance | OPA policy bundles, Buf contracts, a council RFC process | `governance/`, `contracts/`, `docs/rfc/` |

---

## System architecture

```mermaid
flowchart TB
    subgraph Domains["Domain Data Product Teams (decentralized ownership)"]
        S["Sales\ndata products"]
        M["Marketing\ncustomer_360"]
        SC["Supply Chain\ndata products"]
        F["Finance / HR\ndata products"]
    end

    subgraph Contract["Data Product (input ports → transforms → output ports)"]
        IP["Input Ports"] --> TX["Transforms\n(dbt / Spark / Flink)"]
        TX --> OP["Output Ports\nIceberg table · Kafka topic · API"]
    end

    subgraph Platform["Self-Serve Data Platform (central team)"]
        CLI["dpctl CLI"]
        TF["Terraform modules"]
        DQ["DQ framework"]
        OBS["Observability"]
    end

    subgraph Gov["Federated Computational Governance"]
        OPA["OPA policy engine\nL0/L1/L2"]
        BUF["Buf schema registry\ncontract compatibility"]
        RFC["Governance council\nRFC process"]
    end

    subgraph Discovery["Catalog / Marketplace"]
        DH["DataHub"]
        BS["Backstage portal"]
        LIN["OpenLineage → Marquez"]
    end

    Domains --> Contract
    Platform --> Contract
    Contract -- "metadata + lineage + DQ" --> Discovery
    Contract -- "deploy & runtime checks" --> Gov
    OP -- "iceberg:// kafka:// https://" --> Consumers["Consumers\n(Trino · DuckDB · Spark · apps)"]
```

### Output-port semantics

Every product exposes **at least one output port**; ports are **versioned
URIs** and consumers pin a version:

```
iceberg://marketing.customer_360@v2
kafka://marketing.customer_360.events@v1
https://api.mesh/marketing/customer_360/v2
```

### End-to-end flow (manifest → production)

```mermaid
sequenceDiagram
    participant D as Domain team
    participant CI as CI (GitHub Actions)
    participant TF as Terraform
    participant CAT as DataHub / Marketplace
    participant C as Consumer

    D->>CI: PR with data_product.yaml + .proto + tf invocation
    CI->>CI: dpctl validate (spec + L0 OPA)
    CI->>CI: buf breaking (contract compatibility)
    CI-->>D: green / blocked
    Note over CI,TF: on merge to develop → release to main
    TF->>TF: provision Iceberg table + Kafka topic + catalog entry
    CAT->>CAT: auto-ingest metadata, lineage, DQ, health score
    C->>CAT: discover product, sign consumer contract (version + SLA)
    C->>C: read iceberg://...@v2 via Trino / DuckDB / Spark
```

---

## The math behind the platform

### Marketplace health score

Each product surfaces a composite **health score** $H \in [0, 1]$ blending
freshness, quality, and contract stability:

$$
H = w_f \cdot f(\Delta t) + w_q \cdot Q + w_c \cdot C, \qquad w_f + w_q + w_c = 1
$$

Freshness decays exponentially against the SLA freshness target
$\tau$ (seconds since last successful materialization $\Delta t$):

$$
f(\Delta t) = \exp\!\left(-\frac{\Delta t}{\tau}\right)
$$

Quality is the weighted pass-rate over the product's DQ checks
$\{c_i\}$ with severities $s_i$:

$$
Q = \frac{\sum_i s_i \cdot \mathbb{1}[c_i \text{ passed}]}{\sum_i s_i}
$$

Defaults are $w_f = 0.4,\ w_q = 0.4,\ w_c = 0.2$ (tunable per the governance
weight policy). The marketplace withholds any product with $H < 0.5$ or missing
mandatory discoverability fields.

### Federated cost attribution

Cost is attributed to domain $d$ and product $p$ by tagging every resource and
slicing the bill:

$$
\text{Cost}(d) = \sum_{p \in d} \left( \sum_{r \in p} u_r \cdot \text{rate}_r \right)
$$

where $u_r$ is the metered usage of resource $r$ (storage GB-months, Trino CPU
seconds, Kafka partition-hours) and $\text{rate}_r$ its unit price. The finance
dashboard derives **cost-per-query** and flags products over budget.

### SLA error budget

For a freshness SLA with target compliance $\rho$ (e.g. 99%), the monthly error
budget in minutes is:

$$
B = (1 - \rho)\cdot T_{\text{month}}, \qquad T_{\text{month}} = 30 \times 24 \times 60
$$

Burning >50% of $B$ pages the **producer's own on-call** (each domain owns its
rotation).

---

## Repository layout

```
.
├── src/datamesh/            # platform toolkit (importable, tested)
│   ├── spec/                # manifest models, JSON schema, loader/validator
│   ├── cli/                 # dpctl: scaffold/validate/plan/score/catalog
│   ├── governance/          # OPA client + offline policy evaluator
│   ├── contracts/           # protobuf compatibility (semantic-version rules)
│   ├── lineage/             # OpenLineage event builder
│   ├── quality/             # DQ checks + health score
│   ├── catalog/             # DataHub MCE builder + marketplace model
│   ├── cost/                # cost attribution + chargeback
│   └── registry/            # data product registry
├── platform/
│   ├── specs/               # JSON schema for data_product.yaml (source of truth)
│   └── terraform/modules/   # iceberg_table · kafka_topic · data_product
├── contracts/               # .proto data contracts + buf.yaml / buf.gen.yaml
├── governance/policies/     # OPA rego policies (L0/L1/L2) + tests
├── data_products/           # one folder per domain → per product manifest+transforms
│   ├── sales/ marketing/ supply_chain/ finance/ hr/
├── catalog/                 # DataHub ingestion recipes
├── observability/           # Prometheus rules + Grafana dashboards
├── backstage/               # software templates + catalog-info.yaml
├── infra/                   # trino catalogs, k8s, local substrate config
├── examples/                # Trino / DuckDB cross-product queries
├── docs/                    # architecture, ADRs, runbooks, governance RFCs
└── tests/                   # pytest suite (offline; no infra required)
```

---

## Quick start

```bash
# 1. Install the toolkit (offline-first; OFFLINE=1 stubs all external infra)
python -m pip install -e ".[dev]"

# 2. Validate every data product manifest against the spec + L0 governance
make validate

# 3. See marketplace health scores
make score

# 4. Scaffold a brand-new product (manifest + transform + contract + tf)
dpctl scaffold --domain marketing --name customer_360 --owner you@example.com

# 5. Plan the infrastructure a manifest implies (no cloud creds needed)
dpctl plan data_products/marketing/customer_360/data_product.yaml

# 6. (optional) bring up the full local substrate
make infra-up      # MinIO+Iceberg, Kafka, Trino, OPA, Marquez, Postgres
```

> **Offline by default.** The entire `pytest` + `dpctl validate` + `opa test`
> suite runs with `OFFLINE=1` and **zero** external dependencies — exactly what
> CI does. The Docker substrate is only needed for live, end-to-end demos.

---

## Federated governance tiers

| Tier | Meaning | Examples | Enforcement |
|------|---------|----------|-------------|
| **L0** | Mandatory | schema naming, owner exists, classification set, ≥1 output port | **blocks** CI + deploy |
| **L1** | Strongly recommended | DQ checks present, lineage emitted, SLA realistic | warns, tracked on leaderboard |
| **L2** | Optional | semantic tagging, sample query, similar-products | informational |

Policies live in [`governance/policies/`](governance/policies) as OPA Rego and
are unit-tested with `opa test`. The same bundle is evaluated at CI **and** at
runtime against materialization events.

## Contract evolution rules

| Change | Version bump | Requirement |
|--------|--------------|-------------|
| Add optional field | patch | none |
| Rename field | **major** | dual-publish for 90 days |
| Remove field | **major** | 180-day sunset + advance consumer notice |

Buf enforces wire/JSON compatibility in CI. See
[`docs/adr/0004-contract-evolution.md`](docs/adr/0004-contract-evolution.md).

---

## Documentation

- [Architecture overview](docs/architecture.md)
- [Architecture Decision Records](docs/adr/)
- [Governance charter & RFC process](docs/rfc/)
- [Runbooks](docs/runbooks/) — SLA breach, contract break, snapshot expiry
- [Onboarding a domain team](docs/onboarding.md)

## Skills demonstrated

Data Mesh principles · Apache Iceberg as an interoperable substrate · data
contracts & schema evolution · platform engineering for data · federated
governance with OPA · enterprise cataloging · multi-engine query (Trino, Spark,
DuckDB) · organizational design for data · RFC & standards processes.

## License

[MIT](LICENSE) © 2026 Parth Suri
