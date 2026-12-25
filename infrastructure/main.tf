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

    azure-services = {
      start_ip_address = "0.0.0.0"
      end_ip_address   = "0.0.0.0"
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

module "backend_container_app" {
  source = "./modules/container-app"

  name                         = "ca-${var.project_name}-backend-${var.environment}"
  resource_group_name          = azurerm_resource_group.main.name
  container_app_environment_id = module.container_app_environment.id

  container_name = "backend"
  image          = "${module.container_registry.login_server}/lunchy-backend:7f694b8"

  cpu          = 1
  memory       = "2Gi"
  min_replicas = 0
  max_replicas = 2

  identity_id     = module.backend_identity.id
  registry_server = module.container_registry.login_server

  target_port      = 8000
  external_enabled = false

  health_probes_enabled = true

  environment_variables = {
    DB_HOST       = module.postgresql.fqdn
    DB_PORT       = "5432"
    DB_NAME       = module.postgresql.database_name
    DB_USER       = "lunchyapp"
    DB_SSLMODE    = "verify-full"
    PGSSLROOTCERT = "/etc/ssl/certs/ca-certificates.crt"

    ANTHROPIC_MODEL       = "claude-haiku-5-5"
    ANTHROPIC_MAX_TOKENS  = "3000"
    ANTHROPIC_TIMEOUT     = "30"
    ANTHROPIC_MAX_RETRIES = "2"

    AGENT_MAX_ITERATIONS    = "5"
    AGENT_MAX_INPUT_LENGTH  = "2000"
    AGENT_MAX_HISTORY_TURNS = "10"
    AGENT_MAX_TOOL_CALLS    = "10"

    LANGFUSE_BASE_URL = "https://cloud.langfuse.com"

    JWT_ALGORITHM          = "HS256"
    JWT_EXPIRATION_MINUTES = "480"
    AUTH_COOKIE_SECURE     = "true"

    APP_ORIGIN = "https://ca-${var.project_name}-frontend-${var.environment}.${module.container_app_environment.default_domain}"
  }

  key_vault_secrets = {
    anthropic-api-key       = "${module.key_vault.vault_uri}secrets/anthropic-api-key"
    jwt-secret-key          = "${module.key_vault.vault_uri}secrets/jwt-secret-key"
    langfuse-public-key     = "${module.key_vault.vault_uri}secrets/langfuse-public-key"
    langfuse-secret-key     = "${module.key_vault.vault_uri}secrets/langfuse-secret-key"
    postgresql-app-password = "${module.key_vault.vault_uri}secrets/postgresql-app-password"
  }

  secret_environment_variables = {
    ANTHROPIC_API_KEY   = "anthropic-api-key"
    JWT_SECRET_KEY      = "jwt-secret-key"
    LANGFUSE_PUBLIC_KEY = "langfuse-public-key"
    LANGFUSE_SECRET_KEY = "langfuse-secret-key"
    DB_PASSWORD         = "postgresql-app-password"
  }

  depends_on = [
    azurerm_role_assignment.backend_acr_pull,
    azurerm_role_assignment.backend_application_secrets
  ]
}

module "frontend_container_app" {
  source = "./modules/container-app"

  name                         = "ca-${var.project_name}-frontend-${var.environment}"
  resource_group_name          = azurerm_resource_group.main.name
  container_app_environment_id = module.container_app_environment.id

  container_name = "frontend"
  image          = "${module.container_registry.login_server}/lunchy-frontend:3f86740"

  cpu          = 0.25
  memory       = "0.5Gi"
  min_replicas = 0
  max_replicas = 2

  identity_id     = module.frontend_identity.id
  registry_server = module.container_registry.login_server

  target_port      = 80
  external_enabled = true

  environment_variables = {
    BACKEND_URL = "https://${module.backend_container_app.fqdn}"
  }

  depends_on = [
    azurerm_role_assignment.frontend_acr_pull
  ]
}