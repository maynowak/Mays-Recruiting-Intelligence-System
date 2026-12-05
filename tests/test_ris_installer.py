"""
Tests for the RIS foundation installer CLI (no AWS, no terraform binary).

All TerraformRunner subprocess calls are mocked. Verifies project_name
identity, workspace derivation/collision-freedom, backend-config handoff,
dry-run safety, and preservation of existing mechanisms (CWD, init).
"""

import os
import sys
from pathlib import Path
import pytest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from installer import ris
from installer.ris import RisInstallContext, build_parser, main
from installer.terraform_runner import workspace_for_project


def _completed(args, returncode=0):
    proc = MagicMock()
    proc.args = args
    proc.returncode = returncode
    proc.stdout = ""
    proc.stderr = ""
    return proc


def _clean_env():
    return {k: v for k, v in os.environ.items() if k != "TERRAFORM_WORKSPACE"}


def _env_without_aws_profile():
    """Ambient env with the AWS/workspace keys the runner owns removed.

    G6 preflight: the installer tests must pass both with and without an
    ambient AWS_PROFILE. `_terraform_env()` intentionally inherits
    `os.environ` (a Terraform subprocess must see the operator's profile
    when no explicit context is injected), so a test that reads the ambient
    environment outside its own patch inherits whatever the CI machine
    happens to export.
    """
    return {k: v for k, v in os.environ.items()
            if k not in ("TERRAFORM_WORKSPACE", "AWS_PROFILE")}


def test_project_name_is_identity_and_workspace():
    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris")
    assert ctx.workspace == "mays-ris"
    assert ctx.workspace == workspace_for_project("mays-ris")


def test_two_projects_do_not_collide():
    with patch.dict(os.environ, _clean_env(), clear=True):
        first = RisInstallContext(project_name="mays-ris")
        second = RisInstallContext(project_name="mays-ris-test")
    assert first.workspace != second.workspace
    assert first.terraform_vars()["project_name"] != second.terraform_vars()["project_name"]


def test_environment_never_replaces_project_name():
    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris", environment="test")
    assert ctx.workspace == "mays-ris"
    vars = ctx.terraform_vars()
    assert vars["project_name"] == "mays-ris"
    assert vars["environment"] == "test"
    assert "filename" in vars
    assert "health_writer_zip_path" in vars
    assert "health_publisher_zip_path" in vars
    repo_root = Path(__file__).resolve().parent.parent
    for key in ("filename", "health_writer_zip_path", "health_publisher_zip_path"):
        assert Path(vars[key]).is_absolute()
        assert Path(vars[key]).is_relative_to(repo_root), (
            "%s must resolve inside the repository, got %s" % (key, vars[key])
        )
    with pytest.raises(ValueError):
        RisInstallContext(project_name="mays-ris", environment="prod2")


def test_backend_config_from_explicit_flags_only():
    ctx = RisInstallContext(
        project_name="mays-ris",
        backend_bucket="my-bucket",
        backend_region="eu-central-1",
    )
    args = ctx.backend_config().to_args()
    assert "-backend-config=bucket=my-bucket" in args
    assert not any(a.startswith("-var") for a in args)


def test_missing_backend_values_raise_not_invented():
    ctx = RisInstallContext(project_name="mays-ris")
    with pytest.raises(ValueError, match="bucket"):
        ctx.backend_config().to_args()


def test_apply_requires_yes_dry_run_default():
    ctx = RisInstallContext(project_name="mays-ris")
    assert ctx.dry_run is True
    with pytest.raises(RuntimeError, match="dry-run"):
        ris._cmd_apply(ctx)


