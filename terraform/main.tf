terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

# On Windows Docker Desktop use: host = "npipe:////.//pipe//docker_engine"
provider "docker" {
  host = "npipe:////.//pipe//docker_engine"
}

# Resource 1: private network for app + database
resource "docker_network" "sms_network" {
  name = var.network_name
}

# Resource 2: persistent volume for database data
resource "docker_volume" "db_data" {
  name = "sms-tf-dbdata"
}

# Resource 3: PostgreSQL image + container
resource "docker_image" "postgres" {
  name         = "postgres:16-alpine"
  keep_locally = true
}

resource "docker_container" "db" {
  name  = "sms-tf-db"
  image = docker_image.postgres.image_id
  env = [
    "POSTGRES_USER=sms",
    "POSTGRES_PASSWORD=${var.db_password}",
    "POSTGRES_DB=studentsdb",
  ]
  networks_advanced {
    name = docker_network.sms_network.name
  }
  volumes {
    volume_name    = docker_volume.db_data.name
    container_path = "/var/lib/postgresql/data"
  }
}

# Resource 4: application container
resource "docker_container" "app" {
  name    = "sms-tf-app"
  image   = var.app_image
  restart = "on-failure"
  env = [
    "DATABASE_URL=postgresql+psycopg2://sms:${var.db_password}@sms-tf-db:5432/studentsdb",
    "APP_VERSION=terraform",
  ]
  ports {
    internal = 5000
    external = var.app_external_port
  }
  networks_advanced {
    name = docker_network.sms_network.name
  }
  depends_on = [docker_container.db]
}
