provider "azurerm" {
  features {
    key_vault {
      # The pipeline has rights on one resource group only, so it cannot purge or
      # recover deleted vaults. A rebuilt vault gets a new name instead.
      purge_soft_delete_on_destroy    = false
      recover_soft_deleted_key_vaults = false
    }
  }

  resource_provider_registrations = "none"
}
