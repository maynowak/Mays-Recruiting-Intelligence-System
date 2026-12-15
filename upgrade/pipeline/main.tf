data "aws_caller_identity" "current" {}

locals {
  artifact_bucket_name      = "${var.pipeline_name}-${data.aws_caller_identity.current.account_id}-${var.aws_region}"
  target_state_object_arn   = "arn:aws:s3:::${var.state_bucket}/env:/ris-dev2/${var.state_key}"
  target_state_bucket_arn   = "arn:aws:s3:::${var.state_bucket}"
  target_execution_role_arn = "arn:aws:iam::${var.target_account_id}:role/ris-dev2-upgrade-execution"
  upgrade_buildspecs = {
    candidate       = "buildspec-candidate.yml"
    build           = "buildspec-build.yml"
    validate        = "buildspec-validate.yml"
    plan            = "buildspec-plan.yml"
    apply           = "buildspec-apply.yml"
    verify          = "buildspec-verify.yml"
    restore_plan    = "buildspec-restore.yml"
    restore_apply   = "buildspec-restore-apply.yml"
    delta           = "buildspec-delta.yml"
    reconcile_plan  = "buildspec-reconcile-plan.yml"
    reconcile_apply = "buildspec-reconcile-apply.yml"
    acceptance      = "buildspec-acceptance.yml"
    release_plan    = "buildspec-release-plan.yml"
    release_apply   = "buildspec-release-apply.yml"
    cleanup_plan    = "buildspec-cleanup-plan.yml"
    cleanup_apply   = "buildspec-cleanup-apply.yml"
    cleanup_verify  = "buildspec-cleanup-verify.yml"
  }
  enabled_upgrade_projects = setunion(
    toset(["candidate", "build", "validate", "plan", "apply", "verify"]),
    var.enable_restore_stage ? toset(["restore_plan", "restore_apply"]) : toset([]),
    var.enable_delta_stage ? toset(["delta", "reconcile_plan", "reconcile_apply", "acceptance", "release_plan", "release_apply"]) : toset([]),
    var.enable_cleanup_stage ? toset(["cleanup_plan", "cleanup_apply", "cleanup_verify"]) : toset([]),
  )
  enabled_upgrade_buildspecs = {
    for key, buildspec in local.upgrade_buildspecs : key => buildspec
    if contains(local.enabled_upgrade_projects, key)
  }
  upgrade_projects = toset(keys(local.enabled_upgrade_buildspecs))
}

resource "aws_s3_bucket" "artifacts" {
  bucket = local.artifact_bucket_name
}

resource "aws_s3_bucket_versioning" "artifacts" {
  bucket = aws_s3_bucket.artifacts.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "artifacts" {
  bucket = aws_s3_bucket.artifacts.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_public_access_block" "artifacts" {
  bucket                  = aws_s3_bucket.artifacts.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_policy" "artifacts_tls" {
  bucket = aws_s3_bucket.artifacts.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid       = "DenyInsecureTransport"
      Effect    = "Deny"
      Principal = "*"
      Action    = "s3:*"
      Resource  = [aws_s3_bucket.artifacts.arn, "${aws_s3_bucket.artifacts.arn}/*"]
      Condition = { Bool = { "aws:SecureTransport" = "false" } }
    }]
  })
}

resource "aws_s3_bucket" "backups" {
  count  = var.enable_backup_stage ? 1 : 0
  bucket = "${var.pipeline_name}-backup-${data.aws_caller_identity.current.account_id}-${var.aws_region}"
}

resource "aws_s3_bucket_versioning" "backups" {
  count  = var.enable_backup_stage ? 1 : 0
  bucket = aws_s3_bucket.backups[0].id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_public_access_block" "backups" {
  count                   = var.enable_backup_stage ? 1 : 0
  bucket                  = aws_s3_bucket.backups[0].id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_policy" "backups_tls" {
  count  = var.enable_backup_stage ? 1 : 0
  bucket = aws_s3_bucket.backups[0].id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid       = "DenyInsecureTransport"
      Effect    = "Deny"
      Principal = "*"
      Action    = "s3:*"
      Resource  = [aws_s3_bucket.backups[0].arn, "${aws_s3_bucket.backups[0].arn}/*"]
      Condition = { Bool = { "aws:SecureTransport" = "false" } }
    }]
  })
}

resource "aws_s3_bucket_server_side_encryption_configuration" "backups" {
  count  = var.enable_backup_stage ? 1 : 0
  bucket = aws_s3_bucket.backups[0].id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_iam_role" "pipeline" {
  name = "${var.pipeline_name}-pipeline"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "codepipeline.amazonaws.com" }
      Action    = "sts:AssumeRole"
      Condition = {
        StringEquals = { "aws:SourceAccount" = data.aws_caller_identity.current.account_id }
        ArnLike      = { "aws:SourceArn" = "arn:aws:codepipeline:${var.aws_region}:${data.aws_caller_identity.current.account_id}:${var.pipeline_name}" }
      }
    }]
  })
}

