import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.upgrade.preflight import ROOT, load_config, preflight


class UpgradePreflightTests(unittest.TestCase):
    def test_committed_contract_is_valid_and_explicitly_not_authorized(self):
        result = preflight(ROOT / "upgrade/config.json")
        self.assertEqual(result["preflight"], "PASS_SOURCE_SELECTION_ONLY")
        self.assertFalse(result["aws_mutations_allowed"])
        self.assertEqual(result["source"]["installation"], "ris-dev-old")
        self.assertEqual(result["target"]["installation"], "ris-dev2")
        self.assertEqual(result["identity"]["policy"], "PRESERVE_EXISTING")
        self.assertEqual(result["target"]["identity_mode"], "external")
        self.assertFalse(result["identity"]["create_users"])
        self.assertEqual(result["candidate_status"], "QA_CANDIDATE_TESTED_NOT_PROMOTED")
        self.assertEqual(result["pipeline_provenance"]["candidate_mays_orders_commit"], "6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4")
        self.assertEqual(result["target"]["mays_orders_commit"], "db4f9e79980443de1cd3d5b688a33c0cf0eb771f")

    def test_rejects_moving_or_short_source_pin(self):
        config = json.loads((ROOT / "upgrade/config.json").read_text(encoding="utf-8"))
        config["source"]["mays_orders_commit"] = "main"
        with TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(json.dumps(config), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "full lowercase commit SHA"):
                load_config(path)

    def test_rejects_identity_mode_drift_and_mutation_authorization(self):
        config = json.loads((ROOT / "upgrade/config.json").read_text(encoding="utf-8"))
        config["target"]["identity_mode"] = "managed"
        with TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(json.dumps(config), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "identity mode"):
                load_config(path)
        config["target"]["identity_mode"] = "external"
        config["guardrails"]["aws_mutations_allowed"] = True
        with TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(json.dumps(config), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "must not authorize"):
                load_config(path)


if __name__ == "__main__":
    unittest.main()
