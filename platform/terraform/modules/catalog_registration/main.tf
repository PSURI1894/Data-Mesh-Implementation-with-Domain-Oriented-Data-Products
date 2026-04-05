# Self-serve module: register a data product in DataHub so it is discoverable.
# Emits a Metadata Change Proposal via the DataHub REST API.

terraform {
  required_version = ">= 1.6"
  required_providers {
    rest = { source = "Mastercard/restapi", version = ">= 1.18" }
  }
}

resource "restapi_object" "dataset" {
  path = "/openapi/entities/v1/"
  data = jsonencode({
    entity = {
      value = {
        "com.linkedin.metadata.snapshot.DatasetSnapshot" = {
          urn = "urn:li:dataset:(urn:li:dataPlatform:iceberg,${var.product_id},PROD)"
          aspects = [
            { "com.linkedin.dataset.DatasetProperties" = {
              name        = var.product_id
              description = var.description
              customProperties = {
                domain       = var.domain
                output_ports = join(",", var.output_ports)
              }
            } },
            { "com.linkedin.common.Ownership" = {
              owners = [{ owner = "urn:li:corpuser:${var.owner}", type = "DATAOWNER" }]
            } },
          ]
        }
      }
    }
  })
}
