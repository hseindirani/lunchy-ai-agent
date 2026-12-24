resource "azurerm_role_assignment" "backend_acr_pull" {
  scope                = module.container_registry.id
  role_definition_name = "AcrPull"
  principal_id         = module.backend_identity.principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_role_assignment" "frontend_acr_pull" {
  scope                = module.container_registry.id
  role_definition_name = "AcrPull"
  principal_id         = module.frontend_identity.principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_role_assignment" "backend_application_secrets" {
  for_each = toset([
    "anthropic-api-key",
    "jwt-secret-key",
    "langfuse-public-key",
    "langfuse-secret-key",
    "postgresql-app-password"
  ])

  scope                = "${module.key_vault.id}/secrets/${each.value}"
  role_definition_name = "Key Vault Secrets User"
  principal_id         = module.backend_identity.principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_role_assignment" "current_user_key_vault_secrets" {
  scope                = module.key_vault.id
  role_definition_name = "Key Vault Secrets Officer"
  principal_id         = data.azurerm_client_config.current.object_id
  principal_type       = "User"
}