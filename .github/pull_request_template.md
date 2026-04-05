<!-- Platform change OR data product change — tick the relevant gates. -->

## What & why

## Type
- [ ] New data product (`data_products/<domain>/...`)
- [ ] Data product change (schema / SLA / transform)
- [ ] Platform change (`src/`, `platform/`, `governance/`)
- [ ] Contract change (`contracts/**`)

## Federated governance checklist
- [ ] `dpctl validate` passes (spec + L0)
- [ ] Manifest declares owner, classification, ≥1 output port, SLA
- [ ] Sensitive (confidential/PII) product carries `privacy-reviewed`
- [ ] Contract change: version bump matches `buf breaking` verdict
- [ ] Breaking change: sunset window + consumers notified (link the issue)

## Lineage / blast radius
<!-- Run `dpctl` or describe downstream consumers impacted. -->
