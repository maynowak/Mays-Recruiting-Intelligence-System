"""Process-isolated local contract check against the exact Mays source pin."""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
MO_SRC_VALUE = os.environ.get("MO_ORDERS_SRC") or os.environ.get("MO_DSGVO_SOURCE")
MO_SRC = Path(MO_SRC_VALUE) if MO_SRC_VALUE else None
MO_REPO = MO_SRC.parents[1] if MO_SRC else None
MO_CANDIDATE_ID = "mo-ris-dsgvo-integration-05"


class ConditionalFailure(Exception):
    @property
    def response(self):
        return {"Error": {"Code": "ConditionalCheckFailedException"}}


class OrdersTable:
    def __init__(self):
        self.items = {}

    def put_item(self, Item, **kwargs):
        self.items[Item["orderId"]] = dict(Item)

    def query(self, **kwargs):
        pk = (kwargs.get("ExpressionAttributeValues") or {}).get(":pk")
        return {"Items": [
            {"orderId": row["orderId"]} for row in self.items.values()
            if row.get("gsi2pk") == pk
        ]}

    def get_item(self, Key, **kwargs):
        row = next((r for r in self.items.values()
                    if r["pk"] == Key["pk"] and r["sk"] == Key["sk"]), None)
        return {"Item": dict(row)} if row else {}

    def delete_item(self, Key, **kwargs):
        row = next((r for r in self.items.values()
                    if r["pk"] == Key["pk"] and r["sk"] == Key["sk"]), None)
        if not row:
            raise ConditionalFailure()
        self.items.pop(row["orderId"])
        return {}