resource "aws_iam_role_policy" "pipeline" {
  name = "${var.pipeline_name}-pipeline"
  role = aws_iam_role.pipeline.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = concat(
      [
        { Effect = "Allow", Action = ["s3:GetObject", "s3:GetObjectVersion", "s3:PutObject"], Resource = "${aws_s3_bucket.artifacts.arn}/*" },
        { Effect = "Allow", Action = ["s3:GetBucketVersioning", "s3:GetBucketLocation", "s3:ListBucket"], Resource = aws_s3_bucket.artifacts.arn },
        { Effect = "Allow", Action = ["s3:GetObject", "s3:GetObjectVersion"], Resource = "arn:aws:s3:::${var.source_bucket}/${var.source_object_key}" },
        { Effect = "Allow", Action = ["s3:GetBucketVersioning", "s3:GetBucketLocation"], Resource = "arn:aws:s3:::${var.source_bucket}" },
        { Effect = "Allow", Action = ["codebuild:StartBuild", "codebuild:BatchGetBuilds"], Resource = concat([aws_codebuild_project.preflight.arn], [for project in aws_codebuild_project.upgrade : project.arn]) },
      ],
      var.enable_backup_stage ? [
        { Effect = "Allow", Action = ["codebuild:StartBuild", "codebuild:BatchGetBuilds"], Resource = aws_codebuild_project.backup[0].arn },
        { Effect = "Allow", Action = ["s3:GetObject", "s3:GetObjectVersion"], Resource = "arn:aws:s3:::${var.snapshot_bucket}/${var.snapshot_object_key}" },
        { Effect = "Allow", Action = ["s3:GetBucketVersioning"], Resource = "arn:aws:s3:::${var.snapshot_bucket}" },
        { Effect = "Allow", Action = ["kms:Decrypt", "kms:DescribeKey"], Resource = var.snapshot_kms_key_arn }
      ] : []
    )
  })
}

resource "aws_iam_role" "build" {
  name = "${var.pipeline_name}-build"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "codebuild.amazonaws.com" }
      Action    = "sts:AssumeRole"
      Condition = {
        StringEquals = { "aws:SourceAccount" = data.aws_caller_identity.current.account_id }
        ArnLike      = { "aws:SourceArn" = "arn:aws:codebuild:${var.aws_region}:${data.aws_caller_identity.current.account_id}:project/${var.pipeline_name}-*" }
      }
    }]
  })
}

resource "aws_iam_role_policy" "build" {
  name = "${var.pipeline_name}-build"
  role = aws_iam_role.build.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents"], Resource = "${aws_cloudwatch_log_group.preflight.arn}:log-stream:*" },
      { Effect = "Allow", Action = ["s3:GetObject", "s3:GetObjectVersion", "s3:PutObject"], Resource = "${aws_s3_bucket.artifacts.arn}/*" },
      { Effect = "Allow", Action = ["s3:GetBucketVersioning", "s3:GetBucketLocation", "s3:ListBucket"], Resource = aws_s3_bucket.artifacts.arn },
      { Effect = "Allow", Action = ["s3:GetObjectVersion"], Resource = "arn:aws:s3:::${var.source_bucket}/${var.source_object_key}" },
      { Effect = "Allow", Action = ["s3:GetBucketVersioning"], Resource = "arn:aws:s3:::${var.source_bucket}" },
    ]
  })
}

resource "aws_iam_role" "backup_build" {
  count = var.enable_backup_stage ? 1 : 0
  name  = "${var.pipeline_name}-backup-build"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "codebuild.amazonaws.com" }
      Action    = "sts:AssumeRole"
      Condition = {
        StringEquals = { "aws:SourceAccount" = data.aws_caller_identity.current.account_id }
        ArnLike      = { "aws:SourceArn" = "arn:aws:codebuild:${var.aws_region}:${data.aws_caller_identity.current.account_id}:project/${var.pipeline_name}-backup" }
      }
    }]
  })
}

resource "aws_iam_role_policy" "backup_build" {
  count = var.enable_backup_stage ? 1 : 0
  name  = "${var.pipeline_name}-backup-build"
  role  = aws_iam_role.backup_build[0].id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents"], Resource = "${aws_cloudwatch_log_group.backup[0].arn}:log-stream:*" },
      { Effect = "Allow", Action = ["s3:GetObject", "s3:GetObjectVersion"], Resource = "${aws_s3_bucket.artifacts.arn}/*" },
      { Effect = "Allow", Action = ["s3:GetBucketVersioning", "s3:GetBucketLocation", "s3:ListBucket"], Resource = aws_s3_bucket.artifacts.arn },
      { Effect = "Allow", Action = ["s3:PutObject", "s3:AbortMultipartUpload"], Resource = "${aws_s3_bucket.backups[0].arn}/b02/*" },
    ]
  })
}

resource "aws_cloudwatch_log_group" "preflight" {
  name              = "/aws/codebuild/${var.pipeline_name}-preflight"
  retention_in_days = 14
}

resource "aws_cloudwatch_log_group" "backup" {
  count             = var.enable_backup_stage ? 1 : 0
  name              = "/aws/codebuild/${var.pipeline_name}-backup"
  retention_in_days = 14
}

resource "aws_cloudwatch_log_group" "upgrade" {
  for_each          = local.upgrade_projects
  name              = "/aws/codebuild/${var.pipeline_name}-${each.key}"
  retention_in_days = 30
}

resource "aws_iam_role" "upgrade_build" {
  name = "${var.pipeline_name}-upgrade-build"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "codebuild.amazonaws.com" }
      Action    = "sts:AssumeRole"
      Condition = {
        StringEquals = { "aws:SourceAccount" = data.aws_caller_identity.current.account_id }
        ArnLike      = { "aws:SourceArn" = "arn:aws:codebuild:${var.aws_region}:${data.aws_caller_identity.current.account_id}:project/${var.pipeline_name}-*" }
      }
    }]
  })
}

