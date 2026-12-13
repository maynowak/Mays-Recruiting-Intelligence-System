mock_provider "aws" {}

run "stable_writer_role_has_minimal_policy" {
  command = plan

  override_data {
    target          = data.aws_caller_identity.current
    override_during = plan
    values = {
      account_id = "123456789012"
    }
  }

  variables {
    project_name  = "ris-dev2"
    environment   = "dev"
    s3_bucket_arn = "arn:aws:s3:::ris-dev2-dev-health-state"
    aws_region    = "eu-central-1"
  }

  assert {
    condition     = aws_iam_role.lambda_role.name == "ris-dev2-lambda-role"
    error_message = "The existing role identity must remain stable."
  }

  assert {
    condition = (
      jsondecode(aws_iam_role_policy.lambda_policy.policy).Statement[0].Action == ["s3:PutObject"] &&
      jsondecode(aws_iam_role_policy.lambda_policy.policy).Statement[0].Resource == "arn:aws:s3:::ris-dev2-dev-health-state/components/cloudwatch_alarm/*"
    )
    error_message = "The role may only write health alarm component objects."
  }

  assert {
    condition = (
      jsondecode(aws_iam_role_policy.lambda_policy.policy).Statement[1].Action == [
        "logs:CreateLogStream", "logs:PutLogEvents"
      ] && jsondecode(aws_iam_role_policy.lambda_policy.policy).Statement[1].Resource == "arn:aws:logs:eu-central-1:123456789012:log-group:/aws/lambda/ris-dev2-dev-health-writer:log-stream:*"
    )
    error_message = "Log writes must be limited to the health-writer log streams."
  }

  assert {
    condition     = !strcontains(aws_iam_role_policy.lambda_policy.policy, "dynamodb:") && !strcontains(aws_iam_role_policy.lambda_policy.policy, "*:*:*")
    error_message = "The stable writer role must have no unrelated database or wildcard grants."
  }
}
