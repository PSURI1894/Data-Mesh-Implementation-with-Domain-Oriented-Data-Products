# Changelog

All notable changes to the self-serve data platform are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.4.0] - 2026-06-07
### Added
- Backstage software templates for one-click data product scaffolding.
- Federated cost attribution with per-domain chargeback reports.

## [1.3.0] - 2026-05-24
### Added
- Multi-engine access matrix (Trino, DuckDB, Spark) over Iceberg output ports.
- Marketplace health score with freshness/quality/contract weighting.

## [1.2.0] - 2026-05-10
### Added
- OpenLineage emission from every transform; Marquez backend wiring.
- Quality gates: DQ check templates + per-product health surfacing.

## [1.1.0] - 2026-04-26
### Added
- Federated governance engine (OPA) with L0/L1/L2 enforcement tiers.
- Protobuf data contracts + Buf compatibility gates.

## [1.0.0] - 2026-04-12
### Added
- Data Product Specification (YAML manifest) + pydantic models + JSON schema.
- `dpctl` self-serve CLI: scaffold / validate / plan / score / catalog.
- Terraform self-serve modules: iceberg_table, kafka_topic, data_product.