resource "aws_iam_role_policy" "upgrade_build" {
  name = "${var.pipeline_name}-upgrade-build"
  role = aws_iam_role.upgrade_build.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents"], Resource = [for group in aws_cloudwatch_log_group.upgrade : "${group.arn}:log-stream:*"] },
      { Effect = "Allow", Action = ["s3:GetObject", "s3:GetObjectVersion", "s3:PutObject", "s3:AbortMultipartUpload"], Resource = "${aws_s3_bucket.artifacts.arn}/*" },
      { Effect = "Allow", Action = ["s3:GetBucketVersioning"], Resource = aws_s3_bucket.artifacts.arn },
    ]
  })
}

resource "aws_iam_role" "upgrade_deploy" {
  name = "${var.pipeline_name}-upgrade-deploy"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "codebuild.amazonaws.com" }
      Action    = "sts:AssumeRole"
      Condition = {
        StringEquals = { "aws:SourceAccount" = data.aws_caller_identity.current.account_id }
        ArnLike      = { "aws:SourceArn" = "arn:aws:codebuild:${var.aws_region}:${data.aws_caller_identity.current.account_id}:project/${var.pipeline_name}-*" }
      }
    }]
  })
}

resource "aws_iam_role" "dev2_target_execution" {
  count = var.enable_runtime_target_access ? 1 : 0
  name  = "ris-dev2-upgrade-execution"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { AWS = aws_iam_role.upgrade_deploy.arn }
      Action    = "sts:AssumeRole"
    }]
  })

  lifecycle {
    precondition {
      condition     = data.aws_caller_identity.current.account_id == var.target_account_id
      error_message = "The Terraform caller account must be the approved DEV2 target account."
    }
  }
}

resource "aws_iam_role_policy" "dev2_target_plan" {
  count = var.enable_runtime_target_access ? 1 : 0
  name  = "ris-dev2-upgrade-plan-backend"
  role  = aws_iam_role.dev2_target_execution[0].id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["s3:GetObject", "s3:GetObjectVersion"]
        Resource = local.target_state_object_arn
      },
      {
        Effect   = "Allow"
        Action   = ["s3:ListBucket"]
        Resource = local.target_state_bucket_arn
        Condition = {
          StringLike = { "s3:prefix" = ["env:/ris-dev2/${var.state_key}"] }
        }
      },
      {
        Effect   = "Allow"
        Action   = ["s3:GetBucketLocation", "s3:GetBucketVersioning"]
        Resource = local.target_state_bucket_arn
      },
      {
        Effect   = "Allow"
        Action   = ["dynamodb:DescribeTable", "dynamodb:GetItem", "dynamodb:PutItem", "dynamodb:DeleteItem"]
        Resource = "arn:aws:dynamodb:${var.state_region}:${var.target_account_id}:table/${var.state_lock_table}"
      }
    ]
  })
}

resource "aws_ssm_parameter" "dev2_target_configuration" {
  count       = var.enable_runtime_target_access ? 1 : 0
  name        = var.target_config_parameter_name
  description = "Non-secret RIS DEV2 Terraform runtime configuration and owner approval references."
  type        = "String"
  tier        = "Standard"
  value       = jsonencode(var.target_configuration)
}

resource "aws_iam_role_policy" "upgrade_deploy" {
  name = "${var.pipeline_name}-upgrade-deploy"
  role = aws_iam_role.upgrade_deploy.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = concat(
      [
        { Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents"], Resource = [for group in aws_cloudwatch_log_group.upgrade : "${group.arn}:log-stream:*"] },
        { Effect = "Allow", Action = ["s3:GetObject", "s3:GetObjectVersion", "s3:PutObject", "s3:AbortMultipartUpload"], Resource = "${aws_s3_bucket.artifacts.arn}/*" },
        { Effect = "Allow", Action = ["s3:GetBucketVersioning"], Resource = aws_s3_bucket.artifacts.arn },
      ],
      var.enable_runtime_target_access ? [
        { Effect = "Allow", Action = ["ssm:GetParameter"], Resource = "arn:aws:ssm:${var.aws_region}:${data.aws_caller_identity.current.account_id}:parameter${var.target_config_parameter_name}" },
      ] : [],
      var.enable_runtime_target_access ? [
        { Effect = "Allow", Action = ["sts:AssumeRole"], Resource = local.target_execution_role_arn },
      ] : [],
      var.enable_restore_stage ? [
        { Effect = "Allow", Action = ["s3:GetObject", "s3:GetObjectVersion"], Resource = ["arn:aws:s3:::${var.restore_backup_bucket}/${var.restore_backup_key}", "arn:aws:s3:::${var.restore_backup_bucket}/${var.restore_backup_key}.manifest.json"] }
      ] : [],
      var.enable_delta_stage ? [
        { Effect = "Allow", Action = ["s3:GetObject", "s3:GetObjectVersion"], Resource = ["arn:aws:s3:::${var.delta_snapshot_bucket}/${var.delta_snapshot_key}", "arn:aws:s3:::${var.delta_snapshot_bucket}/${var.delta_snapshot_key}.manifest.json"] }
      ] : []
    )
  })
}

resource "aws_iam_role" "cleanup_build" {
  count = var.enable_cleanup_stage ? 1 : 0
  name  = "${var.pipeline_name}-cleanup-build"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "codebuild.amazonaws.com" }
      Action    = "sts:AssumeRole"
      Condition = {
        StringEquals = { "aws:SourceAccount" = data.aws_caller_identity.current.account_id }
        ArnLike      = { "aws:SourceArn" = "arn:aws:codebuild:${var.aws_region}:${data.aws_caller_identity.current.account_id}:project/${var.pipeline_name}-cleanup-*" }
      }
    }]
  })
}

