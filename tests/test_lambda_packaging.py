"""Tests Packaging-Lifecycle (Gate LIFECYCLE-01, Matrix A–H).

A–D/F/G lokal (deterministisch, ohne AWS). E/H lesen Live-State
(Ueberspringen ohne mayaws-Credentials, CI-sicher).
"""

import hashlib
import os
import shutil
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO_ROOT, "lambda"))

from build_zip import (  # noqa: E402
    ALLOWED_SUFFIXES,
    build_agent_bundle,
    build_health_publisher_bundle,
    build_health_writer_bundle,
    build_reader_bundle,
)

ACCOUNT = "240571105849"
LIVE_PROJECT = os.environ.get("RIS_PROJECT", "ris-dev")


def _live():
    import boto3
    profile = os.environ.get("AWS_PROFILE")
    session = boto3.Session(profile_name=profile) if profile else boto3.Session()
    try:
        ident = session.client("sts", region_name="eu-central-1").get_caller_identity()
        return session if ident.get("Account") == ACCOUNT else None
    except Exception:
        return None


def _names(zip_path):
    with zipfile.ZipFile(zip_path) as archive:
        return archive.namelist()


class TestPackage(unittest.TestCase):
    def test_a_clean_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "agent.zip")
            import build_zip
            files = build_zip._collect(__import__("pathlib").Path(REPO_ROOT),
                                       ["lambda/handler.py", "agents", "jobsearch"])
            info = build_zip.build_bundle(
                __import__("pathlib").Path(REPO_ROOT), files,
                lambda s: "handler.py" if s == "lambda/handler.py" else s, out)
            self.assertTrue(os.path.exists(out))
            self.assertGreater(info["files"], 30)

    def test_b_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            import build_zip
            from pathlib import Path
            build_zip.build_bundle(
                Path(REPO_ROOT), ["lambda/orders_reader.py"],
                lambda s: "orders_reader.py",
                os.path.join(tmp, "reader.zip"))
            names = _names(os.path.join(tmp, "reader.zip"))
            self.assertEqual(names, ["orders_reader.py"])

    def test_c_exclusions(self):
        names = _names(os.path.join(REPO_ROOT, "terraform", "lambda.zip"))
        for name in names:
            self.assertTrue(name.endswith(".py"), name)
            for banned in ("__pycache__", ".git/", ".pyc", ".md", ".yaml", ".json"):
                self.assertNotIn(banned, name)
        self.assertIn("handler.py", names)
        self.assertIn("agents/runtime/pipeline.py", names)

    def test_d_reproducibility(self):
        import build_zip
        from pathlib import Path
        with tempfile.TemporaryDirectory() as t1, tempfile.TemporaryDirectory() as t2:
            o1 = os.path.join(t1, "a.zip")
            o2 = os.path.join(t2, "a.zip")
            files = build_zip._collect(Path(REPO_ROOT),
                                       ["lambda/handler.py", "agents", "jobsearch"])
            arc = lambda s: "handler.py" if s == "lambda/handler.py" else s
            h1 = build_zip.build_bundle(Path(REPO_ROOT), files, arc, o1)["sha256"]
            h2 = build_zip.build_bundle(Path(REPO_ROOT), files, arc, o2)["sha256"]
            self.assertEqual(h1, h2)

    def test_i_line_endings_do_not_change_bundle_bytes(self):
        from pathlib import Path
        import build_zip

        with tempfile.TemporaryDirectory() as lf_root, \
                tempfile.TemporaryDirectory() as crlf_root:
            for root, content in ((lf_root, b"first\nsecond\n"),
                                  (crlf_root, b"first\r\nsecond\r\n")):
                source = Path(root) / "source.py"
                source.write_bytes(content)
            lf = build_zip.build_bundle(
                Path(lf_root), ["source.py"], lambda name: name,
                os.path.join(lf_root, "bundle.zip"))
            crlf = build_zip.build_bundle(
                Path(crlf_root), ["source.py"], lambda name: name,
                os.path.join(crlf_root, "bundle.zip"))
            self.assertEqual(lf["sha256"], crlf["sha256"])
            with zipfile.ZipFile(os.path.join(crlf_root, "bundle.zip")) as archive:
                self.assertEqual(b"first\nsecond\n", archive.read("source.py"))
                self.assertEqual(0, archive.getinfo("source.py").create_system)


