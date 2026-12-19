"""Verify CodeBuild's explicit Bash contract and execute Preflight locally."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import zipfile
from pathlib import Path

import yaml
from unittest import TestCase


ROOT = Path(__file__).resolve().parents[1]
PIPELINE = ROOT / "upgrade" / "pipeline"
EXPECTED_RUNTIME_MAYS = "db4f9e79980443de1cd3d5b688a33c0cf0eb771f"
EXPECTED_CANDIDATE_MAYS = "6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4"
EXPECTED_RIS = "a" * 40


def _buildspecs() -> list[tuple[Path, dict]]:
    paths = sorted(PIPELINE.glob("buildspec*.yml"))
    if len(paths) != 19:
        raise AssertionError(f"expected 19 buildspecs, found {len(paths)}")
    return [(path, yaml.safe_load(path.read_text(encoding="utf-8"))) for path in paths]


def test_all_buildspec_commands_are_bash_syntax_and_select_bash():
    bash = shutil.which("bash")
    TestCase().assertIsNotNone(bash, "Bash is required for buildspec shell verification")
    for path, spec in _buildspecs():
        assert spec["version"] == 0.2
        assert spec.get("env", {}).get("shell") == "bash", path.name
        for phase in spec.get("phases", {}).values():
            for command in phase.get("commands", []):
                result = subprocess.run(
                    [bash, "-n"], input=command, text=True, capture_output=True,
                )
                assert result.returncode == 0, f"{path.name}: {result.stderr}\n{command}"


def _make_preflight_fixture(tmp_path: Path) -> tuple[Path, Path, Path]:
    source_dir = tmp_path / "source"
    (source_dir / "scripts" / "upgrade").mkdir(parents=True)
    (source_dir / "upgrade").mkdir()
    for relative in (
        "scripts/upgrade/pipeline_source.py",
        "scripts/upgrade/pipeline_provenance.py",
        "scripts/upgrade/preflight.py",
        "upgrade/config.json",
    ):
        destination = source_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, destination)

    runtime_bundle = b"fixture-runtime-mays-bundle"
    candidate_bundle = b"fixture-candidate-mays-bundle"
    (source_dir / "mays-runtime.bundle").write_bytes(runtime_bundle)
    (source_dir / "mays-candidate.bundle").write_bytes(candidate_bundle)
    manifest = {
        "schema_version": 1,
        "ris_source_commit": EXPECTED_RIS,
        "runtime_mays_orders_commit": EXPECTED_RUNTIME_MAYS,
        "candidate_mays_orders_commit": EXPECTED_CANDIDATE_MAYS,
        "runtime_mays_bundle_sha256": hashlib.sha256(runtime_bundle).hexdigest(),
        "candidate_mays_bundle_sha256": hashlib.sha256(candidate_bundle).hexdigest(),
        "runtime_pin_promoted": False,
        "candidate_status": "QA_CANDIDATE_ONLY_NOT_DEPLOY_AUTHORIZATION",
    }
    (source_dir / "ris-source-manifest.json").write_text(
        json.dumps(manifest), encoding="utf-8",
    )
    source_zip = tmp_path / "pinned-source.zip"
    with zipfile.ZipFile(source_zip, "w") as archive:
        archive.writestr("fixture.txt", "not uploaded; local-only shell test")

    mock_bin = tmp_path / "mock-bin"
    mock_bin.mkdir()
    mock_aws = mock_bin / "aws"
    mock_aws.write_text(
        "#!/usr/bin/env bash\n"
        "set -euo pipefail\n"
        "if [[ ${MOCK_AWS_FAIL:-false} == true ]]; then exit 71; fi\n"
        "if [[ ${1:-} == s3api && ${2:-} == get-bucket-versioning ]]; then\n"
        "  printf 'Enabled\\n'\n"
        "elif [[ ${1:-} == s3api && ${2:-} == get-object ]]; then\n"
        "  while (($#)); do destination=$1; shift; done\n"
        "  cp -- \"$FIXTURE_SOURCE_ZIP\" \"$destination\"\n"
        "else\n"
        "  printf 'unexpected mocked AWS command\\n' >&2; exit 72\n"
        "fi\n",
        encoding="utf-8",
    )
    mock_aws.chmod(0o755)
    return source_dir, source_zip, mock_bin


def _run_preflight_buildspec(source_dir: Path, source_zip: Path,
                             mock_bin: Path, *, mock_failure: bool = False):
    spec = yaml.safe_load((PIPELINE / "buildspec.yml").read_text(encoding="utf-8"))
    command = spec["phases"]["build"]["commands"][0]
    env = os.environ.copy()
    env.update({
        "PATH": f"{mock_bin}{os.pathsep}{env.get('PATH', '')}",
        "CODEBUILD_SRC_DIR": str(source_dir),
        "CODEBUILD_RESOLVED_SOURCE_VERSION": "fixture-version-id",
        "RIS_APPROVED_SOURCE_VERSION_ID": "fixture-version-id",
        "RIS_APPROVED_SOURCE_COMMIT": EXPECTED_RIS,
        "RIS_APPROVED_RUNTIME_MAYS_COMMIT": EXPECTED_RUNTIME_MAYS,
        "RIS_APPROVED_CANDIDATE_MAYS_COMMIT": EXPECTED_CANDIDATE_MAYS,
        "RIS_SOURCE_ARTIFACT_SHA256": hashlib.sha256(source_zip.read_bytes()).hexdigest(),
        "RIS_SOURCE_BUCKET": "local-fixture-only",
        "RIS_SOURCE_OBJECT_KEY": "never-uploaded.zip",
        "FIXTURE_SOURCE_ZIP": str(source_zip),
        "MOCK_AWS_FAIL": "true" if mock_failure else "false",
    })
    return subprocess.run(
        [shutil.which("bash"), "-c", command], cwd=source_dir, env=env,
        text=True, capture_output=True, check=False,
    )


def test_preflight_executes_with_bash_and_creates_verified_handoff(tmp_path: Path):
    source_dir, source_zip, mock_bin = _make_preflight_fixture(tmp_path)
    result = _run_preflight_buildspec(source_dir, source_zip, mock_bin)
    assert result.returncode == 0, result.stdout + result.stderr

    handoff_path = source_dir / "handoff.json"
    assert handoff_path.is_file()
    handoff = json.loads(handoff_path.read_text(encoding="utf-8"))
    assert handoff["source_verification"]["status"] == "PASS"
    assert handoff["source_verification"]["ris_source_commit"] == EXPECTED_RIS
    assert handoff["source_verification"]["source_artifact_sha256"] == hashlib.sha256(
        source_zip.read_bytes()
    ).hexdigest()
    assert handoff["aws_mutations_allowed"] is False


def test_preflight_shell_failure_stops_without_emitting_artifact(tmp_path: Path):
    source_dir, source_zip, mock_bin = _make_preflight_fixture(tmp_path)
    result = _run_preflight_buildspec(
        source_dir, source_zip, mock_bin, mock_failure=True,
    )
    assert result.returncode != 0
    assert not (source_dir / "handoff.json").exists()
