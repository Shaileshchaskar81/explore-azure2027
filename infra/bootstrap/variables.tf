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

variable "developer_object_id" {
  description = "Object ID of the person who runs the agents from a laptop. Set it with TF_VAR_developer_object_id when applying. It is never committed."
  type        = string
  default     = ""
}

variable "eval_environment" {
  description = "GitHub environment the eval gate runs in (story 12.1). Unlike dev, it accepts pull requests, and needs your approval every time."
  type        = string
  default     = "eval"
}
