variable "subscription_id" {
  description = "Azure subscription ID"
  type        = string
}

variable "location" {
  description = "Azure region for Lunchy resources"
  type        = string
  default     = "swedencentral"
}

variable "project_name" {
  description = "Application name"
  type        = string
  default     = "lunchyai"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "demo"
}

variable "postgresql_administrator_login" {
  type    = string
  default = "lunchyadmin"
}

variable "postgresql_administrator_password" {
  type      = string
  sensitive = true
  ephemeral = true
}

variable "postgresql_administrator_password_version" {
  type    = number
  default = 1
}