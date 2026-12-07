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

variable "enable_backup_stage" {
  description = "Expose the S3-input/backup CodeBuild stage only after separate authorization."
  type        = bool
  default     = false
}

variable "snapshot_bucket" {
  description = "Existing private bucket containing a pre-exported snapshot bundle; never read by local checks."
  type        = string
  validation {
    condition     = length(var.snapshot_bucket) > 2 && !strcontains(var.snapshot_bucket, "/")
    error_message = "snapshot_bucket must be a bucket name, not a path or ARN."
  }
}

variable "snapshot_object_key" {
  description = "Content-addressed object key of a pre-exported snapshot ZIP in a versioned private input bucket."
  type        = string
  validation {
    condition     = can(regex("^snapshots/[0-9a-f]{64}\\.zip$", var.snapshot_object_key)) && trimsuffix(basename(var.snapshot_object_key), ".zip") == var.snapshot_object_sha256
    error_message = "Use snapshots/<approved-lowercase-sha256>.zip, with the key digest matching snapshot_object_sha256."
  }
}

variable "snapshot_object_sha256" {
  description = "Approved SHA-256 of the exact snapshot ZIP; checked before unpacking."
  type        = string
  validation {
    condition     = can(regex("^[0-9a-f]{64}$", var.snapshot_object_sha256))
    error_message = "snapshot_object_sha256 must be a full lowercase SHA-256 digest."
  }
}

variable "snapshot_kms_key_arn" {
  description = "KMS key ARN encrypting the pre-exported snapshot ZIP in its input bucket."
  type        = string
  validation {
    condition     = startswith(var.snapshot_kms_key_arn, "arn:")
    error_message = "Provide the owner-verified KMS key ARN for the input snapshot."
  }
}
