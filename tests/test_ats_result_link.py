"""ATS stays disabled and cannot produce or deliver ORDER_RESULT."""

import importlib.util
import json
import os
import sys
import unittest

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO_ROOT)

from agents.agent_body import AgentBody
from agents.ecosystem.registry import AgentRegistry
from agents.runtime.pipeline import process_record

ISSUER = "https://cognito-idp.eu-central-1.amazonaws.com/eu-central-1_TEST"
CLIENT = "client-test"
OWNER_SUB = "owner-1"

os.environ.setdefault("ORDERS_TABLE", "mays-orders")
os.environ.setdefault(
    "ORDERS_SQS_QUEUE_URL",
    "https://sqs.eu-central-1.amazonaws.com/240571105849/mays-orders-orders-queue")
os.environ.setdefault("ORDERS_COGNITO_ISSUER", ISSUER)
os.environ.setdefault("ORDERS_COGNITO_CLIENT_ID", CLIENT)

_SPEC = importlib.util.spec_from_file_location(
    "orders_reader_link", os.path.join(_REPO_ROOT, "lambda", "orders_reader.py"))
orders_reader = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(orders_reader)
OWNER_KEY = orders_reader._owner_key(ISSUER, OWNER_SUB)


class WorkTable:
    class ConditionalFailed(Exception):
        @property
        def response(self):
            return {"Error": {"Code": "ConditionalCheckFailedException"}}

    def __init__(self):
        self.items = {}

    def put_item(self, Item, ConditionExpression=None):
        if ConditionExpression == "attribute_not_exists(workId)" and Item["workId"] in self.items:
            raise WorkTable.ConditionalFailed()
        self.items[Item["workId"]] = dict(Item)

    def get_item(self, Key):
        item = self.items.get(Key["workId"])
        return {"Item": dict(item)} if item else {}

    def update_item(self, Key, UpdateExpression, ExpressionAttributeNames=None,
                    ExpressionAttributeValues=None, ConditionExpression=None):
        item = self.items[Key["workId"]]
        names = ExpressionAttributeNames or {}
        values = ExpressionAttributeValues or {}
        expr = UpdateExpression.split("REMOVE")[0].strip()
        set_part = expr[len("SET "):] if expr.startswith("SET ") else expr
        for assign in set_part.split(","):
            left, right = [part.strip() for part in assign.split("=", 1)]
            item[names.get(left, left)] = values[right]
        if "REMOVE" in UpdateExpression:
            item.pop("error", None)


class OrderTable:
    def __init__(self, item):
        self.item = item

    def get_item(self, Key):
        if Key["pk"] == self.item["pk"] and Key["sk"] == self.item["sk"]:
            return {"Item": dict(self.item)}
        return {}


def work_record():
    return {
        "messageId": "msg-disabled-ats",
        "body": json.dumps({
            "workId": "work-disabled-ats", "type": "ats_process",
            "tenantId": "tenant-a", "userId": "user-1",
            "requestedBy": "user-1", "idempotencyKey": "key-disabled-ats",
            "agentId": "ats-agent", "capability": "analyze.job",
            "apiProfileId": "profile-a", "partnerApplicationId": "app-a",
            "issuer": ISSUER, "orderId": "ord_disabled",
            "correlationId": "corr-disabled", "transportMessageId": "msg-dispatch",
            "payload": {"job": {"title": "Synthetic Engineer"},
                        "profile": {"skills": ["synthetic"]}},
        }),
    }


def reader_event(order_id="ord_disabled", sub=OWNER_SUB, issuer=ISSUER):
    return {
        "routeKey": "GET /orders/{orderId}",
        "pathParameters": {"orderId": order_id},
        "requestContext": {"authorizer": {"jwt": {"claims": {
            "iss": issuer, "sub": sub, "token_use": "access",
            "client_id": CLIENT, "aud": CLIENT,
        }}}},
    }


def order_item(order_id="ord_disabled"):
    return {
        "pk": f"ord_{order_id}", "sk": "#ORDER", "orderId": order_id,
        "orderType": "agent.execution", "status": "PROCESSING",
        "ownerIssuer": ISSUER, "ownerSubject": OWNER_SUB,
        "ownerKey": OWNER_KEY, "ownerClientId": CLIENT,
        "actorType": "user", "actorId": OWNER_SUB,
        "gsi3pk": OWNER_KEY, "gsi3sk": f"2026-11-17T10:00:00.000Z#{order_id}",
    }


class DisabledAtsResultLinkTest(unittest.TestCase):
    def setUp(self):
        self.work_table = WorkTable()
        self.order_table = OrderTable(order_item())
        self.sent = []

    def test_pipeline_never_completes_or_emits_order_result(self):
        with self.assertRaisesRegex(ValueError, "Kein geeigneter Agent"):
            process_record(
                work_record(), table=self.work_table, registry=AgentRegistry(),
                body=AgentBody(), result_sender=self.sent.append)
        self.assertEqual([], self.sent)
        self.assertNotIn("work-disabled-ats", self.work_table.items)

    def test_duplicate_delivery_never_reemits_disabled_result(self):
        for _ in range(2):
            with self.assertRaisesRegex(ValueError, "Kein geeigneter Agent"):
                process_record(
                    work_record(), table=self.work_table, registry=AgentRegistry(),
                    body=AgentBody(), result_sender=self.sent.append)
        self.assertEqual([], self.sent)
        self.assertNotIn("work-disabled-ats", self.work_table.items)

    def test_owner_projection_contains_no_unproduced_ats_result(self):
        response = orders_reader.handler(
            reader_event(), None, self.order_table)
        self.assertEqual(200, response["statusCode"])
        body = json.loads(response["body"])
        self.assertNotIn("processing", body)
        self.assertNotIn("ATSAnalysisResultBody", response["body"])

    def test_foreign_owner_cannot_read_order(self):
        response = orders_reader.handler(
            reader_event(sub="owner-2"), None, self.order_table)
        self.assertEqual(404, response["statusCode"])

    def test_foreign_issuer_cannot_read_order(self):
        other_issuer = "https://cognito-idp.eu-central-1.amazonaws.com/eu-central-1_OTHER"
        response = orders_reader.handler(
            reader_event(issuer=other_issuer), None, self.order_table)
        self.assertEqual(401, response["statusCode"])

    def test_unknown_order_cannot_be_read(self):
        response = orders_reader.handler(
            reader_event(order_id="ord_missing"), None, self.order_table)
        self.assertEqual(404, response["statusCode"])
        self.assertEqual("ORDER_NOT_FOUND",
                         json.loads(response["body"])["error"]["code"])
