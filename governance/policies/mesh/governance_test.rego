package mesh.governance

import rego.v1

clean_product := {
	"id": "sales.orders",
	"owner": "sales-data@example.com",
	"classification": "internal",
	"pii": "none",
	"tags": ["curated"],
	"transforms": {"runtime": "dbt"},
	"slas": {"freshness_seconds": 3600},
	"contracts": [{"port": "table", "version": "1.0.0"}],
	"sample_query": "SELECT 1",
	"output_ports": [{"name": "table", "uri": "iceberg://sales.orders@v1"}],
}

test_clean_product_allowed if {
	decision.allow with input as clean_product
}

test_confidential_without_review_blocks if {
	p := object.union(clean_product, {"classification": "confidential", "tags": []})
	not decision.allow with input as p
}

test_pii_with_review_allowed if {
	p := object.union(clean_product, {"pii": "direct", "tags": ["privacy-reviewed"]})
	decision.allow with input as p
}

test_missing_output_port_blocks if {
	p := object.union(clean_product, {"output_ports": []})
	not decision.allow with input as p
}

test_port_uri_must_address_product if {
	p := object.union(clean_product, {"output_ports": [{"name": "t", "uri": "iceberg://other.x@v1"}]})
	not decision.allow with input as p
}

test_loose_freshness_is_l1_not_blocking if {
	p := object.union(clean_product, {"slas": {"freshness_seconds": 2592000}})
	decision.allow with input as p
	some v in violations with input as p
	v.rule == "freshness_realistic"
}
