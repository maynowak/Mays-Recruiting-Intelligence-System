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
  default     = "integration/ris-upgrade-candidate-01"
}

variable "connection_arn" {
  description = "ARN of a pre-existing CodeConnections connection."
  type        = string
}

variable "approved_source_commit" {
  description = "Owner-approved immutable full RIS Git commit SHA. Supply outside the source tree and pin the CodePipeline execution with sourceRevisions; the pipeline fails closed if they differ."
  type        = string
  validation {
    condition     = can(regex("^[0-9a-f]{40}$", var.approved_source_commit))
    error_message = "approved_source_commit must be the full lowercase 40-character RIS commit SHA approved for this pipeline configuration."
  }
}

variable "pipeline_name" {
  description = "Name prefix for the B03 CodePipeline and its per-routine CodeBuild projects."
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

variable "target_execution_role_arn" {
  description = "Owner-provisioned target execution role; trust must be limited to this pipeline's CodeBuild roles."
  type        = string
  validation {
    condition     = startswith(var.target_execution_role_arn, "arn:")
    error_message = "Provide the explicit owner-approved target execution role ARN."
  }
}

variable "target_account_id" {
  description = "Expected target AWS account ID, verified after role assumption."
  type        = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.target_account_id))
    error_message = "target_account_id must be a 12-digit account ID."
  }
}

variable "state_bucket" {
  description = "Existing target Terraform state bucket; no default is inferred."
  type        = string
}

variable "state_region" {
  description = "AWS region of the existing Terraform state bucket."
  type        = string
  validation {
    condition     = can(regex("^[a-z]{2}(-gov)?-[a-z0-9-]+-[0-9]$", var.state_region))
    error_message = "Provide the explicit AWS region for the target state bucket."
  }
}

variable "state_lock_table" {
  description = "Existing target Terraform lock table; no default is inferred."
  type        = string
}

variable "state_key" {
  description = "Exact workspace-scoped state-key suffix (for example dev/terraform.tfstate); the installer prefixes env:/ris-dev2/."
  type        = string
  validation {
    condition     = length(var.state_key) > 0 && !strcontains(var.state_key, "..") && !startswith(var.state_key, "/")
    error_message = "state_key must be a non-empty relative state-key suffix without parent traversal."
  }
}

variable "target_config_parameter_name" {
  description = "Owner-provisioned SSM SecureString with Terraform variables plus Identity/backend approval evidence for runtime preflight."
  type        = string
  validation {
    condition     = startswith(var.target_config_parameter_name, "/")
    error_message = "target_config_parameter_name must be an absolute SSM parameter name."
  }
}

variable "target_config_kms_key_arn" {
  description = "Owner-verified KMS key ARN for the SSM SecureString target configuration."
  type        = string
  validation {
    condition     = startswith(var.target_config_kms_key_arn, "arn:")
    error_message = "Provide the KMS key ARN used by the target configuration parameter."
  }
}

variable "terraform_parallelism" {
  description = "Terraform plan/apply parallelism, explicitly configurable per installation."
  type        = number
  default     = 5
  validation {
    condition     = var.terraform_parallelism >= 1 && var.terraform_parallelism <= 50 && floor(var.terraform_parallelism) == var.terraform_parallelism
    error_message = "terraform_parallelism must be an integer from 1 through 50."
  }
}

variable "enable_restore_stage" {
  description = "Provision the B04 staging restore stage only after separate owner authorization; defaults off."
  type        = bool
  default     = false
}

variable "restore_backup_bucket" {
  description = "Owner-approved private bucket containing the exact B02 backup archive."
  type        = string
  validation {
    condition     = length(var.restore_backup_bucket) > 2 && !strcontains(var.restore_backup_bucket, "/")
    error_message = "restore_backup_bucket must be a bucket name."
  }
}

variable "restore_backup_key" {
  description = "Immutable B02 archive key; SHA-256 is validated in CodeBuild."
  type        = string
}

variable "restore_backup_sha256" {
  description = "Owner-approved full SHA-256 of the B02 archive."
  type        = string
  validation {
    condition     = can(regex("^[0-9a-f]{64}$", var.restore_backup_sha256))
    error_message = "restore_backup_sha256 must be a full lowercase SHA-256 digest."
  }
}

variable "target_documents_bucket" {
  description = "Existing RIS-DEV2 documents bucket; must be verified at runtime and is never created by restore."
  type        = string
}