class TestMaysPrivacyOwnerContract(unittest.TestCase):
    def test_ris_fixture_is_discoverable_and_scoped_by_pinned_mays_service(self):
        if MO_SRC is None or not MO_SRC.is_dir():
            self.skipTest("Cross-repository Mays source is not in RIS-native scope")
        pin = subprocess.run(
            ["git", "-C", str(MO_REPO), "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True).stdout.strip()
        expected_commit = os.environ.get("MO_ORDERS_EXPECTED_COMMIT")
        if expected_commit:
            self.assertEqual(expected_commit, pin, "Mays source differs from runner pin")
        manifest_path = MO_REPO / "provider-candidate.json"
        if manifest_path.is_file():
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        else:
            manifest = {}
        if manifest.get("candidate_id") == MO_CANDIDATE_ID:
            self.assertEqual(MO_CANDIDATE_ID, manifest.get("candidate_id"))
            self.assertEqual("0.1.0-alpha.2", manifest.get("version"))

        # Create the fixture through the real RIS POST path, then transfer only
        # the persisted synthetic row to a clean child process running Mays.
        sys.path.insert(0, str(ROOT / "lambda"))
        issuer = "https://issuer.example.test/tenant/"
        client = "synthetic-client"
        sub = "synthetic-subject-03"
        claims = {"iss": issuer, "sub": sub, "token_use": "access",
                  "client_id": client, "aud": client}
        event = {"routeKey": "POST /orders", "body": json.dumps({
            "customer": {"name": "Synthetic QA", "email": "qa@example.invalid"},
            "items": [{"sku": "QA", "quantity": 1, "unitPrice": 1}],
            "currency": "EUR", "subjectId": "body-spoof",
            "consumerId": "body-spoof"}),
            "requestContext": {"authorizer": {"jwt": {"claims": claims}}}}
        table = OrdersTable()
        with patch.dict(os.environ, {
            "ORDERS_TABLE": "local-only",
            "ORDERS_COGNITO_ISSUER": issuer,
            "ORDERS_COGNITO_CLIENT_ID": client,
            "ORDERS_SQS_QUEUE_URL": "local-only",
        }):
            import orders_reader
            with patch.object(orders_reader, "_send_order_created", return_value=None):
                response = orders_reader.handler(event, None, table)
        self.assertEqual(201, response["statusCode"], response["body"])
        ris_row = next(iter(table.items.values()))
        self.assertEqual(sub, ris_row["subjectId"])
        self.assertEqual(f"cognito:issuer.example.test/tenant#{client}",
                         ris_row["consumerId"])
        self.assertEqual(f"SUBJECT#{sub}", ris_row["gsi2pk"])
        self.assertEqual(f"{ris_row['orderId']}#{ris_row['createdAt']}",
                         ris_row["gsi2sk"])

        script = r'''\
import json, sys
from order_service import OrderService

fixture = json.loads(sys.stdin.read())
class Table:
    def __init__(self, rows): self.rows = {r["orderId"]: dict(r) for r in rows}
    def query(self, **kw):
        pk = kw["ExpressionAttributeValues"][":pk"]
        return {"Items": [{"orderId": r["orderId"]} for r in self.rows.values()
                          if r.get("gsi2pk") == pk]}
    def get_item(self, Key, **kw):
        r = next((r for r in self.rows.values() if r["pk"] == Key["pk"]), None)
        return {"Item": dict(r)} if r else {}
    def delete_item(self, Key, **kw):
        r = next(r for r in self.rows.values() if r["pk"] == Key["pk"])
        del self.rows[r["orderId"]]
        return {}

# The additional row shares a subject index but belongs to another consumer.
foreign_consumer = dict(fixture, orderId="ord_foreignconsumer00000000",
    pk="ord_ord_foreignconsumer00000000", consumerId="cognito:other#client",
    gsi2sk="ord_foreignconsumer00000000#" + fixture["createdAt"])
table = Table([fixture, foreign_consumer])
service = OrderService("local-only", client=table)
class Ledger:
    def record_mutation(self, item, subject_id, consumer_id, policy):
        assert policy == "ERASE" and item["subjectId"] == subject_id
        assert item["consumerId"] == consumer_id
        table.rows.pop(item["orderId"])
service._erasure_ledger = Ledger()
context = {"project": "mays-orders", "authorized": True,
    "privacy_inspect": True, "privacy_export": True, "privacy_erase": True,
    "consumerId": fixture["consumerId"], "internal_token": "test-secret"}
subject = fixture["subjectId"]
inspection = service.inspect_subject(subject, context=context)
assert inspection["status"] == "COMPLETED" and inspection["affectedRecords"] == 1
exported = service.export_subject(subject, context=context)
assert exported["status"] == "COMPLETED" and exported["recordCount"] == 1
assert exported["orders"][0]["orderId"] == fixture["orderId"]
preview = service.erase_subject(subject, context=context,
    options={"mode": "PREVIEW", "policy": "ERASE"})
assert preview["status"] == "PREVIEW" and preview["plannedDeletes"] == 1
executed = service.erase_subject(subject, context=context,
    options={"mode": "EXECUTE", "policy": "ERASE"})
assert executed["status"] == "COMPLETED" and executed["deletedRecords"] == 1
assert fixture["orderId"] not in table.rows
assert "ord_foreignconsumer00000000" in table.rows
foreign = service.inspect_subject("some-other-subject", context=context)
assert foreign["status"] == "COMPLETED" and foreign["affectedRecords"] == 0
print("MOPrivacyOwnerV1 local contract PASS")
'''
        isolated_env = {
            "PATH": os.environ.get("PATH", ""),
            "PYTHONPATH": str(MO_SRC),
            "ORDERS_PROJECT_NAME": "mays-orders",
            "PRIVACY_INTERNAL_SECRET": "test-secret",
            "AWS_EC2_METADATA_DISABLED": "true",
        }
        result = subprocess.run(
            [sys.executable, "-c", script], input=json.dumps(ris_row),
            capture_output=True, text=True, env=isolated_env, timeout=30)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("MOPrivacyOwnerV1 local contract PASS", result.stdout)


if __name__ == "__main__":
    unittest.main()