def test_plan_wires_runner_cwd_vars_and_backend():
    seen = {}

    def fake_run(args, **kwargs):
        seen.setdefault("cmds", []).append(list(args))
        seen["cwd"] = str(kwargs.get("cwd", ""))
        seen.update(kwargs.get("env", {}))
        return _completed(args)

    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(
            project_name="mays-ris",
            terraform_dir="terraform",
            backend_bucket="b",
            backend_region="r",
        )
    # Mock STS call to return a fixed identity
    with patch("installer.identity_context._run_sts", return_value={
        "Account": "123456789012",
        "UserId": "AIDATEST",
        "Arn": "arn:aws:iam::123456789012:user/tester"
    }):
        with patch("subprocess.run", side_effect=fake_run):
            with patch.object(ris, "_load_plan_for_guard",
                              return_value={"resource_changes": []}):
                results = ris._cmd_plan(ctx, out_file="tfplan")
    flat = [" ".join(c) for c in seen["cmds"]]
    assert any(c.startswith("terraform init -backend-config=") for c in flat)
    assert any("terraform plan" in c and "-var project_name=mays-ris" in c for c in flat)
    assert any("-var environment=dev" in c for c in flat)
    assert "tfplan" in flat[[i for i, c in enumerate(flat) if "terraform plan" in c][0]]
    assert seen["cwd"].endswith("terraform")
    assert seen.get("TERRAFORM_WORKSPACE") == "mays-ris"
    assert all(r.returncode == 0 for r in results)


def test_cli_parsing_defaults():
    parsed = build_parser().parse_args(["validate"])
    assert (parsed.project_name, parsed.environment, parsed.command) == (
        "mays-ris",
        "dev",
        "validate",
    )


# --- AWS context integration (FOUNDATION-INSTALLER-INTEGRATION) ---------

from installer.identity_context import (
    AwsExecutionContext,
    AwsValidationError,
    validate_aws_context,
)


def _aws_ctx():
    return AwsExecutionContext(
        region="eu-central-1",
        account_id="123456789012",
        identity_arn="arn:aws:iam::123456789012:user/tester",
        profile="mayaws",
    )


# Test A — profile independent of project_name (same profile, two projects).
def test_same_profile_two_projects_stay_distinct():
    with patch.dict(os.environ, _clean_env(), clear=True):
        first = RisInstallContext(project_name="mays-ris")
        second = RisInstallContext(project_name="mays-ris-test")
    assert first.workspace != second.workspace


# Test G — AWS context reaches terraform child env (no global mutation).
def test_aws_context_flows_to_child_env():
    from installer.terraform_runner import TerraformRunner

    # G6: the invariant is "constructing the runner must not MUTATE the
    # ambient environment". Asserting that AWS_PROFILE is absent from
    # os.environ only holds on a machine that never exported one, so the
    # original assertion failed whenever CI ran with credentials.
    # Snapshot-compare is environment-independent and tests the real intent.
    before = dict(os.environ)
    with patch.dict(os.environ, _env_without_aws_profile(), clear=True):
        runner = TerraformRunner(
            working_dir="terraform", workspace="mays-ris", aws_context=_aws_ctx()
        )
        env = runner._terraform_env()
    assert env["AWS_REGION"] == "eu-central-1"
    assert env["AWS_PROFILE"] == "mayaws"
    assert env["TERRAFORM_WORKSPACE"] == "mays-ris"
    assert dict(os.environ) == before, "runner construction leaked into os.environ"


# Test G2 — runner without context behaves as before (backward compatible).
def test_runner_without_context_unchanged():
    from installer.terraform_runner import TerraformRunner

    # G6: read the env INSIDE the patch. Reading it after the block exits
    # picks up the real ambient environment, and since `_terraform_env()`
    # deliberately inherits os.environ, an exported AWS_PROFILE leaked in
    # and failed the assertion even though the runner injected nothing.
    with patch.dict(os.environ, _env_without_aws_profile(), clear=True):
        runner = TerraformRunner(working_dir="terraform", workspace="mays-ris")
        env = runner._terraform_env()
    assert "AWS_PROFILE" not in env, \
        "runner must not inject a profile when no context is supplied"
    assert env["TERRAFORM_WORKSPACE"] == "mays-ris"


# Test preflight — read-only validation prints identifiers, no secrets.
def test_preflight_prints_identity_without_secrets(capsys):
    import installer.ris as ris_mod

    fake = {"UserId": "AIDAX", "Account": "123456789012",
            "Arn": "arn:aws:iam::123456789012:user/tester"}
    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris", aws_profile="mayaws")
    with patch("installer.identity_context._run_sts", return_value=fake):
        assert ris_mod._cmd_preflight(ctx) == 0
    out = capsys.readouterr().out
    assert "123456789012" in out and "eu-central-1" in out
    lowered = out.lower()
    assert "secret" not in lowered and "token" not in lowered
    assert ctx.aws_context is not None and ctx.aws_context.validated


