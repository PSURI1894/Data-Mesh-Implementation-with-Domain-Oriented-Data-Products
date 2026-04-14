# Federated Governance

Global interop rules expressed **once** as OPA Rego and enforced **twice**:

- **CI** — `dpctl validate` (offline Python mirror) + `opa test` on every PR.
- **Runtime** — the platform POSTs products/events to OPA's Data API; the query
  gateway consults `mesh.access` before serving a read.

## Tiers

| Tier | Blocks? | Examples |
|------|---------|----------|
| L0 | yes (CI + deploy) | output port, owner, privacy review, port URI naming |
| L1 | warns | paved-road runtime, contract present, realistic freshness |
| L2 | informational | sample query, semantic tags |

## Run

```bash
opa test governance/policies -v          # unit tests
opa eval -d governance/policies \
  -i product.json 'data.mesh.governance.decision'
opa build governance/policies -o bundle.tar.gz   # signed bundle for runtime
```

## Parity guarantee

`tests/test_governance_parity.py` feeds identical fixtures through `opa eval`
(when the binary is on PATH) and the Python engine and asserts identical
decisions, so CI cannot drift from runtime.
