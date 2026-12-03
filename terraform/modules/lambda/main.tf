# Lambda Module - Ground Zero Agent Runtime

locals {
  lambda_name = "${var.project_name}-${var.environment}-agent"
}

data "aws_caller_identity" "lambda_policy" {}
data "aws_partition" "lambda_policy" {}

resource "aws_iam_role" "lambda_execution" {
  name = local.lambda_name

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      },
      {
        # Permit only this role to self-assume with the two verified owner tags.
        Action = ["sts:AssumeRole", "sts:TagSession"]
        Effect = "Allow"
        Principal = {
          AWS = "arn:${data.aws_partition.lambda_policy.partition}:iam::${data.aws_caller_identity.lambda_policy.account_id}:root"
        }
        Condition = {
          ArnEquals = {
            "aws:PrincipalArn" = "arn:${data.aws_partition.lambda_policy.partition}:iam::${data.aws_caller_identity.lambda_policy.account_id}:role/${local.lambda_name}"
          }
          "ForAllValues:StringEquals" = {
            "aws:TagKeys" = ["tenant_id", "user_id"]
          }
          StringLike = {
            "aws:RequestTag/tenant_id" = "?*"
            "aws:RequestTag/user_id"   = "?*"
          }
          Null = {
            "aws:TagKeys"              = "false"
            "aws:RequestTag/tenant_id" = "false"
            "aws:RequestTag/user_id"   = "false"
          }
        }
      }
    ]
  })

  tags = merge({ "Project" = var.project_name }, var.tags)
}

resource "aws_iam_role_policy" "lambda_dynamodb_platform" {
  name = "${var.project_name}-${var.environment}-lambda-dynamodb-platform"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:Query",
          "dynamodb:BatchGetItem",
          "dynamodb:PutItem",
          "dynamodb:UpdateItem"
        ]
        Resource = [
          var.user_profile_table_arn,
          "${var.user_profile_table_arn}/index/*"
        ]
      },
      {
        # UserProfile DELETE and guarded mutations. TransactWriteItems is
        # scoped to this table; the partner-profile guard table is authorized
        # by its separate existing policy below.
        Effect = "Allow"
        Action = [
          "dynamodb:DeleteItem",
          "dynamodb:TransactWriteItems"
        ]
        Resource = [var.user_profile_table_arn]
      },
      {
        # Gate P18: der produktive Catalog-Pfad liest per Scan
        # (catalog_adapter.py scan_all_agent_ids/get_all_agents und
        # handler._get_agent_catalog). Ohne Scan degradierte GET /agents
        # still auf 200 mit leerer Liste (AccessDeniedException).
        # Scan trifft nur den Basis-Tabellen-ARN -> keine Index-ARNs noetig.
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:Query",
          "dynamodb:BatchGetItem",
          "dynamodb:Scan"
        ]
        Resource = [
          var.agent_catalog_table_arn,
          "${var.agent_catalog_table_arn}/index/*"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:Query",
          "dynamodb:BatchGetItem"
        ]
        Resource = [
          var.entitlements_table_arn,
          "${var.entitlements_table_arn}/index/*"
        ]
      }
    ]
  })
}

