# The platform API and its database (story 5.1).
# Cosmos DB serverless: nothing to pay while idle (ADR 0011). Account keys are off, so only the
# agents identity can reach the data, and only with the narrow role below (AD-8).

locals {
  deploy_api = var.api_image_tag != ""
}

resource "random_string" "cosmos_suffix" {
  length  = 6
  special = false
  upper   = false
}

resource "azurerm_cosmosdb_account" "this" {
  name                = "cosmos-sre-dev-${random_string.cosmos_suffix.result}"
  resource_group_name = data.azurerm_resource_group.this.name
  location            = local.location
  offer_type          = "Standard"
  kind                = "GlobalDocumentDB"
  tags                = local.tags

  # No account keys at all. Sign-in with Entra ID is the only way in.
  local_authentication_enabled = false

  capabilities {
    name = "EnableServerless"
  }

  consistency_policy {
    consistency_level = "Session"
  }

  geo_location {
    location          = local.location
    failover_priority = 0
  }
}

resource "azurerm_cosmosdb_sql_database" "this" {
  name                = "sre"
  resource_group_name = data.azurerm_resource_group.this.name
  account_name        = azurerm_cosmosdb_account.this.name
}

# Investigations expire on their own: each item carries its own time to live (90 days).
resource "azurerm_cosmosdb_sql_container" "investigations" {
  name                  = "investigations"
  resource_group_name   = data.azurerm_resource_group.this.name
  account_name          = azurerm_cosmosdb_account.this.name
  database_name         = azurerm_cosmosdb_sql_database.this.name
  partition_key_paths   = ["/investigationId"]
  partition_key_version = 2
  default_ttl           = -1
}

# The audit trail never expires and is never changed (ADR 0011).
resource "azurerm_cosmosdb_sql_container" "audit" {
  name                  = "audit"
  resource_group_name   = data.azurerm_resource_group.this.name
  account_name          = azurerm_cosmosdb_account.this.name
  database_name         = azurerm_cosmosdb_sql_database.this.name
  partition_key_paths   = ["/investigationId"]
  partition_key_version = 2
}

# Add and read, nothing else: no replace, no upsert, no delete.
resource "azurerm_cosmosdb_sql_role_definition" "add_and_read" {
  name                = "sre-add-and-read"
  resource_group_name = data.azurerm_resource_group.this.name
  account_name        = azurerm_cosmosdb_account.this.name
  type                = "CustomRole"
  assignable_scopes   = [azurerm_cosmosdb_account.this.id]

  permissions {
    data_actions = [
      "Microsoft.DocumentDB/databaseAccounts/readMetadata",
      "Microsoft.DocumentDB/databaseAccounts/sqlDatabases/containers/items/create",
      "Microsoft.DocumentDB/databaseAccounts/sqlDatabases/containers/items/read",
      "Microsoft.DocumentDB/databaseAccounts/sqlDatabases/containers/executeQuery",
    ]
  }
}

resource "azurerm_cosmosdb_sql_role_assignment" "investigations" {
  resource_group_name = data.azurerm_resource_group.this.name
  account_name        = azurerm_cosmosdb_account.this.name
  role_definition_id  = azurerm_cosmosdb_sql_role_definition.add_and_read.id
  principal_id        = azurerm_user_assigned_identity.service["agents"].principal_id
  scope               = "${azurerm_cosmosdb_account.this.id}/dbs/${azurerm_cosmosdb_sql_database.this.name}/colls/${azurerm_cosmosdb_sql_container.investigations.name}"
}

resource "azurerm_cosmosdb_sql_role_assignment" "audit" {
  resource_group_name = data.azurerm_resource_group.this.name
  account_name        = azurerm_cosmosdb_account.this.name
  role_definition_id  = azurerm_cosmosdb_sql_role_definition.add_and_read.id
  principal_id        = azurerm_user_assigned_identity.service["agents"].principal_id
  scope               = "${azurerm_cosmosdb_account.this.id}/dbs/${azurerm_cosmosdb_sql_database.this.name}/colls/${azurerm_cosmosdb_sql_container.audit.name}"
}

# The API itself. Public address, token checked inside the app (story 5.1, decision 2).
# It runs as the agents identity, which already reads logs and calls the model.
resource "azurerm_container_app" "api" {
  count = local.deploy_api ? 1 : 0

  name                         = "ca-sre-api-dev"
  resource_group_name          = data.azurerm_resource_group.this.name
  container_app_environment_id = azurerm_container_app_environment.this[0].id
  revision_mode                = "Single"
  tags                         = local.tags

  lifecycle {
    ignore_changes = [workload_profile_name]

    precondition {
      condition     = var.sre_api_audience != "" && var.sre_allowed_oid != ""
      error_message = "Set the SRE_API_AUDIENCE and SRE_ALLOWED_OID secrets first (the one-time app registration)."
    }
  }

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.service["agents"].id]
  }

  # An accepted exception to "identity, not keys": the same as the pilot app (story 1.4).
  secret {
    name  = "appinsights-connection"
    value = azurerm_application_insights.this.connection_string
  }

  template {
    min_replicas = 0
    max_replicas = 1 # never more than one copy: caps cost and keeps one-at-a-time true

    container {
      name   = "sre-api"
      image  = "${var.api_image_prefix}:${var.api_image_tag}"
      cpu    = 0.5
      memory = "1Gi"

      env {
        name        = "APPLICATIONINSIGHTS_CONNECTION_STRING"
        secret_name = "appinsights-connection"
      }
      env {
        name  = "AZURE_CLIENT_ID"
        value = azurerm_user_assigned_identity.service["agents"].client_id
      }
      env {
        name  = "SRE_TENANT_ID"
        value = data.azurerm_client_config.current.tenant_id
      }
      env {
        name  = "SRE_API_AUDIENCE"
        value = var.sre_api_audience
      }
      env {
        name  = "SRE_ALLOWED_OIDS"
        value = var.sre_allowed_oid
      }
      env {
        name  = "SRE_COSMOS_ENDPOINT"
        value = azurerm_cosmosdb_account.this.endpoint
      }
      env {
        name  = "SRE_COSMOS_DATABASE"
        value = azurerm_cosmosdb_sql_database.this.name
      }
      env {
        name  = "SANJAYA_AI_ENDPOINT"
        value = azurerm_cognitive_account.ai.endpoint
      }
      env {
        name  = "SANJAYA_MODEL"
        value = azurerm_cognitive_deployment.mini.name
      }
      env {
        name  = "SANJAYA_WORKSPACE_ID"
        value = azurerm_log_analytics_workspace.this.workspace_id
      }

      liveness_probe {
        transport = "HTTP"
        path      = "/healthz"
        port      = 8000
      }
    }
  }

  ingress {
    external_enabled = true
    target_port      = 8000

    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }
}
