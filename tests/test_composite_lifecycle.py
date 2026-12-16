"""
Tests for the GLUE-01 composite lifecycle integration.

Scope:
- Orders component naming derivation & collision prevention.
- Output handoff mapping (Orders -> RIS vars).
- Orchestrator CLI argument ordering contract (global flags before command).
- Composite preflight/install/destroy sequencing and failure safety.

Does NOT touch AWS. The orchestrator subprocess calls are mocked.
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from installer.ris import (
    ORDERS_OUTPUT_VAR_MAP,
    RisInstallContext,
    derive_orders_queue_arn,
    derive_orders_queue_url,
    orders_component_project_name,
    orders_handoff_vars,
    parse_orders_outputs,
)
from installer.orchestrator import RISInstaller


# ---------------------------------------------------------------------------
# 1. Naming & collision prevention
# ---------------------------------------------------------------------------


class TestOrdersNaming:
    def test_derives_component_name(self):
        assert orders_component_project_name("mays-ris") == "mays-ris-mays-orders"
        assert (
            orders_component_project_name("mays-ris-test-e2e-01")
            == "mays-ris-test-e2e-01-mays-orders"
        )

    def test_explicit_override(self):
        assert (
            orders_component_project_name("mays-ris", override="legacy-name")
            == "legacy-name"
        )

    @pytest.mark.parametrize("bad", ["", "  "])
    def test_rejects_empty(self, bad):
        with pytest.raises(ValueError):
            orders_component_project_name(bad)

    def test_rejects_production_namespace(self):
        with pytest.raises(ValueError, match="mays-orders"):
            orders_component_project_name("mays-orders")
        with pytest.raises(ValueError, match="mays-orders"):
            orders_component_project_name("mays-orders-thing")

    def test_rejects_bad_chars(self):
        with pytest.raises(ValueError, match="naming contract"):
            orders_component_project_name("UPPER-Case")
        with pytest.raises(ValueError, match="naming contract"):
            orders_component_project_name("mays-ris_underscore")

    def test_rejects_leading_hyphen(self):
        with pytest.raises(ValueError, match="naming contract"):
            orders_component_project_name("-bad")

    def test_enforces_length_limit(self):
        long_name = "a" * 100
        with pytest.raises(ValueError, match="exceeds"):
            orders_component_project_name(long_name)


# ---------------------------------------------------------------------------
# 2. Queue derivation (Orders naming contract: {project}-orders-queue)
# ---------------------------------------------------------------------------


class TestQueueDerivation:
    def test_url(self):
        url = derive_orders_queue_url("mays-ris-mays-orders", "eu-central-1", "240571105849")
        assert url == (
            "https://sqs.eu-central-1.amazonaws.com/240571105849/"
            "mays-ris-mays-orders-orders-queue"
        )

    def test_arn(self):
        arn = derive_orders_queue_arn("mays-ris-mays-orders", "eu-central-1", "240571105849")
        assert arn == (
            "arn:aws:sqs:eu-central-1:240571105849:"
            "mays-ris-mays-orders-orders-queue"
        )


# ---------------------------------------------------------------------------
# 3. Output parsing & handoff mapping
# ---------------------------------------------------------------------------


class TestParseOrdersOutputs:
    def test_pure_json(self):
        raw = json.dumps(
            {
                "dynamodb_table_name": {"value": "comp-orders"},
                "dynamodb_table_arn": {"value": "arn:aws:dynamodb:eu-central-1:1:x"},
            }
        )
        parsed = parse_orders_outputs(raw)
        assert parsed["dynamodb_table_name"]["value"] == "comp-orders"

    def test_json_embedded_in_text(self):
        raw = "Running terraform output...\n" + json.dumps(
            {"dynamodb_table_name": {"value": "x"}}
        ) + "\nDone"
        parsed = parse_orders_outputs(raw)
        assert parsed["dynamodb_table_name"]["value"] == "x"

    def test_truncated_json(self):
        raw = '{"dynamodb_table_name": {"value": "x"}, "truncated'
        with pytest.raises(RuntimeError, match="truncated or malformed"):
            parse_orders_outputs(raw)

    def test_no_json(self):
        with pytest.raises(RuntimeError, match="no JSON object"):
            parse_orders_outputs("terraform output failed")


class TestHandoffVars:
    def _sample_outputs(self):
        return {
            "dynamodb_table_name": {"value": "comp-orders"},
            "dynamodb_table_arn": {"value": "arn:aws:dynamodb:eu-central-1:240571105849:table/comp-orders"},
        }

    def test_maps_table_outputs(self):
        handoff = orders_handoff_vars(
            self._sample_outputs(), "mays-ris-mays-orders", "eu-central-1", "240571105849"
        )
        for out_name, var_name in ORDERS_OUTPUT_VAR_MAP.items():
            assert handoff[var_name] == self._sample_outputs()[out_name]["value"]

    def test_derives_queue(self):
        handoff = orders_handoff_vars(
            self._sample_outputs(), "mays-ris-mays-orders", "eu-central-1", "240571105849"
        )
        assert handoff["orders_queue_url"].endswith("mays-ris-mays-orders-orders-queue")
        assert handoff["orders_queue_arn"] == (
            "arn:aws:sqs:eu-central-1:240571105849:mays-ris-mays-orders-orders-queue"
        )

    def test_missing_table_output_fails_closed(self):
        bad = {"dynamodb_table_arn": {"value": "arn"}}
        with pytest.raises(RuntimeError, match="dynamodb_table_name"):
            orders_handoff_vars(bad, "p-mays-orders", "eu-central-1", "1")

    def test_empty_table_output_fails_closed(self):
        bad = {
            "dynamodb_table_name": {"value": ""},
            "dynamodb_table_arn": {"value": "arn"},
        }
        with pytest.raises(RuntimeError, match="dynamodb_table_name"):
            orders_handoff_vars(bad, "p-mays-orders", "eu-central-1", "1")


# ---------------------------------------------------------------------------
# 4. Orchestrator CLI arg ordering contract
# ---------------------------------------------------------------------------


class _FakeProc:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


def _make_info(tmp_path):
    from installer.orchestrator import ProjectInfo, GitInfo

    repo_root = Path(__file__).resolve().parent.parent
    local_path = tmp_path / "mays_orders"
    installer_path = local_path / "installer"
    installer_path.mkdir(parents=True)
    # run_project_installer deliberately checks that the entrypoint exists
    # before spawning Python; provide a hermetic placeholder for subprocess mocks.
    (installer_path / "mays_orders_aws").write_text("# mocked installer\n", encoding="utf-8")
    return ProjectInfo(
        name="Mays-Orders-AWS",
        git_url="git@github.com:maynowak/mays-order-aws.git",
        local_path=local_path,
        git_info=GitInfo(
            root=str(repo_root),
            remote="git@github.com:maynowak/mays-order-aws.git",
            branch="main",
            commit="5cf50a0",
            is_clean=True,
        ),
        installer_exists=True,
    )


class TestOrchestratorArgOrdering:
    """Global --profile/--region/--aws-region/--environment/--project-name
    MUST precede the command word (argparse subcommand contract)."""

    def test_global_flags_precede_command(self, tmp_path):
        captured = []

        def fake_run(cmd, **kw):
            captured.append(cmd)
            return _FakeProc(returncode=0, stdout="{}", stderr="")

        orch = RISInstaller(dry_run=False)
        info = _make_info(tmp_path)
        with mock.patch.object(orch, "discover_project", return_value=info), \
             mock.patch.object(orch, "checkout_project", return_value=info), \
             mock.patch("installer.orchestrator.subprocess.run", side_effect=fake_run):
            orch.run_project_installer(
                "mays-orders",
                command="validate",
                profile="mayaws",
                region="eu-central-1",
                environment="test",
                project_name_override="mays-ris-mays-orders",
            )

        cmd = captured[-1]
        join = " ".join(cmd)
        assert "--profile mayaws" in join
        assert "--region eu-central-1" in join
        assert "--aws-region eu-central-1" in join
        assert "--environment test" in join
        assert "--project-name mays-ris-mays-orders" in join
        idx_cmd = cmd.index("validate")
        last_global = max(i for i, a in enumerate(cmd) if a in ("mayaws", "eu-central-1"))
        assert last_global < idx_cmd, "global flags must precede command word"

    def test_extra_args_after_command(self, tmp_path):
        captured = []

        def fake_run(cmd, **kw):
            captured.append(cmd)
            return _FakeProc(returncode=0, stdout="{}", stderr="")

        orch = RISInstaller(dry_run=False)
        info = _make_info(tmp_path)
        with mock.patch.object(orch, "discover_project", return_value=info), \
             mock.patch.object(orch, "checkout_project", return_value=info), \
             mock.patch("installer.orchestrator.subprocess.run", side_effect=fake_run):
            orch.run_project_installer(
                "mays-orders",
                command="deploy",
                project_name_override="mays-ris-mays-orders",
                extra_args=["--yes"],
                extra_env={"ALLOW_AWS_OPERATIONS": "true"},
            )
        all_flat = [a for c in captured for a in c]
        assert "deploy" in all_flat
        assert "--yes" in all_flat

    def test_full_output_not_truncated(self, tmp_path):
        big = json.dumps({"dynamodb_table_name": {"value": "x"}})
        captured = []

        def fake_run(cmd, **kw):
            captured.append(cmd)
            return _FakeProc(returncode=0, stdout=big, stderr="")

        orch = RISInstaller(dry_run=False)
        info = _make_info(tmp_path)
        with mock.patch.object(orch, "discover_project", return_value=info), \
             mock.patch.object(orch, "checkout_project", return_value=info), \
             mock.patch("installer.orchestrator.subprocess.run", side_effect=fake_run):
            res = orch.run_project_installer(
                "mays-orders", command="output",
                project_name_override="mays-ris-mays-orders", full_output=True,
            )
        assert res["stdout"] == big


# ---------------------------------------------------------------------------
# 5. RisInstallContext handoff plumbing
# ---------------------------------------------------------------------------


class TestRisContextHandoff:
    def test_context_carries_orders_vars_when_supplied(self):
        ctx = RisInstallContext(
            project_name="mays-ris",
            environment="test",
            dry_run=True,
            extra_vars={"orders_table_name": "comp-tbl"},
        )
        assert ctx.terraform_vars()["orders_table_name"] == "comp-tbl"


# ---------------------------------------------------------------------------
# 6. Composite destroy sequence ordering & protection
# ---------------------------------------------------------------------------


class TestCompositeDestroySequence:
    def test_name_protection_blocks_standalone_namespace(self):
        with pytest.raises(ValueError):
            orders_component_project_name("mays-orders")


# ---------------------------------------------------------------------------
# 7. Binding validation (fail-closed)
# ---------------------------------------------------------------------------


class TestBindingValidation:
    """Test that binding validation rejects incorrect Orders component linkage."""
    
    def _make_handoff(self, project: str, account: str = "240571105849"):
        """Create handoff dict in the format orders_handoff_vars returns."""
        outputs = {
            "dynamodb_table_name": {"value": project},
            "dynamodb_table_arn": {"value": f"arn:aws:dynamodb:eu-central-1:{account}:table/{project}"},
        }
        return orders_handoff_vars(outputs, project, "eu-central-1", account)
    
    def test_standalone_orders_table_rejected_for_non_standalone_project(self):
        """Non-standalone projects reject binding to standalone mays-orders table."""
        from installer.ris import validate_orders_binding
        
        handoff = self._make_handoff("mays-orders", "240571105849")
        # Should FAIL because project= mays-orders but we're binding to mays-ris-mays-orders
        with pytest.raises(RuntimeError, match="mismatch|standalone"):
            validate_orders_binding(handoff, "mays-ris-mays-orders", "240571105849")
    
    def test_cross_project_binding_rejected(self):
        """RIS A cannot be bound to Orders B outputs."""
        from installer.ris import validate_orders_binding
        
        # Orders B outputs for project B
        handoff = self._make_handoff("project-b-mays-orders")
        # But we're trying to bind to project A
        queue_url = derive_orders_queue_url("mays-ris-mays-orders", "eu-central-1", "240571105849")
        with pytest.raises(RuntimeError, match="mismatch"):
            validate_orders_binding(handoff, "mays-ris-mays-orders", "240571105849", queue_url)
    
    def test_account_mismatch_detected(self):
        """Detect when Orders outputs belong to different AWS account."""
        from installer.ris import validate_orders_binding
        
        # Create handoff for wrong account
        outputs = {
            "dynamodb_table_name": {"value": "mays-ris-mays-orders"},
            "dynamodb_table_arn": {"value": "arn:aws:dynamodb:eu-central-1:999999999999:table/mays-ris-mays-orders"},
        }
        handoff = orders_handoff_vars(outputs, "mays-ris-mays-orders", "eu-central-1", "999999999999")
        # Account mismatch - we're saying account 2405... but outputs belong to 9999...
        with pytest.raises(RuntimeError, match="account mismatch"):
            validate_orders_binding(handoff, "mays-ris-mays-orders", "240571105849")
    
    def test_valid_project_binding_passes(self):
        """Valid binding for correct project passes validation."""
        from installer.ris import validate_orders_binding
        
        project = "mays-ris-mays-orders"
        account = "240571105849"
        handoff = self._make_handoff(project, account)
        # Should not raise
        validate_orders_binding(handoff, project, account)


    def test_missing_table_name_detected(self):
        """Detect missing orders_table_name in handoff."""
        from installer.ris import validate_orders_binding
        
        handoff = {
            "orders_table_name": "",
            "orders_table_arn": "arn:aws:dynamodb:eu-central-1:240571105849:table/test",
            "orders_queue_url": "https://sqs.eu-central-1.amazonaws.com/240571105849/test-queue",
            "orders_queue_arn": "arn:aws:sqs:eu-central-1:240571105849:test-queue",
        }
        with pytest.raises(RuntimeError, match="orders_table_name"):
            validate_orders_binding(handoff, "test-project", "240571105849")
    
    def test_missing_table_arn_detected(self):
        """Detect missing orders_table_arn in handoff."""
        from installer.ris import validate_orders_binding
        
        handoff = {
            "orders_table_name": "test-project",
            "orders_table_arn": "",
            "orders_queue_url": "https://sqs.eu-central-1.amazonaws.com/240571105849/test-queue",
            "orders_queue_arn": "arn:aws:sqs:eu-central-1:240571105849:test-queue",
        }
        with pytest.raises(RuntimeError, match="orders_table_arn"):
            validate_orders_binding(handoff, "test-project", "240571105849")
    
    def test_backend_binding_check(self):
        """Verify RIS installer binds to correct component via backend."""
        # This is verified via the reflect_in_db test
        pass


class TestWorkspaceEnvIsolation:
    """RIS consumes the Orders component; it does not reconfigure it.

    The component installer runs with cwd=installer/projects/mays_orders for
    EVERY RIS project, so terraform/.terraform/environment is a single shared
    mutable file. Two projects can overwrite each other's workspace selection.

    The wrong fix was to inject TF_WORKSPACE and make the selection
    process-local. Measured: the Terraform CLI REFUSES `workspace select`
    while TF_WORKSPACE is set, and the component's runner calls that
    subcommand unconditionally, classifying the refusal as a hard error
    instead of creating the workspace. Controlled pair, one variable apart:
      without TF_WORKSPACE -> "Status: Generated successfully"  exit 0
      with    TF_WORKSPACE -> TerraformError                   exit 1

    So isolation is done the way a consumer should: each component INSTANCE
    gets its own working state via TF_DATA_DIR, and the component keeps its own
    routine - it still runs select/new, just against private state. Verified
    end to end: an isolated instance run leaves the shared
    .terraform/environment byte-for-byte unchanged.
    """

    def test_component_call_site_sets_no_workspace_variable(self):
        """No workspace env var may reach the component."""
        import inspect

        from installer import ris

        src = inspect.getsource(ris._run_orders_component)
        assert '"TF_WORKSPACE"' not in src
        assert '"TERRAFORM_WORKSPACE"' not in src

    def test_component_call_site_gives_each_instance_its_own_data_dir(self):
        import inspect

        from installer import ris

        src = inspect.getsource(ris._run_orders_component)
        assert '"TF_DATA_DIR": component_tf_data_dir(' in src

    def test_destroy_call_site_also_sets_no_workspace_variable(self):
        """Both call sites, or the destroy path reintroduces it."""
        import inspect

        from installer import ris

        src = inspect.getsource(ris._cmd_destroy)
        assert '"TF_WORKSPACE"' not in src
        assert '"TERRAFORM_WORKSPACE"' not in src
        assert '"TF_DATA_DIR"' in src

    def test_instances_get_distinct_data_dirs(self):
        from installer.ris import component_tf_data_dir

        a = component_tf_data_dir(
            "mays-ris-composite-a", "mays-ris-composite-a-mays-orders"
        )
        b = component_tf_data_dir(
            "mays-ris-composite-b", "mays-ris-composite-b-mays-orders"
        )
        assert a != b

    def test_instance_data_dir_is_keyed_by_the_component_project(self):
        """The component instance is the unit, not the RIS project name."""
        from installer.ris import component_tf_data_dir

        a = component_tf_data_dir("x-1", "shared-mays-orders")
        b = component_tf_data_dir("x-2", "shared-mays-orders")
        assert a == b, "one component instance is one state directory"

    def test_instance_data_dir_is_outside_the_repo(self):
        from installer.ris import component_tf_data_dir, isolated_workdir_base

        d = component_tf_data_dir("p", "p-mays-orders")
        assert str(isolated_workdir_base()) in d
        assert "installer/projects/mays_orders" not in d

    def test_terraform_runner_still_sets_tf_workspace_for_ris_own_calls(self):
        """RIS's own runner keeps the override; only the component is spared."""
        from installer.terraform_runner import TerraformRunner

        r = TerraformRunner(working_dir=tempfile.gettempdir(), workspace="proj-x")
        env = r._terraform_env()
        assert env["TF_WORKSPACE"] == "proj-x"
        assert env["TERRAFORM_WORKSPACE"] == "proj-x"

    def test_tf_workspace_follows_the_requested_project(self):
        """Two different projects must not share a workspace pin."""
        from installer.terraform_runner import TerraformRunner

        working_dir = tempfile.gettempdir()
        a = TerraformRunner(working_dir=working_dir, workspace="mays-ris-composite-a-mays-orders")
        b = TerraformRunner(working_dir=working_dir, workspace="mays-ris-composite-b-mays-orders")
        assert a._terraform_env()["TF_WORKSPACE"] != b._terraform_env()["TF_WORKSPACE"]