# Test preflight failure — error surfaced, exit 1, nothing swallowed.
def test_preflight_failure_returns_error(capsys):
    import installer.ris as ris_mod

    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris", aws_profile="nope")
    with patch("installer.identity_context._run_sts",
               side_effect=AwsValidationError("STS validation failed: x")):
        assert ris_mod._cmd_preflight(ctx) == 1
    assert "error" in capsys.readouterr().err.lower()


# --- Install command + backend bootstrap (CALLPATH-05) --------------------

from installer.backend import (
    BackendBootstrap,
    BackendConflictError,
    BackendNames,
)


def _fake_boto_client_factory(existing=None, tags=None):
    """Fake boto3 clients: existing={'s3': bool, 'dynamodb': bool}."""
    existing = existing or {}
    tags = tags if tags is not None else [{"Key": "Project", "Value": "mays-ris"}]
    calls = []

    class FakeS3:
        def head_bucket(self, Bucket):
            calls.append(("head_bucket", Bucket))
            if not existing.get("s3"):
                raise Exception("404 NoSuchBucket")

        def get_bucket_tagging(self, Bucket):
            return {"TagSet": tags}

        def create_bucket(self, **kwargs):
            calls.append(("create_bucket", kwargs.get("Bucket")))
            return {}

        def put_bucket_encryption(self, **kwargs):
            calls.append(("put_bucket_encryption",))
            return {}

        def put_public_access_block(self, **kwargs):
            calls.append(("put_public_access_block",))
            return {}

        def put_bucket_versioning(self, **kwargs):
            calls.append(("put_bucket_versioning",))
            return {}

        def put_bucket_tagging(self, **kwargs):
            calls.append(("put_bucket_tagging",))
            return {}

    class FakeDynamo:
        def describe_table(self, TableName):
            calls.append(("describe_table", TableName))
            if not existing.get("dynamodb"):
                raise Exception("ResourceNotFoundException")
            return {}

        def create_table(self, **kwargs):
            calls.append(("create_table", kwargs.get("TableName")))
            return {}

    def factory(service, region, profile=None):
        assert region == "eu-central-1"
        return FakeS3() if service == "s3" else FakeDynamo()

    factory.calls = calls
    return factory


# Test: naming derives from project_name (isolation), nothing invented.
def test_backend_names_derive_from_project():
    names = BackendNames.for_project("mays-ris", "dev")
    assert names.bucket == "mays-ris-tf-state-dev"
    assert names.lock_table == "mays-ris-tf-lock"
    assert names.key == "terraform.tfstate"
    other = BackendNames.for_project("mays-ris-test", "dev")
    assert other.bucket != names.bucket and other.lock_table != names.lock_table


# Test: idempotency — existing owned resources cause no create calls.
def test_bootstrap_idempotent_when_owned():
    factory = _fake_boto_client_factory(existing={"s3": True, "dynamodb": True})
    boot = BackendBootstrap(
        BackendNames.for_project("mays-ris", "dev"),
        project_name="mays-ris",
        profile="mayaws",
        client_factory=factory,
    )
    result = boot.ensure_all()
    assert result["bucket"]["created"] is False
    assert result["lock_table"]["created"] is False
    assert not any(c[0] in ("create_bucket", "create_table") for c in factory.calls)


# Test: conflict — foreign bucket is never adopted.
def test_bootstrap_conflict_on_foreign_bucket():
    factory = _fake_boto_client_factory(
        existing={"s3": True, "dynamodb": False},
        tags=[{"Key": "Project", "Value": "someone-else"}],
    )
    boot = BackendBootstrap(
        BackendNames.for_project("mays-ris", "dev"),
        project_name="mays-ris",
        client_factory=factory,
    )
    with pytest.raises(BackendConflictError):
        boot.ensure_bucket()


# Test: missing values fail before any AWS contact (installer level).
def test_install_dry_run_performs_no_mutation(capsys):
    import installer.ris as ris_mod

    fake_ctx = {"UserId": "AIDAX", "Account": "123456789012",
                "Arn": "arn:aws:iam::123456789012:user/tester"}
    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris")
    with patch("installer.ris.validate_aws_context") as v:
        v.return_value = MagicMock(account_id="123456789012", region="eu-central-1")
        with patch("subprocess.run") as run:
            assert ris_mod._cmd_install(ctx, out_file=None) == 0
            run.assert_not_called()
    out = capsys.readouterr().out
    assert "mays-ris-tf-state-dev" in out and "mays-ris-tf-lock" in out
    assert "secret" not in out.lower()


