"""Keep CodeBuild installs independent of optional developer typing tools."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import yaml
import pytest
from unittest import TestCase


ROOT = Path(__file__).resolve().parents[1]
PIPELINE = ROOT / "upgrade" / "pipeline"


def _buildspecs() -> list[tuple[Path, dict]]:
    paths = sorted(PIPELINE.glob("buildspec*.yml"))
    if len(paths) != 19:
        raise AssertionError(f"expected 19 buildspecs, found {len(paths)}")
    return [(path, yaml.safe_load(path.read_text(encoding="utf-8"))) for path in paths]


def test_pipeline_requirements_preserve_base_constraints_without_optional_typing():
    base = {
        line.strip()
        for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    pipeline = {
        line.strip()
        for line in (ROOT / "requirements-pipeline.txt").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    TestCase().assertTrue(pipeline)
    assert pipeline <= base
    assert "mypy>=1.10.0" in base
    assert not any(line.lower().startswith("types-all") for line in base)
    assert not any(line.lower().startswith(("mypy", "types-all")) for line in pipeline)


def test_all_buildspec_dependency_installs_use_pipeline_profile():
    installs = []
    for path, spec in _buildspecs():
        for phase in spec.get("phases", {}).values():
            for command in phase.get("commands", []):
                for line in command.splitlines():
                    if "pip install" in line:
                        installs.append((path.name, line))
    assert len(installs) == 9
    for name, line in installs:
        assert "requirements-pipeline.txt" in line, (name, line)
        assert "requirements.txt" not in line.replace("requirements-pipeline.txt", "")


def test_candidate_failure_keeps_exit_code_and_uploadable_status_artifact(tmp_path: Path):
    bash = shutil.which("bash")
    assert bash, "Bash is required for buildspec shell verification"
    spec = yaml.safe_load((PIPELINE / "buildspec-candidate.yml").read_text(encoding="utf-8"))
    command = spec["phases"]["build"]["commands"][0]
    assert command.index("mkdir -p \"$report_dir\"") < command.index("python -m pip install")
    terraform_install = command.index(
        'bash "$CODEBUILD_SRC_DIR/upgrade/pipeline/install-terraform.sh"'
    )
    assert command.index("python -m pip install") < terraform_install
    assert terraform_install < command.index(
        'python -m module_builder build --target "$CODEBUILD_SRC_DIR/terraform/modules/mays_orders"'
    )
    assert terraform_install < command.index('python -m module_builder build --target "$module_dir"')
    assert 'terraform version | grep -F "Terraform v1.17.0"' in command
    assert "candidate-attempt-status.json" in spec["artifacts"]["files"]
    assert 'git clone --quiet "$source_dir" "$build_source_dir"' in command
    assert '(cd "$build_source_dir" && python lambda/build_zip.py' in command
    assert '--mays-source "$source_dir"' in command
    assert 'python "$CODEBUILD_SRC_DIR/lambda/build_zip.py" --bundle agent' in command
    assert '"$CODEBUILD_SRC_DIR/mays-runtime.bundle"' in command
    assert 'terraform/modules/mays_orders' in command

    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    fake_python = fake_bin / "python"
    fake_python.write_text(
        "#!/usr/bin/env bash\n"
        "if [[ ${1:-} == - ]]; then cat >/dev/null; exit 0; fi\n"
        "if [[ ${1:-} == -m && ${2:-} == pip ]]; then exit 86; fi\n"
        "exit 87\n",
        encoding="utf-8",
    )
    fake_python.chmod(0o755)
    source = tmp_path / "source"
    source.mkdir()
    env = os.environ.copy()
    env.update({
        "PATH": f"{fake_bin}{os.pathsep}{env.get('PATH', '')}",
        "CODEBUILD_SRC_DIR": str(source),
        "CODEBUILD_RESOLVED_SOURCE_VERSION": "fixture-version",
        "CODEBUILD_SRC_DIR_preflight": str(tmp_path / "preflight"),
        "RIS_APPROVED_SOURCE_COMMIT": "a" * 40,
        "RIS_APPROVED_SOURCE_VERSION_ID": "fixture-version",
        "RIS_APPROVED_RUNTIME_MAYS_COMMIT": "b" * 40,
        "RIS_APPROVED_CANDIDATE_MAYS_COMMIT": "c" * 40,
        "RIS_SOURCE_ARTIFACT_SHA256": "d" * 64,
    })
    result = subprocess.run(
        [bash, "-c", command], cwd=ROOT, env=env,
        text=True, capture_output=True, check=False,
    )
    assert result.returncode == 86, result.stdout + result.stderr
    status_path = source / "output" / "candidate-attempt-status.json"
    assert status_path.is_file()
    assert json.loads(status_path.read_text(encoding="utf-8")) == {
        "schema_version": 1,
        "status": "FAILED",
        "exit_code": 86,
    }


def test_terraform_installer_checksum_manifest_uses_downloaded_archive_name():
    script = (PIPELINE / "install-terraform.sh").read_text(encoding="utf-8")
    assert 'archive="terraform_${version}_${platform}.zip"' in script
    assert '"$base/$archive" -o "$tmp/$archive"' in script
    assert 'grep "$archive$" SHA256SUMS | sha256sum --check --status' in script
    assert 'unzip -q "$tmp/$archive"' in script


def test_build_failure_keeps_exit_code_and_uploadable_status_artifact(tmp_path: Path):
    bash = shutil.which("bash")
    assert bash, "Bash is required for buildspec shell verification"
    spec = yaml.safe_load((PIPELINE / "buildspec-build.yml").read_text(encoding="utf-8"))
    command = spec["phases"]["build"]["commands"][0]
    assert command.index("mkdir -p \"$report_dir\"") < command.index("install-terraform.sh")
    assert "build-attempt-status.json" in spec["artifacts"]["files"]

    source = tmp_path / "source"
    source.mkdir()
    env = os.environ.copy()
    env.update({"CODEBUILD_SRC_DIR": str(source)})
    wrapped = (
        "bash() { if [[ ${1:-} == upgrade/pipeline/install-terraform.sh ]]; "
        "then return 87; fi; return 88; }\n" + command
    )
    result = subprocess.run(
        [bash, "-c", wrapped], cwd=ROOT, env=env,
        text=True, capture_output=True, check=False,
    )
    assert result.returncode == 87, result.stdout + result.stderr
    status_path = source / "output" / "build-attempt-status.json"
    assert json.loads(status_path.read_text(encoding="utf-8")) == {
        "schema_version": 1,
        "status": "FAILED",
        "exit_code": 87,
    }


def test_disabled_runtime_plan_guard_fails_before_external_commands(tmp_path: Path):
    bash = shutil.which("bash")
    assert bash, "Bash is required for buildspec shell verification"
    spec = yaml.safe_load((PIPELINE / "buildspec-plan.yml").read_text(encoding="utf-8"))
    command = spec["phases"]["build"]["commands"][0]
    assert command.index("mkdir -p \"$output\"") < command.index("test \"$RIS_RUNTIME_TARGET_ACCESS_ENABLED\"")
    assert "plan-attempt-status.json" in spec["artifacts"]["files"]
    env = os.environ.copy()
    env.update({"CODEBUILD_SRC_DIR": str(tmp_path), "RIS_RUNTIME_TARGET_ACCESS_ENABLED": "false"})
    result = subprocess.run(
        [bash, "-c", command], cwd=ROOT, env=env,
        text=True, capture_output=True, check=False,
    )
    assert result.returncode == 2, result.stdout + result.stderr
    assert "TARGET ACCESS STOP" in result.stderr
    status_path = tmp_path / "output" / "plan-attempt-status.json"
    assert json.loads(status_path.read_text(encoding="utf-8")) == {
        "schema_version": 1,
        "status": "FAILED",
        "exit_code": 2,
    }


def test_validate_extracts_deployment_before_installing_packaged_terraform_script():
    spec = yaml.safe_load((PIPELINE / "buildspec-validate.yml").read_text(encoding="utf-8"))
    command = spec["phases"]["build"]["commands"][0]
    assert command.index('unzip -q "$CODEBUILD_SRC_DIR/deployment-package.zip"') < command.index(
        'bash "$workspace/source/upgrade/pipeline/install-terraform.sh"'
    )
    assert 'bash "$CODEBUILD_SRC_DIR/upgrade/pipeline/install-terraform.sh"' not in command
    assert 'test -s "$CODEBUILD_SRC_DIR/build-handoff.json"' in command
    assert 'cp "$CODEBUILD_SRC_DIR/build-handoff.json" build-handoff.json' not in command


@pytest.mark.parametrize(
    ("buildspec", "package"),
    [
        ("buildspec-plan.yml", "validated-package.zip"),
        ("buildspec-apply.yml", "deployment-package.zip"),
        ("buildspec-verify.yml", "deployment-package.zip"),
    ],
)
def test_runtime_stages_extract_package_before_installing_terraform(buildspec, package):
    spec = yaml.safe_load((PIPELINE / buildspec).read_text(encoding="utf-8"))
    command = spec["phases"]["build"]["commands"][0]
    extraction = f'unzip -q "$CODEBUILD_SRC_DIR/{package}" -d "$workspace/source"'
    install = 'bash "$workspace/source/upgrade/pipeline/install-terraform.sh"'

    assert command.index(extraction) < command.index(install)
    assert 'bash "$CODEBUILD_SRC_DIR/upgrade/pipeline/install-terraform.sh"' not in command


def test_plan_passes_plain_strings_and_json_encodes_structured_terraform_vars():
    spec = yaml.safe_load((PIPELINE / "buildspec-plan.yml").read_text(encoding="utf-8"))
    command = spec["phases"]["build"]["commands"][0]

    assert "rendered = value if isinstance(value, str) else json.dumps(value, separators=(\",\", \":\"))" in command
