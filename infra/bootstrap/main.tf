# One-time setup, run from a laptop by a subscription Owner (story 1.3).
# Creates what the pipeline needs before it can run.

locals {
  tags = {
    project    = "sre-platform"
    managed_by = "terraform"
  }
}

resource "azurerm_resource_group" "state" {
  name     = "rg-sre-tfstate"
  location = var.location
  tags     = local.tags
}

resource "azurerm_resource_group" "dev" {
  name     = "rg-sre-dev"
  location = var.location
  tags     = merge(local.tags, { environment = "dev" })
}

resource "random_string" "suffix" {
  length  = 8
  special = false
  upper   = false
}

resource "azurerm_storage_account" "state" {
  name                = "stsretf${random_string.suffix.result}"
  resource_group_name = azurerm_resource_group.state.name
  location            = azurerm_resource_group.state.location
  tags                = local.tags

  account_tier             = "Standard"
  account_replication_type = "LRS"
  min_tls_version          = "TLS1_2"

  # Entra ID sign-in only (architecture AD-8).
  shared_access_key_enabled       = false
  default_to_oauth_authentication = true
  allow_nested_items_to_be_public = false

  blob_properties {
    versioning_enabled = true

    delete_retention_policy {
      days = 7
    }
  }
}

resource "azurerm_storage_container" "state" {
  name               = "tfstate"
  storage_account_id = azurerm_storage_account.state.id
}

resource "azurerm_user_assigned_identity" "github" {
  name                = "id-sre-github-dev"
  resource_group_name = azurerm_resource_group.state.name
  location            = azurerm_resource_group.state.location
  tags                = local.tags
}

# GitHub Actions signs in as this identity with OIDC. No secret exists.
resource "azurerm_federated_identity_credential" "github" {
  name                      = "github-${var.github_environment}"
  user_assigned_identity_id = azurerm_user_assigned_identity.github.id
  audience                  = ["api://AzureADTokenExchange"]
  issuer                    = "https://token.actions.githubusercontent.com"
  subject                   = "${var.github_subject_prefix}:environment:${var.github_environment}"
}

resource "azurerm_role_assignment" "github_dev" {
  scope                = azurerm_resource_group.dev.id
  role_definition_name = "Contributor"
  principal_id         = azurerm_user_assigned_identity.github.principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_role_assignment" "github_state" {
  scope                = azurerm_storage_container.state.id
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = azurerm_user_assigned_identity.github.principal_id
  principal_type       = "ServicePrincipal"
}
