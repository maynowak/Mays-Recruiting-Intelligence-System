"""Run the read-only CodeBuild acceptance stages against local fixtures only."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]
RUNTIME_MAYS = "db4f9e79980443de1cd3d5b688a33c0cf0eb771f"
CANDIDATE_MAYS = "6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4"
FIXTURE_VERSION_ID = "LOCAL_FIXTURE_VERSION_ID_NOT_S3_EVIDENCE"


def _build_command(spec_path: Path) -> str:
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    commands = spec.get("phases", {}).get("build", {}).get("commands", [])
    if len(commands) != 1 or not isinstance(commands[0], str):
        raise ValueError(f"expected one multiline build command in {spec_path}")
    return commands[0]


def _run_stage(name: str, buildspec: Path, cwd: Path, env: dict[str, str], logs: Path,
               expected: int = 0) -> None:
    command = _build_command(buildspec)
    result = subprocess.run(
        ["bash", "-c", command], cwd=cwd, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False,
    )
    log_path = logs / f"{name}.log"
    log_path.write_bytes(result.stdout)
    if result.returncode != expected:
        tail = result.stdout[-12000:].decode("utf-8", errors="replace")
        raise RuntimeError(f"{name} returned {result.returncode}, expected {expected}\n{tail}")
    print(f"{name}: exit={result.returncode} ({log_path})")


def _copy_artifacts(source: Path, target: Path, names: tuple[str, ...]) -> None:
    target.mkdir(parents=True, exist_ok=True)
    for name in names:
        path = source / name
        if not path.is_file():
            raise FileNotFoundError(f"expected stage artifact is missing: {path}")
        shutil.copy2(path, target / name)


def run(source_zip: Path, work: Path) -> dict[str, object]:
    source_zip, work = source_zip.resolve(), work.resolve()
    if not source_zip.is_file():
        raise FileNotFoundError(source_zip)
    if work.exists():
        raise FileExistsError(f"refusing to overwrite local acceptance workdir: {work}")
    work.mkdir(parents=True)
    logs = work / "logs"
    logs.mkdir()
    source = work / "source"
    source.mkdir()
    preflight_artifacts = work / "preflight-artifacts"
    candidate_artifacts = work / "candidate-artifacts"
    build_artifacts = work / "build-artifacts"
    validate_artifacts = work / "validate-artifacts"
    shim_dir = work / "local-aws-shim"
    shim_dir.mkdir()
    empty_config = work / "empty-aws-config"
    empty_credentials = work / "empty-aws-credentials"
    empty_config.write_text("", encoding="utf-8")
    empty_credentials.write_text("", encoding="utf-8")

    with zipfile.ZipFile(source_zip) as archive:
        if archive.testzip() is not None:
            raise ValueError("source ZIP CRC check failed")
        archive.extractall(source)

    aws_shim = shim_dir / "aws"
    aws_shim.write_text(
        "#!/usr/bin/env bash\n"
        "set -euo pipefail\n"
        "if [[ ${1:-} == s3api && ${2:-} == get-bucket-versioning ]]; then "
        "printf 'Enabled\\n'; exit 0; fi\n"
        "if [[ ${1:-} == s3api && ${2:-} == get-object ]]; then "
        "destination=\"${@: -1}\"; cp -- \"$LOCAL_FIXTURE_SOURCE_ZIP\" \"$destination\"; "
        "printf '{\\\"VersionId\\\":\\\"LOCAL_FIXTURE_VERSION_ID_NOT_S3_EVIDENCE\\\"}\\n'; exit 0; fi\n"
        "printf 'unexpected AWS CLI invocation blocked by local shim\\n' >&2; exit 72\n",
        encoding="utf-8",
    )
    aws_shim.chmod(0o755)

    manifest_path = source / "ris-source-manifest.json"
    source_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    source_commit = source_manifest["ris_source_commit"]
    source_sha256 = hashlib.sha256(source_zip.read_bytes()).hexdigest()
    if source_manifest["runtime_mays_orders_commit"] != RUNTIME_MAYS:
        raise ValueError("runtime Mays pin changed in packaged source")
    if source_manifest["candidate_mays_orders_commit"] != CANDIDATE_MAYS:
        raise ValueError("candidate Mays pin changed in packaged source")

    base_env = os.environ.copy()
    for key in tuple(base_env):
        if key.startswith("AWS_"):
            base_env.pop(key, None)
    base_env.update({
        "PATH": str(shim_dir) + os.pathsep + base_env.get("PATH", ""),
        "AWS_EC2_METADATA_DISABLED": "true",
        "AWS_CONFIG_FILE": str(empty_config),
        "AWS_SHARED_CREDENTIALS_FILE": str(empty_credentials),
        "LOCAL_FIXTURE_SOURCE_ZIP": str(source_zip),
        "RIS_SOURCE_BUCKET": "local-fixture-only",
        "RIS_SOURCE_OBJECT_KEY": "source.zip",
        "RIS_APPROVED_SOURCE_VERSION_ID": FIXTURE_VERSION_ID,
        "CODEBUILD_RESOLVED_SOURCE_VERSION": FIXTURE_VERSION_ID,
        "RIS_APPROVED_SOURCE_COMMIT": source_commit,
        "RIS_APPROVED_RUNTIME_MAYS_COMMIT": RUNTIME_MAYS,
        "RIS_APPROVED_CANDIDATE_MAYS_COMMIT": CANDIDATE_MAYS,
        "RIS_SOURCE_ARTIFACT_SHA256": source_sha256,
        "TF_IN_AUTOMATION": "true",
    })

    preflight_env = {**base_env, "CODEBUILD_SRC_DIR": str(source)}
    _run_stage("preflight", ROOT / "upgrade/pipeline/buildspec.yml", source,
               preflight_env, logs)
    _copy_artifacts(source, preflight_artifacts, ("handoff.json",))

    candidate_env = {
        **base_env,
        "CODEBUILD_SRC_DIR": str(source),
        "CODEBUILD_SRC_DIR_preflight": str(preflight_artifacts),
    }
    _run_stage("candidate-evidence", ROOT / "upgrade/pipeline/buildspec-candidate.yml",
               source, candidate_env, logs)
    candidate_output = source / "output"
    _copy_artifacts(candidate_output, candidate_artifacts, (
        "candidate-attempt-status.json", "candidate-evidence.json",
        "candidate-module-hashes.json", "upgrade-gate.json",
    ))

    build_env = {
        **base_env,
        "CODEBUILD_SRC_DIR": str(source),
        "CODEBUILD_SRC_DIR_preflight": str(preflight_artifacts),
        "CODEBUILD_SRC_DIR_candidate_evidence": str(candidate_artifacts),
    }
    _run_stage("build-package", ROOT / "upgrade/pipeline/buildspec-build.yml",
               source, build_env, logs)
    _copy_artifacts(candidate_output, build_artifacts, (
        "build-attempt-status.json", "deployment-package.zip", "build-handoff.json",
    ))

    validate_env = {**base_env, "CODEBUILD_SRC_DIR": str(build_artifacts)}
    _run_stage("validate", ROOT / "upgrade/pipeline/buildspec-validate.yml",
               build_artifacts, validate_env, logs)
    _copy_artifacts(build_artifacts, validate_artifacts,
                    ("validated-package.zip", "build-handoff.json"))

    plan_env = {
        **base_env,
        "CODEBUILD_SRC_DIR": str(source),
        "RIS_RUNTIME_TARGET_ACCESS_ENABLED": "false",
    }
    _run_stage("disabled-plan-guard", ROOT / "upgrade/pipeline/buildspec-plan.yml",
               source, plan_env, logs, expected=2)
    status_path = source / "output" / "plan-attempt-status.json"
    status = json.loads(status_path.read_text(encoding="utf-8"))
    if status != {"schema_version": 1, "status": "FAILED", "exit_code": 2}:
        raise ValueError(f"disabled plan guard did not record expected failure: {status}")

    result = {
        "schema_version": 1,
        "status": "PASS_LOCAL_SIMULATION_NOT_S3_EVIDENCE",
        "python": sys.version,
        "source_commit": source_commit,
        "source_archive_sha256": source_sha256,
        "mays_runtime_commit": RUNTIME_MAYS,
        "mays_candidate_commit": CANDIDATE_MAYS,
        "fixture_version_id": FIXTURE_VERSION_ID,
        "aws_shim_scope": "local process only; rejects every unrecognized AWS CLI command",
        "stages": {
            "preflight": "PASS",
            "candidate_evidence": "PASS",
            "build_package": "PASS",
            "validate": "PASS",
            "disabled_plan_guard": "EXPECTED_FAIL_CLOSED_EXIT_2",
        },
        "artifacts": {
            "candidate_evidence": str(candidate_artifacts),
            "build_package": str(build_artifacts),
            "validated_package": str(validate_artifacts),
        },
        "logs_directory": str(logs),
    }
    (work / "acceptance-result.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-zip", type=Path, required=True)
    parser.add_argument("--work-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.source_zip, args.work_dir), indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"LOCAL BUILDSPEC ACCEPTANCE STOP: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
