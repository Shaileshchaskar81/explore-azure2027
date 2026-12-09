variable "alert_email" {
  type        = string
  description = "Address that receives cost alerts. Set TF_VAR_alert_email; never commit it."
  sensitive   = true
}

variable "location" {
  type        = string
  description = "Region of the resource group."
  default     = "centralindia"
}

variable "budget_amount" {
  type        = number
  description = "Monthly budget in INR, the subscription's billing currency (2200 is about US$25)."
  default     = 2200
}

variable "budget_start_date" {
  type        = string
  description = "First day of the first budget month."
  default     = "2026-12-01T00:00:00Z"
}
