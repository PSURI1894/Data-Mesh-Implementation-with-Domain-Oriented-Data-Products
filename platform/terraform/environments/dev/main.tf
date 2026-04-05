# Example environment composition — what CI renders from sales/orders'
# manifest on merge. One module block per data product; state is per-domain.

terraform {
  required_version = ">= 1.6"
  backend "s3" {
    bucket = "mesh-tfstate"
    key    = "domains/sales/orders.tfstate"
    region = "us-east-1"
  }
}

module "sales_orders" {
  source = "../../modules/data_product"

  domain         = "sales"
  name           = "orders"
  owner          = "sales-data@example.com"
  description    = "Curated sales orders fact."
  classification = "internal"

  warehouse        = "s3://lakehouse/warehouse"
  warehouse_bucket = "lakehouse"

  tables = [
    { name = "orders", partition_by = ["order_date"] },
  ]
  topics = [
    {
      name            = "sales.orders.events"
      partitions      = 12
      retention_hours = 336
      schema_file     = "${path.root}/../../../../contracts/sales/orders_event.proto"
    },
  ]
  product_tags = ["curated", "fact", "gold"]
}

output "sales_orders_ports" {
  value = module.sales_orders.output_port_uris
}
