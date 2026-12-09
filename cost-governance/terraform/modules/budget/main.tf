resource "azurerm_consumption_budget_subscription" "monthly" {
  name            = var.name
  subscription_id = var.subscription_resource_id
  amount          = var.amount
  time_grain      = "Monthly"

  time_period {
    start_date = var.start_date
  }

  dynamic "notification" {
    for_each = toset([for t in var.actual_thresholds : tostring(t)])
    content {
      threshold      = tonumber(notification.value)
      threshold_type = "Actual"
      operator       = "GreaterThanOrEqualTo"
      contact_groups = [var.action_group_id]
    }
  }

  dynamic "notification" {
    for_each = toset([for t in var.forecast_thresholds : tostring(t)])
    content {
      threshold      = tonumber(notification.value)
      threshold_type = "Forecasted"
      operator       = "GreaterThanOrEqualTo"
      contact_groups = [var.action_group_id]
    }
  }
}
