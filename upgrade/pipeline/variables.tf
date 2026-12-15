variable "aws_region" {
  description = "Region for the separately deployed upgrade pipeline."
  type        = string
  default     = "eu-central-1"
}

variable "approved_source_commit" {
  description = "Owner-approved RIS Git SHA embedded in the verified, versioned S3 source artifact."
  type        = string
  validation {
    condition     = can(regex("^[0-9a-f]{40}$", var.approved_source_commit))
    error_message = "approved_source_commit must be the full lowercase 40-character RIS commit SHA approved for this pipeline configuration."
  }
}

variable "source_bucket" {
  description = "Separate existing versioned private release/source bucket; never reuse the Terraform state bucket."
  type        = string
  default     = "ris-upgrade-b01-source-262370457690-eu-central-1"
  validation {
    condition     = length(var.source_bucket) > 2 && !strcontains(var.source_bucket, "/")
    error_message = "source_bucket must be an existing S3 bucket name."
  }
}

variable "source_object_key" {
  description = "Exact S3 key for the versioned RIS source ZIP; upload/Git changes do not trigger pipeline execution."
  type        = string
  default     = "pipeline-source/ris-upgrade-source.zip"
  validation {
    condition     = length(var.source_object_key) > 0 && !startswith(var.source_object_key, "/") && !strcontains(var.source_object_key, "..")
    error_message = "source_object_key must be a safe relative S3 object key."
  }
}

variable "approved_source_version_id" {
  description = "Owner-approved exact S3 VersionId emitted by packaging/upload review and required by the source preflight."
  type        = string
  validation {
    condition     = length(var.approved_source_version_id) > 0 && length(var.approved_source_version_id) <= 1024
    error_message = "approved_source_version_id must be the exact non-empty S3 VersionId."
  }
}

variable "source_artifact_sha256" {
  description = "Owner-reviewed SHA-256 of the exact source ZIP object version."
  type        = string
  validation {
    condition     = can(regex("^[0-9a-f]{64}$", var.source_artifact_sha256))
    error_message = "source_artifact_sha256 must be the full lowercase SHA-256 of the source ZIP."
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
  default     = ""
  validation {
    condition     = !var.enable_backup_stage || (length(var.snapshot_bucket) > 2 && !strcontains(var.snapshot_bucket, "/"))
    error_message = "snapshot_bucket must be a bucket name, not a path or ARN, when the backup stage is enabled."
  }
}

variable "snapshot_object_key" {
  description = "Content-addressed object key of a pre-exported snapshot ZIP in a versioned private input bucket."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_backup_stage || (can(regex("^snapshots/[0-9a-f]{64}\\.zip$", var.snapshot_object_key)) && trimsuffix(basename(var.snapshot_object_key), ".zip") == var.snapshot_object_sha256)
    error_message = "When backup is enabled, use snapshots/<approved-lowercase-sha256>.zip matching snapshot_object_sha256."
  }
}

variable "snapshot_object_sha256" {
  description = "Approved SHA-256 of the exact snapshot ZIP; checked before unpacking."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_backup_stage || can(regex("^[0-9a-f]{64}$", var.snapshot_object_sha256))
    error_message = "snapshot_object_sha256 must be a full lowercase SHA-256 digest when backup is enabled."
  }
}

variable "snapshot_kms_key_arn" {
  description = "KMS key ARN encrypting the pre-exported snapshot ZIP in its input bucket."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_backup_stage || can(regex("^arn:[^:]+:kms:[^:]+:[0-9]{12}:key/.+$", var.snapshot_kms_key_arn))
    error_message = "Provide the existing owner-verified KMS key ARN for the input snapshot when backup is enabled; no key is created."
  }
}

variable "enable_runtime_target_access" {
  description = "Enable the explicitly scoped DEV2 runtime reference, target role, and pipeline variables after approval."
  type        = bool
  default     = false
}

variable "target_execution_role_arn" {
  description = "Exact DEV2 target execution role ARN managed by this Terraform module."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_runtime_target_access || var.target_execution_role_arn == "arn:aws:iam::${var.target_account_id}:role/ris-dev2-upgrade-execution"
    error_message = "target_execution_role_arn must exactly match the Terraform-managed DEV2 target role."
  }
}

variable "target_account_id" {
  description = "Expected target AWS account ID, verified after role assumption."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_runtime_target_access || var.target_account_id == "262370457690"
    error_message = "DEV2 target_account_id must match the approved account 262370457690."
  }
}

variable "state_bucket" {
  description = "Existing target Terraform state bucket; no default is inferred."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_runtime_target_access || var.state_bucket == "ris-dev2-tf-state-dev"
    error_message = "DEV2 must use the existing approved backend bucket ris-dev2-tf-state-dev."
  }
}

