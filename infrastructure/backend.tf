terraform {
  backend "azurerm" {
    resource_group_name  = "rg-lunchyai-tfstate"
    storage_account_name = "lunchyaitfstate"
    container_name       = "tfstate"
    key                  = "lunchyai-demo.tfstate"

    use_azuread_auth = true
    use_cli          = true
  }
}