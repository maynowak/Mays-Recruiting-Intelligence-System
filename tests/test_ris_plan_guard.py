from installer.ris import (
    HEALTH_CLOUDFRONT_CREATE_ALLOWLIST,
    is_plan_safe,
)
from installer import ris
from pathlib import Path
from types import SimpleNamespace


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


def test_dev2_initial_install_allows_only_owned_cognito_creates():
    owned = plan(
        change("module.cognito[0].aws_cognito_user_pool.users",
               "aws_cognito_user_pool", ["create"]),
        change("module.mays_orders[0].module.cognito[0].aws_cognito_user_pool.users",
               "aws_cognito_user_pool", ["create"]),
    )
    safe, message = is_plan_safe(
        owned, "ris-dev2", "dev", allow_dev2_initial_create=True,
    )
    assert safe, message

    unsafe = [
        ("module.cognito[0].aws_cognito_user_pool.users", "aws_cognito_user_pool", ["update"]),
        ("module.cognito[0].aws_cognito_user_pool.users", "aws_cognito_user_pool", ["delete", "create"]),
        ("module.other.aws_cognito_user_pool.users", "aws_cognito_user_pool", ["create"]),
        ("module.cognito[0].aws_route53_record.custom", "aws_route53_record", ["create"]),
    ]
    for address, resource_type, actions in unsafe:
        safe, message = is_plan_safe(
            plan(change(address, resource_type, actions)),
            "ris-dev2", "dev", allow_dev2_initial_create=True,
        )
        assert not safe, (address, message)


def test_dev2_initial_create_exception_is_not_valid_for_other_identity():
    item = plan(change(
        "module.cognito[0].aws_cognito_user_pool.users",
        "aws_cognito_user_pool", ["create"],
    ))
    for project, environment in (("ris-dev", "dev"), ("ris-dev2", "test")):
        safe, message = is_plan_safe(
            item, project, environment, allow_dev2_initial_create=True,
        )
        assert not safe, message


def test_initial_deployment_requires_empty_selected_workspace_and_pure_creates():
    class Runner:
        def __init__(self, stdout="", returncode=0):
            self.result = SimpleNamespace(stdout=stdout, returncode=returncode)

        def state_list(self):
            return self.result

    ctx = SimpleNamespace(
        project_name="ris-dev2", environment="dev", workspace="ris-dev2"
    )
    candidate = plan(
        change("module.cognito[0].aws_cognito_user_pool.users",
               "aws_cognito_user_pool", ["create"]),
        change("aws_s3_bucket.data", "aws_s3_bucket", ["create"]),
    )
    assert ris._dev2_empty_workspace_initial_plan(Runner(), candidate, ctx)
    assert not ris._dev2_empty_workspace_initial_plan(
        Runner(stdout="aws_cognito_user_pool.users"), candidate, ctx
    )
    assert not ris._dev2_empty_workspace_initial_plan(
        Runner(returncode=1), candidate, ctx
    )
    mixed = plan(
        change("module.cognito[0].aws_cognito_user_pool.users",
               "aws_cognito_user_pool", ["create"]),
        change("aws_s3_bucket.data", "aws_s3_bucket", ["update"]),
    )
    assert not ris._dev2_empty_workspace_initial_plan(Runner(), mixed, ctx)


def test_explicit_dev2_destroy_only_allows_managed_cognito_and_health_deletes():
    teardown = plan(
        change(
            "module.cognito[0].aws_cognito_resource_server.api",
            "aws_cognito_resource_server",
            ["delete"],
        ),
        change(
            "module.health_public.aws_cloudfront_distribution.health_public",
            "aws_cloudfront_distribution",
            ["delete"],
        ),
    )
    safe, message = is_plan_safe(
        teardown, "ris-dev2", "dev", allow_dev2_teardown=True,
    )
    assert safe, message

    # Generated Mays-Orders resources inside this exact RIS state/workspace
    # are included, but only for pure deletes under the module-owned pool.
    nested = plan(change(
        "module.mays_orders[0].module.cognito[0].aws_cognito_user_group.staff",
        "aws_cognito_user_group", ["delete"],
    ))
    safe, message = is_plan_safe(
        nested, "ris-dev2", "dev", allow_dev2_teardown=True,
    )
    assert safe, message

    unsafe_cases = [
        ("ris-dev", "dev", True),
        ("ris-dev2", "test", True),
        ("ris-dev2", "dev", False),
    ]
    for project, environment, authorized in unsafe_cases:
        safe, message = is_plan_safe(
            teardown, project, environment,
            allow_dev2_teardown=authorized,
        )
        assert not safe
        assert "Protected" in message

    for action in (["create"], ["update"], ["delete", "create"]):
        safe, message = is_plan_safe(
            plan(change(
                "module.cognito[0].aws_cognito_resource_server.api",
                "aws_cognito_resource_server", action,
            )),
            "ris-dev2", "dev", allow_dev2_teardown=True,
        )
        assert not safe
        assert "Protected" in message


def test_dev2_destroy_exception_does_not_cover_other_cloudfront_or_dns():
    for item in (
        change("module.other.aws_cloudfront_distribution.other",
               "aws_cloudfront_distribution", ["delete"]),
        change("module.cognito[0].aws_route53_record.custom",
               "aws_route53_record", ["delete"]),
    ):
        safe, message = is_plan_safe(
            plan(item), "ris-dev2", "dev", allow_dev2_teardown=True,
        )
        assert not safe
        assert "Protected" in message


def test_nested_cognito_teardown_does_not_allow_create_update_or_replacement():
    for action in (["create"], ["update"], ["delete", "create"]):
        safe, message = is_plan_safe(
            plan(change(
                "module.mays_orders[0].module.cognito[0].aws_cognito_user_group.staff",
                "aws_cognito_user_group", action,
            )),
            "ris-dev2", "dev", allow_dev2_teardown=True,
        )
        assert not safe
        assert "Protected" in message


def test_plan_safety_aggregates_all_incompatible_deletes():
    safe, message = is_plan_safe(plan(
        change("module.other.aws_cloudfront_distribution.other",
               "aws_cloudfront_distribution", ["delete"]),
        change("module.cognito[0].aws_route53_record.custom",
               "aws_route53_record", ["delete"]),
    ), "ris-dev2", "dev", allow_dev2_teardown=True)
    assert not safe
    assert "CloudFront" in message
    assert "aws_route53_record" in message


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


def test_documents_dev2_cors_does_not_inherit_production_partner_origin():
    root = (ROOT / "terraform/main.tf").read_text(encoding="utf-8")
    variables = (ROOT / "terraform/variables.tf").read_text(encoding="utf-8")
    assert 'var.project_name == "ris-dev2" ? var.dev2_documents_test_origins' in root
    assert 'default     = []' in variables.split(
        'variable "dev2_documents_test_origins"', 1
    )[1].split("validation {", 1)[0]
    assert 'regex("[*]", origin)' in variables
    assert 'endswith(lower(origin), "mays-job-matcher.app")' in variables
    documents = root.split('module "documents"', 1)[1].split("\n}", 1)[0]
    assert 'var.project_name == "ris-dev2" ? var.dev2_documents_test_origins' in documents


def test_ephemeral_cleanup_and_handoff_routine_is_binding():
    policy = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    for required in (
        "RIS-DEV=KEEP", "RIS-DEV2=EPHEMERAL", "RIS-Agent=separate lifecycle",
        "Shared Infrastructure=PROTECTED", "daily read-only",
        "cleanup owner/deadline", "No automatic deletion",
    ):
        assert required.lower() in policy.lower(), required
