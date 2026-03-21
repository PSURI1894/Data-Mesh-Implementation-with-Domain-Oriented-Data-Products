# ADR-0001: Record architecture decisions

- Status: Accepted
- Date: 2026-03-18

## Context
This is a long-running, multi-team architecture. Decisions need a durable,
reviewable record so new domain teams understand *why*, not just *what*.

## Decision
We use lightweight ADRs (Nygard format) in `docs/adr/`. Each ADR is immutable
once Accepted; superseding decisions get a new ADR that links back.

## Consequences
- A clear audit trail for the governance council.
- ADRs are referenced from `CONTRIBUTING.md` and the RFC process.
