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

    queue_blocks = re.findall(
        r'resource "aws_sqs_queue" "[^"]+"\s*\{(.*?)\n\}', source, re.S
    )
    assert len(queue_blocks) == 5
    for block in queue_blocks:
        assert "sqs_managed_sse_enabled = var.sqs_managed_sse_enabled" in block
        assert 'kms_master_key_id       = var.sqs_managed_sse_enabled ? null : "alias/aws/sqs"' in block
