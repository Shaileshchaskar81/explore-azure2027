# The dev environment (story 1.3). Everything here can be destroyed and rebuilt.

data "azurerm_resource_group" "this" {
  name = var.resource_group_name
}

data "azurerm_client_config" "current" {}

locals {
  location = data.azurerm_resource_group.this.location
  tags = {
    project     = "sre-platform"
    environment = "dev"
    managed_by  = "terraform"
  }
}

resource "azurerm_virtual_network" "this" {
  name                = "vnet-sre-dev"
  resource_group_name = data.azurerm_resource_group.this.name
  location            = local.location
  address_space       = ["10.20.0.0/16"]
  tags                = local.tags
}

# Reserved for the Container Apps environment (ADR 0009).
resource "azurerm_subnet" "apps" {
  name                 = "snet-apps"
  resource_group_name  = data.azurerm_resource_group.this.name
  virtual_network_name = azurerm_virtual_network.this.name
  address_prefixes     = ["10.20.0.0/23"]

  delegation {
    name = "container-apps"

    service_delegation {
      name    = "Microsoft.App/environments"
      actions = ["Microsoft.Network/virtualNetworks/subnets/join/action"]
    }
  }
}

resource "azurerm_log_analytics_workspace" "this" {
  name                = "log-sre-dev"
  resource_group_name = data.azurerm_resource_group.this.name
  location            = local.location
  sku                 = "PerGB2018"
  retention_in_days   = var.log_retention_days
  daily_quota_gb      = var.log_daily_quota_gb
  tags                = local.tags
}

resource "random_string" "vault_suffix" {
  length  = 8
  special = false
  upper   = false
}

resource "azurerm_key_vault" "this" {
  name                = "kv-sre-dev-${random_string.vault_suffix.result}"
  resource_group_name = data.azurerm_resource_group.this.name
  location            = local.location
  tenant_id           = data.azurerm_client_config.current.tenant_id
  sku_name            = "standard"
  tags                = local.tags

  # Entra ID roles only, no access policies (AD-8).
  rbac_authorization_enabled = true
  soft_delete_retention_days = 7
  purge_protection_enabled   = false
}

# Identities get no roles here. Each later story grants only what it needs.
resource "azurerm_user_assigned_identity" "service" {
  for_each = toset(["api", "agents"])

  name                = "id-sre-${each.key}-dev"
  resource_group_name = data.azurerm_resource_group.this.name
  location            = local.location
  tags                = local.tags
}
