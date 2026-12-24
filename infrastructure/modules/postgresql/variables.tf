variable "name" {
  type = string
}

variable "resource_group_name" {
  type = string
}

variable "location" {
  type = string
}

variable "postgresql_version" {
  type    = string
  default = "17"
}

variable "sku_name" {
  type    = string
  default = "B_Standard_B1ms"
}

variable "storage_mb" {
  type    = number
  default = 32768
}

variable "administrator_login" {
  type = string
}

variable "administrator_password" {
  type      = string
  sensitive = true
  ephemeral = true
}

variable "administrator_password_version" {
  type    = number
  default = 1
}

variable "database_name" {
  type = string
}

variable "backup_retention_days" {
  type    = number
  default = 7
}

variable "firewall_rules" {
  type = map(object({
    start_ip_address = string
    end_ip_address   = string
  }))

  default = {}
}