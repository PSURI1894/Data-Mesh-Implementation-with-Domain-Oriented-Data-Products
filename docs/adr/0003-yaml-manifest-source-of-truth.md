# ADR-0003: The YAML manifest is the single source of truth

- Status: Accepted
- Date: 2026-03-29

## Context
A data product spans infra, catalog, tests, contracts and CI. If these are
authored independently they drift.

## Decision
`data_product.yaml` is authoritative. CI derives everything else from it:
Terraform invocations, catalog/marketplace entries, the JSON Schema, and test
fixtures. A change to the product **is** a change to the manifest.

## Consequences
- One reviewable artifact per change; `CODEOWNERS` routes it to the owning team.
- Requires a strong typed model (`datamesh.spec`) + JSON Schema, and a drift
  check in CI (`dpctl schema` diff).
- Tools (Backstage scaffolder, editors) consume the JSON Schema.
