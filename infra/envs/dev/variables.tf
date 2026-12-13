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

variable "api_image_tag" {
  description = "Commit ID of the platform API image to run. Empty means the API is not deployed."
  type        = string
  default     = ""
}

variable "api_image_prefix" {
  description = "Where the API image lives. The tag is added at the end."
  type        = string
  default     = "ghcr.io/shaileshchaskar81/sre-platform-api"
}

variable "sre_api_audience" {
  description = "Application ID of the Entra app registration the API accepts tokens for."
  type        = string
  default     = ""
  sensitive   = true
}

variable "sre_allowed_oid" {
  description = "Object ID of the one account allowed to use the API."
  type        = string
  default     = ""
  sensitive   = true
}

variable "log_retention_days" {
  description = "How long Log Analytics keeps data. 365 so the recorded eval windows stay queryable (story 12.1)."
  type        = number
  default     = 365
}
