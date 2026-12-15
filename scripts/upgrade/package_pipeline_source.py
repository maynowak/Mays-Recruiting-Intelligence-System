"""Build a pinned, offline-consumable CodePipeline S3 source archive."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNTIME_MAYS = "db4f9e79980443de1cd3d5b688a33c0cf0eb771f"
CANDIDATE_MAYS = "6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4"
SHA1_LENGTH = 40
CRLF = bytes((13, 10))


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args], check=True,
        capture_output=True, text=True,
    )
    return result.stdout.strip()


def verify_checkout(repo: Path, expected: str, label: str) -> None:
    actual = git(repo, "rev-parse", "HEAD")
    if len(actual) != SHA1_LENGTH or actual != expected:
        raise ValueError(f"{label} checkout must be exact {expected}; got {actual}")
    if git(repo, "status", "--porcelain"):
        raise ValueError(f"{label} checkout is dirty")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_source_zip(path: Path) -> dict[str, int]:
    """Fail closed if a packaged shell script has CRLF or bundle bytes drift."""
    shell_scripts = 0
    with zipfile.ZipFile(path) as archive:
        corrupt_member = archive.testzip()
        if corrupt_member is not None:
            raise ValueError(f"source ZIP CRC check failed: {corrupt_member}")
        for name in archive.namelist():
            if name.lower().endswith(".sh"):
                shell_scripts += 1
                if CRLF in archive.read(name):
                    raise ValueError(f"source ZIP shell script contains CRLF: {name}")
        manifest = json.loads(archive.read("ris-source-manifest.json"))
        for field, member in (
            ("runtime_mays_bundle_sha256", "mays-runtime.bundle"),
            ("candidate_mays_bundle_sha256", "mays-candidate.bundle"),
        ):
            actual = hashlib.sha256(archive.read(member)).hexdigest()
            if actual != manifest.get(field):
                raise ValueError(f"source ZIP embedded bundle hash mismatch: {member}")
    return {"shell_scripts": shell_scripts}


def package(ris_repo: Path, runtime_repo: Path, candidate_repo: Path,
            output: Path) -> dict[str, str]:
    ris_repo, runtime_repo, candidate_repo = map(Path.resolve,
                                                  (ris_repo, runtime_repo, candidate_repo))
    output = output.resolve()
    ris_commit = git(ris_repo, "rev-parse", "HEAD")
    verify_checkout(ris_repo, ris_commit, "RIS")
    verify_checkout(runtime_repo, RUNTIME_MAYS, "runtime Mays-Orders")
    verify_checkout(candidate_repo, CANDIDATE_MAYS, "QA candidate Mays-Orders")
    output.parent.mkdir(parents=True, exist_ok=True)
    runtime_bundle = output.with_name("mays-runtime.bundle")
    candidate_bundle = output.with_name("mays-candidate.bundle")
    for repo, bundle in ((runtime_repo, runtime_bundle), (candidate_repo, candidate_bundle)):
        subprocess.run(["git", "-C", str(repo), "bundle", "create", str(bundle), "HEAD"], check=True)

    manifest = {
        "schema_version": 1,
        "ris_source_commit": ris_commit,
        "runtime_mays_orders_commit": RUNTIME_MAYS,
        "candidate_mays_orders_commit": CANDIDATE_MAYS,
        "runtime_mays_bundle_sha256": sha256(runtime_bundle),
        "candidate_mays_bundle_sha256": sha256(candidate_bundle),
        "runtime_pin_promoted": False,
        "candidate_status": "QA_CANDIDATE_ONLY_NOT_DEPLOY_AUTHORIZATION",
    }

    # Git archive includes only committed RIS files, never local credentials,
    # generated module clones, Terraform state, or untracked workspace files.
    archive = subprocess.run(
        ["git", "-C", str(ris_repo), "archive", "--format=tar", ris_commit],
        check=True, capture_output=True,
    ).stdout
    temp_tar = output.with_suffix(".tar")
    temp_tar.write_bytes(archive)
    import tarfile
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        with tarfile.open(temp_tar, "r") as tf:
            for member in sorted(tf.getmembers(), key=lambda item: item.name):
                if member.issym() or member.islnk():
                    raise ValueError(f"source tree contains an unsupported link: {member.name}")
                if not member.isfile():
                    continue
                source = tf.extractfile(member)
                if source is None:
                    raise ValueError(f"cannot read committed source file {member.name}")
                content = source.read()
                if member.name.lower().endswith(".sh") and CRLF in content:
                    raise ValueError(f"source archive shell script contains CRLF: {member.name}")
                info = zipfile.ZipInfo(member.name, date_time=(2020, 1, 1, 0, 0, 0))
                info.external_attr = (member.mode & 0xFFFF) << 16
                zf.writestr(info, content)
        for path, name in ((runtime_bundle, "mays-runtime.bundle"),
                           (candidate_bundle, "mays-candidate.bundle")):
            info = zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
            zf.writestr(info, path.read_bytes())
        info = zipfile.ZipInfo("ris-source-manifest.json", date_time=(2020, 1, 1, 0, 0, 0))
        zf.writestr(info, json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    temp_tar.unlink()
    runtime_bundle.unlink()
    candidate_bundle.unlink()
    validate_source_zip(output)
    output_hash = sha256(output)
    sidecar = {
        **manifest,
        "source_artifact_sha256": output_hash,
        "source_artifact_filename": output.name,
        "s3_version_id": "OWNER_RECORDS_AFTER_VERSIONED_UPLOAD",
    }
    output.with_suffix(output.suffix + ".manifest.json").write_text(
        json.dumps(sidecar, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return sidecar


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ris-repo", type=Path, default=ROOT)
    parser.add_argument("--runtime-mays-repo", type=Path, required=True)
    parser.add_argument("--candidate-mays-repo", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(package(args.ris_repo, args.runtime_mays_repo,
                                 args.candidate_mays_repo, args.output),
                         indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"SOURCE PACKAGE STOP: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
