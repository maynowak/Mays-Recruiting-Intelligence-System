"""R08-C0F-2C durable upload-ticket ledger tests."""

from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from agents.ecosystem.privacy_upload_ticket import (
    STATUS_COMPLETED, STATUS_COMPLETING, STATUS_ISSUED, UploadTicketConflict,
    UploadTicketLedgerRepository, UploadTicketLedgerV1,
    UploadTicketUnavailable)
from agents.ecosystem.privacy_erasure_contract import FREEZE_ACTIVE


NOW = datetime.now(timezone.utc).isoformat()


def ticket(**changes):
    values = dict(
        ticket_id="ticket-doc-1", cv_id="cv-1", document_id="doc-1",
        user_id="user-1", tenant_id="tenant-1",
        partner_application_id="partner-1", issuer="https://issuer.example",
        issued_at=NOW, expires_at="2099-01-01T00:00:00+00:00")
    values.update(changes)
    return UploadTicketLedgerV1(**values)


class Client:
    def __init__(self, fail=False):
        self.calls = []
        self.items = {}
        self.fail = fail

    def transact_write_items(self, *, TransactItems):
        self.calls.append(TransactItems)
        if self.fail:
            raise Exception("ConditionalCheckFailedException")
        for action in TransactItems:
            if "Put" in action:
                put = action["Put"]
                resource = put["Item"]["resourceId"]["S"]
                if (put.get("ConditionExpression") ==
                        "attribute_not_exists(resourceId)") \
                        and resource in self.items:
                    raise Exception("ConditionalCheckFailedException")
                self.items[resource] = put["Item"]
            if "Update" in action:
                update = action["Update"]
                resource = update["Key"]["resourceId"]["S"]
                item = self.items.setdefault(resource, {})
                expected = update["ExpressionAttributeValues"][":oldv"]["N"]
                if item.get("version", {}).get("N") not in (None, expected):
                    raise Exception("ConditionalCheckFailedException")
                item["resourceType"] = {"S": "UploadTicketLedgerV1"}
                item["ticketId"] = {"S": resource}
                item["cvId"] = {"S": "cv-1"}
                item["documentId"] = {"S": "doc-1"}
                item["userId"] = {"S": "user-1"}
                item["tenantId"] = {"S": "tenant-1"}
                item["partnerApplicationId"] = {"S": "partner-1"}
                item["issuer"] = {"S": "https://issuer.example"}
                item["issuedAt"] = {"S": NOW}
                item["expiresAt"] = {"S": "2099-01-01T00:00:00+00:00"}
                item["status"] = {"S": "COMPLETED"}
                item["version"] = {"N": "2"}

    def get_item(self, *, TableName, Key, ConsistentRead):
        return {"Item": self.items.get(Key["resourceId"]["S"])}


class OwnerScanClient(Client):
    def __init__(self, rows):
        super().__init__()
        self.rows = list(rows)
        self.scan_calls = []

    def scan(self, **kwargs):
        self.scan_calls.append(kwargs)
        start = kwargs.get("ExclusiveStartKey", {}).get("resourceId", {}).get("S")
        index = 0
        if start:
            index = next(i for i, row in enumerate(self.rows)
                         if row["resourceId"]["S"] == start) + 1
        limit = kwargs["Limit"]
        page = self.rows[index:index + limit]
        next_index = index + len(page)
        result = {
            "Items": page,
            "ScannedCount": len(page),
        }
        if next_index < len(self.rows):
            result["LastEvaluatedKey"] = {
                "resourceId": {"S": self.rows[next_index - 1]["resourceId"]["S"]}}
        return result


def repo(client, enabled=True):
    return UploadTicketLedgerRepository(
        client=client, table_name="ticket-ledger",
        guard_table_name="profiles", enabled=enabled)


def test_registration_is_atomic_and_stores_no_secret_material():
    client = Client()
    stored = repo(client).register(ticket())
    assert stored.status == STATUS_ISSUED
    assert len(client.calls) == 1
    actions = client.calls[0]
    assert sum("ConditionCheck" in action for action in actions) == 2
    assert sum("Put" in action for action in actions) == 2
    rendered = str(client.items).lower()
    assert "presigned" not in rendered
    assert "uploadurl" not in rendered
    assert "s3://" not in rendered
    assert "credential" not in rendered


def test_duplicate_registration_replays_same_ticket():
    client = Client()
    ledger = repo(client)
    first = ledger.register(ticket())
    replay = ledger.register(ticket())
    assert replay.ticket_id == first.ticket_id
    assert len(client.calls) == 2


def test_guard_or_registration_conflict_fails_closed():
    with pytest.raises(Exception):
        repo(Client(fail=True)).register(ticket())
    ledger = repo(Client())
    conflict_client = Client()
    conflict_ledger = repo(conflict_client)
    conflict_ledger.register(ticket())
    with pytest.raises(UploadTicketConflict):
        conflict_ledger.register(ticket(ticket_id="ticket-other"))


def test_completion_is_versioned_and_rechecks_guards():
    client = Client()
    ledger = repo(client)
    current = ledger.register(ticket())
    completed = ledger.transition(current, status=STATUS_COMPLETED,
                                  expected_version=1)
    assert completed.status == STATUS_COMPLETED
    assert completed.version == 2
    assert len(client.calls[-1]) == 3
    with pytest.raises(UploadTicketConflict):
        ledger.transition(current, status=STATUS_COMPLETED, expected_version=1)


