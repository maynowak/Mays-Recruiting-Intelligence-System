variable "aws_region" {
  description = "Region for the separately deployed upgrade pipeline."
  type        = string
  default     = "eu-central-1"
}

variable "github_owner" {
  description = "GitHub organization or owner connected through CodeConnections."
  type        = string
}

variable "github_repo" {
  description = "Repository name connected through CodeConnections."
  type        = string
}

variable "source_branch" {
  description = "CodePipeline source ref; the preflight still requires the exact configured commit."
  type        = string
  default     = "feature/ris-upgrader-old-f4-reuse"
}

variable "connection_arn" {
  description = "ARN of a pre-existing CodeConnections connection."
  type        = string
}

variable "pipeline_name" {
  description = "Name prefix for this B01 source/preflight pipeline."
  type        = string
  default     = "ris-upgrade-b01"
}
