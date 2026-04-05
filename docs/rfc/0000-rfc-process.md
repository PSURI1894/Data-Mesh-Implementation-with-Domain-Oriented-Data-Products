# RFC-0000: The RFC process

- Status: Accepted

## Why
Council debates stalled decisions. We adopt a lightweight RFC process with
**mandatory deadlines** so standards move.

## Lifecycle
`Draft → Comment (min 5 business days) → {Accepted | Rejected | Deferred}`

- **Non-controversial** standards auto-approve at the deadline if no blocking
  objection is raised (lazy consensus).
- **Blocking objections** must propose an alternative, not just veto.
- Genuine conflicts escalate to the council chair → ruling within 5 business
  days.

## What needs an RFC
- Any new/changed **L0** standard.
- Cross-domain interop changes (URI scheme, tag taxonomy, contract rules).
- Platform module changes that break backward compatibility.

## What does NOT
- New data products (just a PR), L2 nudges, docs.

## Template
See [`template.md`](template.md). RFCs are numbered and immutable once decided.
