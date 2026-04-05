# Runbook: SLA breach (freshness / availability)

**Pages the OWNING domain's on-call**, not the platform team.

## Detect
`DataProductFreshnessSLOBurn` fires when `now - last_success > freshness_sla`.
Error budget: `B = (1 - rho) * 30d`. Burning >50% of `B` pages.

## Triage
1. Open the product's lineage in Marquez — is an **upstream** stale? If so, the
   breach likely belongs to the upstream owner; page them.
2. Check the last transform run (Airflow/Spark/Flink UI) for failures.
3. Check DQ results — did a quality gate block publication?

## Mitigate
- Transient upstream lag: wait / re-trigger the run.
- Bad data blocked by DQ: fix source, re-run; do **not** disable the gate.
- Engine capacity: request a temporary Trino/Spark quota bump from platform.

## Communicate
- Post in the product's channel; if consumers are SLA-bound, notify them.
- Use `ProductRegistry.blast_radius()` to find downstream products at risk.

## After
File a short postmortem; if recurring, open an RFC for an SLA change or a
platform investment (e.g. a backfill module).
