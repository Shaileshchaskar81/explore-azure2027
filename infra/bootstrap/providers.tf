# The subscription comes from the ARM_SUBSCRIPTION_ID environment variable.
provider "azurerm" {
  features {
    storage {
      # Create the storage account without needing data-plane access to it.
      data_plane_available = false
    }
  }

  storage_use_azuread             = true
  resource_provider_registrations = "none"
}
