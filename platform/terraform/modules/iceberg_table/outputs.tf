output "table_identifier" {
  value       = local.full_name
  description = "Fully-qualified <domain>.<table> identifier."
}

output "location" {
  value       = local.table_location
  description = "Physical warehouse location of the table."
}

output "output_port_uri" {
  value       = "iceberg://${local.full_name}"
  description = "Base output-port URI (consumers pin @vN)."
}
