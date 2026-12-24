resource "azurerm_resource_group" "main" {
  name     = "rg-${var.project_name}-${var.environment}"
  location = var.location
}

module "monitoring" {
  source = "./modules/monitoring"

  name                = "log-${var.project_name}-${var.environment}"
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
}

module "container_registry" {
  source = "./modules/container-registry"

  name                = "${var.project_name}cr${var.environment}"
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
  sku                 = "Basic"
}

module "backend_identity" {
  source = "./modules/identity"

  name                = "id-${var.project_name}-backend-${var.environment}"
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
}

module "frontend_identity" {
  source = "./modules/identity"

  name                = "id-${var.project_name}-frontend-${var.environment}"
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
}

module "key_vault" {
  source = "./modules/key-vault"

  name                = "kv-${var.project_name}-${var.environment}"
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
  tenant_id           = data.azurerm_client_config.current.tenant_id
  sku_name            = "standard"
}

module "postgresql" {
  source = "./modules/postgresql"

  name                = "psql-${var.project_name}-${var.environment}"
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location

  postgresql_version = "17"
  sku_name           = "B_Standard_B1ms"
  storage_mb         = 32768

  administrator_login            = var.postgresql_administrator_login
  administrator_password         = var.postgresql_administrator_password
  administrator_password_version = var.postgresql_administrator_password_version

  database_name         = "lunchy"
  backup_retention_days = 7

  firewall_rules = {
    local-administration = {
      start_ip_address = var.local_public_ip
      end_ip_address   = var.local_public_ip
    }
  }
}

module "container_app_environment" {
  source = "./modules/container-app-environment"

  name                       = "cae-${var.project_name}-${var.environment}"
  resource_group_name        = azurerm_resource_group.main.name
  location                   = azurerm_resource_group.main.location
  log_analytics_workspace_id = module.monitoring.id
}