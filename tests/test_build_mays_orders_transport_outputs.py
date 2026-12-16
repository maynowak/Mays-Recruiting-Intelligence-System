"""RIS-ANALYSIS-16C2-QA2: generated module result-transport output contract."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import installer.build_mays_orders_module as builder


class TransportOutputInjectionTest(unittest.TestCase):
    BASE = 'output "sqs_queue_name" {\n  value = module.sqs.queue_name\n}\n'

    def _write(self, text=BASE, name="outputs.tf"):
        self._counter += 1
        directory = Path(self.tmp.name) / f"mod{self._counter}"
        directory.mkdir()
        path = directory / name
        path.write_text(text, encoding="utf-8")
        return directory, path

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self._counter = 0

    def tearDown(self):
        self.tmp.cleanup()

    def test_injection_adds_exactly_three_references_deterministically(self):
        first, first_path = self._write()
        second, second_path = self._write()
        builder.inject_transport_outputs(first)
        builder.inject_transport_outputs(second)
        first_text = first_path.read_text(encoding="utf-8")
        second_text = second_path.read_text(encoding="utf-8")
        self.assertEqual(first_text, second_text)
        self.assertEqual(
            hashlib.sha256(first_path.read_bytes()).hexdigest(),
            hashlib.sha256(second_path.read_bytes()).hexdigest(),
        )
        for name, ref in (
            ("results_queue_url",
             "module.agent_transport[0].results_queue_url"),
            ("results_queue_arn",
             "module.agent_transport[0].results_queue_arn"),
            ("result_hmac_secret_arn",
             "module.agent_transport[0].result_hmac_secret_arn"),
        ):
            self.assertEqual(1, first_text.count(f'output "{name}"'))
            self.assertIn(ref, first_text)

    def test_duplicate_injection_fails_closed(self):
        directory, path = self._write()
        builder.inject_transport_outputs(directory)
        before = path.read_text(encoding="utf-8")
        with self.assertRaisesRegex(RuntimeError, "exportiert bereits"):
            builder.inject_transport_outputs(directory)
        self.assertEqual(before, path.read_text(encoding="utf-8"))

    def test_existing_upstream_output_fails_closed(self):
        text = self.BASE + '\noutput "results_queue_url" {\n  value = "x"\n}\n'
        directory, path = self._write(text)
        before = path.read_text(encoding="utf-8")
        with self.assertRaisesRegex(RuntimeError, "exportiert bereits"):
            builder.inject_transport_outputs(directory)
        self.assertEqual(before, path.read_text(encoding="utf-8"))

    def test_missing_output_is_rejected(self):
        with self.assertRaisesRegex(RuntimeError, "genau einmal"):
            builder.validate_transport_outputs(self.BASE)

    def test_duplicate_output_is_rejected(self):
        text = self.BASE + (
            '\noutput "results_queue_url" {\n'
            '  value = try(module.agent_transport[0].results_queue_url, "")\n'
            '}\n'
        ) * 2
        with self.assertRaisesRegex(RuntimeError, "genau einmal"):
            builder.validate_transport_outputs(text)

    def test_wrong_reference_is_rejected(self):
        text = self.BASE
        for name in builder.TRANSPORT_OUTPUT_NAMES:
            text += (
                f'\noutput "{name}" {{\n'
                f'  value = module.wrong.{name}\n'
                '}\n'
            )
        with self.assertRaisesRegex(RuntimeError, "referenziert nicht"):
            builder.validate_transport_outputs(text)

    def test_outputs_add_no_resources_permissions_or_secret_values(self):
        block = builder.TRANSPORT_OUTPUTS
        self.assertEqual(3, block.count("output "))
        for forbidden in (
            'resource "', 'data "', "aws_secretsmanager_secret",
            "secret_string", "policy", "iam", "sqs_queue",
        ):
            self.assertNotIn(forbidden, block)
        for name in builder.TRANSPORT_OUTPUT_NAMES:
            self.assertIn(f'output "{name}"', block)

    def test_active_provider_contract_excludes_candidate_ledger_requirements(self):
        source = Path(builder.__file__).read_text(encoding="utf-8")
        inject = source.index("inject_transport_outputs(TEMP_MODULE_DIR)")
        validate = source.index("validate_generated_contract(\n            TEMP_MODULE_DIR,")
        self.assertLess(inject, validate)
        self.assertIn('required_outputs_count = 23', source)
        self.assertIn('if include_erasure_ledger:', source)
        self.assertIn('candidate_ledger_contract = (source_root / "provider-candidate.json").is_file()', source)
        self.assertIn('"erasure_ledger_table_name"', source)
        self.assertIn('"erasure_ledger_table_arn"', source)
        for name in builder.TRANSPORT_OUTPUT_NAMES:
            self.assertIn(f'"{name}"', source)

    def test_terraform_lookup_uses_cross_platform_path_resolution(self):
        with patch.object(builder.shutil, "which", return_value="/usr/bin/terraform") as which:
            self.assertEqual("/usr/bin/terraform", builder._terraform_exe())
        which.assert_called_once_with("terraform")


class PatchFreeContractDetectionTest(unittest.TestCase):
    """MO 03B (db4f9e7+) is detected from its generated files only."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _module(self, outputs=True, variable=True, merge=True):
        root = self.root
        (root / "modules" / "lambda").mkdir(parents=True)
        output_blocks = "\n".join(
            f'output "{name}" {{\n  value = try(module.agent_transport[0].{name}, "")\n}}\n'
            for name in builder.TRANSPORT_OUTPUT_NAMES
        ) if outputs else 'output "sqs_queue_name" {\n  value = "x"\n}\n'
        variable_block = ('variable "additional_environment" {\n  type = map(string)\n}\n'
                          if variable else "")
        lambda_main = ('variables = merge({\n  ORDERS_TABLE = "x"\n}, '
                       'var.additional_environment)\n' if merge else
                       'variables = { ORDERS_TABLE = "x" }\n')
        (root / "outputs.tf").write_text(output_blocks, encoding="utf-8")
        (root / "variables.tf").write_text(variable_block, encoding="utf-8")
        (root / "modules" / "lambda" / "main.tf").write_text(
            lambda_main, encoding="utf-8")
        return root

    def test_complete_contract_is_patch_free(self):
        self.assertTrue(builder.is_patch_free_contract(self._module()))

    def test_missing_transport_output_falls_back_to_legacy(self):
        self.assertFalse(builder.is_patch_free_contract(self._module(outputs=False)))

    def test_missing_additional_environment_falls_back_to_legacy(self):
        self.assertFalse(builder.is_patch_free_contract(self._module(variable=False)))

    def test_missing_env_merge_falls_back_to_legacy(self):
        self.assertFalse(builder.is_patch_free_contract(self._module(merge=False)))

    def test_incomplete_module_falls_back_to_legacy(self):
        self.assertFalse(builder.is_patch_free_contract(self.root / "absent"))

    def test_optional_lambda_log_output_is_safe_when_monitoring_disabled(self):
        module = self._module()
        outputs = module / "modules" / "lambda" / "outputs.tf"
        outputs.write_text(
            'output "log_group_name" {\n'
            '  value       = aws_cloudwatch_log_group.handler[0].name\n'
            '}\n', encoding="utf-8",
        )
        builder.make_optional_lambda_log_output_safe(module)
        patched = outputs.read_text(encoding="utf-8")
        self.assertIn(
            'try(aws_cloudwatch_log_group.handler[0].name, "")', patched
        )
        before = patched
        builder.make_optional_lambda_log_output_safe(module)
        self.assertEqual(before, outputs.read_text(encoding="utf-8"))

    def test_optional_lambda_log_output_patch_fails_closed_on_contract_drift(self):
        module = self._module()
        outputs = module / "modules" / "lambda" / "outputs.tf"
        outputs.write_text('output "log_group_name" { value = "changed" }\n',
                           encoding="utf-8")
        with self.assertRaisesRegex(RuntimeError, "changed"):
            builder.make_optional_lambda_log_output_safe(module)


class CandidateSourceValidationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.commit = "922e7e9873550b4e2a08e847230a57d94c03f4e7"
        candidate_artifact = self.root / "lambda" / "dist" / "lambda.zip"
        candidate_artifact.parent.mkdir(parents=True)
        candidate_artifact.write_bytes(b"exact candidate artifact")
        artifact_sha = hashlib.sha256(candidate_artifact.read_bytes()).hexdigest()
        (self.root / "provider-candidate.json").write_text(
            json.dumps({
                "candidate_id": "mo-ris-dsgvo-integration-05",
                "version": "0.1.0-alpha.2",
                "artifacts_sha256": {
                    "lambda/dist/lambda.zip": artifact_sha,
                },
            }),
            encoding="utf-8",
        )
        qa_registry = self.root / "installer" / "mays-orders-test-versions.json"
        qa_registry.parent.mkdir(parents=True)
        qa_registry.write_text(json.dumps({
            "versions": {"dsgvo_candidate": {
                "candidate_id": "mo-ris-dsgvo-integration-05",
                "version": "0.1.0-alpha.2",
                "commit": self.commit,
            }},
        }), encoding="utf-8")
        self.root_patch = patch.object(builder, "RIS_ROOT", self.root)
        self.root_patch.start()

    def tearDown(self):
        self.root_patch.stop()
        self.tmp.cleanup()

    def test_candidate_requires_matching_versioned_manifest(self):
        with self.assertRaisesRegex(RuntimeError, "ID/version"):
            builder.validate_candidate_source(self.root, "wrong-id")

    @patch("installer.build_mays_orders_module.subprocess.run")
    def test_candidate_requires_exact_clean_expected_origin(self, run):
        from subprocess import CompletedProcess

        run.side_effect = [
            CompletedProcess([], 0, self.commit + "\n", ""),
            CompletedProcess([], 0, "https://github.com/maynowak/mays-order-aws.git\n", ""),
            CompletedProcess([], 0, "", ""),
        ]
        self.assertEqual(
            self.root.resolve(),
            builder.validate_candidate_source(
                self.root, "mo-ris-dsgvo-integration-05"),
        )
        self.assertEqual(3, run.call_count)

    @patch("installer.build_mays_orders_module.subprocess.run")
    def test_candidate_origin_host_spoof_is_rejected(self, run):
        from subprocess import CompletedProcess

        run.side_effect = [
            CompletedProcess([], 0, self.commit + "\n", ""),
            CompletedProcess(
                [], 0,
                "https://example.test/github.com/maynowak/mays-order-aws.git",
                "",
            ),
        ]
        with self.assertRaisesRegex(RuntimeError, "origin"):
            builder.validate_candidate_source(
                self.root, "mo-ris-dsgvo-integration-05")

    @patch("installer.build_mays_orders_module.subprocess.run")
    def test_candidate_commit_must_match_registered_qa_sha(self, run):
        from subprocess import CompletedProcess

        run.side_effect = [
            CompletedProcess([], 0, "a" * 40 + "\n", ""),
            CompletedProcess(
                [], 0, "https://github.com/maynowak/mays-order-aws.git", ""),
        ]
        with self.assertRaisesRegex(RuntimeError, "registered exact QA SHA"):
            builder.validate_candidate_source(
                self.root, "mo-ris-dsgvo-integration-05")

    @patch("installer.build_mays_orders_module.subprocess.run")
    def test_candidate_artifact_must_match_manifest_sha(self, run):
        from subprocess import CompletedProcess

        run.side_effect = [
            CompletedProcess([], 0, self.commit + "\n", ""),
            CompletedProcess(
                [], 0, "https://github.com/maynowak/mays-order-aws.git", ""),
        ]
        artifact = self.root / "lambda" / "dist" / "lambda.zip"
        artifact.write_bytes(b"changed candidate artifact")
        with self.assertRaisesRegex(RuntimeError, "artifact SHA"):
            builder.validate_candidate_source(
                self.root, "mo-ris-dsgvo-integration-05")

    @patch("installer.build_mays_orders_module.subprocess.run")
    def test_dirty_candidate_fails_closed(self, run):
        from subprocess import CompletedProcess

        run.side_effect = [
            CompletedProcess([], 0, self.commit + "\n", ""),
            CompletedProcess([], 0, "https://github.com/maynowak/mays-order-aws.git", ""),
            CompletedProcess([], 0, " M lambda/src/index.py\n", ""),
        ]
        with self.assertRaisesRegex(RuntimeError, "clean and committed"):
            builder.validate_candidate_source(
                self.root, "mo-ris-dsgvo-integration-05")

    def test_candidate_build_cannot_replace_active_module_directory(self):
        active = self.root / "active-module"
        active.mkdir()
        sentinel = active / "keep.txt"
        sentinel.write_text("active module", encoding="utf-8")
        with patch.object(builder, "TARGET_MODULE_DIR", active):
            with self.assertRaisesRegex(RuntimeError, "must not replace"):
                builder.build_module(
                    "ris-dev2", False, source_root=self.root,
                    candidate_output=active,
                )
        self.assertEqual("active module", sentinel.read_text(encoding="utf-8"))


class BuilderToolResolutionTest(unittest.TestCase):
    @patch("installer.build_mays_orders_module.shutil.which")
    def test_terraform_is_resolved_from_path_on_any_platform(self, which):
        which.return_value = "/usr/bin/terraform"
        self.assertEqual("/usr/bin/terraform", builder._terraform_exe())
        which.assert_called_once_with("terraform")

    @patch("installer.build_mays_orders_module.subprocess.run")
    def test_git_commands_use_path_without_windows_executable_rewrite(self, run):
        from subprocess import CompletedProcess

        run.return_value = CompletedProcess(["git", "status"], 0, "", "")
        builder.run(["git", "status"])
        self.assertEqual("git", run.call_args.args[0][0])


if __name__ == "__main__":
    unittest.main()
