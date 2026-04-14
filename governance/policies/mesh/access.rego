# Runtime access policy — row-level filtering + consent for sensitive products.
# Consulted by the query gateway before a consumer reads a product.
package mesh.access

import rego.v1

default allow := false

# Public/internal data: any authenticated consumer with a signed consumer
# contract for the pinned version may read.
allow if {
	input.product.classification in {"public", "internal"}
	input.consumer.contract_signed
}

# Confidential / PII: additionally requires an org-scope grant and a consent
# record, and the query must carry the row-level filter.
allow if {
	input.product.classification == "confidential"
	input.consumer.contract_signed
	input.consumer.org_scope_grant
	input.consumer.consent_record
	row_filter_present
}

row_filter_present if {
	some f in input.query.filters
	f.column == input.product.row_filter_column
}

# Reasons surfaced to the caller when access is denied.
deny_reasons contains "consumer contract not signed" if not input.consumer.contract_signed

deny_reasons contains "org-scope grant required" if {
	input.product.classification == "confidential"
	not input.consumer.org_scope_grant
}

deny_reasons contains "row-level filter missing" if {
	input.product.classification == "confidential"
	not row_filter_present
}
