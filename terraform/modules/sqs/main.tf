# SQS Module - Ground Zero Work System

locals {
  queue_definitions = {
    work_queue = {
      name                       = "${var.project_name}-${var.environment}-work-queue"
      visibility_timeout_seconds = var.queue_config.visibility_timeout_seconds
      message_retention_seconds  = var.queue_config.message_retention_seconds
      max_message_size           = 256000
      delay_seconds              = 0
      receive_wait_time_seconds  = 20
      redrive                    = true
    }
    dlq = {
      name                       = "${var.project_name}-${var.environment}-dlq"
      visibility_timeout_seconds = null
      message_retention_seconds  = 1209600
      max_message_size           = null
      delay_seconds              = null
      receive_wait_time_seconds  = null
      redrive                    = false
    }
    agent_cv_queue = {
      name                       = "${var.project_name}-${var.environment}-cv-queue"
      visibility_timeout_seconds = var.queue_config.visibility_timeout_seconds
      message_retention_seconds  = var.queue_config.message_retention_seconds
      max_message_size           = null
      delay_seconds              = null
      receive_wait_time_seconds  = null
      redrive                    = true
    }
    agent_ats_queue = {
      name                       = "${var.project_name}-${var.environment}-ats-queue"
      visibility_timeout_seconds = var.queue_config.visibility_timeout_seconds
      message_retention_seconds  = var.queue_config.message_retention_seconds
      max_message_size           = null
      delay_seconds              = null
      receive_wait_time_seconds  = null
      redrive                    = true
    }
    agent_match_queue = {
      name                       = "${var.project_name}-${var.environment}-match-queue"
      visibility_timeout_seconds = var.queue_config.visibility_timeout_seconds
      message_retention_seconds  = var.queue_config.message_retention_seconds
      max_message_size           = null
      delay_seconds              = null
      receive_wait_time_seconds  = null
      redrive                    = true
    }
  }

  worker_queue_definitions = {
    for key, definition in local.queue_definitions : key => definition
    if key != "dlq"
  }
  active_queues = var.sqs_managed_sse_enabled ? merge(
    aws_sqs_queue.sse_sqs,
    { dlq = aws_sqs_queue.sse_sqs_dlq[0] }
    ) : merge(
    aws_sqs_queue.sse_kms,
    { dlq = aws_sqs_queue.sse_kms_dlq[0] }
  )
}

# Keep state addresses for existing KMS-backed installations.
moved {
  from = aws_sqs_queue.work_queue
  to   = aws_sqs_queue.sse_kms["work_queue"]
}

moved {
  from = aws_sqs_queue.dlq
  to   = aws_sqs_queue.sse_kms_dlq[0]
}

moved {
  from = aws_sqs_queue.agent_cv_queue
  to   = aws_sqs_queue.sse_kms["agent_cv_queue"]
}

moved {
  from = aws_sqs_queue.agent_ats_queue
  to   = aws_sqs_queue.sse_kms["agent_ats_queue"]
}

moved {
  from = aws_sqs_queue.agent_match_queue
  to   = aws_sqs_queue.sse_kms["agent_match_queue"]
}

# Provider schema marks these two arguments as conflicting. Separate resource
# families ensure exactly one encryption mode is configured for each queue.
resource "aws_sqs_queue" "sse_sqs" {
  for_each = var.sqs_managed_sse_enabled ? local.worker_queue_definitions : {}

  name                       = each.value.name
  visibility_timeout_seconds = each.value.visibility_timeout_seconds
  message_retention_seconds  = each.value.message_retention_seconds
  max_message_size           = each.value.max_message_size
  delay_seconds              = each.value.delay_seconds
  receive_wait_time_seconds  = each.value.receive_wait_time_seconds
  sqs_managed_sse_enabled    = true
  redrive_policy = each.value.redrive ? jsonencode({
    deadLetterTargetArn = aws_sqs_queue.sse_sqs_dlq[0].arn
    maxReceiveCount     = var.queue_config.dlq_max_receive_count
  }) : null

  tags = merge({ "Project" = var.project_name }, var.tags)
}

resource "aws_sqs_queue" "sse_sqs_dlq" {
  count = var.sqs_managed_sse_enabled ? 1 : 0

  name                      = local.queue_definitions.dlq.name
  message_retention_seconds = local.queue_definitions.dlq.message_retention_seconds
  sqs_managed_sse_enabled   = true

  tags = merge({ "Project" = var.project_name }, var.tags)
}

resource "aws_sqs_queue" "sse_kms" {
  for_each = var.sqs_managed_sse_enabled ? {} : local.worker_queue_definitions

  name                       = each.value.name
  visibility_timeout_seconds = each.value.visibility_timeout_seconds
  message_retention_seconds  = each.value.message_retention_seconds
  max_message_size           = each.value.max_message_size
  delay_seconds              = each.value.delay_seconds
  receive_wait_time_seconds  = each.value.receive_wait_time_seconds
  kms_master_key_id          = "alias/aws/sqs"
  redrive_policy = each.value.redrive ? jsonencode({
    deadLetterTargetArn = aws_sqs_queue.sse_kms_dlq[0].arn
    maxReceiveCount     = var.queue_config.dlq_max_receive_count
  }) : null

  tags = merge({ "Project" = var.project_name }, var.tags)
}

resource "aws_sqs_queue" "sse_kms_dlq" {
  count = var.sqs_managed_sse_enabled ? 0 : 1

  name                      = local.queue_definitions.dlq.name
  message_retention_seconds = local.queue_definitions.dlq.message_retention_seconds
  kms_master_key_id         = "alias/aws/sqs"

  tags = merge({ "Project" = var.project_name }, var.tags)
}

output "work_queue_url" {
  description = "Work queue URL"
  value       = local.active_queues["work_queue"].id
}

output "work_queue_arn" {
  description = "Work queue ARN"
  value       = local.active_queues["work_queue"].arn
}

output "work_queue_name" {
  description = "Work queue name (fuer CloudWatch-Dimensionen)"
  value       = local.active_queues["work_queue"].name
}

output "cv_queue_url" {
  description = "CV agent queue URL"
  value       = local.active_queues["agent_cv_queue"].id
}

output "ats_queue_url" {
  description = "ATS agent queue URL"
  value       = local.active_queues["agent_ats_queue"].id
}

output "match_queue_url" {
  description = "Match agent queue URL"
  value       = local.active_queues["agent_match_queue"].id
}

output "dlq_url" {
  description = "Dead letter queue URL"
  value       = local.active_queues["dlq"].id
}

output "dlq_arn" {
  description = "Dead letter queue ARN"
  value       = local.active_queues["dlq"].arn
}

output "dlq_name" {
  description = "Dead letter queue name (fuer CloudWatch-Dimensionen)"
  value       = local.active_queues["dlq"].name
}

output "queue_urls" {
  description = "All queue URLs"
  value = {
    work  = local.active_queues["work_queue"].id
    cv    = local.active_queues["agent_cv_queue"].id
    ats   = local.active_queues["agent_ats_queue"].id
    match = local.active_queues["agent_match_queue"].id
  }
}

output "queue_arns" {
  description = "All queue ARNs"
  value = {
    work  = local.active_queues["work_queue"].arn
    cv    = local.active_queues["agent_cv_queue"].arn
    ats   = local.active_queues["agent_ats_queue"].arn
    match = local.active_queues["agent_match_queue"].arn
    dlq   = local.active_queues["dlq"].arn
  }
}