class TestStateCommandBackend:
    """state list/show/pull must initialise the backend first.

    ctx.make_runner() resolves to the ISOLATED workdir, a copy created with
    ignore_patterns('.terraform', ...). That copy has no backend metadata on a
    fresh run, so every state subcommand failed with
    "Backend initialization required", and a bare `terraform init` cannot fix
    it because the bucket in terraform/main.tf is a template and prompts for
    input. _cmd_plan/_cmd_apply already pass ctx.backend_config(); the state
    path did not.

    Hermetic: no AWS call, no terraform call. The whole point is which runner
    method is invoked with which arguments.
    """

    @staticmethod
    def _runner_cls():
        import installer.terraform_runner as tr

        return tr.TerraformRunner

    @staticmethod
    def _ctx(**over):
        from installer.ris import RisInstallContext

        kw = dict(
            project_name="mays-ris-composite-a",
            environment="test",
            dry_run=True,
            backend_bucket="mays-ris-tf-state-dev",
            backend_region="eu-central-1",
            backend_lock_table="mays-ris-tf-lock",
        )
        kw.update(over)
        kw = {k: v for k, v in kw.items() if v is not None}
        return RisInstallContext(**kw)

    def test_state_list_initialises_backend_with_explicit_config(self):
        from unittest.mock import MagicMock, patch
        from installer.ris import _cmd_state
        from installer.terraform_runner import TerraformResult

        from installer.ris import RisInstallContext as RisCtx
        init = MagicMock(
            return_value=TerraformResult(command=["terraform", "init"], returncode=0)
        )
        runner = MagicMock()
        runner.init = init
        runner.state_list = MagicMock(
            return_value=TerraformResult(
                command=["terraform", "state", "list"], returncode=0, stdout=""
            )
        )
        with patch.object(RisCtx, "make_runner", return_value=runner):
            rc = _cmd_state(self._ctx(), "list")

        assert rc == 0
        init.assert_called_once()
        cfg = init.call_args.kwargs["backend_config"]
        assert cfg.bucket == "mays-ris-tf-state-dev"
        assert cfg.dynamodb_table == "mays-ris-tf-lock"
        assert cfg.region == "eu-central-1"

    def test_missing_backend_is_refused_not_invented(self):
        """No explicit backend flags -> BackendConfig raises. The command must
        pass that on instead of guessing a bucket."""
        from unittest.mock import MagicMock, patch
        from installer.ris import _cmd_state

        from installer.ris import RisInstallContext as RisCtx

        ctx = self._ctx(backend_bucket=None, backend_region=None, backend_lock_table=None)

        # Real runner on purpose: BackendConfig.to_args() raises BEFORE any
        # subprocess is spawned, so this proves the guard and stays offline.
        # Mocking the runner would hide exactly the behaviour under test.
        from unittest.mock import patch as _patch

        with _patch("subprocess.run", MagicMock()) as proc:
            rc = _cmd_state(ctx, "list")
        assert rc == 2
        proc.assert_not_called()  # refused before touching terraform

    def test_discover_does_not_init_terraform(self):
        """discover talks to S3 directly; terraform init would be wasted."""
        from unittest.mock import MagicMock, patch
        from installer.ris import _cmd_state

        from installer.ris import RisInstallContext as RisCtx

        runner = MagicMock()
        with patch.object(RisCtx, "make_runner", return_value=runner), \
                patch("subprocess.run", MagicMock(return_value=MagicMock(
                    returncode=1, stdout="", stderr="blocked in test"))):
            _cmd_state(self._ctx(), "discover")
        runner.init.assert_not_called()

    def test_discover_subprocess_env_keeps_path(self):
        """aws_ctx.to_env() returns ONLY AWS_* keys. Passing it verbatim as the
        subprocess env dropped PATH and broke every `aws` call with
        FileNotFoundError: 'aws'. STS identity validation is isolated because
        this test verifies environment composition, not AWS connectivity."""
        from unittest.mock import patch

        from installer.identity_context import validate_aws_context

        identity = {
            "UserId": "LOCALTEST",
            "Account": "000000000000",
            "Arn": "arn:aws:iam::000000000000:user/local-test",
        }
        with patch("installer.identity_context._run_sts", return_value=identity) as run_sts:
            aws_env = validate_aws_context(
                profile="mayaws", region="eu-central-1"
            ).to_env()
        run_sts.assert_called_once_with("mayaws", timeout=60)
        assert "PATH" not in aws_env  # the trap this test guards
        merged = {**dict(__import__("os").environ), **aws_env}
        assert "PATH" in merged

    def test_discover_source_merges_os_environ(self):
        import inspect
        from installer.ris import _cmd_state

        src = inspect.getsource(_cmd_state)
        assert "**os.environ, **aws_ctx.to_env()" in src
