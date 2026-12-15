"""Focused reuse regression for OLD managed Orders result wiring."""

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


def test_root_reads_managed_result_references_from_pinned_module_outputs():
    root = read("terraform/main.tf")
    assert "try(module.mays_orders[0].results_queue_url, \"\")" in root
    assert "try(module.mays_orders[0].results_queue_arn, \"\")" in root
    assert "try(module.mays_orders[0].result_hmac_secret_arn, \"\")" in root
    assert "order_result_queue_url          = local.agent_result_queue_url" in root
    assert "order_result_queue_arn          = local.agent_result_queue_arn" in root
    assert "order_result_secret_arn         = local.agent_result_secret_arn" in root
    assert "ris_result_producer_role_arns = local.orders_agent_result_enabled ? [module.lambda.lambda_role_arn]" in root


def test_dispatch_queue_uses_managed_handler_role_and_queue_output():
    root = read("terraform/main.tf")
    assert "orders_producer_role_arns       = local.orders_managed ? [module.mays_orders[0].iam_handler_role_arn]" in root
    assert "order_result_queue_url          = local.agent_result_queue_url" in root
    assert "order_result_queue_arn          = local.agent_result_queue_arn" in root
    assert "order_result_secret_arn         = local.agent_result_secret_arn" in root
    assert "ORDER_DISPATCH_QUEUE_URL = local.agent_dispatch_queue_url" in root
    assert "local.agent_dispatch_enabled ? {" in root


def test_result_iam_counts_use_plan_known_flag_not_apply_time_arns():
    source = read("terraform/modules/lambda/main.tf")
    variables = read("terraform/modules/lambda/variables.tf")
    assert 'variable "order_result_enabled"' in variables
    blocks = re.findall(
        r'resource "aws_iam_role_policy" "(?:lambda_order_result_send|lambda_order_result_secret|order_result_transport)" \{(.*?)\n\}',
        source, re.S,
    )
    assert len(blocks) == 3
    assert all("count = var.order_result_enabled ? 1 : 0" in body
               for body in blocks)
    assert "order_result_enabled            = local.orders_agent_result_enabled" in read("terraform/main.tf")
    assert 'var.order_result_enabled ? {' in source
    assert 'ORDER_RESULT_QUEUE_URL = var.order_result_queue_url' in source
    assert 'ORDER_RESULT_SECRET_ARN = var.order_result_secret_arn' in source


def test_db4_outputs_are_native_builder_contract_not_reinjected():
    generated = read("terraform/modules/mays_orders/outputs.tf")
    for name in ("results_queue_url", "results_queue_arn", "result_hmac_secret_arn"):
        assert f'output "{name}"' in generated
    builder = read("installer/build_mays_orders_module.py")
    assert "Patch-free MO contract detected: no RIS post-processing applied." in builder
