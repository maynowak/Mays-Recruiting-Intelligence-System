"""Read-only validation of the RIS source release contract."""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEMVER = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)


def validate(root=ROOT, check_git=True):
    root = Path(root)
    errors = []
    version = (root / "VERSION").read_text(encoding="utf-8").strip()
    if not SEMVER.fullmatch(version):
        errors.append(f"VERSION is not SemVer: {version}")
    index = json.loads(
        (root / "docs/releases/RELEASE_INDEX.json").read_text(encoding="utf-8")
    )
    entries = index.get("releases", [])
    versions = [item.get("version") for item in entries]
    if len(versions) != len(set(versions)):
        errors.append("release index contains duplicate versions")
    matching = [item for item in entries if item.get("version") == version]
    if len(matching) != 1:
        errors.append(f"VERSION must have exactly one index entry: {version}")
    changelog = (root / "docs/CHANGELOG.md").read_text(encoding="utf-8")
    if len(re.findall(rf"^## \[{re.escape(version)}\]", changelog, re.M)) != 1:
        errors.append(f"changelog must contain exactly one heading for {version}")
    if matching:
        item = matching[0]
        tag = item.get("release_tag")
        status = item.get("publication_status")
        commit = item.get("release_commit")
        if status == "UNPUBLISHED" and (tag is not None or commit is not None):
            errors.append("unpublished release cannot declare a tag or release commit")
        if status == "PUBLISHED" and (not tag or not commit):
            errors.append("published release requires immutable tag and commit")
        if check_git and status == "PUBLISHED":
            result = subprocess.run(
                ["git", "rev-parse", f"refs/tags/{tag}^{{}}"],
                cwd=root,
                text=True,
                capture_output=True,
                check=False,
            )
            if result.returncode or result.stdout.strip() != commit:
                errors.append(f"tag {tag} does not resolve to indexed release commit")
        for field in (
            "release_classification",
            "ci_qa_evidence",
            "dependency_pins",
            "open_risks_and_blockers",
            "deployment_status",
            "live_acceptance_status",
            "audit_reference",
            "execution_report_reference",
        ):
            if field not in item:
                errors.append(f"release index entry missing {field}")
        for ref_field in ("audit_reference", "execution_report_reference"):
            ref = item.get(ref_field)
            if ref and not (root / ref).is_file():
                errors.append(f"release evidence reference does not exist: {ref}")
    return errors


if __name__ == "__main__":
    failures = validate()
    if failures:
        print("\n".join(failures))
        raise SystemExit(1)
    print("Release validation passed (read-only)")
