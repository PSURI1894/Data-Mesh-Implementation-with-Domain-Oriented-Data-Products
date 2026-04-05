# RFC-0001: Output-port URI scheme

- Status: Accepted
- Deciders: governance council
- Relates to: ADR-0002, ADR-0003

## Summary
Standardize output-port addressing so consumers pin a stable, versioned URI
independent of physical layout.

## Proposal
```
<substrate>://<domain>.<product>[.<stream>]@v<major>
  iceberg://marketing.customer_360@v2
  kafka://sales.orders.events@v1
  https://api.mesh/marketing.customer_360@v2
```
- `@vN` is the **major** version of the output port (tracks the contract major).
- The substrate scheme selects the engine path; the authority is always
  `<domain>.<product>`, which doubles as the catalog/DataHub id.

## Enforcement
- L0 policy `port_uri_addresses_product`: the URI must contain the product id.
- `OutputPort` model validates `@vN` is present and matches `version`.

## Alternatives considered
- Opaque UUIDs (rejected: not human-discoverable).
- Physical S3 paths (rejected: leaks layout; breaks on relocation).
