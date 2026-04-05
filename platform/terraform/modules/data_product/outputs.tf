output "product_id" {
  value = "${var.domain}.${var.name}"
}

output "table_identifiers" {
  value = [for t in module.tables : t.table_identifier]
}

output "output_port_uris" {
  value = concat(
    [for t in module.tables : t.output_port_uri],
    [for t in module.topics : t.output_port_uri],
  )
}
