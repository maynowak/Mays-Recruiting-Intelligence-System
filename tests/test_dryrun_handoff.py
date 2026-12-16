"""Dry-run must rehearse the WHOLE chain.

The problem this covers: in a dry run nothing is applied, so the component's
`terraform output` is empty and RIS has no binding to plan against. A dry run
that stops there rehearses nothing.

The fix reads the component's PLAN instead. Measured on a real composite plan
(Terraform v1.16.1):
  dynamodb_table_name -> known
  dynamodb_table_arn  -> unknown=True
Terraform cannot know a computed ARN before creation, so exactly one value is
derived - from the service's fixed ARN format - and everything else that stays
unknown must fail loudly instead of being invented.

These tests use the real captured plan JSON and never touch AWS.
"""

import json

import pytest

from installer.ris import (
    ORDERS_OUTPUT_VAR_MAP,
    _has_consumable_outputs,
    orders_handoff_vars,
    orders_outputs_from_plan,
    orders_plan_path_from_output,
    predict_orders_outputs,
)

REGION = "eu-central-1"
ACCOUNT = "240571105849"
PROJECT = "mays-ris-composite-a-mays-orders"

REAL_ARN = "arn:aws:dynamodb:eu-central-1:240571105849:table/mays-orders-terraform-locks"


def _plan():
    """A plan shaped like the measured real one."""
    return {
        "output_changes": {
            "dynamodb_table_name": {"after": PROJECT, "after_unknown": False},
            "dynamodb_table_arn": {"after": None, "after_unknown": True},
            "cognito_user_pool_id": {"after": None, "after_unknown": True},
            "lambda_function_name": {
                "after": f"{PROJECT}-handler",
                "after_unknown": False,
            },
        }
    }


class TestExtractFromPlan:
    def test_known_values_are_carried_through(self):
        out = orders_outputs_from_plan(_plan())
        assert out["dynamodb_table_name"] == PROJECT

    def test_unknown_values_become_none_not_guesses(self):
        out = orders_outputs_from_plan(_plan())
        assert out["dynamodb_table_arn"] is None

    def test_unknown_values_are_listed(self):
        out = orders_outputs_from_plan(_plan())
        assert "dynamodb_table_arn" in out["_unknown"]
        assert "dynamodb_table_name" not in out["_unknown"]

    def test_plan_without_output_changes_is_rejected(self):
        """A plan RIS cannot read must fail, not yield an empty handoff."""
        with pytest.raises(RuntimeError, match="output_changes"):
            orders_outputs_from_plan({"format_version": "1.2"})

    def test_list_valued_after_unknown_is_treated_as_unknown(self):
        plan = _plan()
        plan["output_changes"]["dynamodb_table_arn"]["after_unknown"] = ["id"]
        out = orders_outputs_from_plan(plan)
        assert out["dynamodb_table_arn"] is None
        assert "dynamodb_table_arn" in out["_unknown"]


