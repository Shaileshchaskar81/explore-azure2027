resource "azurerm_monitor_action_group" "cost" {
  name                = var.name
  resource_group_name = var.resource_group_name
  short_name          = var.short_name
  tags                = var.tags

  email_receiver {
    name                    = "cost-alert-email"
    email_address           = var.alert_email
    use_common_alert_schema = true
  }
}