class TestSourceChange(unittest.TestCase):
    def test_f_change_detected_and_g_restored_noop(self):
        import build_zip
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            mirror = os.path.join(tmp, "repo")
            # Only the source roots consumed by the canonical agent bundle are
            # mirrored. Copying the entire repository made this lifecycle test
            # depend on unrelated archived evidence, long Windows paths and
            # files that are never read by the builder.
            for relative in ("lambda", "agents", "jobsearch"):
                shutil.copytree(
                    os.path.join(REPO_ROOT, relative),
                    os.path.join(mirror, relative),
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
                )
            files = build_zip._collect(Path(mirror),
                                       ["lambda/handler.py", "agents", "jobsearch"])
            arc = lambda s: "handler.py" if s == "lambda/handler.py" else s
            base = build_zip.build_bundle(
                Path(mirror), files, arc, os.path.join(tmp, "base.zip"))["sha256"]
            handler_path = Path(mirror) / "lambda" / "handler.py"
            marker = b"\n# lifecycle-test: temporaere Aenderung\n"
            handler_path.write_bytes(handler_path.read_bytes() + marker)
            changed = build_zip.build_bundle(
                Path(mirror), files, arc, os.path.join(tmp, "changed.zip"))["sha256"]
            self.assertNotEqual(base, changed, "Source-Aenderung muss Hash aendern")
            handler_path.write_bytes(handler_path.read_bytes().replace(marker, b""))
            restored = build_zip.build_bundle(
                Path(mirror), files, arc, os.path.join(tmp, "restored.zip"))["sha256"]
            self.assertEqual(base, restored, "Restore muss Hash zuruecksetzen")

    def test_h_archive_path_traversal_is_rejected(self):
        import build_zip
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                build_zip.build_bundle(
                    Path(REPO_ROOT), ["lambda/handler.py"],
                    lambda _source: "../escape.py",
                    os.path.join(tmp, "unsafe.zip"))


class TestHealthPackages(unittest.TestCase):
    def test_health_lambda_bundles_contain_entrypoints_and_imports(self):
        writer = build_health_writer_bundle(REPO_ROOT)
        publisher = build_health_publisher_bundle(REPO_ROOT)
        writer_names = _names(writer["output"])
        publisher_names = _names(publisher["output"])
        self.assertEqual(["handler.py"], writer_names)
        self.assertEqual(
            ["agents/__init__.py", "agents/health/contract.py",
             "agents/health/publisher.py"],
            publisher_names,
        )

class TestLiveContract(unittest.TestCase):
    def test_e_noop_live_hash_matches(self):
        """Gleiche Quelle -> gleicher Hash wie Live-State (kein TF-Delta)."""
        session = _live()
        if session is None:
            raise unittest.SkipTest("keine mayaws-Credentials")
        import build_zip
        from pathlib import Path
        # Gate-02 G2-AWS-DEPLOY-VERIFY-01: MUST use the canonical builder
        # (build_agent_bundle), exactly as the reader test uses
        # build_reader_bundle. This test previously hardcoded
        # ["lambda/handler.py", "agents", "jobsearch"], which omits
        # lambda/documents.py -- so it rebuilt a 52-file artifact and
        # compared it against the deployed 53-file artifact. Two different
        # artifacts, so the comparison could never match, and the failure
        # was misread as deployment drift.
        with tempfile.TemporaryDirectory() as tmp:
            local = build_zip.build_bundle(
                Path(REPO_ROOT),
                build_zip._collect(Path(REPO_ROOT),
                                   build_zip.AGENT_FILES + build_zip.AGENT_DIRS),
                lambda s: s[len("lambda/"):] if s.startswith("lambda/") else s,
                os.path.join(tmp, "live-check.zip"))["sha256"]
        tf = session.client("lambda", region_name="eu-central-1")
        live_sha = tf.get_function_configuration(
            FunctionName=f"{LIVE_PROJECT}-dev-agent")["CodeSha256"]
        import base64
        self.assertEqual(base64.b64decode(live_sha).hex(),
                         local,
                         "Live-Code muss kanonischem Build entsprechen")

    def test_h_reader_hash_matches(self):
        session = _live()
        if session is None:
            raise unittest.SkipTest("keine mayaws-Credentials")
        info = build_reader_bundle(REPO_ROOT)
        tf = session.client("lambda", region_name="eu-central-1")
        live_sha = tf.get_function_configuration(
            FunctionName=f"{LIVE_PROJECT}-dev-orders-reader")["CodeSha256"]
        import base64
        self.assertEqual(base64.b64decode(live_sha).hex(), info["sha256"])


if __name__ == "__main__":
    unittest.main()
