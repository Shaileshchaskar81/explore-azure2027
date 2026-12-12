variable "resource_group_name" {
  description = "Created by infra/bootstrap."
  type        = string
  default     = "rg-sre-dev"
}

variable "log_daily_quota_gb" {
  description = "Daily ingestion cap for Log Analytics (architecture AD-11)."
  type        = number
  default     = 0.15
}
