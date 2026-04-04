# Composite self-serve module: from one data product it provisions the Iceberg
# table(s), Kafka topic(s), catalog registration and cost-attribution tags.
# This is the single module a domain team's generated plan invokes.

terraform {
  required_version = ">= 1.6"
}

locals {
  base_tags = {
    domain         = var.domain
    data_product   = "${var.domain}.${var.name}"
    classification = var.classification
    managed_by     = "self-serve-platform"
  }
}

module "tables" {
  source   = "../iceberg_table"
  for_each = { for t in var.tables : t.name => t }

  domain                  = var.domain
  table_name              = each.value.name
  partition_by            = each.value.partition_by
  warehouse               = var.warehouse
  warehouse_bucket        = var.warehouse_bucket
  snapshot_retention_days = var.snapshot_retention_days
  tags                    = local.base_tags
}

module "topics" {
  source   = "../kafka_topic"
  for_each = { for t in var.topics : t.name => t }

  topic           = each.value.name
  partitions      = each.value.partitions
  retention_hours = each.value.retention_hours
  schema_file     = each.value.schema_file
}

# Register the product itself in the catalog/marketplace so it is discoverable
# the moment infrastructure exists.
module "catalog" {
  source = "../catalog_registration"

  product_id   = "${var.domain}.${var.name}"
  domain       = var.domain
  owner        = var.owner
  description  = var.description
  output_ports = concat(
    [for t in module.tables : t.output_port_uri],
    [for t in module.topics : t.output_port_uri],
  )
  tags = var.product_tags
}
