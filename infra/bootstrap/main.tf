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

# The eval gate (story 12.1) runs on pull requests, which the dev environment refuses on
# purpose (it deploys from main only). So the gate has its own environment, with its own
# sign-in. It can do exactly what the pipeline identity can, and a person must approve each run.
resource "azurerm_federated_identity_credential" "github_eval" {
  name                      = "github-${var.eval_environment}"
  user_assigned_identity_id = azurerm_user_assigned_identity.github.id
  audience                  = ["api://AzureADTokenExchange"]
  issuer                    = "https://token.actions.githubusercontent.com"
  subject                   = "${var.github_subject_prefix}:environment:${var.eval_environment}"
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

# Story 3.1. The pipeline may hand out roles inside rg-sre-dev, but only these four, and
# it cannot make anyone an owner. The condition applies to both creating and deleting.
locals {
  assignable_role_ids = {
    log_analytics_reader = "73c42c96-874c-492b-b04d-ab87d138a893"
    monitoring_reader    = "43d0d8ad-25c7-4714-9337-8ba259a9fe05"
    openai_user          = "5e0bd9bd-7b93-4f28-af87-19fc36ad61bd"
    vault_data_reader    = "4633458b-17de-408a-b874-0445c86b69e6"
  }
  assignable_role_list = join(", ", values(local.assignable_role_ids))
}

resource "azurerm_role_assignment" "github_dev_rbac" {
  scope                = azurerm_resource_group.dev.id
  role_definition_name = "Role Based Access Control Administrator"
  principal_id         = azurerm_user_assigned_identity.github.principal_id
  principal_type       = "ServicePrincipal"
  condition_version    = "2.0"
  condition            = <<-EOT
    (
     (
      !(ActionMatches{'Microsoft.Authorization/roleAssignments/write'})
     )
     OR
     (
      @Request[Microsoft.Authorization/roleAssignments:RoleDefinitionId] ForAnyOfAnyValues:GuidEquals {${local.assignable_role_list}}
     )
    )
    AND
    (
     (
      !(ActionMatches{'Microsoft.Authorization/roleAssignments/delete'})
     )
     OR
     (
      @Resource[Microsoft.Authorization/roleAssignments:RoleDefinitionId] ForAnyOfAnyValues:GuidEquals {${local.assignable_role_list}}
     )
    )
  EOT
}

# Lets the developer run the agents from a laptop. Skipped when no object ID is given.
resource "azurerm_role_assignment" "developer_openai_user" {
  count = var.developer_object_id == "" ? 0 : 1

  scope                = azurerm_resource_group.dev.id
  role_definition_name = "Cognitive Services OpenAI User"
  principal_id         = var.developer_object_id
  principal_type       = "User"
}
