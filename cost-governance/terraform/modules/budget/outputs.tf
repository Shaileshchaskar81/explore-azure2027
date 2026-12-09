output "budget_name" {
  description = "Name of the budget."
  value       = azurerm_consumption_budget_subscription.monthly.name
}
