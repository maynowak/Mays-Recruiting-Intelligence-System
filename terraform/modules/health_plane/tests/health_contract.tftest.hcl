mock_provider "aws" {}

run "health_writer_and_publisher_contract" {
  command = plan

  override_resource {
    target          = aws_s3_bucket.health_state
    override_during = plan
    values = {
      arn    = "arn:aws:s3:::ris-dev2-dev-health-state"
      bucket = "ris-dev2-dev-health-state"
    }
  }

  override_resource {
    target          = aws_cloudwatch_log_group.health_writer
    override_during = plan
    values = {
      arn = "arn:aws:logs:eu-central-1:123456789012:log-group:/aws/lambda/ris-dev2-dev-health-writer"
    }
  }

  override_resource {
    target          = aws_cloudwatch_log_group.health_publisher
    override_during = plan
    values = {
      arn = "arn:aws:logs:eu-central-1:123456789012:log-group:/aws/lambda/ris-dev2-dev-health-publisher"
    }
  }

  variables {
    project_name       = "ris-dev2"
    environment        = "dev"
    writer_role_arn    = "arn:aws:iam::123456789012:role/ris-dev2-lambda-role"
    writer_zip_path    = "mock-health-writer.zip"
    publisher_zip_path = "mock-health-publisher.zip"
    public_bucket_name = "ris-dev2-public-health"
    public_bucket_arn  = "arn:aws:s3:::ris-dev2-public-health"
  }

  assert {
    condition     = aws_lambda_function.health_writer.environment[0].variables.HEALTH_BUCKET == aws_s3_bucket.health_state.bucket
    error_message = "The health writer must receive its managed health-state bucket."
  }

  assert {
    condition     = aws_lambda_function.health_writer.role == var.writer_role_arn
    error_message = "The writer must use its stable execution role."
  }

  assert {
    condition     = strcontains(aws_lambda_function.health_publisher.environment[0].variables.HEALTH_ALLOWLIST, "cloudwatch_alarm")
    error_message = "Publisher allowlist must accept the writer's component type."
  }

  assert {
    condition = (
      !strcontains(aws_iam_policy.health_publisher.policy, "/aws/lambda/*") &&
      strcontains(aws_iam_policy.health_publisher.policy, "/components/*")
    )
    error_message = "Publisher grants must be limited to health components and its own log group."
  }
}
