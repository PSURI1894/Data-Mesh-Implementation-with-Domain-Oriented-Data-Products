# Self-serve module: provision an Iceberg table + register it in the REST
# catalog. Domain teams invoke this from their data_product.yaml-derived plan;
# the platform team owns the module and guarantees backward compatibility.

terraform {
  required_version = ">= 1.6"
  required_providers {
    aws = { source = "hashicorp/aws", version = ">= 5.0" }
    rest = { source = "Mastercard/restapi", version = ">= 1.18" }
  }
}

locals {
  table_location = "${var.warehouse}/${var.domain}/${var.table_name}"
  full_name      = "${var.domain}.${var.table_name}"
}

# Object-store prefix that backs the table data + metadata.
resource "aws_s3_object" "table_prefix" {
  bucket = var.warehouse_bucket
  key    = "${var.domain}/${var.table_name}/"
  content = ""
  tags = merge(var.tags, {
    domain        = var.domain
    data_product  = local.full_name
    managed_by    = "self-serve-platform"
  })
}

# Register the table in the Iceberg REST catalog with the declared partition spec.
resource "restapi_object" "catalog_table" {
  path = "/v1/namespaces/${var.domain}/tables"
  data = jsonencode({
    name = var.table_name
    location = local.table_location
    "partition-spec" = [
      for i, col in var.partition_by : {
        "source-id" = i + 1
        transform   = "identity"
        name        = col
      }
    ]
    properties = {
      "write.format.default"          = "parquet"
      "write.parquet.compression-codec" = "zstd"
      "history.expire.max-snapshot-age-ms" = tostring(var.snapshot_retention_days * 86400000)
    }
  })
}
