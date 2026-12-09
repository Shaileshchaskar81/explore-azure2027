variable "name" {
  type        = string
  description = "Name of the action group."
}

variable "resource_group_name" {
  type        = string
  description = "Resource group that holds the action group."
}

variable "short_name" {
  type        = string
  description = "Short name shown in notifications."

  validation {
    condition     = length(var.short_name) >= 1 && length(var.short_name) <= 12
    error_message = "The short_name must be 1 to 12 characters."
  }
}

variable "alert_email" {
  type        = string
  description = "Address that receives cost alerts. Pass it with TF_VAR_alert_email; never commit it."
  sensitive   = true

  validation {
    condition     = can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", var.alert_email))
    error_message = "The alert_email must be a single valid email address."
  }
}

variable "tags" {
  type        = map(string)
  description = "Tags applied to the action group."
  default     = {}
}
