variable "topic" {
  type        = string
  description = "Topic name, e.g. sales.orders.events."
}

variable "partitions" {
  type        = number
  default     = 6
  validation {
    condition     = var.partitions >= 1 && var.partitions <= 200
    error_message = "partitions must be between 1 and 200."
  }
}

variable "replication_factor" {
  type    = number
  default = 3
}

variable "retention_hours" {
  type    = number
  default = 168
}

variable "cleanup_policy" {
  type    = string
  default = "delete"
  validation {
    condition     = contains(["delete", "compact"], var.cleanup_policy)
    error_message = "cleanup_policy must be 'delete' or 'compact'."
  }
}

variable "schema_file" {
  type        = string
  description = "Path to the Protobuf value schema (the data contract)."
}
