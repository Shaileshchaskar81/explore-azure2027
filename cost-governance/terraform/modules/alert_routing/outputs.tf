output "action_group_id" {
  description = "Action group ID, for budgets and later alert rules."
  value       = azurerm_monitor_action_group.cost.id
}