resource "aws_iam_role_policy" "cleanup_build" {
  count = var.enable_cleanup_stage ? 1 : 0
  name  = "${var.pipeline_name}-cleanup-build"
  role  = aws_iam_role.cleanup_build[0].id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = concat(
      [
        { Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents"], Resource = [for key in ["cleanup_plan", "cleanup_apply", "cleanup_verify"] : "${aws_cloudwatch_log_group.upgrade[key].arn}:log-stream:*"] },
        { Effect = "Allow", Action = ["s3:GetObject", "s3:GetObjectVersion", "s3:PutObject", "s3:AbortMultipartUpload"], Resource = "${aws_s3_bucket.artifacts.arn}/*" },
        { Effect = "Allow", Action = ["s3:GetBucketVersioning", "s3:GetBucketLocation"], Resource = aws_s3_bucket.artifacts.arn },
      ],
      var.enable_cleanup_stage ? [
        { Effect = "Allow", Action = ["sts:AssumeRole"], Resource = var.old_cleanup_role_arn }
      ] : []
    )
  })
}

resource "aws_codebuild_project" "upgrade" {
  for_each               = local.enabled_upgrade_buildspecs
  name                   = "${var.pipeline_name}-${each.key}"
  service_role           = contains(["cleanup_plan", "cleanup_apply", "cleanup_verify"], each.key) ? aws_iam_role.cleanup_build[0].arn : contains(["plan", "apply", "verify", "reconcile_plan", "reconcile_apply", "acceptance", "release_plan", "release_apply", "delta"], each.key) ? aws_iam_role.upgrade_deploy.arn : aws_iam_role.upgrade_build.arn
  build_timeout          = each.key == "candidate" ? 90 : each.key == "cleanup_apply" ? 120 : 60
  queued_timeout         = 30
  auto_retry_limit       = 0
  concurrent_build_limit = 1
  artifacts {
    type = "CODEPIPELINE"
  }
  environment {
    compute_type                = "BUILD_GENERAL1_MEDIUM"
    image                       = "aws/codebuild/standard:7.0"
    type                        = "LINUX_CONTAINER"
    image_pull_credentials_type = "CODEBUILD"
    dynamic "environment_variable" {
      for_each = {
        RIS_PROJECT_NAME                    = "ris-dev2"
        RIS_APPROVED_SOURCE_COMMIT          = var.approved_source_commit
        RIS_APPROVED_SOURCE_VERSION_ID      = var.approved_source_version_id
        RIS_SOURCE_BUCKET                   = var.source_bucket
        RIS_SOURCE_OBJECT_KEY               = var.source_object_key
        RIS_SOURCE_ARTIFACT_SHA256          = var.source_artifact_sha256
        RIS_APPROVED_RUNTIME_MAYS_COMMIT    = "db4f9e79980443de1cd3d5b688a33c0cf0eb771f"
        RIS_APPROVED_CANDIDATE_MAYS_COMMIT  = "6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4"
        RIS_REGION                          = var.aws_region
        RIS_RUNTIME_TARGET_ACCESS_ENABLED   = tostring(var.enable_runtime_target_access)
        RIS_EXPECTED_ACCOUNT                = var.target_account_id
        RIS_TARGET_ROLE_ARN                 = var.enable_runtime_target_access ? local.target_execution_role_arn : ""
        RIS_BACKEND_BUCKET                  = var.state_bucket
        RIS_BACKEND_REGION                  = var.state_region
        RIS_BACKEND_LOCK_TABLE              = var.state_lock_table
        RIS_BACKEND_KEY                     = var.state_key
        RIS_TARGET_CONFIG_PARAMETER         = var.target_config_parameter_name
        RIS_TARGET_CONFIG_PARAMETER_TYPE    = var.target_config_parameter_type
        RIS_TERRAFORM_PARALLELISM           = tostring(var.terraform_parallelism)
        RIS_PIPELINE_NAME                   = var.pipeline_name
        RIS_RESTORE_ENABLED                 = tostring(var.enable_restore_stage)
        RIS_RESTORE_BACKUP_BUCKET           = var.restore_backup_bucket
        RIS_RESTORE_BACKUP_KEY              = var.restore_backup_key
        RIS_RESTORE_BACKUP_SHA256           = var.restore_backup_sha256
        RIS_RESTORE_DOCUMENTS_BUCKET        = var.target_documents_bucket
        RIS_DELTA_ENABLED                   = tostring(var.enable_delta_stage)
        RIS_DELTA_BUCKET                    = var.delta_snapshot_bucket
        RIS_DELTA_KEY                       = var.delta_snapshot_key
        RIS_DELTA_SHA256                    = var.delta_snapshot_sha256
        RIS_OLD_MAINTENANCE_EVIDENCE_KEY    = var.old_maintenance_evidence_key
        RIS_OLD_MAINTENANCE_EVIDENCE_SHA256 = var.old_maintenance_evidence_sha256
        RIS_OLD_API_BASE_URL                = var.old_api_base_url
        RIS_V2_API_BASE_URL                 = var.target_v2_api_base_url
        RIS_ARTIFACT_BUCKET                 = aws_s3_bucket.artifacts.bucket
        RIS_CLEANUP_ENABLED                 = tostring(var.enable_cleanup_stage)
        RIS_OLD_CLEANUP_ROLE_ARN            = var.old_cleanup_role_arn
        RIS_OLD_CLEANUP_CONFIG_PARAMETER    = var.old_cleanup_config_parameter_name
        RIS_OLD_CLEANUP_EXPECTED_ACCOUNT    = var.old_cleanup_expected_account_id
        RIS_OLD_CLEANUP_REGION              = var.old_cleanup_region
      }
      content {
        name  = environment_variable.key
        value = environment_variable.value
      }
    }
  }
  source {
    type      = "CODEPIPELINE"
    buildspec = file("${path.module}/${each.value}")
  }
  logs_config {
    cloudwatch_logs {
      group_name = aws_cloudwatch_log_group.upgrade[each.key].name
      status     = "ENABLED"
    }
  }
}

