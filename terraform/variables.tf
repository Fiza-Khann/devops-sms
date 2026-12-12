variable "app_image" {
  description = "Docker image for the Student Management System (build it first with docker build)"
  type        = string
  default     = "sms-app:1.0"
}

variable "app_external_port" {
  description = "Host port to expose the app on"
  type        = number
  default     = 8080
}

variable "db_password" {
  description = "PostgreSQL password"
  type        = string
  default     = "sms123"
  sensitive   = true
}

variable "network_name" {
  description = "Name of the Docker network"
  type        = string
  default     = "sms-tf-network"
}
