"""MO-INSTALLER-PLAN-METADATA-CONSOLIDATION-01 (RIS side) regression tests.

Offline only: no Terraform, no AWS. Contract: Mays-Orders-AWS
``docs/contracts/INSTALLER-PLAN-AND-METADATA-CONTRACT.md``.
"""

import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from installer.ris import RisInstallContext, _plan_output_path, _verify_saved_plan  # noqa: E402


class TestModuleEntryPoint(unittest.TestCase):
    def test_python_dash_m_installer_runs_cli(self):
        # Regression: the entry point used to call a non-existent method and
        # exit 0 without doing anything.
        proc = subprocess.run(
            [sys.executable, "-m", "installer", "--help"],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("usage", (proc.stdout + proc.stderr).lower())


class TestPlanOutputResolution(unittest.TestCase):
    def test_absent_out_uses_plans_dir(self):
        d = Path(tempfile.gettempdir()) / "plans-x"
        self.assertEqual(_plan_output_path(d, None, "ws"), d / "ws-plan.tfplan")

    def test_relative_out_resolves_against_plans_dir(self):
        d = Path(tempfile.gettempdir()) / "plans-x"
        self.assertEqual(_plan_output_path(d, "a.tfplan", "ws"), d / "a.tfplan")

    def test_absolute_out_is_kept(self):
        d = Path(tempfile.gettempdir()) / "plans-x"
        absolute_out = Path(tempfile.gettempdir()) / "absolute-plan.tfplan"
        self.assertEqual(_plan_output_path(d, str(absolute_out), "ws"), absolute_out)


class TestSavedPlanVerification(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.plans = Path(self._tmp.name) / "plans"
        self.plans.mkdir()
        self.payload = b"approved-plan-bytes"
        (self.plans / "x.tfplan").write_bytes(self.payload)
        self.sha = hashlib.sha256(self.payload).hexdigest()

    def tearDown(self):
        self._tmp.cleanup()

    def test_relative_out_is_resolved_and_hash_checked(self):
        path, digest = _verify_saved_plan(
            "x.tfplan", self.sha, "approval-1", plans_dir=self.plans)
        self.assertEqual(path, (self.plans / "x.tfplan").resolve())
        self.assertEqual(digest, self.sha)

    def test_hash_mismatch_is_rejected(self):
        with self.assertRaises(RuntimeError):
            _verify_saved_plan("x.tfplan", "0" * 64, "approval-1", plans_dir=self.plans)

    def test_missing_approval_is_rejected(self):
        with self.assertRaises(RuntimeError):
            _verify_saved_plan("x.tfplan", self.sha, "  ", plans_dir=self.plans)


class TestPlanSurvivesWorkdirRefresh(unittest.TestCase):
    """A plan saved by one invocation must still exist for the next one."""

    def test_plans_dir_is_not_wiped_by_isolated_workdir_refresh(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            tf = tmp / "terraform"
            tf.mkdir()
            (tf / "main.tf").write_text("terraform {}\n", encoding="utf-8")
            base = tmp / "workdirs"

            first = RisInstallContext(
                project_name="proj", environment="dev",
                terraform_dir=str(tf), _workdir_base=str(base),
            )
            first._ensure_isolated_workdir()
            plan = first.plans_dir / "ws-plan.tfplan"
            plan.parent.mkdir(parents=True, exist_ok=True)
            plan.write_bytes(b"saved-plan")

            # second invocation: new process-like context, same base
            second = RisInstallContext(
                project_name="proj", environment="dev",
                terraform_dir=str(tf), _workdir_base=str(base),
            )
            second._ensure_isolated_workdir()
            self.assertTrue(plan.exists(), "saved plan was wiped by workdir refresh")


if __name__ == "__main__":
    unittest.main()