variable "enable_delta_stage" {
  description = "Enable the controlled B05 sequence (technical OLD evidence, final V2 staging reconciliation, manual partner switch/acceptance, and exact-plan V2 write release); defaults off and requires RestoreIdentity. No OLD writes are granted to the Pipeline."
  type        = bool
  default     = false
}

variable "enable_cleanup_stage" {
  description = "Expose B07 OLD cleanup planning/apply/verification only after the explicit post-write rollback-window closure and separate cleanup approvals. Defaults off."
  type        = bool
  default     = false
}

variable "old_cleanup_role_arn" {
  description = "Owner-provisioned OLD-account CodeBuild assume-role target, scoped to OLD state and explicitly approved REMOVE resources."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_cleanup_stage || can(regex("^arn:[^:]+:iam::[0-9]{12}:role/.+$", var.old_cleanup_role_arn))
    error_message = "An owner-provisioned OLD cleanup role ARN is required when B07 is enabled."
  }
}

variable "old_cleanup_expected_account_id" {
  description = "Owner-verified 12-digit AWS account ID for the OLD cleanup assume-role target."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_cleanup_stage || can(regex("^[0-9]{12}$", var.old_cleanup_expected_account_id))
    error_message = "An explicit OLD AWS account ID is required when B07 is enabled."
  }
}

variable "old_cleanup_region" {
  description = "Owner-verified AWS region for OLD state, source archive, and cleanup SecureString."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_cleanup_stage || can(regex("^[a-z]{2}(-gov)?-[a-z0-9-]+-[0-9]$", var.old_cleanup_region))
    error_message = "An explicit OLD AWS region is required when B07 is enabled."
  }
}

variable "old_cleanup_config_parameter_name" {
  description = "OLD-account SSM SecureString containing the owner-approved OLD backend, exact Terraform source, resource inventory, retention, cost, and clearance inputs."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_cleanup_stage || startswith(var.old_cleanup_config_parameter_name, "/")
    error_message = "An absolute OLD-account cleanup configuration SSM parameter name is required when B07 is enabled."
  }
}

variable "delta_snapshot_bucket" {
  description = "Owner-provided private bucket containing the exact post-backup OLD snapshot archive."
  type        = string
  validation {
    condition     = length(var.delta_snapshot_bucket) > 2 && !strcontains(var.delta_snapshot_bucket, "/")
    error_message = "delta_snapshot_bucket must be a bucket name."
  }
}

variable "delta_snapshot_key" {
  description = "Immutable key for the current exported OLD snapshot ZIP."
  type        = string
}

variable "delta_snapshot_sha256" {
  description = "Owner-approved SHA-256 for the current OLD snapshot archive."
  type        = string
  validation {
    condition     = can(regex("^[0-9a-f]{64}$", var.delta_snapshot_sha256))
    error_message = "delta_snapshot_sha256 must be a full lowercase SHA-256 digest."
  }
}

variable "old_maintenance_evidence_key" {
  description = "Owner-uploaded read-only OLD maintenance/drain evidence object key inside the CodePipeline artifact bucket."
  type        = string
  validation {
    condition     = length(var.old_maintenance_evidence_key) > 0 && !strcontains(var.old_maintenance_evidence_key, "..") && !startswith(var.old_maintenance_evidence_key, "/")
    error_message = "old_maintenance_evidence_key must be a safe relative object key."
  }
}

variable "old_maintenance_evidence_sha256" {
  description = "Owner-approved SHA-256 for the technical OLD maintenance/drain evidence artifact."
  type        = string
  validation {
    condition     = can(regex("^[0-9a-f]{64}$", var.old_maintenance_evidence_sha256))
    error_message = "old_maintenance_evidence_sha256 must be a full lowercase SHA-256 digest."
  }
}

variable "old_api_base_url" {
  description = "Owner-verified OLD API endpoint presented for the existing partner RIS_API_BASE_URL switch. No partner config is changed by RIS."
  type        = string
  validation {
    condition     = can(regex("^https://[^/@]+(/[^?#]*)?$", var.old_api_base_url))
    error_message = "old_api_base_url must be an explicit HTTPS URL without userinfo or query."
  }
}

variable "target_v2_api_base_url" {
  description = "Owner-verified HTTPS V2 API endpoint; Pipeline verifies this equals the endpoint returned by target verification and shows it at partner approval."
  type        = string
  validation {
    condition     = can(regex("^https://[^/@]+(/[^?#]*)?$", var.target_v2_api_base_url))
    error_message = "target_v2_api_base_url must be an explicit HTTPS URL without userinfo or query."
  }
}
