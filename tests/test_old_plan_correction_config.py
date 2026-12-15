"""OLD-only opt-outs keep shared installation defaults unchanged."""

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_old_disables_only_the_optional_public_health_cdn():
    config = json.loads(
        (ROOT / "installer/project-configs/ris-dev-old.json").read_text(
            encoding="utf-8"
        )
    )
    variables = (ROOT / "terraform/variables.tf").read_text(encoding="utf-8")
    root = (ROOT / "terraform/main.tf").read_text(encoding="utf-8")
    module_vars = (ROOT / "terraform/modules/health_public/variables.tf").read_text(
        encoding="utf-8"
    )
    module = (ROOT / "terraform/modules/health_public/main.tf").read_text(
        encoding="utf-8"
    )

    assert config["terraform_vars"]["health_public_cdn_enabled"] == "false"
    assert re.search(
        r'variable "health_public_cdn_enabled"\s*\{[^}]*default\s+=\s+true',
        variables,
        re.S,
    )
    assert "cdn_enabled  = var.health_public_cdn_enabled" in root
    assert re.search(
        r'variable "cdn_enabled"\s*\{[^}]*default\s+=\s+true',
        module_vars,
        re.S,
    )

    for resource in (
        'resource "aws_s3_bucket_policy" "public_presentation"',
        'resource "aws_cloudfront_origin_access_control" "health_public"',
        'resource "aws_cloudfront_distribution" "health_public"',
    ):
        block_start = module.index(resource)
        block = module[block_start : module.index("\n}", block_start) + 2]
        assert re.search(r"count\s*=\s*var\.cdn_enabled \? 1 : 0", block)

    # Keep the private bucket and publisher output contract available.
    assert 'resource "aws_s3_bucket" "public_presentation"' in module
    assert 'output "bucket_name"' in (
        ROOT / "terraform/modules/health_public/outputs.tf"
    ).read_text(encoding="utf-8")


def test_old_empty_document_origins_skip_invalid_s3_cors_configuration():
    config = json.loads(
        (ROOT / "installer/project-configs/ris-dev-old.json").read_text(
            encoding="utf-8"
        )
    )
    root = (ROOT / "terraform/main.tf").read_text(encoding="utf-8")
    variables = (ROOT / "terraform/modules/documents/variables.tf").read_text(
        encoding="utf-8"
    )
    module = (ROOT / "terraform/modules/documents/main.tf").read_text(
        encoding="utf-8"
    )

    assert config["terraform_vars"]["ris_dev_old_documents_test_origins"] == "[]"
    assert "browser_allowed_origins = var.project_name == \"ris-dev-old\" ? var.ris_dev_old_documents_test_origins" in root
    assert 'default     = ["https://www.mays-job-matcher.app"]' in variables
    start = module.index('resource "aws_s3_bucket_cors_configuration" "documents"')
    block = module[start : module.index("\n}", start) + 2]
    assert 'resource "aws_s3_bucket_cors_configuration" "documents" {' in block
    assert 'allowed_origins = length(var.browser_allowed_origins) > 0 ? var.browser_allowed_origins : ["https://invalid.invalid"]' in block
    assert "count" not in block
