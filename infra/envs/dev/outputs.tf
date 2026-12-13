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

output "ai_endpoint" {
  description = "Address of the AI account. Hidden in logs; read it with az."
  value       = azurerm_cognitive_account.ai.endpoint
  sensitive   = true
}

output "ai_model_deployment" {
  value = azurerm_cognitive_deployment.mini.name
}

output "api_url" {
  description = "Public address of the platform API. Empty when the API is not deployed."
  value       = local.deploy_api ? "https://${azurerm_container_app.api[0].ingress[0].fqdn}" : ""
}

output "cosmos_account_name" {
  value = azurerm_cosmosdb_account.this.name
}
