"""MAYS-AWS-QA-COST-AND-LIFECYCLE-POLICY-01: RIS documentation anchors.

The ephemeral QA rule is owned by the Orders installer contract (§14); RIS references it and states
its own application without claiming a plan manifest it does not have. Docs-only guard; no AWS.
"""

import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
REF = ROOT / "docs" / "installer" / "PLAN-AND-METADATA-CONTRACT-REF.md"
AGENTS = ROOT / "AGENTS.md"

POLICY_HEADING = "## Ephemeral QA infrastructure policy (RIS application)"


class TestEphemeralQaPolicyDocs(unittest.TestCase):
    def test_reference_pins_the_contract_revision_with_section_14(self):
        text = REF.read_text(encoding="utf-8")
        self.assertIn("b6ecd5bb748f53d5a41d803a5fce5baed2f1a729", text)
        self.assertIn("Ephemeral QA infrastructure policy", text)
        self.assertIn(POLICY_HEADING, text)
        self.assertIn("Orders contract §14", text)

    def test_reference_applies_the_rule_with_existing_commands(self):
        text = REF.read_text(encoding="utf-8")
        section = text.split(POLICY_HEADING, 1)[1]
        self.assertIn("package → plan → apply → verify → functional E2E → destroy", section)
        self.assertIn("--approval-ref", section)
        self.assertIn("--expected-state-serial", section)
        self.assertIn("--state-command list|inventory", section)
        self.assertIn("no plan manifest", section)
        self.assertIn("automatic deletion/expiry routines", section)
        self.assertIn("shared backend bucket and lock table", section)

    def test_agents_references_the_rule(self):
        agents = AGENTS.read_text(encoding="utf-8")
        self.assertIn("Ephemeral QA infrastructure", agents)
        self.assertIn("PLAN-AND-METADATA-CONTRACT-REF.md", agents)
        self.assertIn("§14", agents)


if __name__ == "__main__":
    unittest.main()