variable "state_region" {
  description = "AWS region of the existing Terraform state bucket."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_runtime_target_access || var.state_region == "eu-central-1"
    error_message = "DEV2 must use the existing approved backend region eu-central-1."
  }
}

variable "state_lock_table" {
  description = "Existing target Terraform lock table; no default is inferred."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_runtime_target_access || var.state_lock_table == "ris-dev2-tf-lock"
    error_message = "DEV2 must use the existing approved lock table ris-dev2-tf-lock."
  }
}

variable "state_key" {
  description = "Exact relative DEV2 backend key suffix. With fixed project ris-dev2 and workspace_key_prefix env:, the only accepted full key is env:/ris-dev2/dev/terraform.tfstate."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_runtime_target_access || var.state_key == "dev/terraform.tfstate"
    error_message = "When runtime target access is enabled, state_key must be exactly dev/terraform.tfstate; with workspace ris-dev2 and prefix env: this resolves to env:/ris-dev2/dev/terraform.tfstate."
  }
}

variable "target_config_parameter_name" {
  description = "Terraform-managed SSM String with non-secret DEV2 variables plus Identity/backend approval evidence."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_runtime_target_access || var.target_config_parameter_name == "/ris-upgrade-b01/targets/ris-dev2"
    error_message = "DEV2 must use the exact approved SSM parameter name."
  }
}

variable "target_config_parameter_type" {
  description = "SSM target configuration type. DEV2 accepts only String because all configured values are non-secret."
  type        = string
  default     = "String"
  validation {
    condition     = var.target_config_parameter_type == "String"
    error_message = "DEV2 target configuration must use SSM String; SecureString and KMS are out of scope."
  }
}

variable "target_config_kms_key_arn" {
  description = "Must remain empty: the DEV2 target configuration is a non-secret SSM String."
  type        = string
  default     = ""
  validation {
    condition     = var.target_config_kms_key_arn == ""
    error_message = "DEV2 SSM String must not configure a KMS key."
  }
}

variable "target_configuration" {
  description = "Non-secret DEV2 Terraform variables, install/upgrade policy, and approval references stored as SSM String."
  type = object({
    project_name                         = string
    environment                          = string
    aws_region                           = string
    identity_mode                        = string
    owner_verified_identity_reference    = bool
    identity_reference_approval_id       = string
    backend_reference_approval_id        = string
    empty_state_installation_approval_id = string
    external_cognito_user_pool_id        = string
    external_cognito_account_id          = string
    external_cognito_user_pool_arn       = string
    external_cognito_issuer              = string
    external_cognito_human_client_id     = string
    external_cognito_m2m_client_id       = string
    enable_cloudtrail                    = bool
    health_public_cdn_enabled            = bool
    orders_lifecycle                     = string
    enable_agent_transport               = bool
    enable_analysis_runtime              = bool
    enable_analysis_jobs_storage         = optional(bool, true)
    deployment_mode                      = optional(string, "install")
    approved_in_place_update_addresses   = optional(list(string), [])
    in_place_update_approval_id          = optional(string, "")
  })
  default = null
  validation {
    condition = var.target_configuration == null || (
      var.target_configuration.project_name == "ris-dev2" &&
      var.target_configuration.environment == "dev" &&
      var.target_configuration.aws_region == var.aws_region &&
      var.target_configuration.identity_mode == "external" &&
      var.target_configuration.owner_verified_identity_reference &&
      var.target_configuration.identity_reference_approval_id == "RIS-DEV2-IDENTITY-REFERENCE-01" &&
      var.target_configuration.backend_reference_approval_id == "RIS-PIPELINE-END-TO-END-ACCEPTANCE-01/DEV2-RESUME" &&
      var.target_configuration.empty_state_installation_approval_id == "RIS-PIPELINE-END-TO-END-ACCEPTANCE-01/DEV2-RESUME" &&
      var.target_configuration.external_cognito_user_pool_id == "eu-central-1_VPpZNBApa" &&
      var.target_configuration.external_cognito_account_id == var.target_account_id &&
      var.target_configuration.external_cognito_user_pool_arn == "arn:aws:cognito-idp:eu-central-1:262370457690:userpool/eu-central-1_VPpZNBApa" &&
      var.target_configuration.external_cognito_issuer == "https://cognito-idp.eu-central-1.amazonaws.com/eu-central-1_VPpZNBApa" &&
      var.target_configuration.external_cognito_human_client_id == "3fgggt52dtiutdh77j3qcr5g6t" &&
      var.target_configuration.external_cognito_m2m_client_id == "264974bgssvn6vk07bn9h50mga" &&
      var.target_configuration.enable_cloudtrail == false &&
      var.target_configuration.health_public_cdn_enabled == false &&
      var.target_configuration.orders_lifecycle == "disabled" &&
      var.target_configuration.enable_agent_transport == false &&
      var.target_configuration.enable_analysis_runtime == false &&
      contains(["install", "upgrade"], var.target_configuration.deployment_mode) &&
      (
        var.target_configuration.deployment_mode == "upgrade" ||
        (
          length(var.target_configuration.approved_in_place_update_addresses) == 0 &&
          var.target_configuration.in_place_update_approval_id == ""
        )
      ) &&
      (
        length(var.target_configuration.approved_in_place_update_addresses) == 0 ||
        trimspace(var.target_configuration.in_place_update_approval_id) != ""
      )
    )
    error_message = "target_configuration must match the approved DEV2-only configuration and boundaries; install mode cannot carry upgrade updates, and every allowlisted update needs an approval reference."
  }
  validation {
    condition     = !var.enable_runtime_target_access || var.target_configuration != null
    error_message = "Provide the approved non-secret target_configuration when runtime target access is enabled."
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
  default     = ""
  validation {
    condition     = !var.enable_restore_stage || (length(var.restore_backup_bucket) > 2 && !strcontains(var.restore_backup_bucket, "/"))
    error_message = "restore_backup_bucket must be a bucket name when Restore is enabled."
  }
}

variable "restore_backup_key" {
  description = "Immutable B02 archive key; SHA-256 is validated in CodeBuild."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_restore_stage || (length(var.restore_backup_key) > 0 && !startswith(var.restore_backup_key, "/") && !strcontains(var.restore_backup_key, ".."))
    error_message = "restore_backup_key must be a safe immutable object key when Restore is enabled."
  }
}

