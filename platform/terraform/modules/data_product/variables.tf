variable "domain" { type = string }
variable "name" { type = string }
variable "owner" { type = string }
variable "description" { type = string }
variable "classification" {
  type    = string
  default = "internal"
  validation {
    condition     = contains(["public", "internal", "confidential"], var.classification)
    error_message = "classification must be public, internal, or confidential."
  }
}

variable "warehouse" { type = string }
variable "warehouse_bucket" { type = string }
variable "snapshot_retention_days" {
  type    = number
  default = 7
}

variable "tables" {
  type = list(object({
    name         = string
    partition_by = list(string)
  }))
  default = []
}

variable "topics" {
  type = list(object({
    name            = string
    partitions      = number
    retention_hours = number
    schema_file     = string
  }))
  default = []
}

variable "product_tags" {
  type    = list(string)
  default = []
}
