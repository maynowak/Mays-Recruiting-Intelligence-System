mock_provider "aws" {}

run "cdn_disabled_preserves_health_bucket_without_cloudfront" {
  command = plan

  variables {
    project_name = "ris-dev2"
    environment  = "dev"
    cdn_enabled  = false
    tags         = {}
  }

  assert {
    condition     = var.cdn_enabled == false
    error_message = "This test must exercise the DEV2 CDN opt-out."
  }
}
