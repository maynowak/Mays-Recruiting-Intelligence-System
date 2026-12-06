from installer.ris import (
    HEALTH_CLOUDFRONT_CREATE_ALLOWLIST,
    is_plan_safe,
)
from pathlib import Path
from types import SimpleNamespace
from installer import ris


ROOT = Path(__file__).resolve().parents[1]


def change(address, resource_type, actions):
    return {
        "address": address,
        "type": resource_type,
        "change": {"actions": actions, "before": None, "after": {}},
    }


def plan(*changes):
    return {"resource_changes": list(changes)}


def test_health_cloudfront_allowlist_accepts_only_exact_creates():
    assert len(HEALTH_CLOUDFRONT_CREATE_ALLOWLIST) == 2
    safe, message = is_plan_safe(
        plan(
            change(
                "module.health_public.aws_cloudfront_distribution.health_public",
                "aws_cloudfront_distribution",
                ["create"],
            ),
            change(
                "module.health_public.aws_cloudfront_origin_access_control.health_public",
                "aws_cloudfront_origin_access_control",
                ["create"],
            ),
        ),
        "ris-dev2",
        "dev",
    )
    assert safe, message


def test_health_allowlist_rejects_other_address_or_action():
    cases = [
        change(
            "module.other.aws_cloudfront_distribution.health_public",
            "aws_cloudfront_distribution",
            ["create"],
        ),
        change(
            "module.health_public.aws_cloudfront_distribution.health_public",
            "aws_cloudfront_distribution",
            ["update"],
        ),
        change(
            "module.health_public.aws_cloudfront_distribution.health_public",
            "aws_cloudfront_distribution",
            ["delete", "create"],
        ),
    ]
    for item in cases:
        safe, message = is_plan_safe(plan(item), "ris-dev2", "dev")
        assert not safe
        assert "CloudFront" in message


def test_health_allowlist_is_not_valid_for_another_project():
    item = change(
        "module.health_public.aws_cloudfront_distribution.health_public",
        "aws_cloudfront_distribution",
        ["create"],
    )
    safe, message = is_plan_safe(plan(item), "ris-dev", "dev")
    assert not safe
    assert "CloudFront" in message


def test_noop_protected_resources_are_not_actions():
    for resource_type in (
        "aws_cognito_user_pool",
        "aws_cognito_resource_server",
        "aws_cloudfront_distribution",
        "aws_route53_record",
        "aws_acm_certificate",
        "aws_sqs_queue",
        "aws_dynamodb_table",
    ):
        safe, message = is_plan_safe(
            plan(change("inventory", resource_type, ["no-op"])),
            "ris-dev2",
            "dev",
        )
        assert safe, (resource_type, message)
        safe, message = is_plan_safe(
            plan(change("inventory", resource_type, ["read"])),
            "ris-dev2",
            "dev",
        )
        assert safe, (resource_type, message)


def test_cognito_dns_and_acm_remain_forbidden():
    for resource_type in (
        "aws_cognito_user_pool",
        "aws_cognito_user_pool_client",
        "aws_route53_record",
        "aws_acm_certificate",
    ):
        safe, message = is_plan_safe(
            plan(change("protected", resource_type, ["create"])),
            "ris-dev2",
            "dev",
        )
        assert not safe
        assert "Protected resource action" in message


def test_old_initial_cognito_create_is_scoped_and_create_only():
    owned = plan(
        change("module.cognito[0].aws_cognito_user_pool.users",
               "aws_cognito_user_pool", ["create"]),
        change("module.mays_orders[0].module.cognito[0].aws_cognito_user_pool.users",
               "aws_cognito_user_pool", ["create"]),
    )
    safe, message = is_plan_safe(
        owned, "ris-dev-old", "dev", allow_dev_old_initial_create=True
    )
    assert safe, message

    for address, resource_type, actions in (
        ("module.other.aws_cognito_user_pool.users", "aws_cognito_user_pool", ["create"]),
        ("module.cognito[0].aws_cognito_user_pool.users", "aws_cognito_user_pool", ["update"]),
        ("module.cognito[0].aws_cognito_user_pool.users", "aws_cognito_user_pool", ["delete", "create"]),
    ):
        safe, message = is_plan_safe(
            plan(change(address, resource_type, actions)), "ris-dev-old", "dev",
            allow_dev_old_initial_create=True,
        )
        assert not safe, message

    item = plan(change(
        "module.cognito[0].aws_cognito_user_pool.users",
        "aws_cognito_user_pool", ["create"],
    ))
    assert not is_plan_safe(item, "ris-dev2", "dev",
                            allow_dev_old_initial_create=True)[0]
    assert not is_plan_safe(item, "ris-dev-old", "test",
                            allow_dev_old_initial_create=True)[0]


def test_old_initial_create_requires_empty_readable_state_and_pure_creates():
    class Runner:
        def __init__(self, stdout="", returncode=0):
            self.result = SimpleNamespace(stdout=stdout, returncode=returncode)

        def state_list(self):
            return self.result

    ctx = SimpleNamespace(project_name="ris-dev-old", environment="dev",
                          workspace="ris-dev-old")
    candidate = plan(
        change("module.cognito[0].aws_cognito_user_pool.users",
               "aws_cognito_user_pool", ["create"]),
        change("aws_s3_bucket.data", "aws_s3_bucket", ["create"]),
    )
    assert ris._dev_old_empty_workspace_initial_plan(Runner(), candidate, ctx)
    assert not ris._dev_old_empty_workspace_initial_plan(
        Runner(stdout="module.cognito[0].aws_cognito_user_pool.users"), candidate, ctx
    )
    assert not ris._dev_old_empty_workspace_initial_plan(
        Runner(returncode=1), candidate, ctx
    )
    mixed = plan(
        change("module.cognito[0].aws_cognito_user_pool.users",
               "aws_cognito_user_pool", ["create"]),
        change("aws_s3_bucket.data", "aws_s3_bucket", ["update"]),
    )
    assert not ris._dev_old_empty_workspace_initial_plan(Runner(), mixed, ctx)


def test_old_documents_cors_defaults_to_no_browser_origins():
    root = (ROOT / "terraform/main.tf").read_text(encoding="utf-8")
    variables = (ROOT / "terraform/variables.tf").read_text(encoding="utf-8")
    assert 'var.project_name == "ris-dev-old" ? var.ris_dev_old_documents_test_origins' in root
    block = variables.split('variable "ris_dev_old_documents_test_origins"', 1)[1]
    assert 'default     = []' in block.split("validation {", 1)[0]
    assert 'regex("[*]", origin)' in block
    assert 'endswith(lower(origin), "mays-job-matcher.app")' in block


def test_health_public_isolated_configuration_has_no_custom_domain_bindings():
    source = (ROOT / "terraform/modules/health_public/main.tf").read_text(
        encoding="utf-8"
    )
    assert '"${var.project_name}-${var.environment}-health-public"' in source
    assert '"${var.project_name}-${var.environment}-health-oac"' in source
    assert 'origin_id                = "S3-health-public"' in source
    assert "aliases" not in source
    assert "acm_certificate_arn" not in source
    assert "route53" not in source.lower()
    assert 'cloudfront_default_certificate = true' in source
