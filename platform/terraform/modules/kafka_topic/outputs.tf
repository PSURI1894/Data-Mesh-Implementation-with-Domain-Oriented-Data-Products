output "topic" {
  value = kafka_topic.this.name
}

output "output_port_uri" {
  value       = "kafka://${kafka_topic.this.name}"
  description = "Base output-port URI (consumers pin @vN)."
}

output "value_subject" {
  value = kafka_schema.value.subject
}
