output "app_url" {
  description = "URL of the deployed application"
  value       = "http://localhost:${var.app_external_port}"
}

output "network_name" {
  value = docker_network.sms_network.name
}

output "app_container_id" {
  value = docker_container.app.id
}

output "db_container_name" {
  value = docker_container.db.name
}