class TestPrediction:
    def test_table_arn_is_derived_with_the_services_format(self):
        out = predict_orders_outputs(
            orders_outputs_from_plan(_plan()), PROJECT, REGION, ACCOUNT
        )
        assert out["dynamodb_table_arn"] == (
            f"arn:aws:dynamodb:{REGION}:{ACCOUNT}:table/{PROJECT}"
        )

    def test_the_format_matches_a_real_table_in_the_account(self):
        """Verified against mays-orders-terraform-locks, not assumed."""
        from installer.ris import derive_orders_table_arn

        name = REAL_ARN.rsplit("/", 1)[1]
        assert derive_orders_table_arn(name, REGION, ACCOUNT) == REAL_ARN

    def test_prediction_is_recorded_not_silent(self):
        out = predict_orders_outputs(
            orders_outputs_from_plan(_plan()), PROJECT, REGION, ACCOUNT
        )
        assert out["_predicted"] == ["dynamodb_table_arn"]

    def test_unconsumed_unknowns_do_not_block_the_rehearsal(self):
        """cognito_user_pool_id is unknown and RIS never reads it."""
        out = predict_orders_outputs(
            orders_outputs_from_plan(_plan()), PROJECT, REGION, ACCOUNT
        )
        assert "cognito_user_pool_id" in out["_unknown"]

    def test_a_required_unknown_that_is_not_derivable_raises(self):
        """The whole point: never invent a binding."""
        plan = _plan()
        # Make the NAME unknown too - now nothing is derivable.
        plan["output_changes"]["dynamodb_table_name"]["after_unknown"] = True
        out = orders_outputs_from_plan(plan)
        with pytest.raises(RuntimeError, match="table name"):
            predict_orders_outputs(out, PROJECT, REGION, ACCOUNT)

    def test_a_consumed_output_staying_unknown_raises_even_when_derivable(self):
        """The general guard, independent of the ARN special case.

        The ARN is always handled before this guard, so on its own it cannot
        fire. Here the ARN is known and the NAME is not: nothing is derivable,
        and the run must stop rather than bind RIS to a name it does not have.
        This is what protects a future output RIS starts consuming.
        """
        plan = _plan()
        plan["output_changes"]["dynamodb_table_arn"] = {
            "after": f"arn:aws:dynamodb:{REGION}:{ACCOUNT}:table/{PROJECT}",
            "after_unknown": False,
        }
        plan["output_changes"]["dynamodb_table_name"]["after_unknown"] = True
        out = orders_outputs_from_plan(plan)
        with pytest.raises(RuntimeError, match="not\\s+deterministically derivable"):
            predict_orders_outputs(out, PROJECT, REGION, ACCOUNT)

    def test_prediction_does_not_mutate_its_input(self):
        out = orders_outputs_from_plan(_plan())
        predict_orders_outputs(out, PROJECT, REGION, ACCOUNT)
        assert out["dynamodb_table_arn"] is None


class TestHandoffFromDryRun:
    def test_a_dry_run_produces_a_complete_binding(self):
        out = predict_orders_outputs(
            orders_outputs_from_plan(_plan()), PROJECT, REGION, ACCOUNT
        )
        handoff = orders_handoff_vars(out, PROJECT, REGION, ACCOUNT)
        for var in ORDERS_OUTPUT_VAR_MAP.values():
            assert handoff[var], f"{var} must not be empty in a dry run"
        assert handoff["orders_queue_url"]
        assert handoff["orders_queue_arn"]

    def test_empty_outputs_are_recognised_as_unbound(self):
        """What a real dry-run `terraform output` gives back."""
        from installer.ris import parse_orders_outputs

        assert _has_consumable_outputs({}) is False
        assert _has_consumable_outputs(parse_orders_outputs("no outputs yet\n{}\n")) is False

    def test_plan_derived_outputs_count_as_bound(self):
        out = predict_orders_outputs(
            orders_outputs_from_plan(_plan()), PROJECT, REGION, ACCOUNT
        )
        assert _has_consumable_outputs(out) is True


    def test_names_the_new_code_uses_are_imported_at_module_level(self):
        """A NameError in a rarely-run branch is invisible to the suite.

        Two real runtime failures shipped past a green suite in this area:
        checkout_project() subscripted as a dict, and `os` not imported at
        module level. Both only appear when the dry-run branch actually runs.
        So the dependency is pinned directly.
        """
        import installer.ris as ris

        for name in ("os", "json", "subprocess", "Path"):
            assert hasattr(ris, name), (
                f"{name} must be a module-level attribute of installer.ris; "
                "a function-local import hides the dependency from every other "
                "call site"
            )

    def test_no_function_shadows_os_with_a_local_import(self):
        """A local `import os` alongside a module-level one is dead weight and
        hides which imports the module actually relies on.

        Only imports INSIDE function bodies count. My first version walked
        every Import node and therefore flagged the module-level one too,
        which was itself a bug in the test, not in the code.
        """
        import ast
        import pathlib

        tree = ast.parse(pathlib.Path("installer/ris.py").read_text())
        local_os = []
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for inner in ast.walk(node):
                if isinstance(inner, ast.Import):
                    if any(alias.name == "os" for alias in inner.names):
                        local_os.append(inner.lineno)
        assert not local_os, f"redundant local 'import os' at line(s) {local_os}"


