"""Regression guard for the consent contract inside the shipped agent bundle.

The limited-beta consent exchange with Mays Jobsearch is only functional while
the Lambda bundle that the installer/upgrade routine builds actually contains
the approved consent contract. A rebuild from an older or unrelated checkout
can silently replace that contract with a previous revision.

This test builds the canonical agent bundle from the current working tree and
asserts the contract *inside the bundle*: the three approved purposes, the
approved notice versions, the external text mappings, the Art. 9 / text proof
validation, and the partner consent and erasure routes.

It is intentionally read-only and AWS-free.
"""

from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "lambda"))

import build_zip  # noqa: E402


def _build_agent_bundle(destination: Path) -> Path:
    files = build_zip._collect(
        REPO_ROOT, build_zip.AGENT_FILES + build_zip.AGENT_DIRS
    )

    def arcname(source_rel: str) -> str:
        if source_rel.startswith("lambda/"):
            return source_rel[len("lambda/"):]
        return source_rel

    output = destination / "agent.zip"
    build_zip.build_bundle(REPO_ROOT, files, arcname, str(output))
    return output


def _load_bundle_contract(bundle: Path, destination: Path):
    with zipfile.ZipFile(bundle) as archive:
        archive.extract("jobsearch/consent_contract.py", destination)
    module_path = destination / "jobsearch" / "consent_contract.py"
    spec = importlib.util.spec_from_file_location(
        "bundle_consent_contract", module_path
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    # Dataclasses resolve their module through sys.modules during class
    # creation, so register the bundle module before executing it.
    sys.modules[spec.name] = module
    try:
        spec.loader.exec_module(module)
    finally:
        sys.modules.pop(spec.name, None)
    return module


class ConsentBundleContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls._root = Path(cls._tmp.name)
        cls.bundle = _build_agent_bundle(cls._root)
        with zipfile.ZipFile(cls.bundle) as archive:
            cls.handler_source = archive.read("handler.py").decode("utf-8")
        cls.contract = _load_bundle_contract(cls.bundle, cls._root)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_all_approved_purposes_are_shipped(self):
        self.assertEqual(
            set(self.contract.CONSENT_PURPOSES),
            {"application-storage", "cv-storage", "search-profile-storage"},
        )
        self.assertEqual(
            set(self.contract.NOTICE_REGISTRY),
            {"application-storage", "cv-storage", "search-profile-storage"},
        )

    def test_notice_versions_are_approved_for_the_limited_pilot(self):
        expected = {
            "application-storage": "JM-APPLICATION-STORAGE-V4-PILOT-2026-11-08",
            "cv-storage": "JM-CV-STORAGE-V1-BETA-2026-11-08",
            "search-profile-storage": "JM-SEARCH-PROFILE-STORAGE-V1-2026-11-08",
        }
        for purpose, approval_ref in expected.items():
            notices = self.contract.NOTICE_REGISTRY[purpose]
            self.assertEqual(set(notices), {"1.0"}, purpose)
            notice = notices["1.0"]
            self.assertEqual(notice.state, self.contract.NOTICE_APPROVED, purpose)
            self.assertEqual(notice.legal_approval_ref, approval_ref, purpose)

    def test_external_texts_stay_mapped_to_their_versions(self):
        application = self.contract.EXTERNAL_NOTICE_REFS["application-storage"]
        v4 = application["application-storage-consent-2026-11-07-v4"]
        self.assertEqual(v4["noticeState"], self.contract.NOTICE_APPROVED)
        self.assertEqual(v4["noticeVersion"], "1.0")
        self.assertEqual(
            v4["textSha256"],
            "8722aed9fa78e5ee49c2b5e5a031bfd53a7109bf625dfb0e0c99743fd82443c7",
        )
        cv_storage = self.contract.EXTERNAL_NOTICE_REFS["cv-storage"]
        self.assertEqual(
            cv_storage["cv-storage-consent-2026-11-08-v1"]["noticeVersion"],
            "1.0",
        )
        search = self.contract.EXTERNAL_NOTICE_REFS["search-profile-storage"]
        self.assertEqual(
            search["search-profile-storage-consent-2026-11-08-v2"][
                "noticeVersion"
            ],
            "1.0",
        )

    def test_art9_proof_is_required_and_validated(self):
        digest = self.contract.ART9_EXTERNAL_TEXT_SHA256
        version = self.contract.ART9_EXTERNAL_TEXT_VERSION
        consent, categories, text_version, text_sha = (
            self.contract.validate_consent_proof(
                "application-storage",
                special_categories_consent=True,
                special_categories=["health"],
                external_text_version=version,
                external_text_sha256=digest,
            )
        )
        self.assertTrue(consent)
        self.assertEqual(categories, ["health"])
        self.assertEqual(text_version, version)
        self.assertEqual(text_sha, digest)
        with self.assertRaises(self.contract.ConsentContractError):
            self.contract.validate_consent_proof(
                "application-storage",
                special_categories_consent=True,
                special_categories=["health"],
                external_text_version=None,
                external_text_sha256=None,
            )

    def test_catalog_is_grantable_under_enforcement(self):
        previous = os.environ.get("CONSENT_NOTICE_STATE_ENFORCED")
        os.environ["CONSENT_NOTICE_STATE_ENFORCED"] = "true"
        try:
            for purpose in self.contract.CONSENT_PURPOSES:
                catalog = self.contract.catalog_payload(purpose)
                self.assertEqual(len(catalog), 1, purpose)
                entry = catalog[0]
                self.assertEqual(entry["noticeState"], "APPROVED", purpose)
                self.assertTrue(entry["noticeApproved"], purpose)
                self.assertTrue(entry["acceptedForNewGrant"], purpose)
        finally:
            if previous is None:
                os.environ.pop("CONSENT_NOTICE_STATE_ENFORCED", None)
            else:
                os.environ["CONSENT_NOTICE_STATE_ENFORCED"] = previous

    def test_status_payload_carries_the_stored_proof_fields(self):
        payload = self.contract.status_payload(
            "application-storage",
            status="GRANTED",
            notice_version="1.0",
            granted_at="2026-11-08T00:00:00Z",
            withdrawn_at=None,
            special_categories_consent=True,
            special_categories=["health"],
            external_text_version=self.contract.ART9_EXTERNAL_TEXT_VERSION,
            external_text_sha256=self.contract.ART9_EXTERNAL_TEXT_SHA256,
        )
        self.assertTrue(payload["specialCategoriesConsent"])
        self.assertEqual(payload["specialCategories"], ["health"])
        self.assertEqual(
            payload["externalTextVersion"],
            self.contract.ART9_EXTERNAL_TEXT_VERSION,
        )
        self.assertEqual(
            payload["externalTextSha256"],
            self.contract.ART9_EXTERNAL_TEXT_SHA256,
        )

    def test_partner_consent_and_erasure_routes_are_in_the_bundle(self):
        self.assertIn("/v1/partner/me/consents", self.handler_source)
        self.assertIn("/v1/partner/me/consents/withdraw", self.handler_source)
        self.assertIn("/v1/partner/me/erasure", self.handler_source)


if __name__ == "__main__":
    unittest.main()
