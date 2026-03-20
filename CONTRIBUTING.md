# Contributing

This repository is the **data products monorepo** for the enterprise data mesh.
It is owned jointly by the **central platform team** and the **domain data
product teams**, under **federated computational governance**.

## Two kinds of change

1. **Platform changes** (`src/`, `platform/`, `governance/`, `.github/`) — owned
   by the platform team. Backward compatibility of Terraform modules and the
   `dpctl` CLI is mandatory; breaking module changes require a major version and
   a migration note in `docs/adr/`.
2. **Data product changes** (`data_products/<domain>/...`) — owned by the
   relevant domain team (see `CODEOWNERS`). The `data_product.yaml` manifest is
   the **source of truth**; CI regenerates infra, catalog entries, and tests
   from it.

## Workflow

We follow trunk-based GitFlow:

- Branch from `develop`: `feat/<scope>` or `fix/<scope>`.
- Keep commits small and [Conventional Commits](https://www.conventionalcommits.org)
  formatted (`feat(governance): ...`, `fix(lineage): ...`, `docs: ...`).
- Open a PR into `develop`. CI must be green:
  - `dpctl validate --all` (spec + L0 governance)
  - `buf lint` + `buf breaking` (contract compatibility)
  - `opa test` (policy unit tests)
  - `pytest` + `ruff` + `mypy`
- `develop` is promoted to `main` via tagged **release** merges
  (`Release Staging Deployment vX.Y.Z to Production`).

## Adding a new data product

```bash
dpctl scaffold --domain marketing --name customer_360 --owner you@example.com
# edit data_products/marketing/customer_360/data_product.yaml
dpctl validate data_products/marketing/customer_360/data_product.yaml
dpctl plan   data_products/marketing/customer_360/data_product.yaml
```

Then open a PR. On merge, Terraform provisions the Iceberg table + Kafka topic
and DataHub auto-ingests the metadata.

## Contract evolution rules

| Change                | Version bump | Requirement                       |
| --------------------- | ------------ | --------------------------------- |
| Add optional field    | patch        | none                              |
| Rename field          | major        | dual-publish for 90 days          |
| Remove field          | major        | 180-day sunset + consumer notice  |

CI **blocks** breaking changes that lack a major version bump.
