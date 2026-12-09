variable "location" {
  description = "Azure region (ADR 0010)."
  type        = string
  default     = "southindia"
}

variable "github_subject_prefix" {
  description = "OIDC subject prefix of this repository, from: gh api repos/<owner>/<repo>/actions/oidc/customization/sub"
  type        = string
  default     = "repo:Shaileshchaskar81@64277036/explore-azure2027@1476401236"
}

variable "github_environment" {
  description = "GitHub environment allowed to deploy."
  type        = string
  default     = "dev"
}