# Test: install --yes order is preflight-gated then bootstrap->init->validate->plan->apply.
def test_install_full_order_with_yes():
    import installer.ris as ris_mod

    order = []
    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris", dry_run=False, composite=False)
    with patch("installer.ris.validate_aws_context") as v, \
         patch("installer.backend.BackendBootstrap.ensure_all") as boot, \
         patch("subprocess.run") as run:
        v.return_value = MagicMock(account_id="1", region="eu-central-1")
        boot.return_value = {"bucket": {}, "lock_table": {}}
        run.return_value = _completed(["terraform"])
        with patch.object(ris_mod, "_load_plan_for_guard",
                          return_value={"resource_changes": []}):
            assert ris_mod._cmd_install(ctx, out_file="tfplan") == 0
    cmds = [" ".join(c.args[0]) for c in run.call_args_list]
    assert any("terraform init -backend-config=" in c for c in cmds)
    assert any(c == "terraform validate" for c in cmds)
    assert any("terraform plan" in c and "-var project_name=mays-ris" in c for c in cmds)
    # New behavior: apply uses plan file, not -auto-approve
    assert any("terraform apply" in c and "tfplan" in c for c in cmds)


# Test: preflight failure stops installation before any mutation.
def test_install_stops_when_preflight_fails():
    import installer.ris as ris_mod

    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris", dry_run=False)
    with patch("installer.ris.validate_aws_context",
               side_effect=__import__("installer.identity_context", fromlist=["AwsValidationError"]).AwsValidationError("bad")):
        with patch("subprocess.run") as run:
            assert ris_mod._cmd_install(ctx) == 1
            run.assert_not_called()


# --- State commands (MO statefile approach consolidated) ------------------

# Test: list/show/pull pass through with workspace resolution.
def test_state_read_commands_passthrough():
    import installer.ris as ris_mod

    with patch.dict(os.environ, _clean_env(), clear=True):
        # Backend values are explicit-only, never invented. _cmd_state now
        # inits the isolated workdir before reading, and BackendConfig raises
        # without a bucket, so a backendless context is refused with rc=2
        # (see test_state_read_commands_require_explicit_backend). This test
        # covers the pass-through itself, so it supplies the backend.
        ctx = RisInstallContext(
            project_name="mays-ris",
            backend_bucket="mays-ris-tf-state-dev",
            backend_region="eu-central-1",
            backend_lock_table="mays-ris-tf-lock",
        )
    with patch("subprocess.run") as run:
        run.return_value = _completed(["terraform"])
        assert ris_mod._cmd_state(ctx, "list") == 0
        assert ris_mod._cmd_state(ctx, "show", address="aws_s3_bucket.data") == 0
        assert ris_mod._cmd_state(ctx, "pull") == 0
    called = [" ".join(c.args[0]) for c in run.call_args_list]
    assert any("terraform state list" in c for c in called)
    assert any("terraform state show aws_s3_bucket.data" in c for c in called)
    assert any("terraform state pull" in c for c in called)
    # workspace ensured (non-default) for state commands
    assert any("workspace select mays-ris" in c for c in called)
    # backend wired up before the state read
    assert any("terraform init" in c for c in called)


# Test: reading state without explicit backend values is refused, not guessed.
def test_state_read_commands_require_explicit_backend():
    import installer.ris as ris_mod

    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris")  # no backend_*
    with patch("subprocess.run") as run:
        assert ris_mod._cmd_state(ctx, "list") == 2
        # Refused before terraform was invoked at all.
        run.assert_not_called()


# Test: show without address fails cleanly.
def test_state_show_requires_address(capsys):
    import installer.ris as ris_mod

    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris")
    assert ris_mod._cmd_state(ctx, "show") == 2


# Test: push refused in dry-run (no mutation).
def test_state_push_refused_without_yes(capsys):
    import installer.ris as ris_mod

    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris")
    with patch("subprocess.run") as run:
        assert ris_mod._cmd_state(ctx, "push", state_file="s.tfstate") == 1
        run.assert_not_called()
    assert "mutat" in capsys.readouterr().err.lower()


