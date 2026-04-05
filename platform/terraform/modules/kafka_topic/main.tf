# Self-serve module: provision a Kafka topic output port + register its value
# schema in the Schema Registry. Partition count and retention align to the
# product's consumption pattern (Scaling Considerations §9).

terraform {
  required_version = ">= 1.6"
  required_providers {
    kafka = { source = "Mongey/kafka", version = ">= 0.7" }
  }
}

resource "kafka_topic" "this" {
  name               = var.topic
  partitions         = var.partitions
  replication_factor = var.replication_factor
  config = {
    "retention.ms"  = tostring(var.retention_hours * 3600000)
    "cleanup.policy" = var.cleanup_policy
    "compression.type" = "zstd"
    "min.insync.replicas" = tostring(max(1, var.replication_factor - 1))
  }
}

# Register the Protobuf value schema; compatibility enforced by Buf in CI and
# by the registry at publish time.
resource "kafka_schema" "value" {
  subject    = "${var.topic}-value"
  schema     = file(var.schema_file)
  schema_type = "PROTOBUF"
  compatibility_level = "BACKWARD_TRANSITIVE"
}
