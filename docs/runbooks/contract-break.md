# Runbook: contract break / pending breaking change

## Detect
- CI: `buf breaking` fails on a PR, or `check_contract_versions.py` flags a
  version mismatch.
- Runtime: `PendingBreakingContractChange` alert (a major bump is live but the
  sunset window hasn't elapsed).

## If caught in CI (preferred)
1. Determine the change kind (rename/remove/retype/add-required).
2. Apply the rule (ADR-0004): bump **major**, declare the sunset window.
3. For rename → **dual-publish** both fields for 90 days. For remove → keep the
   field for 180 days, marked deprecated.
4. Notify consumers (blast radius) with the migration window.

## If a consumer already broke
1. Roll the producer back to the previous major (output ports are versioned;
   `@vN` still resolves to the prior snapshot lineage).
2. Re-enable dual-publish.
3. Postmortem: why did the gate not catch it? (e.g. consumer pinned `latest`.)

## Prevention
Consumers must pin `@vN`. The marketplace warns on `latest` pins.
