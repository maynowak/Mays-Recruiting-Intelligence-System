# L07 / W01 — Dispatch ingress Lambda (module gate keeps it default-off).
# Handler lives in the existing agent bundle: dispatch_ingress.handler.

variable "lambda_zip_path" {
  description = "Path to the agent bundle (contains dispatch_ingress.py)."
  type        = string
  default     = ""
}

variable "lambda_runtime" {
  type    = string
  default = "python3.14"
}

variable "work_items_table_name" {
  type = string
}

variable "work_items_table_arn" {
  type = string
}

variable "api_profiles_table_name" {
  type = string
}

variable "api_profiles_table_arn" {
  type = string
}

variable "entitlements_table_name" {
  type = string
}

variable "entitlements_table_arn" {
  type = string
}

variable "dispatch_batch_size" {
  type    = number
  default = 5
}

variable "dispatch_batch_window_seconds" {
  type    = number
  default = 0
}

variable "timeout_seconds" {
  description = "Execution timeout for the inline dispatch ingress (ATS headroom)."
  type        = number
  default     = 60
}

variable "upgrade_maintenance_mode" {
  description = "Block dispatch admission and pause dispatch SQS polling during a controlled migration window."
  type        = bool
  default     = false
}

variable "upgrade_workers_paused" {
  description = "Pause dispatch SQS polling after the maintenance-mode drain has completed."
  type        = bool
  default     = false
}

variable "ats_api_base_url" {
  description = "ATS analysis endpoint used by the inline ATS agent."
  type        = string
  default     = "https://mays-jobsearch.vercel.app"
}

variable "result_transport_enabled" {
  description = "Deprecated compatibility flag; result wiring is driven by the order_result_* values."
  type        = bool
  default     = false
}

variable "analysis_function_name" {
  description = "Dedicated analysis Lambda invoked through the Agent Body remote handler; empty disables remote execution."
  type        = string
  default     = ""
}

variable "analysis_remote_timeout_seconds" {
  type    = number
  default = 45
}

variable "work_queue_url" {
  description = "Existing shared RIS work queue; ORDER_DISPATCH persists then enqueues here."
  type        = string
}

variable "work_queue_arn" {
  description = "ARN of the existing shared RIS work queue (send permission only)."
  type        = string
}

locals {
  ingress_name = "${var.project_name}-${var.environment}-agent-dispatch-ingress"
}

resource "aws_cloudwatch_log_group" "dispatch_ingress" {
  name              = "/aws/lambda/${local.ingress_name}"
  retention_in_days = 14
  tags              = merge({ "Project" = var.project_name }, var.tags)
}

resource "aws_iam_role" "dispatch_ingress" {
  name = local.ingress_name

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })

  tags = merge({ "Project" = var.project_name }, var.tags)
}

resource "aws_iam_role_policy" "dispatch_ingress" {
  name = "${local.ingress_name}-policy"
  role = aws_iam_role.dispatch_ingress.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "Logs"
        Effect   = "Allow"
        Action   = ["logs:CreateLogStream", "logs:PutLogEvents"]
        Resource = "${aws_cloudwatch_log_group.dispatch_ingress.arn}:*"
      },
      {
        Sid      = "ReadProfiles"
        Effect   = "Allow"
        Action   = ["dynamodb:GetItem"]
        Resource = var.api_profiles_table_arn
      },
      {
        Sid    = "WorkItems"
        Effect = "Allow"
        Action = ["dynamodb:GetItem", "dynamodb:PutItem",
          "dynamodb:UpdateItem", "dynamodb:Query",
        "dynamodb:ConditionCheckItem"]
        Resource = [
          var.work_items_table_arn,
          "${var.work_items_table_arn}/index/*",
        ]
      },
      {
        Sid    = "Entitlements"
        Effect = "Allow"
        Action = ["dynamodb:GetItem", "dynamodb:Query"]
        Resource = [
          var.entitlements_table_arn,
          "${var.entitlements_table_arn}/index/*",
        ]
      },
      {
        Sid    = "ConsumeDispatchQueue"
        Effect = "Allow"
        Action = ["sqs:ReceiveMessage", "sqs:DeleteMessage",
        "sqs:GetQueueAttributes"]
        Resource = aws_sqs_queue.dispatch.arn
      },
      {
        Sid      = "SendToWorkQueue"
        Effect   = "Allow"
        Action   = ["sqs:SendMessage"]
        Resource = var.work_queue_arn
      },
    ]
  })
}

resource "aws_iam_role_policy" "dispatch_result_send" {
  count = var.result_transport_enabled ? 1 : 0
  name  = "${local.ingress_name}-result-send"
  role  = aws_iam_role.dispatch_ingress.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["sqs:SendMessage"]
      Resource = [var.order_result_queue_arn]
    }]
  })
}

resource "aws_iam_role_policy" "dispatch_result_secret" {
  count = var.result_transport_enabled ? 1 : 0
  name  = "${local.ingress_name}-result-secret"
  role  = aws_iam_role.dispatch_ingress.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["secretsmanager:GetSecretValue"]
      Resource = [var.order_result_secret_arn]
    }]
  })
}

resource "aws_lambda_function" "dispatch_ingress" {
  function_name = local.ingress_name
  role          = aws_iam_role.dispatch_ingress.arn
  handler       = "dispatch_ingress.handler"
  runtime       = var.lambda_runtime
  filename      = var.lambda_zip_path

  source_code_hash = (
    var.lambda_zip_path != "" ? filebase64sha256(var.lambda_zip_path) : null
  )

  timeout     = var.timeout_seconds
  memory_size = 256

  environment {
    variables = merge({
      WORK_ITEMS_TABLE             = var.work_items_table_name
      API_PROFILES_TABLE           = var.api_profiles_table_name
      ENTITLEMENTS_TABLE           = var.entitlements_table_name
      DISPATCH_QUEUE_ARN           = aws_sqs_queue.dispatch.arn
      ATS_API_BASE_URL             = var.ats_api_base_url
      WORK_QUEUE_URL               = var.work_queue_url
      RIS_UPGRADE_MAINTENANCE_MODE = tostring(var.upgrade_maintenance_mode)
      RIS_UPGRADE_WORKERS_PAUSED   = tostring(var.upgrade_workers_paused)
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
    aws_cloudwatch_log_group.dispatch_ingress,
    aws_iam_role_policy.dispatch_result_send,
    aws_iam_role_policy.dispatch_result_secret,
  ]
  tags = merge({ "Project" = var.project_name }, var.tags)
}

resource "aws_lambda_event_source_mapping" "dispatch" {
  event_source_arn                   = aws_sqs_queue.dispatch.arn
  function_name                      = aws_lambda_function.dispatch_ingress.arn
  batch_size                         = var.dispatch_batch_size
  maximum_batching_window_in_seconds = var.dispatch_batch_window_seconds
  function_response_types            = ["ReportBatchItemFailures"]
  enabled                            = !var.upgrade_workers_paused
}

output "ingress_function_name" {
  value = aws_lambda_function.dispatch_ingress.function_name
}

output "dispatch_ingress_role_arn" {
  value = aws_iam_role.dispatch_ingress.arn
}
