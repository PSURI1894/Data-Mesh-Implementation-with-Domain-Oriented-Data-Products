# ADR-0006: A paved road of transformation runtimes

- Status: Accepted
- Date: 2026-04-26

## Context
Eight domains arrived with eight transformation tools. Supporting all of them
diluted platform investment and fractured CI patterns.

## Decision
Define a **paved road**: dbt (SQL), Spark (big data), Flink (streaming). These
get first-class CI templates, lineage emission, and support. A **rough road**
(anything else) is allowed only with a justified exception and carries no
platform SLA. Off-paved-road runtimes raise an L1 governance warning.

## Consequences
- Concentrated platform investment; consistent lineage + DQ.
- Exceptions are visible (L1) and reviewed, not silently proliferating.
