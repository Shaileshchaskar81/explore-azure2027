output "state_storage_account" {
  description = "Set as the GitHub environment secret TFSTATE_STORAGE_ACCOUNT."
  value       = azurerm_storage_account.state.name
}

output "pipeline_client_id" {
  description = "Set as the GitHub environment secret AZURE_CLIENT_ID."
  value       = azurerm_user_assigned_identity.github.client_id
  sensitive   = true
}