# Test: push requires state file even with --yes.
def test_state_push_requires_state_file():
    import installer.ris as ris_mod

    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris", dry_run=False)
    with patch("subprocess.run") as run:
        assert ris_mod._cmd_state(ctx, "push") == 2
        run.assert_not_called()


# Test: push with --yes and file issues the command.
def test_state_push_with_yes_and_file():
    import installer.ris as ris_mod

    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris", dry_run=False)
    with patch("subprocess.run") as run:
        run.return_value = _completed(["terraform"])
        assert ris_mod._cmd_state(ctx, "push", state_file="s.tfstate") == 0
    called = [" ".join(c.args[0]) for c in run.call_args_list]
    assert any("terraform state push s.tfstate" in c for c in called)


# --- Run artifacts (MO statefile routine consolidated) --------------------

from installer.artifacts import RunArtifacts, sanitize_plan_json


# Test: sanitization redacts secrets, never mutates input.
def test_sanitize_plan_json_redacts_without_mutation():
    plan = {"resource_changes": [
        {"change": {"after": {"password": "p@ss", "name": "x"},
                     "before": {"api_key": "k", "size": 3}}},
        {"change": {"after": None, "before": "scalar"}},
        "not-a-dict",
    ]}
    clean = sanitize_plan_json(plan)
    after = clean["resource_changes"][0]["change"]["after"]
    before = clean["resource_changes"][0]["change"]["before"]
    assert after["password"] == "***REDACTED***" and after["name"] == "x"
    assert before["api_key"] == "***REDACTED***" and before["size"] == 3
    assert plan["resource_changes"][0]["change"]["after"]["password"] == "p@ss"


# Test: sanitize handles missing/non-dict shapes.
def test_sanitize_plan_json_robust_shapes():
    assert sanitize_plan_json({}) == {}
    assert sanitize_plan_json({"resource_changes": "x"}) == {"resource_changes": "x"}


# Test: run dir lifecycle in isolated base (no repo pollution).
def test_run_artifacts_lifecycle_tmp(tmp_path):
    store = RunArtifacts(base_dir=str(tmp_path / "runs"))
    run_dir = store.create_run_dir("r1")
    assert (run_dir / "logs").is_dir() and (run_dir / "plans").is_dir()
    ctx_file = store.save_context(run_dir, {"project_name": "mays-ris"})
    assert ctx_file.is_file()
    plan_file = store.save_plan_copy(run_dir, {"resource_changes": []})
    assert plan_file.is_file()
    log_file = store.save_log(run_dir, "line1\n")
    assert log_file.is_file()
    store.create_run_dir("r2")
    assert [p.name for p in store.list_runs()] == ["r2", "r1"]
    assert store.cleanup_old_runs(keep_last=1) == 1
    assert [p.name for p in store.list_runs()] == ["r2"]


# Test: backend-less validate skips workspace ops (no backend to select in).
def test_validate_skips_workspace_without_backend():
    import installer.ris as ris_mod

    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris")
    with patch("subprocess.run") as run:
        run.return_value = _completed(["terraform"])
        results = ris_mod._cmd_validate(ctx)
    called = [" ".join(c.args[0]) for c in run.call_args_list]
    assert not any("workspace" in c for c in called)
    assert all(r.returncode == 0 for r in results)


def test_var_parsing_and_identity_protection():
    from installer.ris import parse_var_args
    assert parse_var_args(["a=1", "b=x=y"]) == {"a": "1", "b": "x=y"}
    assert parse_var_args([]) == {}
    assert parse_var_args(None) == {}
    with pytest.raises(ValueError):
        parse_var_args(["nonsense"])
    with pytest.raises(ValueError):
        parse_var_args(["=empty"])
    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris", environment="dev",
                                 extra_vars={"identity_email_subject": "Hi",
                                             "project_name": "EVIL",
                                             "environment": "prod"})
    vars_ = ctx.terraform_vars()
    assert vars_["identity_email_subject"] == "Hi"
    assert vars_["project_name"] == "mays-ris"
    assert vars_["environment"] == "dev"


