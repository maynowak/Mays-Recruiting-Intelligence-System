"""OLD-only SSE-SQS configuration without changing shared queue contracts."""

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_old_overlay_opts_into_sqs_managed_encryption():
    config = json.loads(
        (ROOT / "installer/project-configs/ris-dev-old.json").read_text(
            encoding="utf-8"
        )
    )
    assert config["project_name"] == "ris-dev-old"
    assert config["terraform_vars"]["sqs_managed_sse_enabled"] == "true"


def test_core_queue_module_keeps_existing_default_and_supports_sse_sqs():
    root_vars = (ROOT / "terraform/variables.tf").read_text(encoding="utf-8")
    module_vars = (ROOT / "terraform/modules/sqs/variables.tf").read_text(
        encoding="utf-8"
    )
    source = (ROOT / "terraform/modules/sqs/main.tf").read_text(encoding="utf-8")

    assert 'variable "sqs_managed_sse_enabled"' in root_vars
    assert 'variable "sqs_managed_sse_enabled"' in module_vars
    assert re.search(r'default\s+=\s+false', root_vars)
    assert re.search(r'default\s+=\s+false', module_vars)

    assert 'resource "aws_sqs_queue" "sse_sqs"' in source
    assert 'resource "aws_sqs_queue" "sse_kms"' in source
    assert "key != \"dlq\"" in source
    assert (
        "for_each = var.sqs_managed_sse_enabled ? local.worker_queue_definitions : {}"
        in source
    )
    assert (
        "for_each = var.sqs_managed_sse_enabled ? {} : local.worker_queue_definitions"
        in source
    )
    assert 'resource "aws_sqs_queue" "sse_sqs_dlq"' in source
    assert 'resource "aws_sqs_queue" "sse_kms_dlq"' in source
    assert "deadLetterTargetArn = aws_sqs_queue.sse_sqs_dlq[0].arn" in source
    assert "deadLetterTargetArn = aws_sqs_queue.sse_kms_dlq[0].arn" in source
    assert 'to   = aws_sqs_queue.sse_kms_dlq[0]' in source
    assert "sqs_managed_sse_enabled    = true" in source
    assert 'kms_master_key_id          = "alias/aws/sqs"' in source

    resource_blocks = re.findall(
        r'^resource "aws_sqs_queue" "[^"]+"\s*\{(.*?)^\}',
        source,
        re.M | re.S,
    )
    assert len(resource_blocks) == 4
    assert all(
        not (
            re.search(r"^\s*sqs_managed_sse_enabled\s*=", block, re.M)
            and re.search(r"^\s*kms_master_key_id\s*=", block, re.M)
        )
        for block in resource_blocks
    )
    moves = {
        old: new
        for old, new in re.findall(
            r"moved \{\s*from\s*=\s*(\S+)\s+to\s*=\s*(\S+)\s*\}",
            source,
        )
    }
    assert moves == {
        "aws_sqs_queue.work_queue": 'aws_sqs_queue.sse_kms["work_queue"]',
        "aws_sqs_queue.dlq": "aws_sqs_queue.sse_kms_dlq[0]",
        "aws_sqs_queue.agent_cv_queue": 'aws_sqs_queue.sse_kms["agent_cv_queue"]',
        "aws_sqs_queue.agent_ats_queue": 'aws_sqs_queue.sse_kms["agent_ats_queue"]',
        "aws_sqs_queue.agent_match_queue": 'aws_sqs_queue.sse_kms["agent_match_queue"]',
    }


def test_all_terraform_sqs_queue_resources_use_one_encryption_mode():
    terraform = ROOT / "terraform"
    for path in terraform.rglob("*.tf"):
        source = path.read_text(encoding="utf-8")
        for block in re.findall(
            r'^resource "aws_sqs_queue" "[^"]+"\s*\{(.*?)^\}',
            source,
            re.M | re.S,
        ):
            assert not (
                re.search(r"^\s*sqs_managed_sse_enabled\s*=", block, re.M)
                and re.search(r"^\s*kms_master_key_id\s*=", block, re.M)
            ), f"conflicting SSE-SQS/SSE-KMS arguments in {path}"