resource "aws_codebuild_project" "preflight" {
  name          = "${var.pipeline_name}-preflight"
  service_role  = aws_iam_role.build.arn
  build_timeout = 15
  artifacts { type = "CODEPIPELINE" }
  environment {
    compute_type                = "BUILD_GENERAL1_SMALL"
    image                       = "aws/codebuild/standard:7.0"
    type                        = "LINUX_CONTAINER"
    image_pull_credentials_type = "CODEBUILD"
    environment_variable {
      name  = "RIS_APPROVED_SOURCE_COMMIT"
      value = var.approved_source_commit
    }
    environment_variable {
      name  = "RIS_APPROVED_SOURCE_VERSION_ID"
      value = var.approved_source_version_id
    }
    environment_variable {
      name  = "RIS_SOURCE_BUCKET"
      value = var.source_bucket
    }
    environment_variable {
      name  = "RIS_SOURCE_OBJECT_KEY"
      value = var.source_object_key
    }
    environment_variable {
      name  = "RIS_SOURCE_ARTIFACT_SHA256"
      value = var.source_artifact_sha256
    }
    environment_variable {
      name  = "RIS_APPROVED_RUNTIME_MAYS_COMMIT"
      value = "db4f9e79980443de1cd3d5b688a33c0cf0eb771f"
    }
    environment_variable {
      name  = "RIS_APPROVED_CANDIDATE_MAYS_COMMIT"
      value = "6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4"
    }
  }
  source {
    type      = "CODEPIPELINE"
    buildspec = file("${path.module}/buildspec.yml")
  }
  logs_config {
    cloudwatch_logs {
      group_name = aws_cloudwatch_log_group.preflight.name
      status     = "ENABLED"
    }
  }
}

resource "aws_codebuild_project" "backup" {
  count         = var.enable_backup_stage ? 1 : 0
  name          = "${var.pipeline_name}-backup"
  service_role  = aws_iam_role.backup_build[0].arn
  build_timeout = 60
  artifacts { type = "NO_ARTIFACTS" }
  environment {
    compute_type                = "BUILD_GENERAL1_SMALL"
    image                       = "aws/codebuild/standard:7.0"
    type                        = "LINUX_CONTAINER"
    image_pull_credentials_type = "CODEBUILD"
    environment_variable {
      name  = "RIS_BACKUP_BUCKET"
      value = aws_s3_bucket.backups[0].bucket
    }
    environment_variable {
      name  = "RIS_BACKUP_INPUT_BASENAME"
      value = basename(var.snapshot_object_key)
    }
    environment_variable {
      name  = "RIS_BACKUP_INPUT_SHA256"
      value = var.snapshot_object_sha256
    }
    environment_variable {
      name  = "RIS_BACKUP_EXECUTION_ENABLED"
      value = tostring(var.enable_backup_stage)
    }
  }
  source {
    type      = "CODEPIPELINE"
    buildspec = file("${path.module}/buildspec-backup.yml")
  }
  logs_config {
    cloudwatch_logs {
      group_name = aws_cloudwatch_log_group.backup[0].name
      status     = "ENABLED"
    }
  }
}

