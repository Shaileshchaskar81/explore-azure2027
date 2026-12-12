output "key_vault_name" {
  value = azurerm_key_vault.this.name
}

output "log_analytics_workspace_name" {
  value = azurerm_log_analytics_workspace.this.name
}

output "apps_subnet_name" {
  value = azurerm_subnet.apps.name
}

output "pilot_web_url" {
  description = "Public address of shop-web. Empty when the pilot is not deployed."
  value       = local.deploy_pilot ? "https://${azurerm_container_app.web[0].ingress[0].fqdn}" : ""
}

output "application_insights_name" {
  value = azurerm_application_insights.this.name
}
