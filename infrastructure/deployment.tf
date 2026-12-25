module "deployment_identity" {
  source = "./modules/identity"

  name                = "id-${var.project_name}-deployment-${var.environment}"
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
}

resource "azurerm_federated_identity_credential" "github_actions" {
  name                      = "github-actions-main"
  user_assigned_identity_id = module.deployment_identity.id

  issuer   = "https://token.actions.githubusercontent.com"
  audience = ["api://AzureADTokenExchange"]
  subject  = "repo:hseindirani/lunchy-ai-agent:ref:refs/heads/main"
}