def test_apply_forwards_vars():
    seen = {}

    def fake_run(args, **kwargs):
        seen.setdefault("cmds", []).append(list(args))
        return _completed(args)

    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(
            project_name="mays-ris", terraform_dir="terraform",
            backend_bucket="b", backend_region="r",
            dry_run=False,
            extra_vars={"identity_email_verification_enabled": "true"},
        )
    # Mock STS call to return a fixed identity
    with patch("installer.identity_context._run_sts", return_value={
        "Account": "123456789012",
        "UserId": "AIDATEST",
        "Arn": "arn:aws:iam::123456789012:user/tester"
    }):
        with patch("subprocess.run", side_effect=fake_run):
            with patch.object(ris, "_load_plan_for_guard",
                              return_value={"resource_changes": []}), \
                 patch.object(ris, "mirror_project_state",
                              return_value=None):
                results = ris._cmd_apply(ctx)
    flat = [" ".join(c) for c in seen["cmds"]]
    # New behavior: plan phase includes vars, apply phase uses plan file
    plan_cmds = [c for c in flat if c.startswith("terraform plan")]
    apply_cmds = [c for c in flat if c.startswith("terraform apply")]
    assert len(plan_cmds) == 1
    assert len(apply_cmds) == 1
    assert "-var identity_email_verification_enabled=true" in plan_cmds[0]
    assert "-var project_name=mays-ris" in plan_cmds[0]
    assert "apply" in apply_cmds[0] and ".tfplan" in apply_cmds[0]
    assert all(r.returncode == 0 for r in results)


def test_install_refuses_unsupported_through():
    import installer.ris as ris_mod

    ctx = RisInstallContext(project_name="mays-ris", dry_run=False)
    assert ris_mod._cmd_install(ctx, through="orders-deploy") == 1


def test_destroy_refuses_dry_run():
    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris-lifecycle", environment="dev")
    assert ris._cmd_destroy(ctx) == 1


def test_destroy_plan_only_is_dev2_workspace_bound_and_never_applies(tmp_path):
    from types import SimpleNamespace

    plan_path = tmp_path / "ris-dev2-destroy.tfplan"
    plan_path.write_bytes(b"mock saved plan")
    destroy_plan = {"resource_changes": [{
        "address": "aws_security_group.dev2_test",
        "type": "aws_security_group",
        "change": {
            "actions": ["delete"],
            "before": {"id": "sg-dev2-test", "tags": {"Project": "ris-dev2"}},
            "after": None,
        },
    }, {
        "address": "module.cognito[0].aws_cognito_resource_server.api",
        "type": "aws_cognito_resource_server",
        "change": {"actions": ["delete"], "before": {}, "after": None},
    }, {
        "address": "module.health_public.aws_cloudfront_distribution.health_public",
        "type": "aws_cloudfront_distribution",
        "change": {"actions": ["delete"], "before": {}, "after": None},
    }]}
    seen = []

    class FakeRunner:
        def init(self, **kwargs):
            return SimpleNamespace(command=["terraform", "init"], returncode=0,
                                   stdout="", stderr="")

        def workspace_list(self):
            return SimpleNamespace(returncode=0, stdout="  default\n* ris-dev2\n",
                                   stderr="")

        def state_pull(self):
            return SimpleNamespace(
                returncode=0,
                stdout='{"lineage":"test-lineage","serial":7}', stderr="",
            )

        def state_list(self):
            return SimpleNamespace(
                returncode=0,
                stdout="aws_security_group.dev2_test\n"
                       "module.cognito[0].aws_cognito_resource_server.api\n"
                       "module.health_public.aws_cloudfront_distribution.health_public\n",
                stderr="",
            )

        def plan(self, **kwargs):
            seen.append(("plan", kwargs))
            return SimpleNamespace(command=["terraform", "plan", "-destroy"],
                                   returncode=0, stdout="", stderr="")

        def show_json(self, path):
            return destroy_plan

        def run_and_get_result(self, args, **kwargs):
            seen.append(("run", args))
            return SimpleNamespace(command=["terraform", *args], returncode=0,
                                   stdout="", stderr="")

    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(
            project_name="ris-dev2", environment="dev", dry_run=True,
            composite=False, backend_bucket="b", backend_region="eu-central-1",
            backend_lock_table="locks", aws_profile="default",
            shared_teardown_intent="CHG-DEV2-TEARDOWN-01",
            dev2_data_disposition_ref="DATA-DEV2-APPROVED-01",
            dev2_cloudtrail_disposition="delete-approved-and-source-emptied",
            dev2_cloudtrail_disposition_ref="CT-DEV2-APPROVED-01",
        )
    ctx.make_runner = lambda: FakeRunner()
    dev2_aws_ctx = AwsExecutionContext(
        region="eu-central-1", account_id="262370457690",
        identity_arn="arn:aws:iam::262370457690:user/tester", profile="default",
    )
    with patch.object(ris, "validate_aws_context", return_value=dev2_aws_ctx), \
         patch.object(ris, "_resolve_plan_path", return_value=plan_path):
        rc = ris._cmd_destroy(ctx, out_file=str(plan_path), plan_only=True)

    assert rc == 0
    assert any(item[0] == "plan" for item in seen)
    assert not any(item[0] == "run" and item[1][0] == "apply" for item in seen)