class TestPlanToJsonConversion:
    """The plan->JSON step shells out; its wiring must be pinned.

    A real bug lived here and the whole suite missed it: checkout_project()
    returns a ProjectInfo, not a dict, so `.local_path` was subscripted wrongly
    and the branch raised TypeError on first real use. Every unit test passed
    because none of them executed this path.
    """

    def test_component_dir_uses_the_object_attribute_not_a_key(self):
        """checkout_project returns ProjectInfo; local_path is an attribute.

        The AST shape is Subscript(value=Call(func=Attribute(...))), so the
        check has to look at n.value.func.attr - my first version looked at
        n.value.attr, found nothing, and passed green against the very bug it
        was written for.
        """
        import ast
        import inspect
        import textwrap

        from installer import ris

        tree = ast.parse(textwrap.dedent(inspect.getsource(ris._run_orders_component)))
        offenders = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Subscript):
                continue
            inner = node.value
            if not (isinstance(inner, ast.Call) and isinstance(inner.func, ast.Attribute)):
                continue
            if inner.func.attr == "checkout_project":
                offenders.append(node.lineno)
        assert not offenders, (
            f"checkout_project() subscripted at line(s) {offenders}; it "
            "returns a ProjectInfo object and subscripting it is a TypeError "
            "at runtime"
        )

    def test_the_component_dir_is_read_as_an_attribute(self):
        """Positive counterpart: the attribute access must exist."""
        import ast
        import inspect
        import textwrap

        from installer import ris

        tree = ast.parse(textwrap.dedent(inspect.getsource(ris._run_orders_component)))
        found = any(
            isinstance(n, ast.Attribute) and n.attr == "local_path"
            for n in ast.walk(tree)
        )
        assert found, "expected checkout_project(...).local_path to be read"

    def test_conversion_is_called_with_the_component_terraform_dir(self):
        """cwd must be the component's terraform directory, not the clone root.

        Measured: `terraform show -json` fails with 'Failed to load plugin
        schemas' from the clone root even though every provider binary is
        present.
        """
        import inspect

        from installer.ris import load_orders_plan_json

        src = inspect.getsource(load_orders_plan_json)
        assert 'os.path.join(component_dir, "terraform")' in src

    def test_relative_plan_path_is_resolved_against_the_clone_root(self):
        """The component prints .mays-installer/runs/... which is relative to
        the CLONE ROOT, not to terraform/.

        Measured: passing it through unchanged fails with 'Failed to read the
        given file as a state or plan file' - a different error from the cwd
        mistake above, and easy to mistake for it.
        """
        import inspect

        from installer.ris import load_orders_plan_json

        src = inspect.getsource(load_orders_plan_json)
        assert "resolve_plan_path(plan_path, component_dir)" in src

    def test_absolute_plan_paths_are_left_alone(self, tmp_path):
        """Resolution must not double-prefix an already absolute path."""
        from installer.ris import resolve_plan_path

        absolute = tmp_path / "runs" / "plan.tfplan"
        assert resolve_plan_path(str(absolute), "/clone") == str(absolute)

    def test_relative_plan_paths_are_anchored_to_the_clone(self):
        from installer.ris import resolve_plan_path

        got = resolve_plan_path(".mays-installer/runs/x/plans/p.tfplan", "/clone")
        assert got.replace("\\", "/") == "/clone/.mays-installer/runs/x/plans/p.tfplan"

    def test_only_a_show_json_command_is_ever_issued(self):
        """It converts a plan the component made; it must not touch state.

        Asserted on the command list via AST, not on the source text: the
        docstring of the helper itself contains the word "workspace", so a
        substring check would fail for the wrong reason - or, worse, pass for
        the wrong one if the wording changed.
        """
        import ast
        import inspect
        import textwrap

        from installer.ris import load_orders_plan_json

        tree = ast.parse(textwrap.dedent(inspect.getsource(load_orders_plan_json)))
        literals = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                if node.func.id != "_run_plain_process":
                    continue
                if not node.args or not isinstance(node.args[0], ast.List):
                    continue
                parts = [
                    el.value for el in node.args[0].elts if isinstance(el, ast.Constant)
                ]
                literals.append(parts)
        assert literals, "expected exactly one _run_plain_process call"
        for cmd in literals:
            assert cmd[:3] == ["terraform", "show", "-json"], cmd
            for forbidden in ("apply", "destroy", "init", "state", "workspace", "lock", "push", "import"):
                assert forbidden not in cmd, f"{forbidden} must never be issued here"


