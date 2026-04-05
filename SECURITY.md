# Security Policy

## Supported Versions

The platform toolkit follows the data product contract evolution rules. The
two most recent minor releases receive security patches.

| Version | Supported          |
| ------- | ------------------ |
| 1.x     | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

Please report security vulnerabilities to `security@example.com` with the
subject line `[SECURITY] data-mesh-platform`. Do **not** open a public issue.

We will acknowledge within 2 business days and aim to provide a remediation
timeline within 7 business days. Reports that touch data classification,
PII handling, row-level access, or consent records are treated as **P1**.

## Scope

In scope:

- The `datamesh` platform toolkit and CLI
- Terraform self-serve modules
- OPA governance policies and bundles
- CI workflows and supply-chain integrity (pinned actions, SLSA provenance)

Out of scope:

- Third-party services (DataHub, Trino, Kafka) deployed by operators
- Domain-owned transformation code (owned by each domain team)