def test_destroy_plan_only_refuses_wrong_workspace_before_aws_validation():
    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(
            project_name="ris-dev", environment="dev", composite=False,
        )
    with patch.object(ris, "validate_aws_context") as validate:
        assert ris._cmd_destroy(ctx, plan_only=True) == 1
    validate.assert_not_called()


def test_destroy_plans_and_applies_scope():
    seen = {}

    def fake_run(args, **kwargs):
        seen.setdefault("cmds", []).append(list(args))
        return _completed(args)

    class FakeCtx:
        pass

    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(
            project_name="mays-ris-lifecycle", environment="dev",
            terraform_dir="terraform", backend_bucket="b", backend_region="r",
            dry_run=False, composite=False,
            shared_teardown_intent="CHG-RIS-DESTROY-01",
        )
    destroy_plan = {"resource_changes": [{
        "address": "module.agent_transport[0].aws_sqs_queue.dispatch",
        "type": "aws_sqs_queue",
        "change": {"actions": ["delete"], "before": {}, "after": None}}]}
    with patch("subprocess.run", side_effect=fake_run):
        with patch.object(ris, "validate_aws_context", return_value=_aws_ctx()):
            with patch.object(ris, "_load_plan_for_guard",
                              return_value=destroy_plan):
                rc = ris._cmd_destroy(ctx, out_file="gone.tfplan")
    flat = [" ".join(c) for c in seen["cmds"]]
    assert rc == 0
    assert any("terraform plan -destroy" in c and "-out gone.tfplan" in c for c in flat)
    assert any(c.startswith("terraform apply gone.tfplan") for c in flat)
    assert "-var project_name=mays-ris-lifecycle" in \
        [c for c in flat if "terraform plan -destroy" in c][0]


def test_destroy_in_commands():
    assert "destroy" in ris.COMMANDS
    parsed = build_parser().parse_args(["destroy", "--yes"])
    assert parsed.command == "destroy" and parsed.yes is True
    plan_only = build_parser().parse_args([
        "--project-name", "ris-dev2", "--no-composite", "--plan-only",
        "destroy",
    ])
    assert plan_only.command == "destroy" and plan_only.plan_only is True


def test_destroy_cli_exposes_explicit_dev2_data_and_cloudtrail_dispositions():
    parsed = build_parser().parse_args([
        "--project-name", "ris-dev2", "--no-composite", "--plan-only",
        "--shared-teardown-intent", "RIS-DEV2-TEARDOWN-03",
        "--dev2-data-disposition-ref", "DATA-DEV2-01",
        "--dev2-cloudtrail-disposition", "archive-and-source-emptied",
        "--dev2-cloudtrail-disposition-ref", "CT-DEV2-01",
        "destroy",
    ])
    assert parsed.dev2_data_disposition_ref == "DATA-DEV2-01"
    assert parsed.dev2_cloudtrail_disposition == "archive-and-source-emptied"
    assert parsed.dev2_cloudtrail_disposition_ref == "CT-DEV2-01"


def test_dev2_plan_only_never_creates_a_missing_workspace(tmp_path):
    from types import SimpleNamespace

    class MissingWorkspaceRunner:
        plans = 0

        def init(self, **kwargs):
            return SimpleNamespace(returncode=0, command=["terraform", "init"],
                                   stdout="", stderr="")

        def workspace_list(self):
            return SimpleNamespace(returncode=0, stdout="  default\n",
                                   stderr="")

        def plan(self, **kwargs):
            self.plans += 1
            raise AssertionError("must not plan/create a missing workspace")

    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(
            project_name="ris-dev2", environment="dev", dry_run=True,
            composite=False, backend_bucket="b", backend_region="eu-central-1",
            backend_lock_table="locks", aws_profile="default",
        )
    runner = MissingWorkspaceRunner()
    ctx.make_runner = lambda: runner
    aws_ctx = AwsExecutionContext(
        region="eu-central-1", account_id="262370457690",
        identity_arn="arn:aws:iam::262370457690:user/tester", profile="default",
    )
    with patch.object(ris, "validate_aws_context", return_value=aws_ctx):
        assert ris._cmd_destroy(ctx, plan_only=True) == 1
    assert runner.plans == 0


