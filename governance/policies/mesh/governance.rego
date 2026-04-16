# Federated computational governance — the canonical policy bundle.
#
# Evaluated at CI (against the manifest) and at runtime (against materialization
# events) via the OPA Data API. `datamesh.governance.engine.OfflinePolicyEngine`
# is a Python mirror of these rules; tests/test_governance_parity.py keeps the
# two in lock-step.
package mesh.governance

import rego.v1

# ---- decision -------------------------------------------------------------
# The platform reads `decision.violations` and blocks deploy iff any L0 fires.
decision := {
	"allow": count(blocking) == 0,
	"violations": violations,
}

blocking contains v if {
	some v in violations
	v.severity == "L0"
}

# ---- L0: mandatory --------------------------------------------------------
violations contains {
	"rule": "output_port_required",
	"severity": "L0",
	"message": "product must expose >=1 output port",
} if {
	count(input.output_ports) == 0
}

violations contains {
	"rule": "owner_required",
	"severity": "L0",
	"message": "product must declare an owner",
} if {
	not input.owner
}

violations contains {
	"rule": "privacy_review_required",
	"severity": "L0",
	"message": "confidential/PII products must carry the 'privacy-reviewed' tag",
} if {
	is_sensitive
	not "privacy-reviewed" in input.tags
}

violations contains {
	"rule": "port_uri_addresses_product",
	"severity": "L0",
	"message": sprintf("port %q URI must reference product id %q", [port.name, input.id]),
} if {
	some port in input.output_ports
	not contains(port.uri, input.id)
}

# ---- L1: strongly recommended --------------------------------------------
violations contains {
	"rule": "paved_road_runtime",
	"severity": "L1",
	"message": sprintf("runtime %q is off the paved road", [input.transforms.runtime]),
} if {
	not input.transforms.runtime in {"dbt", "spark", "flink"}
}

violations contains {
	"rule": "contract_recommended",
	"severity": "L1",
	"message": "no data contract declared for any port",
} if {
	count(input.contracts) == 0
}

violations contains {
	"rule": "freshness_realistic",
	"severity": "L1",
	"message": "freshness SLA looser than 7d is rarely useful to consumers",
} if {
	input.slas.freshness_seconds > 604800
}

# ---- L2: optional ---------------------------------------------------------
violations contains {
	"rule": "sample_query",
	"severity": "L2",
	"message": "add a sample query to improve discoverability",
} if {
	not input.sample_query
}

violations contains {
	"rule": "semantic_tags",
	"severity": "L2",
	"message": "add semantic tags to improve search",
} if {
	count(input.tags) == 0
}

# ---- helpers --------------------------------------------------------------
is_sensitive if input.classification == "confidential"

is_sensitive if {
	input.pii != "none"
}
