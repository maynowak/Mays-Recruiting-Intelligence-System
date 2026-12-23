"""R01 regression matrix for canonical source blobs vs checkout EOL views."""

import hashlib
import subprocess
from pathlib import Path

import pytest

from workflow_source_provenance import verify_workflow_source


WORKFLOW = ".github/workflow-staging/security.yml.disabled"
SOURCE_CONTENT = b"name: historical workflow\non:\n  push:\n    branches: [main]\n"


def _git(root: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(root), *args], text=True,
    ).strip()


def _fixture(root: Path, *, autocrlf: str = "false") -> tuple[str, str]:
    root.mkdir()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run(["git", "-C", str(root), "config", "user.name", "R01 Fixture"], check=True)
    subprocess.run(["git", "-C", str(root), "config", "user.email",
                    "r01@example.invalid"], check=True)
    subprocess.run(["git", "-C", str(root), "config", "core.autocrlf", autocrlf], check=True)
    target = root / WORKFLOW
    target.parent.mkdir(parents=True)
    target.write_bytes(SOURCE_CONTENT)
    subprocess.run(["git", "-C", str(root), "add", WORKFLOW], check=True)
    subprocess.run(["git", "-C", str(root), "commit", "-qm", "R01 fixture"], check=True)
    revision = _git(root, "rev-parse", "HEAD")
    blob = _git(root, "rev-parse", f"HEAD:{WORKFLOW}")
    return revision, blob


def _verify(root: Path, source: str, target: str, blob: str,
            expected_sha: str | None = None):
    return verify_workflow_source(
        root,
        source_revision=source,
        target_revision=target,
        path=WORKFLOW,
        expected_blob=blob,
        expected_sha256=expected_sha or hashlib.sha256(SOURCE_CONTENT).hexdigest(),
        expected_length=len(SOURCE_CONTENT),
    )


def test_r01_a_unchanged_lf_repository_evidence_passes(tmp_path):
    root = tmp_path / "lf"
    revision, blob = _fixture(root)

    evidence = _verify(root, revision, revision, blob)

    assert evidence["source_blob"] == evidence["target_blob"] == blob
    assert evidence["index_blob"] == blob
    assert evidence["working_tree_representation"] == "exact_blob_bytes"


def test_r01_b_git_explained_crlf_worktree_keeps_canonical_provenance(tmp_path):
    root = tmp_path / "crlf"
    revision, blob = _fixture(root, autocrlf="true")
    path = root / WORKFLOW
    path.write_bytes(SOURCE_CONTENT.replace(b"\n", b"\r\n"))

    evidence = _verify(root, revision, revision, blob)

    assert evidence["canonical_sha256"] == hashlib.sha256(SOURCE_CONTENT).hexdigest()
    assert evidence["canonical_length"] == len(SOURCE_CONTENT)
    assert evidence["working_tree_representation"] == "git_eol_checkout_conversion"
    assert evidence["working_tree_sha256"] != evidence["canonical_sha256"]


def test_r01_c_content_changed_workflow_is_rejected(tmp_path):
    root = tmp_path / "changed"
    revision, blob = _fixture(root)
    (root / WORKFLOW).write_bytes(SOURCE_CONTENT + b"# altered\n")

    with pytest.raises(AssertionError, match="working-tree content differs"):
        _verify(root, revision, revision, blob)


def test_r01_d_different_target_git_blob_is_rejected(tmp_path):
    root = tmp_path / "different-blob"
    source_revision, source_blob = _fixture(root)
    (root / WORKFLOW).write_bytes(b"name: different workflow\n")
    subprocess.run(["git", "-C", str(root), "add", WORKFLOW], check=True)
    subprocess.run(["git", "-C", str(root), "commit", "-qm", "different target"], check=True)
    target_revision = _git(root, "rev-parse", "HEAD")

    with pytest.raises(AssertionError, match="target blob mismatch"):
        _verify(root, source_revision, target_revision, source_blob)


def test_r01_e_different_expected_canonical_sha256_is_rejected(tmp_path):
    root = tmp_path / "wrong-digest"
    revision, blob = _fixture(root)

    with pytest.raises(AssertionError, match="canonical source SHA-256 mismatch"):
        _verify(root, revision, revision, blob, expected_sha="0" * 64)


def test_r01_f_unapproved_worktree_and_index_changes_are_detected(tmp_path):
    root = tmp_path / "mutations"
    revision, blob = _fixture(root)
    path = root / WORKFLOW
    path.write_bytes(SOURCE_CONTENT + b"# worktree change\n")
    with pytest.raises(AssertionError, match="working-tree content differs"):
        _verify(root, revision, revision, blob)

    path.write_bytes(SOURCE_CONTENT + b"# staged index change\n")
    subprocess.run(["git", "-C", str(root), "add", WORKFLOW], check=True)
    with pytest.raises(AssertionError, match="index blob mismatch"):
        _verify(root, revision, revision, blob)


def test_r01_g_historical_workflow_remains_inactive():
    root = Path(__file__).parents[1]
    active = root / ".github" / "workflows"
    assert not (active / "security.yml").exists()
    assert not (active / "security.yaml").exists()
    for path in active.glob("*.y*ml"):
        text = path.read_text(encoding="utf-8")
        assert "workflow-staging/security.yml.disabled" not in text