# P23-01: entitlements become writable, and only for the operations the
# Product Admin grant actually reaches.
#
# Belegt durch Code -> Route -> Handler -> Domain Store (Auftrag §12):
#   POST /v1/offers/{id}/grant
#     -> _handle_offer_grant -> offers.grant_offer
#     -> DynamoDBEntitlementStore.put_entitlements_batch
#        -> transact_write_items        (atomic all-or-nothing grant)
#     -> find_by_user  -> query (gsi-user)     [already allowed]
#     -> find_by_key   -> scan (idempotency)   [NOT yet allowed]
#     -> get_entitlement -> get_item            [already allowed]
#   POST /v1/offers/{id}/withdraw
#     -> withdraw_entitlement -> delete_item    [NOT yet allowed]
#
# So exactly three additions are justified: TransactWriteItems (grant),
# Scan (grant idempotency lookup) and DeleteItem (withdraw). No dynamodb:*,
# no extra tables, no unused writes. This stays product authorization only:
# `admins` is a Cognito group and confers no AWS rights.
resource "aws_iam_role_policy" "lambda_dynamodb_entitlements_admin" {
  name = "${var.project_name}-${var.environment}-lambda-dynamodb-entitlements-admin"
  role = aws_iam_role.lambda_execution.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "dynamodb:TransactWriteItems",
          "dynamodb:PutItem",
          "dynamodb:Scan",
          "dynamodb:DeleteItem"
        ]
        Resource = [
          var.entitlements_table_arn
        ]
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_dynamodb_work" {
  name = "${var.project_name}-${var.environment}-lambda-dynamodb-work"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "dynamodb:PutItem",
          "dynamodb:TransactWriteItems",
          "dynamodb:ConditionCheckItem",
          "dynamodb:GetItem",
          "dynamodb:UpdateItem",
          "dynamodb:Query",
          "dynamodb:DeleteItem",
          "dynamodb:BatchGetItem"
        ]
        Resource = [
          var.dynamodb_table_arn,
          "${var.dynamodb_table_arn}/index/*"
        ]
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_sqs_send" {
  name = "${var.project_name}-${var.environment}-lambda-sqs-send"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "sqs:SendMessage",
          "sqs:ReceiveMessage",
          "sqs:DeleteMessage",
          "sqs:GetQueueAttributes"
        ]
        Resource = [
          var.sqs_queue_arn
        ]
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_s3" {
  name = "${var.project_name}-${var.environment}-lambda-s3"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject"
        ]
        Resource = [
          "${var.s3_bucket_arn}/*"
        ]
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_dynamodb_jobsearch" {
  name = "${var.project_name}-${var.environment}-lambda-dynamodb-jobsearch"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "dynamodb:PutItem",
          "dynamodb:GetItem",
          "dynamodb:Query",
          "dynamodb:DeleteItem"
        ]
        Resource = [
          var.jobsearch_table_arn,
          "${var.jobsearch_table_arn}/index/*"
        ]
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_dynamodb_partner_profiles" {
  name = "${var.project_name}-${var.environment}-lambda-dynamodb-partner-profiles"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "dynamodb:PutItem",
          "dynamodb:GetItem",
          "dynamodb:Query",
          "dynamodb:DeleteItem",
          "dynamodb:UpdateItem",
          "dynamodb:TransactWriteItems"
        ]
        Resource = [
          var.partner_profiles_table_arn,
          "${var.partner_profiles_table_arn}/index/*"
        ]
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_dynamodb_applications" {
  name = "${var.project_name}-${var.environment}-lambda-dynamodb-applications"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Action = [
        "dynamodb:PutItem",
        "dynamodb:GetItem",
        "dynamodb:Query",
        "dynamodb:DeleteItem",
        "dynamodb:TransactWriteItems"
      ]
      Resource = [var.applications_table_arn, var.applications_gsi_owner_arn]
    }]
  })
}

resource "aws_iam_role_policy" "lambda_consents" {
  name = "${var.project_name}-${var.environment}-lambda-dynamodb-consents"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Action = [
        "dynamodb:GetItem",
        "dynamodb:PutItem",
        "dynamodb:Query",
        "dynamodb:TransactWriteItems"
      ]
      Resource = [var.consents_table_arn]
    }]
  })
}

resource "aws_iam_role_policy" "lambda_cursor_secret" {
  count = var.applications_cursor_secret_arn != "" ? 1 : 0
  name  = "${var.project_name}-${var.environment}-lambda-cursor-secret"
  role  = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["secretsmanager:GetSecretValue"]
      Resource = [var.applications_cursor_secret_arn]
    }]
  })
}

resource "aws_iam_role_policy" "lambda_order_result_send" {
  # Legacy address retained so the live policy is not replaced. The new
  # order_result_transport policy covers the same grant during migration.
  count = var.order_result_queue_arn != "" ? 1 : 0
  name  = "${var.project_name}-${var.environment}-lambda-order-result-send"
  role  = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["sqs:SendMessage"]
      Resource = [var.order_result_queue_arn]
    }]
  })
}

resource "aws_iam_role_policy" "lambda_order_result_secret" {
  count = var.order_result_secret_arn != "" ? 1 : 0
  name  = "${var.project_name}-${var.environment}-lambda-order-result-secret"
  role  = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["secretsmanager:GetSecretValue"]
      Resource = [var.order_result_secret_arn]
    }]
  })
}