def test_dev2_plan_only_blocks_if_state_serial_changes_during_plan(tmp_path):
    from types import SimpleNamespace

    plan_path = tmp_path / "dev2.tfplan"
    plan_json = {"resource_changes": [{
        "address": "aws_security_group.dev2_test",
        "type": "aws_security_group",
        "change": {"actions": ["delete"],
                    "before": {"tags": {"Project": "ris-dev2"}},
                    "after": None},
    }]}

    class ChangingStateRunner:
        pulls = 0
        applies = 0

        def init(self, **kwargs):
            return SimpleNamespace(returncode=0, command=["terraform", "init"],
                                   stdout="", stderr="")

        def workspace_list(self):
            return SimpleNamespace(returncode=0, stdout="* ris-dev2\n",
                                   stderr="")

        def state_pull(self):
            self.pulls += 1
            serial = 7 if self.pulls == 1 else 8
            return SimpleNamespace(returncode=0,
                                   stdout='{"lineage":"L","serial":%d}' % serial,
                                   stderr="")

        def state_list(self):
            return SimpleNamespace(returncode=0,
                                   stdout="aws_security_group.dev2_test\n",
                                   stderr="")

        def plan(self, **kwargs):
            plan_path.write_bytes(b"mock plan")
            return SimpleNamespace(returncode=0, command=["terraform", "plan"],
                                   stdout="", stderr="")

        def show_json(self, path):
            return plan_json

        def run_and_get_result(self, args, **kwargs):
            if args and args[0] == "apply":
                self.applies += 1
            return SimpleNamespace(returncode=0, command=args, stdout="", stderr="")

    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(
            project_name="ris-dev2", environment="dev", dry_run=True,
            composite=False, backend_bucket="b", backend_region="eu-central-1",
            backend_lock_table="locks", aws_profile="default",
            shared_teardown_intent="RIS-DEV2-TEARDOWN-03",
            dev2_data_disposition_ref="DATA-DEV2-03",
            dev2_cloudtrail_disposition="archive-and-source-emptied",
            dev2_cloudtrail_disposition_ref="CT-DEV2-03",
        )
    runner = ChangingStateRunner()
    ctx.make_runner = lambda: runner
    aws_ctx = AwsExecutionContext(
        region="eu-central-1", account_id="262370457690",
        identity_arn="arn:aws:iam::262370457690:user/tester", profile="default",
    )
    with patch.object(ris, "validate_aws_context", return_value=aws_ctx), \
         patch.object(ris, "_resolve_plan_path", return_value=plan_path):
        assert ris._cmd_destroy(ctx, out_file=str(plan_path), plan_only=True) == 1
    assert runner.applies == 0


def test_package_runs_bundle_script():
    seen = {}

    def fake_run(args, **kwargs):
        seen["args"] = list(args)
        seen["cwd"] = str(kwargs.get("cwd", ""))
        return _completed(args)

    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris", terraform_dir="terraform")
    with patch("subprocess.run", side_effect=fake_run):
        rc = ris._cmd_package(ctx, bundle="agent")
    assert rc == 0
    assert seen["args"][-2:] == ["--bundle", "agent"]
    assert seen["args"][0].endswith("python") or "python" in seen["args"][0]
    assert "build_zip.py" in seen["args"][1]


def test_package_rejects_unknown_bundle():
    with patch.dict(os.environ, _clean_env(), clear=True):
        ctx = RisInstallContext(project_name="mays-ris")
    assert ris._cmd_package(ctx, bundle="nope") == 2


def test_package_in_commands():
    assert "package" in ris.COMMANDS
    parsed = build_parser().parse_args(["package", "--bundle", "reader"])
    assert (parsed.command, parsed.bundle) == ("package", "reader")
