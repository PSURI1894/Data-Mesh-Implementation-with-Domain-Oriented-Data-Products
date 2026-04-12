# ADR-0004: Data contracts and schema evolution rules

- Status: Accepted
- Date: 2026-04-05
- Relates to: ADR-0002

## Context
Late-caught contract violations break consumers. Buf gives mechanical wire/JSON
compatibility, but the *organizational* rules (versioning + sunset windows) need
to be explicit and enforced.

## Decision
Protobuf contracts per output port, semantically versioned. Evolution rules:

| Change | Bump | Window |
|--------|------|--------|
| add optional field | patch | — |
| rename field | major | dual-publish 90d |
| remove field | major | sunset 180d |
| change type / add required | major | — |

CI runs `buf breaking` against `main` and `scripts/check_contract_versions.py`;
`datamesh.contracts.verify_evolution` encodes the bump logic and is unit-tested.

## Consequences
- Breaking changes are blocked unless a major bump + sunset are declared.
- Consumers get advance notice via blast-radius analysis.
- Dual-publish requires producers to emit both versions during the window.