resource "aws_iam_role_policy" "lambda_privacy_receipts" {
  name = "${var.project_name}-${var.environment}-lambda-dynamodb-privacy-receipts"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "dynamodb:PutItem",
          "dynamodb:GetItem",
          "dynamodb:Query"
        ]
        Resource = [
          var.privacy_receipts_table_arn,
          "${var.privacy_receipts_table_arn}/index/*"
        ]
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_erasure_operations" {
  name = "${var.project_name}-${var.environment}-lambda-erasure-operations"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        # C0B uses point reads, conditional PutItem and TransactWriteItems
        # for idempotent creation and versioned checkpoints. No Scan/Delete
        # path is part of the repository contract.
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:PutItem",
          "dynamodb:TransactWriteItems"
        ]
        Resource = [var.erasure_operations_table_arn]
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_s3_erasure_phases" {
  name = "${var.project_name}-${var.environment}-lambda-s3-erasure-phases"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        # C0F reads and atomically advances the fenced phase ledger.
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:TransactWriteItems",
          "dynamodb:PutItem",
          "dynamodb:DeleteItem"
        ]
        Resource = [var.s3_erasure_phases_table_arn]
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_upload_ticket_ledger" {
  name = "${var.project_name}-${var.environment}-lambda-upload-ticket-ledger"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        # Ticket reads, bounded strongly consistent owner scans, registration,
        # and transitions use this ledger. Freeze ConditionChecks target the
        # separately authorized partner-profile guard table.
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:Scan",
          "dynamodb:TransactWriteItems"
        ]
        Resource = [var.upload_ticket_ledger_table_arn]
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_deletion_ledger" {
  name = "${var.project_name}-${var.environment}-lambda-deletion-ledger"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Action = ["dynamodb:GetItem", "dynamodb:PutItem", "dynamodb:Query"]
      Resource = [
        var.deletion_ledger_table_arn,
        "${var.deletion_ledger_table_arn}/index/*"
      ]
    }]
  })
}

resource "aws_iam_role_policy" "lambda_upload_cutover" {
  name = "${var.project_name}-${var.environment}-lambda-upload-cutover"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        # Cutover evidence is one versioned item written conditionally and
        # read back consistently; there is no scan or delete operation.
        Effect   = "Allow"
        Action   = ["dynamodb:GetItem", "dynamodb:PutItem"]
        Resource = [var.upload_cutover_table_arn]
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_documents" {
  name = "${var.project_name}-${var.environment}-lambda-documents"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:PutObject",
          "s3:GetObject",
          "s3:DeleteObject",
          "s3:AbortMultipartUpload",
          "s3:ListMultipartUploadParts"
        ]
        Resource = [
          "${var.documents_bucket_arn}/tenant/*"
        ]
      },
      {
        # ListBucket is used by the legacy document deletion path only.
        Effect   = "Allow"
        Action   = ["s3:ListBucket"]
        Resource = [var.documents_bucket_arn]
      },
      {
        Effect   = "Allow"
        Action   = ["s3:ListBucketMultipartUploads"]
        Resource = [var.documents_bucket_arn]
        Condition = {
          StringLike = {
            "s3:prefix" = ["tenant/*/users/*/documents/*"]
          }
        }
      },
      {
        # Version listing is granted only to the tagged self-assumed session.
        # Exact prefix is matched against the same owner principal tags.
        Effect   = "Allow"
        Action   = ["s3:ListBucketVersions"]
        Resource = [var.documents_bucket_arn]
        Condition = {
          StringEquals = {
            "s3:prefix" = "tenant/$${aws:PrincipalTag/tenant_id}/users/$${aws:PrincipalTag/user_id}/documents/"
          }
          Null = { "s3:prefix" = "false" }
        }
      },
      {
        Effect   = "Allow"
        Action   = ["s3:DeleteObjectVersion"]
        Resource = ["${var.documents_bucket_arn}/tenant/$${aws:PrincipalTag/tenant_id}/users/$${aws:PrincipalTag/user_id}/documents/*"]
      },
      {
        # The base execution session can assume only this same role and only
        # with tenant_id/user_id tags. These permissions do not grant S3
        # version access to the untagged execution session.
        Effect   = "Allow"
        Action   = ["sts:AssumeRole", "sts:TagSession"]
        Resource = ["arn:${data.aws_partition.lambda_policy.partition}:iam::${data.aws_caller_identity.lambda_policy.account_id}:role/${local.lambda_name}"]
        Condition = {
          "ForAllValues:StringEquals" = {
            "aws:TagKeys" = ["tenant_id", "user_id"]
          }
          StringLike = {
            "aws:RequestTag/tenant_id" = "?*"
            "aws:RequestTag/user_id"   = "?*"
          }
          Null = {
            "aws:TagKeys"              = "false"
            "aws:RequestTag/tenant_id" = "false"
            "aws:RequestTag/user_id"   = "false"
          }
        }
      }
    ]
  })
}

