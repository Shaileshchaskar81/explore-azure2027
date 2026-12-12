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

variable "pilot_image_tag" {
  description = "Commit ID of the pilot images to run. Empty means the pilot apps are not deployed."
  type        = string
  default     = ""
}

variable "pilot_image_prefix" {
  description = "Where the pilot images live. The service name is added at the end."
  type        = string
  default     = "ghcr.io/shaileshchaskar81/sre-pilot-"
}
