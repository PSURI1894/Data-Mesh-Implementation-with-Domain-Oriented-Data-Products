# Onboarding a domain team

Welcome. This is the paved road from zero to a live, discoverable data product.

## 0. Prerequisites
- Your team is in `CODEOWNERS` for `data_products/<your_domain>/`.
- You have an on-call rotation (you own your products' reliability).

## 1. Scaffold
```bash
pip install -e .
dpctl scaffold --domain <domain> --name <product> --owner you@example.com
```

## 2. Declare the contract
Edit `contracts/<domain>/<product>.proto`. Run `buf lint`. Pick a starting
semver (`1.0.0`).

## 3. Write the transform
Choose a paved-road runtime: dbt (SQL), Spark (big data), or Flink (streaming).
Emit OpenLineage events (the templates do this for you).

## 4. Validate locally
```bash
dpctl validate data_products/<domain>/<product>/data_product.yaml
dpctl plan     data_products/<domain>/<product>/data_product.yaml
```
Fix every **L0**; address **L1** warnings before going `active`.

## 5. Open a PR into `develop`
CI runs spec validation, governance, Buf, OPA, and tests. On merge to `develop`
and promotion to `main`, Terraform provisions your Iceberg table + Kafka topic
and DataHub auto-ingests the metadata.

## 6. Go live
Flip `lifecycle: active`, add a `sample_query`, and announce in the marketplace.
Consumers will sign a consumer contract pinning your version + SLA.

## What you own vs. what the platform owns
| You (domain) | Platform |
|--------------|----------|
| Manifest, contract, transform, DQ checks, on-call | Modules, CLI, catalog, lineage backend, governance engine |
