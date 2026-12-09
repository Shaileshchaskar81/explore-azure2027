# The subscription comes from the ARM_SUBSCRIPTION_ID environment variable.
provider "azurerm" {
  features {}

  # Do not register resource providers as a side effect of plan or apply.
  resource_provider_registrations = "none"
}
