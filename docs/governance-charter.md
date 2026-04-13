# Federated Governance Charter

## Mandate
A federated council (one rep per domain + platform + security/privacy) defines
**global interop standards** while domains retain autonomy over *what* they
build and *how* they transform.

## Decision tiers
- **L0 (mandatory)** — encoded as blocking OPA policy. Examples: schema naming,
  owner present, classification set, ≥1 output port, privacy review for
  confidential/PII.
- **L1 (strongly recommended)** — warns; tracked on the domain leaderboard.
- **L2 (optional)** — informational nudges.

A standard may only become L0 via an approved [RFC](rfc/0000-rfc-process.md)
*and* a corresponding policy + Python-engine implementation with parity tests.

## Cadence
- **Async, continuous**: non-controversial standards auto-approve after the RFC
  comment window with no blocking objections.
- **Quarterly forum**: cross-domain conflicts, retired products, new standards,
  and a published roadmap of platform investment.

## Anti-stall rules
- Every RFC has a mandatory decision deadline.
- Silence past the deadline = lazy consensus (approve).
- Genuine conflicts escalate to the council chair, who must rule within 5
  business days.

## Metrics the council watches
Policy violations by tier, sunset compliance, contract breakages, % of products
meeting L0/L1, and the domain SLA-compliance leaderboard.
