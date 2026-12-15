mock_provider "aws" {}

run "dev2_sse_sqs_queue_graph" {
  command = plan

  override_resource {
    target          = aws_sqs_queue.sse_sqs_dlq[0]
    override_during = plan
    values = {
      arn = "arn:aws:sqs:eu-central-1:123456789012:ris-dev2-dev-dlq"
    }
  }

  variables {
    project_name = "ris-dev2"
    environment  = "dev"
    queue_config = {
      visibility_timeout_seconds = 300
      message_retention_seconds  = 345600
      dlq_max_receive_count      = 3
    }
    sqs_managed_sse_enabled = true
  }

  assert {
    condition     = length(aws_sqs_queue.sse_sqs) == 4
    error_message = "DEV2 SSE-SQS mode must plan the four worker queues."
  }

  assert {
    condition     = length(aws_sqs_queue.sse_sqs_dlq) == 1
    error_message = "DEV2 SSE-SQS mode must plan one separately managed DLQ."
  }

  assert {
    condition     = length(aws_sqs_queue.sse_kms) == 0 && length(aws_sqs_queue.sse_kms_dlq) == 0
    error_message = "DEV2 SSE-SQS mode must not plan SSE-KMS queues."
  }

  assert {
    condition = alltrue([
      for queue in values(aws_sqs_queue.sse_sqs) :
      queue.sqs_managed_sse_enabled &&
      queue.kms_master_key_id == null
    ])
    error_message = "Every DEV2 worker queue must use SSE-SQS and omit SSE-KMS."
  }

  assert {
    condition     = aws_sqs_queue.sse_sqs_dlq[0].sqs_managed_sse_enabled && aws_sqs_queue.sse_sqs_dlq[0].kms_master_key_id == null
    error_message = "The DEV2 DLQ must use SSE-SQS without a customer-managed KMS key."
  }

  assert {
    condition     = aws_sqs_queue.sse_sqs["work_queue"].name == "ris-dev2-dev-work-queue"
    error_message = "The DEV2 work-queue name must remain unchanged."
  }
}

run "existing_sse_kms_queue_graph" {
  command = plan

  override_resource {
    target          = aws_sqs_queue.sse_kms_dlq[0]
    override_during = plan
    values = {
      arn = "arn:aws:sqs:eu-central-1:123456789012:ris-regression-dev-dlq"
    }
  }

  variables {
    project_name = "ris-regression"
    environment  = "dev"
    queue_config = {
      visibility_timeout_seconds = 300
      message_retention_seconds  = 345600
      dlq_max_receive_count      = 3
    }
    sqs_managed_sse_enabled = false
  }

  assert {
    condition     = length(aws_sqs_queue.sse_kms) == 4
    error_message = "Default KMS mode must plan the four worker queues."
  }

  assert {
    condition     = length(aws_sqs_queue.sse_kms_dlq) == 1
    error_message = "Default KMS mode must plan one separately managed DLQ."
  }

  assert {
    condition     = length(aws_sqs_queue.sse_sqs) == 0 && length(aws_sqs_queue.sse_sqs_dlq) == 0
    error_message = "Default KMS mode must not plan SSE-SQS queues."
  }

  assert {
    condition = alltrue([
      for queue in values(aws_sqs_queue.sse_kms) :
      queue.kms_master_key_id == "alias/aws/sqs"
    ])
    error_message = "Every KMS worker queue must retain the existing alias/aws/sqs key."
  }

  assert {
    condition     = aws_sqs_queue.sse_kms_dlq[0].kms_master_key_id == "alias/aws/sqs"
    error_message = "The KMS DLQ must retain the existing AWS-managed alias."
  }
}
