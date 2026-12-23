variable "mysql_root_password" {
  type      = string
  sensitive = true
  default   = "local_root_change_me"
}

variable "mysql_password" {
  type      = string
  sensitive = true
  default   = "local_app_change_me"
}

resource "docker_network" "ventes" {
  name = "ventes-terraform"
}

resource "docker_volume" "mysql" {
  name = "ventes-mysql"
}

resource "docker_image" "mysql" {
  name         = "mysql:8.4.13"
  keep_locally = true
}

resource "docker_container" "mysql" {
  name  = "ventes-terraform-mysql"
  image = docker_image.mysql.image_id

  networks_advanced {
    name = docker_network.ventes.name
  }

  env = [
    "MYSQL_ROOT_PASSWORD=${var.mysql_root_password}",
    "MYSQL_DATABASE=sales",
    "MYSQL_USER=sales_app",
    "MYSQL_PASSWORD=${var.mysql_password}"
  ]

  volumes {
    volume_name    = docker_volume.mysql.name
    container_path = "/var/lib/mysql"
  }

  ports {
    internal = 3306
    external = 3307
  }

  healthcheck {
    test     = ["CMD-SHELL", "mysqladmin ping -h 127.0.0.1 --silent"]
    interval = "5s"
    timeout  = "5s"
    retries  = 12
  }
}

output "mysql_container_name" {
  description = "Nom du conteneur MySQL créé par Terraform."
  value       = docker_container.mysql.name
}

output "mysql_port" {
  description = "Port MySQL publié sur la machine hôte."
  value       = 3307
}
