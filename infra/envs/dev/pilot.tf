# The pilot app (story 1.4): two sample services the platform will investigate.

locals {
  deploy_pilot = var.pilot_image_tag != ""
  # The Container Apps environment has a standing cost of its own: Azure puts a load balancer and a
  # public IP behind a network-attached environment, about INR 33 a day even with every app at zero
  # copies. So it exists only while some app is wanted. A deploy with every image tag empty "parks"
  # the platform: the apps and the environment go, everything that holds data stays (ADR 0009).
  deploy_apps = local.deploy_pilot || local.deploy_api
}

resource "azurerm_application_insights" "this" {
  name                = "appi-sre-dev"
  resource_group_name = data.azurerm_resource_group.this.name
  location            = local.location
  workspace_id        = azurerm_log_analytics_workspace.this.id
  application_type    = "web"
  tags                = local.tags
}

# Consumption plan only: no machines to pay for while idle (ADR 0009).
# The environment became conditional, so its address gained an index. This keeps Terraform from
# destroying and rebuilding it just because of that.
moved {
  from = azurerm_container_app_environment.this
  to   = azurerm_container_app_environment.this[0]
}

resource "azurerm_container_app_environment" "this" {
  count = local.deploy_apps ? 1 : 0

  name                       = "cae-sre-dev"
  resource_group_name        = data.azurerm_resource_group.this.name
  location                   = local.location
  log_analytics_workspace_id = azurerm_log_analytics_workspace.this.id
  infrastructure_subnet_id   = azurerm_subnet.apps.id
  tags                       = local.tags

  # Azure adds a "Consumption" workload profile on its own. Without this, every plan
  # wants to remove it and the "second plan shows no changes" check fails.
  lifecycle {
    ignore_changes = [workload_profile]
  }
}

# Back service. Reachable only from inside the environment.
resource "azurerm_container_app" "orders" {
  count = local.deploy_pilot ? 1 : 0

  name                         = "ca-shop-orders-dev"
  resource_group_name          = data.azurerm_resource_group.this.name
  container_app_environment_id = azurerm_container_app_environment.this[0].id
  revision_mode                = "Single"
  tags                         = local.tags

  # Same reason as on the environment: Azure fills this in.
  lifecycle {
    ignore_changes = [workload_profile_name]
  }

  secret {
    name  = "appinsights-connection"
    value = azurerm_application_insights.this.connection_string
  }

  template {
    min_replicas = 0
    max_replicas = 2

    container {
      name   = "shop-orders"
      image  = "${var.pilot_image_prefix}shop-orders:${var.pilot_image_tag}"
      cpu    = 0.25
      memory = "0.5Gi"

      env {
        name        = "APPLICATIONINSIGHTS_CONNECTION_STRING"
        secret_name = "appinsights-connection"
      }
      env {
        name  = "OTEL_SERVICE_NAME"
        value = "shop-orders"
      }
      # Test faults (story 1.5). "none" is normal. pilot/faults.py changes this on a running
      # app, and the next deploy sets it back.
      env {
        name  = "FAULT"
        value = "none"
      }

      liveness_probe {
        transport = "HTTP"
        path      = "/healthz"
        port      = 8000
      }
    }
  }

  ingress {
    external_enabled = false
    target_port      = 8000

    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }
}

# Front service. Public, made-up data only, capped at two copies (story 1.4, decision 1).
resource "azurerm_container_app" "web" {
  count = local.deploy_pilot ? 1 : 0

  name                         = "ca-shop-web-dev"
  resource_group_name          = data.azurerm_resource_group.this.name
  container_app_environment_id = azurerm_container_app_environment.this[0].id
  revision_mode                = "Single"
  tags                         = local.tags

  # Same reason as on the environment: Azure fills this in.
  lifecycle {
    ignore_changes = [workload_profile_name]
  }

  secret {
    name  = "appinsights-connection"
    value = azurerm_application_insights.this.connection_string
  }

  template {
    min_replicas = 0
    max_replicas = 2

    container {
      name   = "shop-web"
      image  = "${var.pilot_image_prefix}shop-web:${var.pilot_image_tag}"
      cpu    = 0.25
      memory = "0.5Gi"

      env {
        name        = "APPLICATIONINSIGHTS_CONNECTION_STRING"
        secret_name = "appinsights-connection"
      }
      env {
        name  = "OTEL_SERVICE_NAME"
        value = "shop-web"
      }
      # Test faults (story 1.5). "none" is normal. pilot/faults.py changes this on a running
      # app, and the next deploy sets it back.
      env {
        name  = "FAULT"
        value = "none"
      }
      env {
        name  = "ORDERS_URL"
        value = "https://${azurerm_container_app.orders[0].ingress[0].fqdn}"
      }
      # shop-orders scales to zero, and waking it takes about 30 seconds.
      env {
        name  = "ORDERS_TIMEOUT_SECONDS"
        value = "45"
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