# P18: platform product tables (APIProfile/Offer/Credential, P10/P11/P09
# domains). Least privilege per ACTUAL code use (adapters):
# api-profiles: GetItem (get), Query (list_by_owner via gsi-owner),
#   PutItem (create/conditional + full update).
# offers: GetItem (get), Scan (list_offers), PutItem (create/update).
# credentials: GetItem (get), Query (get_by_digest via gsi-digest),
#   PutItem (issue/rotate), UpdateItem (status/mark_used), Scan
#   (management list/find_by_key — rare admin/support reads).
# NO DeleteItem (no delete path: REVOKED persists for audit),
# NO Batch*, NO Transact* (grant writes target the EXISTING
# entitlements table — separate follow-up, NOT this gate),
# NO dynamodb:*, scoped to the three table ARNs + their indexes.
resource "aws_iam_role_policy" "lambda_dynamodb_product" {
  name = "${var.project_name}-${var.environment}-lambda-dynamodb-product"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:Query",
          "dynamodb:PutItem",
          "dynamodb:UpdateItem"
        ]
        Resource = [
          var.api_profiles_table_arn,
          "${var.api_profiles_table_arn}/index/*"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:Scan",
          "dynamodb:PutItem",
          "dynamodb:UpdateItem"
        ]
        Resource = [
          var.offers_table_arn
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:Query",
          "dynamodb:Scan",
          "dynamodb:PutItem",
          "dynamodb:UpdateItem"
        ]
        Resource = [
          var.credentials_table_arn,
          "${var.credentials_table_arn}/index/*"
        ]
      }
    ]
  })
}

# Partner Application Registry — RUNTIME ROLE, READ ONLY.
#
# The runtime execution path (lambda/handler.py _partner_execute_agent and
# _machine_execute_agent) calls resolve_partner_application ONLY. That function
# performs two DynamoDB operations:
#   1. Query on the gsi-client index  -> LOCATES the application
#   2. GetItem on the base table      -> AUTHORITATIVE read
# The second read is mandatory, not an optimisation: GSI queries support
# eventual consistency only, so a strongly consistent base-table read is the
# only way to make partner deactivation take effect immediately instead of
# lagging on the authorization hot path.
#
# It deliberately does NOT receive create/deactivate/list permissions:
#   - create_partner_application needs dynamodb:TransactWriteItems
#   - deactivate_partner_application needs dynamodb:UpdateItem
#   - list_partner_applications needs dynamodb:Scan
# Those are ADMINISTRATIVE operations driven by tools/ris_admin/cli.py and run
# under an operator IAM identity, never under the public-facing API Lambda.
#
# DynamoDB does not accept a table ARN for index access, so gsi-client is
# granted on its own ARN; GetItem is granted on the table ARN.
resource "aws_iam_role_policy" "lambda_dynamodb_partner_registry" {
  name = "${var.project_name}-${var.environment}-lambda-dynamodb-partner-registry"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "dynamodb:Query"
        ]
        Resource = [
          var.partner_applications_gsi_client_arn
        ]
      },
      {
        # Authoritative re-read of the application row. Read-only.
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem"
        ]
        Resource = [
          var.partner_applications_table_arn
        ]
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_logs" {
  name = "${var.project_name}-${var.environment}-lambda-logs"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:*:*:*"
      }
    ]
  })
}