variable "restore_backup_sha256" {
  description = "Owner-approved full SHA-256 of the B02 archive."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_restore_stage || can(regex("^[0-9a-f]{64}$", var.restore_backup_sha256))
    error_message = "restore_backup_sha256 must be a full lowercase SHA-256 digest when Restore is enabled."
  }
}

variable "target_documents_bucket" {
  description = "Existing RIS-DEV2 documents bucket; must be verified at runtime and is never created by restore."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_restore_stage || (length(var.target_documents_bucket) > 2 && !strcontains(var.target_documents_bucket, "/"))
    error_message = "target_documents_bucket must be an existing bucket name when Restore is enabled."
  }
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
  default     = ""
  validation {
    condition     = !var.enable_delta_stage || (length(var.delta_snapshot_bucket) > 2 && !strcontains(var.delta_snapshot_bucket, "/"))
    error_message = "delta_snapshot_bucket must be a bucket name when Delta is enabled."
  }
}

variable "delta_snapshot_key" {
  description = "Immutable key for the current exported OLD snapshot ZIP."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_delta_stage || (length(var.delta_snapshot_key) > 0 && !startswith(var.delta_snapshot_key, "/") && !strcontains(var.delta_snapshot_key, ".."))
    error_message = "delta_snapshot_key must be a safe immutable object key when Delta is enabled."
  }
}

variable "delta_snapshot_sha256" {
  description = "Owner-approved SHA-256 for the current OLD snapshot archive."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_delta_stage || can(regex("^[0-9a-f]{64}$", var.delta_snapshot_sha256))
    error_message = "delta_snapshot_sha256 must be a full lowercase SHA-256 digest when Delta is enabled."
  }
}

variable "old_maintenance_evidence_key" {
  description = "Owner-uploaded read-only OLD maintenance/drain evidence object key inside the CodePipeline artifact bucket."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_delta_stage || (length(var.old_maintenance_evidence_key) > 0 && !strcontains(var.old_maintenance_evidence_key, "..") && !startswith(var.old_maintenance_evidence_key, "/"))
    error_message = "old_maintenance_evidence_key must be a safe relative object key when Delta is enabled."
  }
}

variable "old_maintenance_evidence_sha256" {
  description = "Owner-approved SHA-256 for the technical OLD maintenance/drain evidence artifact."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_delta_stage || can(regex("^[0-9a-f]{64}$", var.old_maintenance_evidence_sha256))
    error_message = "old_maintenance_evidence_sha256 must be a full lowercase SHA-256 digest when Delta is enabled."
  }
}

variable "old_api_base_url" {
  description = "Owner-verified OLD API endpoint presented for the existing partner RIS_API_BASE_URL switch. No partner config is changed by RIS."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_delta_stage || can(regex("^https://[^/@]+(/[^?#]*)?$", var.old_api_base_url))
    error_message = "old_api_base_url must be an explicit HTTPS URL without userinfo or query when Delta is enabled."
  }
}

variable "target_v2_api_base_url" {
  description = "Owner-verified HTTPS V2 API endpoint; Pipeline verifies this equals the endpoint returned by target verification and shows it at partner approval."
  type        = string
  default     = ""
  validation {
    condition     = !var.enable_delta_stage || can(regex("^https://[^/@]+(/[^?#]*)?$", var.target_v2_api_base_url))
    error_message = "target_v2_api_base_url must be an explicit HTTPS URL without userinfo or query when Delta is enabled."
  }
}