resource "aws_codepipeline" "upgrade" {
  name           = var.pipeline_name
  role_arn       = aws_iam_role.pipeline.arn
  pipeline_type  = "V1"
  execution_mode = "SUPERSEDED"
  depends_on     = [aws_iam_role_policy.pipeline]
  lifecycle {
    precondition {
      condition     = !var.enable_delta_stage || var.enable_restore_stage
      error_message = "B05 final reconciliation requires the baseline RestoreIdentity stage to be enabled."
    }
    precondition {
      condition     = !var.enable_cleanup_stage || var.enable_delta_stage
      error_message = "B07 OLD cleanup requires the complete B05 acceptance and V2 write-release stages to be enabled."
    }
    precondition {
      condition     = var.enable_runtime_target_access || !(var.enable_restore_stage || var.enable_delta_stage || var.enable_cleanup_stage)
      error_message = "Restore, B05, and cleanup stages require enable_runtime_target_access=true; bootstrap mode provisions them disabled."
    }
  }
  artifact_store {
    location = aws_s3_bucket.artifacts.bucket
    type     = "S3"
  }
  stage {
    name = "Source"
    action {
      name             = "RISSource"
      category         = "Source"
      owner            = "AWS"
      provider         = "S3"
      version          = "1"
      output_artifacts = ["source"]
      configuration = {
        S3Bucket             = var.source_bucket
        S3ObjectKey          = var.source_object_key
        PollForSourceChanges = "false"
      }
    }
    dynamic "action" {
      for_each = var.enable_backup_stage ? [1] : []
      content {
        name             = "PreExportedSnapshot"
        category         = "Source"
        owner            = "AWS"
        provider         = "S3"
        version          = "1"
        output_artifacts = ["snapshot"]
        configuration = {
          S3Bucket             = var.snapshot_bucket
          S3ObjectKey          = var.snapshot_object_key
          PollForSourceChanges = "false"
        }
      }
    }
  }
  stage {
    name = "ExecutionAuthorization"
    action {
      name     = "AuthorizeThisExactSourceExecution"
      category = "Approval"
      owner    = "AWS"
      provider = "Manual"
      version  = "1"
      configuration = {
        CustomData = "Provisioning safeguard: approve only after verifying the exact RISSource revision equals the externally owner-approved approved_source_commit (${var.approved_source_commit}), and confirming this execution is intentionally authorized. Reject executions caused by initial pipeline creation or any unexpected trigger. This approval authorizes technical preflight/build/plan only; the later exact saved-plan approval remains mandatory, and neither approval authorizes data migration."
      }
    }
  }
  stage {
    name = "Preflight"
    action {
      name             = "ValidatePinnedSource"
      category         = "Build"
      owner            = "AWS"
      provider         = "CodeBuild"
      version          = "1"
      input_artifacts  = ["source"]
      output_artifacts = ["preflight"]
      configuration = {
        ProjectName = aws_codebuild_project.preflight.name
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_backup_stage ? [1] : []
    content {
      name = "Backup"
      action {
        name            = "CreateVersionedBackup"
        category        = "Build"
        owner           = "AWS"
        provider        = "CodeBuild"
        version         = "1"
        input_artifacts = ["source", "snapshot"]
        configuration = {
          ProjectName   = aws_codebuild_project.backup[0].name
          PrimarySource = "source"
        }
      }
    }
  }
  stage {
    name = "CandidateEvidence"
    action {
      name             = "VerifyExactMaysCandidate"
      category         = "Build"
      owner            = "AWS"
      provider         = "CodeBuild"
      version          = "1"
      input_artifacts  = ["source", "preflight"]
      output_artifacts = ["candidate_evidence"]
      configuration = {
        ProjectName   = aws_codebuild_project.upgrade["candidate"].name
        PrimarySource = "source"
      }
    }
  }
  stage {
    name = "BuildPackage"
    action {
      name             = "BuildPinnedModulesAndLambdas"
      category         = "Build"
      owner            = "AWS"
      provider         = "CodeBuild"
      version          = "1"
      input_artifacts  = ["source", "candidate_evidence", "preflight"]
      output_artifacts = ["deployment_package"]
      configuration = {
        ProjectName   = aws_codebuild_project.upgrade["build"].name
        PrimarySource = "source"
      }
    }
  }
  stage {
    name = "Validate"
    action {
      name             = "ValidateBuiltSource"
      category         = "Build"
      owner            = "AWS"
      provider         = "CodeBuild"
      version          = "1"
      input_artifacts  = ["deployment_package"]
      output_artifacts = ["validated_package"]
      configuration = {
        ProjectName = aws_codebuild_project.upgrade["validate"].name
      }
    }
  }
  stage {
    name = "Plan"
    action {
      name             = "CreateGuardedSavedPlan"
      category         = "Build"
      owner            = "AWS"
      provider         = "CodeBuild"
      version          = "1"
      input_artifacts  = ["validated_package"]
      output_artifacts = ["saved_plan"]
      configuration = {
        ProjectName = aws_codebuild_project.upgrade["plan"].name
      }
    }
  }
  stage {
    name = "Approval"
    action {
      name     = "ApproveExactSavedPlan"
      category = "Approval"
      owner    = "AWS"
      provider = "Manual"
      version  = "1"
      configuration = {
        CustomData = "Review the saved plan and manifest SHA-256, source revision, target account/workspace, state lineage/serial, deployment mode, approval reference, and every resource/action. Upgrade mode permits only creates and exact allowlisted in-place Lambda updates; delete, replacement, protected-resource, and unlisted actions must remain absent. Confirm the publisher update's before/after diff and rationale. Approve only this execution and exact saved-plan hash; otherwise reject. This approval does not authorize migration or any other pipeline stage."
      }
    }
  }
  stage {
    name = "Apply"
    action {
      name             = "ApplyApprovedSavedPlanOnce"
      category         = "Build"
      owner            = "AWS"
      provider         = "CodeBuild"
      version          = "1"
      input_artifacts  = ["saved_plan"]
      output_artifacts = ["apply_evidence"]
      configuration = {
        ProjectName = aws_codebuild_project.upgrade["apply"].name
      }
    }
  }
  stage {
    name = "Verify"
    action {
      name             = "VerifyInstallationAndHandoff"
      category         = "Build"
      owner            = "AWS"
      provider         = "CodeBuild"
      version          = "1"
      input_artifacts  = ["apply_evidence"]
      output_artifacts = ["restore_handoff"]
      configuration = {
        ProjectName = aws_codebuild_project.upgrade["verify"].name
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_restore_stage ? [1] : []
    content {
      name = "RestorePreflight"
      action {
        name             = "VerifyBackupAndIdentityReferences"
        category         = "Build"
        owner            = "AWS"
        provider         = "CodeBuild"
        version          = "1"
        input_artifacts  = ["source", "restore_handoff"]
        output_artifacts = ["restore_plan"]
        configuration = {
          ProjectName   = aws_codebuild_project.upgrade["restore_plan"].name
          PrimarySource = "source"
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_restore_stage ? [1] : []
    content {
      name = "RestoreApproval"
      action {
        name     = "ApproveStagingRestore"
        category = "Approval"
        owner    = "AWS"
        provider = "Manual"
        version  = "1"
        configuration = {
          CustomData = "Approve only the exact B02 archive SHA and staging import plan. This does not authorize a productive switch or Cognito mutation. Confirm OLD operating window, mapping, deletion-ledger reconciliation, and target Identity references."
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_restore_stage ? [1] : []
    content {
      name = "RestoreIdentity"
      action {
        name             = "ImportApprovedStagingData"
        category         = "Build"
        owner            = "AWS"
        provider         = "CodeBuild"
        version          = "1"
        input_artifacts  = ["source", "restore_handoff", "restore_plan"]
        output_artifacts = ["restore_result"]
        configuration = {
          ProjectName   = aws_codebuild_project.upgrade["restore_apply"].name
          PrimarySource = "source"
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_delta_stage ? [1] : []
    content {
      name = "DeltaPlan"
      action {
        name             = "ClassifyOldSnapshotChanges"
        category         = "Build"
        owner            = "AWS"
        provider         = "CodeBuild"
        version          = "1"
        input_artifacts  = ["source", "restore_handoff", "restore_result"]
        output_artifacts = ["delta_plan"]
        configuration = {
          ProjectName   = aws_codebuild_project.upgrade["delta"].name
          PrimarySource = "source"
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_delta_stage ? [1] : []
    content {
      name = "DeltaReview"
      action {
        name     = "ApproveDeltaClassificationOnly"
        category = "Approval"
        owner    = "AWS"
        provider = "Manual"
        version  = "1"
        configuration = {
          CustomData = "Review delta-plan.json and version-switch.json, including verified OLD maintenance/drain evidence hash, exact OLD/V2 API URLs, deletion-ledger-backed/unresolved removals, and archive hashes. This approval authorizes no data writes, partner config change, Cognito change, or switch. Unresolved deletions require a stop."
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_delta_stage ? [1] : []
    content {
      name = "FinalReconcilePlan"
      action {
        name             = "PrepareApprovedFinalSnapshotReconciliation"
        category         = "Build"
        owner            = "AWS"
        provider         = "CodeBuild"
        version          = "1"
        input_artifacts  = ["source", "restore_handoff", "restore_result", "delta_plan"]
        output_artifacts = ["final_reconcile_plan"]
        configuration = {
          ProjectName   = aws_codebuild_project.upgrade["reconcile_plan"].name
          PrimarySource = "source"
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_delta_stage ? [1] : []
    content {
      name = "FinalReconcileApproval"
      action {
        name     = "ApproveExactFinalReconcilePlan"
        category = "Approval"
        owner    = "AWS"
        provider = "Manual"
        version  = "1"
        configuration = {
          CustomData = "Review final-reconcile-plan.json hashes/counts, deletion-ledger-backed removals, target identity mode, and proof that V2 maintenance/workers remain paused. Approval authorizes only this exact final archive reconciliation into V2 staging."
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_delta_stage ? [1] : []
    content {
      name = "FinalReconcile"
      action {
        name             = "ApplyApprovedFinalSnapshotReconciliationOnce"
        category         = "Build"
        owner            = "AWS"
        provider         = "CodeBuild"
        version          = "1"
        input_artifacts  = ["source", "restore_handoff", "restore_result", "delta_plan", "final_reconcile_plan"]
        output_artifacts = ["reconcile_result"]
        configuration = {
          ProjectName   = aws_codebuild_project.upgrade["reconcile_apply"].name
          PrimarySource = "source"
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_delta_stage ? [1] : []
    content {
      name = "PartnerSwitch"
      action {
        name     = "PartnerOperatorSwitchesRISAPIBaseURL"
        category = "Approval"
        owner    = "AWS"
        provider = "Manual"
        version  = "1"
        configuration = {
          CustomData = "MANUAL PARTNER SWITCH — set existing RIS_API_BASE_URL exactly as follows. OLD (rollback target): ${var.old_api_base_url} | V2 (new value): ${var.target_v2_api_base_url}. The owner-verified V2 URL must match version-switch.json. Verify partner application configuration before approval. Do not release V2 writes yet."
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_delta_stage ? [1] : []
    content {
      name = "PartnerAcceptanceCheck"
      action {
        name             = "VerifyV2HealthAndReconciliationReceipt"
        category         = "Build"
        owner            = "AWS"
        provider         = "CodeBuild"
        version          = "1"
        input_artifacts  = ["source", "candidate_evidence", "restore_handoff", "delta_plan", "reconcile_result"]
        output_artifacts = ["acceptance_evidence"]
        configuration = {
          ProjectName   = aws_codebuild_project.upgrade["acceptance"].name
          PrimarySource = "source"
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_delta_stage ? [1] : []
    content {
      name = "PartnerAcceptanceApproval"
      action {
        name     = "PartnerOperatorConfirmsEffectiveV2Binding"
        category = "Approval"
        owner    = "AWS"
        provider = "Manual"
        version  = "1"
        configuration = {
          CustomData = "Review acceptance-evidence.json and local-acceptance.json: Mays/XRepo + RIS integration, consent/erasure tests, security/tenant isolation, and partner/CV/document/completed-order read-back groups must all be PASS. These local/synthetic tests are NOT legal/privacy approval. Reconcile this exact scope with docs/privacy/RIS_PRIVACY_DATA_INVENTORY_V1.md and docs/reports/RIS-PRIVACY-R08-GATE-B-ORCH-01-LEGAL-DECISIONS.md; legal bases, retention, full erasure, backup/PITR and third-party transfer decisions remain open unless separately evidenced. Confirm V2 health at ${var.target_v2_api_base_url}, partner-owned RIS_API_BASE_URL binding, unchanged external Identity, and an approved data/transfer scope before approving any live writes. This approval alone does not release V2 writes."
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_delta_stage ? [1] : []
    content {
      name = "V2WriteReleasePlan"
      action {
        name             = "PrepareNarrowTerraformWriteReleasePlan"
        category         = "Build"
        owner            = "AWS"
        provider         = "CodeBuild"
        version          = "1"
        input_artifacts  = ["source", "deployment_package", "restore_handoff", "restore_result", "acceptance_evidence"]
        output_artifacts = ["release_plan"]
        configuration = {
          ProjectName   = aws_codebuild_project.upgrade["release_plan"].name
          PrimarySource = "source"
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_delta_stage ? [1] : []
    content {
      name = "V2WriteReleaseApproval"
      action {
        name     = "ApproveExactNarrowWriteReleasePlan"
        category = "Approval"
        owner    = "AWS"
        provider = "Manual"
        version  = "1"
        configuration = {
          CustomData = "Review release-manifest.json: exact saved-plan SHA, state lineage/serial, and only true→false RIS maintenance/worker flags plus disabled→enabled RIS event mappings. Confirm the required privacy/transfer/legal approval references for the actual live data scope; local B06 tests do not close the open DSGVO master decisions. This is the irreversible boundary: after the durable marker, no simple OLD rollback; separate data reconciliation is required."
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_delta_stage ? [1] : []
    content {
      name = "V2WriteRelease"
      action {
        name             = "ApplyApprovedV2WriteReleaseOnce"
        category         = "Build"
        owner            = "AWS"
        provider         = "CodeBuild"
        version          = "1"
        input_artifacts  = ["source", "release_plan", "acceptance_evidence", "reconcile_result", "restore_result"]
        output_artifacts = ["write_release_evidence"]
        configuration = {
          ProjectName   = aws_codebuild_project.upgrade["release_apply"].name
          PrimarySource = "source"
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_cleanup_stage ? [1] : []
    content {
      name = "RollbackWindowClosure"
      action {
        name     = "OwnerConfirmsRollbackWindowClosed"
        category = "Approval"
        owner    = "AWS"
        provider = "Manual"
        version  = "1"
        configuration = {
          CustomData = "Irreversible OLD cleanup gate. Confirm V2 writes are released and stable, B06 acceptance passed, the documented rollback window has ended, and rollback is explicitly closed. Record the owner change/reference ID and close timestamp in the OLD cleanup SecureString. No cleanup is authorized by this approval alone."
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_cleanup_stage ? [1] : []
    content {
      name = "OldCleanupPlan"
      action {
        name             = "ValidateExactOldDestroyScope"
        category         = "Build"
        owner            = "AWS"
        provider         = "CodeBuild"
        version          = "1"
        input_artifacts  = ["source", "deployment_package", "acceptance_evidence", "write_release_evidence"]
        output_artifacts = ["old_cleanup_plan"]
        configuration = {
          ProjectName   = aws_codebuild_project.upgrade["cleanup_plan"].name
          PrimarySource = "source"
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_cleanup_stage ? [1] : []
    content {
      name = "OldCleanupApproval"
      action {
        name     = "ApproveExactOldDestroyPlan"
        category = "Approval"
        owner    = "AWS"
        provider = "Manual"
        version  = "1"
        configuration = {
          CustomData = "Review old-cleanup-manifest.json: exact OLD account/workspace/state lineage+serial, plan/config SHA, REMOVE addresses, KEEP transfer receipts, B06/V2 write-release digests, closed rollback window, backup retention, and per-resource cost estimates. Reconcile each data disposition with docs/privacy/RIS_PRIVACY_DATA_INVENTORY_V1.md and docs/reports/RIS-PRIVACY-R08-GATE-B-ORCH-01-LEGAL-DECISIONS.md; generic/local test PASS is not a legal hold, retention, backup purge, or erasure clearance. Require explicit legal/owner clearance for each persistent-data resource and applicable third-party transfer. Approve only this exact saved plan. Reject any protected/shared/V2-dependent resource or unresolved privacy scope."
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_cleanup_stage ? [1] : []
    content {
      name = "OldCleanupApply"
      action {
        name             = "ApplyApprovedOldDestroyPlanOnce"
        category         = "Build"
        owner            = "AWS"
        provider         = "CodeBuild"
        version          = "1"
        input_artifacts  = ["source", "old_cleanup_plan", "acceptance_evidence", "write_release_evidence"]
        output_artifacts = ["old_cleanup_apply"]
        configuration = {
          ProjectName   = aws_codebuild_project.upgrade["cleanup_apply"].name
          PrimarySource = "source"
        }
      }
    }
  }
  dynamic "stage" {
    for_each = var.enable_cleanup_stage ? [1] : []
    content {
      name = "OldCleanupVerify"
      action {
        name             = "VerifyOldStateEmptyAndReportKeepCosts"
        category         = "Build"
        owner            = "AWS"
        provider         = "CodeBuild"
        version          = "1"
        input_artifacts  = ["source", "old_cleanup_plan", "old_cleanup_apply"]
        output_artifacts = ["old_cleanup_report"]
        configuration = {
          ProjectName   = aws_codebuild_project.upgrade["cleanup_verify"].name
          PrimarySource = "source"
        }
      }
    }
  }
}