def test_multipart_upload_id_is_private_and_attached_only_while_unfrozen():
    client = Client()
    ledger = repo(client)
    current = ledger.register(ticket())
    bound = ledger.attach_upload_id(
        current, upload_id="s3-mpu-private", expected_version=current.version)
    assert bound.upload_id == "s3-mpu-private"
    assert bound.version == 2
    actions = client.calls[-1]
    assert sum("ConditionCheck" in action for action in actions) == 2
    update = next(action["Update"] for action in actions if "Update" in action)
    assert "attribute_not_exists(uploadId)" in update["ConditionExpression"]
    assert update["ExpressionAttributeValues"][":upload"] == {"S": "s3-mpu-private"}
    with pytest.raises(UploadTicketConflict):
        ledger.attach_upload_id(bound, upload_id="other", expected_version=bound.version)


def test_reconciliation_terminal_state_is_bound_to_matching_active_freeze():
    client = Client()
    ledger = repo(client)
    current = ledger.attach_upload_id(
        ledger.register(ticket()), upload_id="private-mpu",
        expected_version=1)
    operation = SimpleNamespace(
        operation_id="erase-1", user_id="user-1", tenant_id="tenant-1",
        partner_application_id="partner-1", issuer="https://issuer.example",
        scope="USER", cv_id=None)
    freeze = SimpleNamespace(state=FREEZE_ACTIVE, operation_id="erase-1", version=3)
    revoked = ledger.mark_reconciled(
        current, operation=operation, freeze=freeze, status="REVOKED")
    assert revoked.status == "REVOKED"
    assert revoked.version == current.version + 1
    actions = client.calls[-1]
    assert len(actions) == 2
    guard = next(action["ConditionCheck"] for action in actions
                 if "ConditionCheck" in action)
    assert guard["ConditionExpression"].find("operationId = :op") >= 0
    assert guard["ExpressionAttributeValues"][":fv"] == {"N": "3"}
    with pytest.raises(UploadTicketConflict):
        ledger.mark_reconciled(
            current, operation=operation,
            freeze=SimpleNamespace(state="RELEASED", operation_id="erase-1", version=3),
            status="REVOKED")


def test_legacy_direct_put_and_completing_tickets_never_prove_quiescence():
    from agents.ecosystem.privacy_s3_erasure import (
        InMemoryS3QuiescenceLeaseStore, S3QuiescenceCoordinator)

    legacy = ticket(status=STATUS_ISSUED).quiescence_evidence()
    completing = ticket(status=STATUS_COMPLETING,
                         upload_id="private-mpu").quiescence_evidence()
    assert legacy.upload_id_known is False
    assert legacy.terminal_reconciled is False
    assert completing.upload_id_known is True
    assert completing.terminal_reconciled is False

    coordinator = S3QuiescenceCoordinator(
        lease_store=InMemoryS3QuiescenceLeaseStore(), enabled=True)
    for evidence in (legacy, completing):
        assessment = coordinator.assess(
            freeze_active=True, new_tickets_blocked=True, tickets=[evidence],
            active_actions=0, inventory_complete=True, inventory_empty=True,
            cutover_proven=True)
        assert assessment.ready is False


def test_owner_ticket_scan_is_strong_complete_and_scope_isolated():
    owner = ticket(ticket_id="ticket-owner-1")
    other_user = ticket(ticket_id="ticket-other-user", user_id="user-2")
    other_tenant = ticket(ticket_id="ticket-other-tenant", tenant_id="tenant-2")
    marker = {"resourceId": "upload-ticket-dedupe#private-marker",
              "resourceType": "UploadTicketIdempotencyV1"}
    rows = [repo(Client())._serialize(value.to_item()) for value in (
        other_user, owner, other_tenant)]
    rows.append(repo(Client())._serialize(marker))
    client = OwnerScanClient(rows)
    repository = repo(client)
    context = {"userId": "user-1", "tenantId": "tenant-1",
               "partnerApplicationId": "partner-1", "issuer": "https://issuer.example"}
    operation = SimpleNamespace(operation_id="erase-1")

    class Freezes:
        def __init__(self):
            self.reads = 0

        def get(self, received_operation, received_context):
            assert received_operation is operation
            assert received_context == context
            self.reads += 1
            return SimpleNamespace(state=FREEZE_ACTIVE, operation_id="erase-1")

    freezes = Freezes()
    result = repository.list_by_owner(
        context, operation=operation, freezes=freezes, page_size=2)
    assert [value.ticket_id for value in result] == ["ticket-owner-1"]
    assert freezes.reads == len(client.scan_calls)
    assert all(call["ConsistentRead"] is True for call in client.scan_calls)
    for call in client.scan_calls:
        values = call["ExpressionAttributeValues"]
        assert values[":u"] == {"S": "user-1"}
        assert values[":t"] == {"S": "tenant-1"}
        assert values[":p"] == {"S": "partner-1"}
        assert values[":i"] == {"S": "https://issuer.example"}


def test_owner_ticket_scan_requires_active_freeze_and_fails_on_bound():
    client = OwnerScanClient([])
    repository = repo(client)
    context = {"userId": "user-1", "tenantId": "tenant-1",
               "partnerApplicationId": "partner-1", "issuer": "https://issuer.example"}
    operation = SimpleNamespace(operation_id="erase-1")

    class Freezes:
        def __init__(self, state):
            self.state = state

        def get(self, *_args):
            return SimpleNamespace(state=self.state, operation_id="erase-1")

    with pytest.raises(UploadTicketConflict):
        repository.list_by_owner(context, operation=operation,
                                 freezes=Freezes("RELEASED"))
    client.rows = [repo(Client())._serialize(ticket(ticket_id=f"ticket-{n}").to_item())
                   for n in range(3)]
    with pytest.raises(UploadTicketUnavailable, match="bound"):
        repository.list_by_owner(context, operation=operation,
                                 freezes=Freezes(FREEZE_ACTIVE),
                                 page_size=1, max_scanned=1)