resource "aws_iam_role_policy" "order_result_transport" {
  count = var.order_result_queue_arn != "" && var.order_result_secret_arn != "" ? 1 : 0

  name = "${local.lambda_name}-order-result"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "SendOrderResult"
        Effect   = "Allow"
        Action   = ["sqs:SendMessage"]
        Resource = var.order_result_queue_arn
      },
      {
        Sid      = "ReadOrderResultSecret"
        Effect   = "Allow"
        Action   = ["secretsmanager:GetSecretValue"]
        Resource = var.order_result_secret_arn
      },
    ]
  })
}

resource "aws_lambda_function" "agent" {
  function_name = local.lambda_name
  role          = aws_iam_role.lambda_execution.arn
  handler       = var.lambda_config.handler
  runtime       = var.lambda_config.runtime
  timeout = (var.timeout_seconds != null
    ? var.timeout_seconds
  : var.lambda_config.timeout)
  memory_size = var.lambda_config.memory_size

  filename         = var.lambda_config.filename
  source_code_hash = filebase64sha256(var.lambda_config.filename)

  environment {
    variables = merge({
      WORK_ITEMS_TABLE      = var.dynamodb_table_name
      USER_PROFILE_TABLE    = var.user_profile_table_name
      AGENT_CATALOG_TABLE   = var.agent_catalog_table_name
      ENTITLEMENTS_TABLE    = var.entitlements_table_name
      WORK_QUEUE_URL        = var.work_queue_url
      JOBSEARCH_TABLE       = var.jobsearch_table_name
      PARTNER_PROFILE_TABLE = var.partner_profiles_table_name
      APPLICATIONS_TABLE    = var.applications_table_name
      # ARN only. Empty means no secret is provisioned and pagination
      # fails closed instead of falling back to a static key.
      RIS_CURSOR_SECRET_ARN = var.applications_cursor_secret_arn
      # Orders result transport (Transport V1). Empty => forwarder skips
      # fail-closed. ARNs only; the HMAC value is fetched at runtime.
      DOCUMENTS_BUCKET      = var.documents_bucket_name
      OWNER_SCOPED_ROLE_ARN = aws_iam_role.lambda_execution.arn
      API_PROFILES_TABLE    = var.api_profiles_table_name
      OFFERS_TABLE          = var.offers_table_name
      CREDENTIALS_TABLE     = var.credentials_table_name
      # Partner Application Registry. Read by resolve_partner_application on
      # every authorized partner/M2M execution. Absent -> registry returns
      # None -> both partner routes fail closed with 403.
      RIS_PARTNER_APPLICATIONS_TABLE = var.partner_applications_table_name
      PRIVACY_RECEIPTS_TABLE         = var.privacy_receipts_table_name
      # R08-A1: durable journal is provisioned but writes stay fail-closed
      # until the retention/legal policy and R08-A2 integration are approved.
      # Contract spelling is kept visible for static policy checks; this must
      # remain false until R08-A2 retention/legal approval.
      # PRIVACY_RECEIPT_JOURNAL_ENABLED = "false"
      PRIVACY_RECEIPT_JOURNAL_ENABLED      = "false"
      ERASURE_OPERATION_TABLE              = var.erasure_operations_table_name
      ERASURE_OPERATION_REPOSITORY_ENABLED = tostring(var.erasure_operation_repository_enabled)
      ERASURE_S3_PHASE_TABLE               = var.s3_erasure_phases_table_name
      ERASURE_S3_PHASE_REPOSITORY_ENABLED  = tostring(var.erasure_s3_phase_repository_enabled)
      ERASURE_S3_EXECUTION_ENABLED         = tostring(var.erasure_s3_execution_enabled)
      ERASURE_S3_QUIESCENCE_ENABLED        = tostring(var.erasure_s3_quiescence_enabled)
      ERASURE_WRITE_FREEZE_ENABLED         = tostring(var.erasure_write_freeze_enabled)
      # Application deletion stays disconnected until the data-protection
      # decision (RG-09) explicitly enables it.
      ERASURE_APPLICATIONS_ENABLED         = "false"
      ERASURE_UPLOAD_TICKET_LEDGER_ENABLED = tostring(var.erasure_upload_ticket_ledger_enabled)
      ERASURE_UPLOAD_CUTOVER_ENABLED       = tostring(var.erasure_upload_cutover_enabled)
      UPLOAD_TICKET_LEDGER_TABLE           = var.upload_ticket_ledger_table_name
      UPLOAD_CUTOVER_TABLE                 = var.upload_cutover_table_name
      UPLOAD_CUTOVER_ID                    = var.upload_cutover_id
      DELETION_LEDGER_ENABLED              = "false"
      # New partner/personal routes stay closed until the data-protection
      # decision is signed off; deploying infrastructure is not approval.
      PARTNER_SURFACE_ENABLED                 = var.partner_surface_enabled ? "true" : "false"
      CONSENTS_TABLE                          = var.consents_table_name
      APPLICATION_CONSENT_ENFORCED            = var.application_consent_enforced ? "true" : "false"
      CV_STORAGE_CONSENT_ENFORCED             = var.cv_storage_consent_enforced ? "true" : "false"
      SEARCH_PROFILE_STORAGE_CONSENT_ENFORCED = var.search_profile_storage_consent_enforced ? "true" : "false"
      CONSENT_NOTICE_STATE_ENFORCED           = var.consent_notice_state_enforced ? "true" : "false"
      DELETION_LEDGER_TABLE                   = var.deletion_ledger_table_name
      LOG_LEVEL                               = var.log_level
      # Project-owned Orders facade + ATS endpoint for the domain agent.
      ORDERS_BASE_URL  = var.orders_base_url
      ATS_API_BASE_URL = var.ats_api_base_url
      },
      var.order_result_queue_url != "" ? {
        ORDER_RESULT_QUEUE_URL = var.order_result_queue_url
      } : {},
      var.order_result_secret_arn != "" ? {
        ORDER_RESULT_SECRET_ARN = var.order_result_secret_arn
      } : {},
      var.analysis_function_name != "" ? {
        ANALYSIS_FUNCTION_NAME          = var.analysis_function_name
        ANALYSIS_REMOTE_TIMEOUT_SECONDS = tostring(var.analysis_remote_timeout_seconds)
      } : {},
    )
  }

  depends_on = [
    aws_iam_role_policy.lambda_dynamodb_platform,
    aws_iam_role_policy.lambda_dynamodb_work,
    aws_iam_role_policy.lambda_dynamodb_jobsearch,
    aws_iam_role_policy.lambda_dynamodb_partner_profiles,
    aws_iam_role_policy.lambda_privacy_receipts,
    aws_iam_role_policy.lambda_erasure_operations,
    aws_iam_role_policy.lambda_s3_erasure_phases,
    aws_iam_role_policy.lambda_upload_ticket_ledger,
    aws_iam_role_policy.lambda_upload_cutover,
    aws_iam_role_policy.lambda_deletion_ledger,
    aws_iam_role_policy.lambda_dynamodb_product,
    aws_iam_role_policy.lambda_dynamodb_partner_registry,
    aws_iam_role_policy.lambda_dynamodb_applications,
    aws_iam_role_policy.lambda_cursor_secret,
    aws_iam_role_policy.lambda_consents,
    aws_iam_role_policy.lambda_documents,
    aws_iam_role_policy.lambda_s3,
    aws_iam_role_policy.lambda_logs,
    aws_cloudwatch_log_group.lambda_logs
  ]

  tags = merge({ "Project" = var.project_name }, var.tags)
}

resource "aws_cloudwatch_log_group" "lambda_logs" {
  name              = "/aws/lambda/${local.lambda_name}"
  retention_in_days = var.lambda_config.log_retention_days

  tags = merge({ "Project" = var.project_name }, var.tags)
}

resource "aws_lambda_event_source_mapping" "sqs_mapping" {
  event_source_arn = var.sqs_queue_arn
  function_name    = aws_lambda_function.agent.arn
  batch_size       = 5
}

output "function_name" {
  value = aws_lambda_function.agent.function_name
}

output "function_arn" {
  value = aws_lambda_function.agent.arn
}

output "invoke_arn" {
  value = aws_lambda_function.agent.invoke_arn
}

output "lambda_role_arn" {
  value = aws_iam_role.lambda_execution.arn
}
