data "azurerm_subscription" "current" {}

locals {
  tags = {
    env         = "prod"
    owner       = "shailesh"
    costProtect = "true"
    costCenter  = "sre-capstone"
  }
}

resource "azurerm_resource_group" "cost" {
  name     = "rg-sre-cost"
  location = var.location
  tags     = local.tags
}

module "alert_routing" {
  source = "../../modules/alert_routing"

  name                = "ag-sre-cost"
  short_name          = "srecost"
  resource_group_name = azurerm_resource_group.cost.name
  alert_email         = var.alert_email
  tags                = local.tags
}

module "budget" {
  source = "../../modules/budget"

  name                     = "budget-sre-monthly"
  subscription_resource_id = data.azurerm_subscription.current.id
  amount                   = var.budget_amount
  start_date               = var.budget_start_date
  actual_thresholds        = [50, 80, 100]
  forecast_thresholds      = [100, 110]
  action_group_id          = module.alert_routing.action_group_id
}
