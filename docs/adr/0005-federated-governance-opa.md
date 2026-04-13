# ADR-0005: Federated governance via OPA, enforced at CI and runtime

- Status: Accepted
- Date: 2026-04-19

## Context
Standards enforced only by review don't scale across many autonomous teams; the
same rule must hold at author time and at run time.

## Decision
Express global rules once as OPA Rego (`governance/policies`), tiered L0/L1/L2.
Enforce at CI (offline Python mirror in `datamesh.governance` for speed + zero
infra) and at runtime (OPA Data API on materialization + read). A parity test
keeps the two implementations identical.

## Consequences
- Fast, hermetic CI; identical runtime decisions.
- Two implementations to maintain — mitigated by the parity test gate.
- New L0 rules require RFC approval + policy + engine + tests together.
