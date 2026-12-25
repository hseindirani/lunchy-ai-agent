variable "name" {
  type = string
}

variable "resource_group_name" {
  type = string
}

variable "container_app_environment_id" {
  type = string
}

variable "container_name" {
  type = string
}

variable "image" {
  type = string
}

variable "cpu" {
  type = number
}

variable "memory" {
  type = string
}

variable "min_replicas" {
  type    = number
  default = 0
}

variable "max_replicas" {
  type    = number
  default = 2
}

variable "identity_id" {
  type = string
}

variable "target_port" {
  type = number
}

variable "external_enabled" {
  type = bool
}

variable "registry_server" {
  type    = string
  default = null
}

variable "environment_variables" {
  type    = map(string)
  default = {}
}

variable "key_vault_secrets" {
  type    = map(string)
  default = {}
}

variable "secret_environment_variables" {
  type    = map(string)
  default = {}
}

variable "health_probes_enabled" {
  type    = bool
  default = false
}

variable "health_path" {
  type    = string
  default = "/api/health"
}

variable "readiness_path" {
  type    = string
  default = "/api/health/ready"
}