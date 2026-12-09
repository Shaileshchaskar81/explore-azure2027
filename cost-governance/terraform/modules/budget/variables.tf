variable "name" {
  type        = string
  description = "Budget name."
}

variable "subscription_resource_id" {
  type        = string
  description = "Subscription resource ID in the form /subscriptions/<id>."
}

variable "amount" {
  type        = number
  description = "Monthly amount in the subscription's billing currency."

  validation {
    condition     = var.amount > 0
    error_message = "The amount must be greater than zero."
  }
}

variable "start_date" {
  type        = string
  description = "First day of the first budget month, for example 2026-12-01T00:00:00Z."

  validation {
    condition     = can(regex("^\\d{4}-\\d{2}-01T00:00:00Z$", var.start_date))
    error_message = "The start_date must be the first day of a month, as YYYY-MM-01T00:00:00Z."
  }
}

variable "actual_thresholds" {
  type        = list(number)
  description = "Percentages of the amount that trigger an alert on actual spend."
}

variable "forecast_thresholds" {
  type        = list(number)
  description = "Percentages of the amount that trigger an alert on forecast spend."
}

variable "action_group_id" {
  type        = string
  description = "Action group to notify."
}
