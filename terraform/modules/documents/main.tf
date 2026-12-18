# Documents Module — privater Dokumenten-Storage (Gate 14).

# Muster: Root-Data-Bucket (Versioning + PAB + SSE), als eigenes Modul mit
# project_name-Namen (Isolation). KEINE Bucket-Policy (default-privat + PAB
# genuegt; kein CloudTrail-/Cross-Account-Zugriff noetig). KEIN Lifecycle
# (Versionen bleiben bis Delete-Regelung in separatem Backup-Gate).
# Key-Schema (Code): tenant/{tenantId}/users/{userId}/documents/{docId}
# (kein PII im Key; Tenant strukturell).

resource "aws_s3_bucket" "documents" {
  bucket = "${var.project_name}-${var.environment}-documents"

  tags = merge({ "Project" = var.project_name }, var.tags)
}

resource "aws_s3_bucket_versioning" "documents" {
  bucket = aws_s3_bucket.documents.id
  versioning_configuration {
    status = "Enabled"
  }
}

# Safety-net cleanup for abandoned sessions. This is not used as quiescence
# evidence: runtime reconciliation explicitly aborts and re-lists each ticket's
# multipart upload before S3 inventory.
resource "aws_s3_bucket_lifecycle_configuration" "documents" {
  bucket = aws_s3_bucket.documents.id

  rule {
    id     = "abort-incomplete-document-multipart-uploads"
    status = "Enabled"

    filter {}

    abort_incomplete_multipart_upload {
      days_after_initiation = 1
    }
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "documents" {
  bucket = aws_s3_bucket.documents.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_public_access_block" "documents" {
  bucket                  = aws_s3_bucket.documents.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Browser uploads use short-lived presigned PUT URLs. The bucket stays private;
# CORS only lets the approved Jobsearch origin perform the signed request.
# An empty project-specific list has no usable browser origin; the reserved
# .invalid domain keeps S3's required CORS rule valid without granting access.
resource "aws_s3_bucket_cors_configuration" "documents" {
  bucket = aws_s3_bucket.documents.id

  cors_rule {
    allowed_origins = length(var.browser_allowed_origins) > 0 ? var.browser_allowed_origins : ["https://invalid.invalid"]
    allowed_methods = ["PUT", "GET", "HEAD"]
    allowed_headers = ["*"]
    expose_headers  = ["ETag"]
    max_age_seconds = 900
  }
}
