variable "domain" {
  type        = string
  description = "Owning domain (Iceberg namespace)."
}

variable "table_name" {
  type        = string
  description = "Table name within the domain namespace."
}

variable "warehouse" {
  type        = string
  description = "Iceberg warehouse URI, e.g. s3://lakehouse/warehouse."
}

variable "warehouse_bucket" {
  type        = string
  description = "Bucket name backing the warehouse."
}

variable "partition_by" {
  type        = list(string)
  default     = []
  description = "Identity-partition columns."
}

variable "snapshot_retention_days" {
  type        = number
  default     = 7
  description = "Max snapshot age before expiry (Iceberg metadata scaling)."
  validation {
    condition     = var.snapshot_retention_days >= 1 && var.snapshot_retention_days <= 90
    error_message = "snapshot_retention_days must be between 1 and 90."
  }
}

variable "tags" {
  type        = map(string)
  default     = {}
  description = "Cost-attribution tags; domain + data_product are added automatically."
}