class TestPlanPathIsReadNotGuessed:
    """The plan path must come from the component, not from discovery.

    A concurrent component run writes its plan next to ours; globbing would let
    RIS read the wrong one.
    """

    def test_path_is_taken_from_the_deploy_instruction(self):
        stdout = (
            "Plan Summary:\n"
            "  Plan file: orders-0003.tfplan\n"
            "  Deploy with: ./Mays-Order-AWS-installer deploy --plan "
            ".mays-installer/runs/20261017-114621/plans/orders-0003.tfplan\n"
        )
        assert orders_plan_path_from_output(stdout) == (
            ".mays-installer/runs/20261017-114621/plans/orders-0003.tfplan"
        )

    def test_last_instruction_wins(self):
        """A re-plan in the same output must not hand back an older plan."""
        stdout = (
            "--plan .mays-installer/runs/OLD/plans/a.tfplan\n"
            "retrying\n"
            "--plan .mays-installer/runs/NEW/plans/b.tfplan\n"
        )
        assert orders_plan_path_from_output(stdout).startswith(
            ".mays-installer/runs/NEW"
        )

    def test_no_instruction_yields_none_not_a_guess(self):
        assert orders_plan_path_from_output("nothing here") is None

    def test_nothing_is_discovered_by_globbing(self):
        """A concurrent run must not make RIS read someone else's plan.

        Checked on the AST, not the source text: the docstring itself says
        "nothing is discovered by globbing", so a substring assertion would pass
        even if the function started globbing.
        """
        import ast
        import inspect
        import textwrap

        from installer import ris

        tree = ast.parse(textwrap.dedent(inspect.getsource(ris.orders_plan_path_from_output)))
        called = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        for forbidden in ("glob", "rglob", "listdir", "iterdir", "scandir", "walk"):
            assert forbidden not in called, f"{forbidden} would allow reading another run's plan"


class TestRealPlanFixture:
    """The captured plan from an actual composite run, if it is still around.

    Not required: the synthetic plans above mirror its measured shape. When
    the artefact is present this pins our reading of it against reality.
    """

    @pytest.fixture()
    def real_plan(self):
        import pathlib
        import tempfile

        path = pathlib.Path(tempfile.gettempdir()) / "opencode" / "mo-plan.json"
        if not path.exists():
            pytest.skip("captured real plan not present in this environment")
        return json.loads(path.read_text())

    def test_real_plan_name_is_known_and_arn_is_not(self, real_plan):
        out = orders_outputs_from_plan(real_plan)
        assert out["dynamodb_table_name"] == PROJECT
        assert out["dynamodb_table_arn"] is None
        assert "dynamodb_table_arn" in out["_unknown"]

    def test_real_plan_yields_a_usable_binding(self, real_plan):
        out = predict_orders_outputs(
            orders_outputs_from_plan(real_plan), PROJECT, REGION, ACCOUNT
        )
        handoff = orders_handoff_vars(out, PROJECT, REGION, ACCOUNT)
        assert handoff["orders_table_name"] == PROJECT
        assert handoff["orders_table_arn"].startswith("arn:aws:dynamodb:")
