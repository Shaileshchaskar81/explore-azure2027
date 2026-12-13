# The first AI resources (story 3.1): one Foundry (AI Services) account and one small model.
# Local keys are off, so only Entra ID sign-in works (AD-8). Region and model: ADR 0010.

resource "random_string" "ai_suffix" {
  length  = 6
  special = false
  upper   = false
}

resource "azurerm_cognitive_account" "ai" {
  name                  = "ai-sre-dev-${random_string.ai_suffix.result}"
  resource_group_name   = data.azurerm_resource_group.this.name
  location              = local.location
  kind                  = "AIServices"
  sku_name              = "S0"
  custom_subdomain_name = "ai-sre-dev-${random_string.ai_suffix.result}"
  tags                  = local.tags

  local_auth_enabled = false
}

# 30 means 30,000 tokens a minute (story 12.1: a 26 question run would take 25 minutes at 10). The cost comes from use only, nothing while idle.
resource "azurerm_cognitive_deployment" "mini" {
  name                 = "gpt-5-4-mini"
  cognitive_account_id = azurerm_cognitive_account.ai.id

  model {
    format  = "OpenAI"
    name    = "gpt-5.4-mini"
    version = "2026-03-17"
  }

  sku {
    name     = "GlobalStandard"
    capacity = 30
  }
}

# Least privilege for the agents identity: read logs, call the model, nothing else.
resource "azurerm_role_assignment" "agents_read_logs" {
  scope                = azurerm_log_analytics_workspace.this.id
  role_definition_name = "Log Analytics Reader"
  principal_id         = azurerm_user_assigned_identity.service["agents"].principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_role_assignment" "agents_use_model" {
  scope                = azurerm_cognitive_account.ai.id
  role_definition_name = "Cognitive Services OpenAI User"
  principal_id         = azurerm_user_assigned_identity.service["agents"].principal_id
  principal_type       = "ServicePrincipal"
}

# The eval gate (story 12.1) runs in the pipeline, as the pipeline identity. It needs to read the
# logs and call the model, nothing else. These two roles are among the four the bootstrap lets the
# pipeline hand out, and only inside this resource group. The principal is whoever applies this,
# which is the pipeline identity when it runs from GitHub Actions.
resource "azurerm_role_assignment" "pipeline_read_logs" {
  scope                = azurerm_log_analytics_workspace.this.id
  role_definition_name = "Log Analytics Reader"
  principal_id         = data.azurerm_client_config.current.object_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_role_assignment" "pipeline_use_model" {
  scope                = azurerm_cognitive_account.ai.id
  role_definition_name = "Cognitive Services OpenAI User"
  principal_id         = data.azurerm_client_config.current.object_id
  principal_type       = "ServicePrincipal"
}
