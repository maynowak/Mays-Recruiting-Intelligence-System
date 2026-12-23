"""Verify canonical workflow Git blobs and narrowly explain checkout EOL views."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path


def _git(root: Path, *args: str, input_bytes: bytes | None = None) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        input=input_bytes, capture_output=True, check=False,
    )
    if result.returncode:
        raise AssertionError(f"git source-provenance command failed: {args[0]}")
    return result.stdout


def verify_workflow_source(
    root: Path,
    *,
    source_revision: str,
    target_revision: str,
    path: str,
    source_path: str | None = None,
    expected_blob: str,
    expected_sha256: str,
    expected_length: int,
) -> dict[str, object]:
    """Verify source/target/index bytes and tightly constrain working-tree EOL."""
    source_path = path if source_path is None else source_path
    source_oid = _git(root, "rev-parse", f"{source_revision}:{source_path}").decode().strip()
    target_oid = _git(root, "rev-parse", f"{target_revision}:{path}").decode().strip()
    index_oid = _git(root, "rev-parse", f":{path}").decode().strip()
    assert source_oid == expected_blob, "historical source blob mismatch"
    assert target_oid == expected_blob, "target blob mismatch"
    assert index_oid == expected_blob, "index blob mismatch"

    canonical = _git(root, "cat-file", "blob", source_oid)
    canonical_digest = hashlib.sha256(canonical).hexdigest()
    assert canonical_digest == expected_sha256, "canonical source SHA-256 mismatch"
    assert len(canonical) == expected_length, "canonical source byte length mismatch"

    working = (root / path).read_bytes()
    representation = "exact_blob_bytes"
    if working != canonical:
        # Permit only Git's narrowly evidenced LF -> CRLF checkout conversion.
        # Content, whitespace, encoding and arbitrary filters must stay exact.
        assert b"\r" not in canonical, "canonical source is not LF-only"
        crlf_view = canonical.replace(b"\n", b"\r\n")
        assert working == crlf_view, "working-tree content differs from source"
        eol_record = _git(root, "ls-files", "--eol", "--", path).decode()
        fields = eol_record.split()
        assert len(fields) >= 3, "Git EOL metadata unavailable"
        assert fields[0] == "i/lf" and fields[1] == "w/crlf", (
            "Git EOL metadata does not describe LF-to-CRLF conversion"
        )
        attrs = _git(root, "check-attr", "text", "eol", "filter",
                     "working-tree-encoding", "--", path).decode()
        attr_values = {
            line.split(": ", 2)[1]: line.rsplit(": ", 1)[1].strip()
            for line in attrs.splitlines() if ": " in line
        }
        assert attr_values.get("filter") == "unspecified", (
            "custom Git filter is not allowed for source verification"
        )
        assert attr_values.get("working-tree-encoding") == "unspecified", (
            "working-tree encoding conversion is not allowed"
        )
        autocrlf = _git(root, "config", "--type=bool", "--get",
                        "core.autocrlf").decode().strip()
        assert autocrlf == "true" or attr_values.get("eol") == "crlf", (
            "LF-to-CRLF view is not explained by active Git rules"
        )
        clean_oid = _git(
            root, "hash-object", f"--path={path}", "--stdin",
            input_bytes=working,
        ).decode().strip()
        assert clean_oid == expected_blob, "Git clean conversion changed source blob"
        representation = "git_eol_checkout_conversion"

    return {
        "source_blob": source_oid,
        "target_blob": target_oid,
        "index_blob": index_oid,
        "canonical_sha256": canonical_digest,
        "canonical_length": len(canonical),
        "working_tree_representation": representation,
        "working_tree_sha256": hashlib.sha256(working).hexdigest(),
    }
