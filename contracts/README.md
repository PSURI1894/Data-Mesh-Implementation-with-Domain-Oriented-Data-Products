# Data Contracts

Producers declare each output port's schema as Protobuf. **Buf** enforces
wire/JSON compatibility against `main` in CI; the organizational evolution
rules layered on top live in [`docs/adr/0004-contract-evolution.md`](../docs/adr/0004-contract-evolution.md).

```bash
buf lint
buf breaking --against '.git#branch=main'
buf generate          # → gen/python (typed stubs + validators)
```

| Change | Bump | Window |
|--------|------|--------|
| add optional field | patch | — |
| rename field | major | dual-publish 90d |
| remove field | major | sunset 180d |
| change type / add required | major | — |

Every `.proto` file path is referenced from a `data_product.yaml` `contracts[]`
entry; CI cross-checks that the `schema_uri` resolves and the declared semantic
version is consistent with the Buf verdict.
