data "aws_caller_identity" "current" {}

locals {
  artifact_bucket_name = "${var.pipeline_name}-${data.aws_caller_identity.current.account_id}-${var.aws_region}"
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
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.backups.arn
    }
    bucket_key_enabled = true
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
  bucket = "${var.pipeline_name}-backup-${data.aws_caller_identity.current.account_id}-${var.aws_region}"
}

resource "aws_s3_bucket_versioning" "backups" {
  bucket = aws_s3_bucket.backups.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_public_access_block" "backups" {
  bucket                  = aws_s3_bucket.backups.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_policy" "backups_tls" {
  bucket = aws_s3_bucket.backups.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid       = "DenyInsecureTransport"
      Effect    = "Deny"
      Principal = "*"
      Action    = "s3:*"
      Resource  = [aws_s3_bucket.backups.arn, "${aws_s3_bucket.backups.arn}/*"]
      Condition = { Bool = { "aws:SecureTransport" = "false" } }
    }]
  })
}

resource "aws_kms_key" "backups" {
  description             = "Encryption key for RIS upgrade pipeline artifacts and backups"
  deletion_window_in_days = 30
  enable_key_rotation     = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "backups" {
  bucket = aws_s3_bucket.backups.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.backups.arn
    }
    bucket_key_enabled = true
  }
}

resource "aws_iam_role" "pipeline" {
  name = "${var.pipeline_name}-pipeline"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "codepipeline.amazonaws.com" }, Action = "sts:AssumeRole" }]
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
        { Effect = "Allow", Action = ["s3:GetBucketVersioning"], Resource = aws_s3_bucket.artifacts.arn },
        { Effect = "Allow", Action = ["codeconnections:UseConnection"], Resource = var.connection_arn },
        { Effect = "Allow", Action = ["codebuild:StartBuild", "codebuild:BatchGetBuilds"], Resource = aws_codebuild_project.preflight.arn },
        { Effect = "Allow", Action = ["kms:Decrypt", "kms:Encrypt", "kms:GenerateDataKey", "kms:DescribeKey"], Resource = aws_kms_key.backups.arn }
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
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "codebuild.amazonaws.com" }, Action = "sts:AssumeRole" }]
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
      { Effect = "Allow", Action = ["s3:GetBucketVersioning"], Resource = aws_s3_bucket.artifacts.arn },
      { Effect = "Allow", Action = ["kms:Decrypt", "kms:Encrypt", "kms:GenerateDataKey", "kms:DescribeKey"], Resource = aws_kms_key.backups.arn }
    ]
  })
}

resource "aws_iam_role" "backup_build" {
  name = "${var.pipeline_name}-backup-build"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "codebuild.amazonaws.com" }, Action = "sts:AssumeRole" }]
  })
}

resource "aws_iam_role_policy" "backup_build" {
  name = "${var.pipeline_name}-backup-build"
  role = aws_iam_role.backup_build.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents"], Resource = "${aws_cloudwatch_log_group.backup.arn}:log-stream:*" },
      { Effect = "Allow", Action = ["s3:GetObject", "s3:GetObjectVersion"], Resource = "${aws_s3_bucket.artifacts.arn}/*" },
      { Effect = "Allow", Action = ["s3:GetBucketVersioning"], Resource = aws_s3_bucket.artifacts.arn },
      { Effect = "Allow", Action = ["s3:PutObject", "s3:AbortMultipartUpload"], Resource = "${aws_s3_bucket.backups.arn}/b02/*" },
      { Effect = "Allow", Action = ["kms:Decrypt", "kms:Encrypt", "kms:GenerateDataKey", "kms:DescribeKey"], Resource = aws_kms_key.backups.arn }
    ]
  })
}

resource "aws_cloudwatch_log_group" "preflight" {
  name              = "/aws/codebuild/${var.pipeline_name}-preflight"
  retention_in_days = 14
}

resource "aws_cloudwatch_log_group" "backup" {
  name              = "/aws/codebuild/${var.pipeline_name}-backup"
  retention_in_days = 14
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
  }
  source {
    type      = "CODEPIPELINE"
    buildspec = "upgrade/pipeline/buildspec.yml"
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
  service_role  = aws_iam_role.backup_build.arn
  build_timeout = 60
  artifacts { type = "NO_ARTIFACTS" }
  environment {
    compute_type                = "BUILD_GENERAL1_SMALL"
    image                       = "aws/codebuild/standard:7.0"
    type                        = "LINUX_CONTAINER"
    image_pull_credentials_type = "CODEBUILD"
    environment_variable {
      name  = "RIS_BACKUP_BUCKET"
      value = aws_s3_bucket.backups.bucket
    }
    environment_variable {
      name  = "RIS_BACKUP_KMS_KEY_ARN"
      value = aws_kms_key.backups.arn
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
    buildspec = "upgrade/pipeline/buildspec-backup.yml"
  }
  logs_config {
    cloudwatch_logs {
      group_name = aws_cloudwatch_log_group.backup.name
      status     = "ENABLED"
    }
  }
}

resource "aws_codepipeline" "upgrade" {
  name     = var.pipeline_name
  role_arn = aws_iam_role.pipeline.arn
  artifact_store {
    location = aws_s3_bucket.artifacts.bucket
    type     = "S3"
    encryption_key {
      id   = aws_kms_key.backups.arn
      type = "KMS"
    }
  }
  stage {
    name = "Source"
    action {
      name             = "RISSource"
      category         = "Source"
      owner            = "AWS"
      provider         = "CodeStarSourceConnection"
      version          = "1"
      output_artifacts = ["source"]
      configuration = {
        ConnectionArn        = var.connection_arn
        FullRepositoryId     = "${var.github_owner}/${var.github_repo}"
        BranchName           = var.source_branch
        DetectChanges        = "false"
        OutputArtifactFormat = "CODE_ZIP"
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
}
