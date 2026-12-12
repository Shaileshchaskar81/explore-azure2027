output "key_vault_name" {
  value = azurerm_key_vault.this.name
}

output "log_analytics_workspace_name" {
  value = azurerm_log_analytics_workspace.this.name
}

output "apps_subnet_name" {
  value = azurerm_subnet.apps.name
}
