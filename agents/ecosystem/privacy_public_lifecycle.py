"""Public self-service adapter for the existing C1A/C1B erasure components.

This module owns only request-to-operation orchestration. Persistence, profile
deletion, S3 fencing and quiescence remain injected existing components. It
does not create AWS clients or weaken their disabled-by-default gates.
"""

from __future__ import annotations

import uuid
from typing import Any, Callable, Mapping, Optional

from agents.ecosystem.privacy_erasure_contract import (
    ErasureExecutionContextV1,
    FREEZE_ACTIVE,
    OPERATION_SCOPE_USER,
    new_operation,
)
from agents.ecosystem.privacy_erasure_repository import (
    ErasureOperationNotFound,
)


class PublicErasureLifecycleError(RuntimeError):
    """Safe public-lifecycle error; messages contain no subject data."""


class PublicErasureLifecycle:
    """Identity-scoped execute/resume/inspect over the durable C1A/C1B flow."""

    def __init__(self, *, operations: Any, freezes: Any,
                 document_integration: Any,
                 quiescence_inputs: Optional[Callable[[Any, Any], tuple]] = None,
                 clock: Optional[Callable[[], str]] = None):
        self.operations = operations
        self.freezes = freezes
        self.document_integration = document_integration
        self.quiescence_inputs = quiescence_inputs
        self.clock = clock

    @staticmethod
    def _scope(user_context: Mapping[str, Any]) -> dict:
        required = ("userId", "tenantId", "partnerApplicationId", "issuer")
        if any(not isinstance(user_context.get(key), str)
               or not user_context[key] for key in required):
            raise PublicErasureLifecycleError("verified scope is incomplete")
        return {
            "userId": user_context["userId"],
            "tenantId": user_context["tenantId"],
            "partnerApplicationId": user_context["partnerApplicationId"],
            "issuer": user_context["issuer"],
        }

    def execute(self, *, idempotency_key: str,
                user_context: Mapping[str, Any]):
        scope = self._scope(user_context)
        operation = new_operation(
            operation_id="erasure-" + uuid.uuid4().hex,
            idempotency_key=idempotency_key,
            user_id=scope["userId"], tenant_id=scope["tenantId"],
            partner_application_id=scope["partnerApplicationId"],
            issuer=scope["issuer"], scope=OPERATION_SCOPE_USER,
            now=self.clock() if self.clock else None)
        operation = self.operations.create(operation, scope)
        if operation.status == "COMPLETED":
            return operation
        return self._run(operation, scope)

    def resume(self, *, operation_id: str,
               user_context: Mapping[str, Any]):
        scope = self._scope(user_context)
        operation = self.operations.get(operation_id, scope)
        if operation.status == "COMPLETED":
            return operation
        return self._run(operation, scope)

    def inspect(self, *, operation_id: str,
                user_context: Mapping[str, Any]):
        return self.operations.get(operation_id, self._scope(user_context))

    def pre_serving_restore_gate(self, *, operation_id: str,
                                 user_context: Mapping[str, Any],
                                 restored_resources: Any,
                                 inventory_complete: bool):
        """Require durable ledger reconciliation before restored data serves."""
        scope = self._scope(user_context)
        executor = getattr(self.document_integration, "profile_executor", None)
        ledger = getattr(executor, "deletion_ledger", None)
        if ledger is None:
            raise PublicErasureLifecycleError("restore ledger is unavailable")
        from agents.ecosystem.privacy_deletion_ledger import LedgerScope
        return ledger.require_restore_clean(
            operation_id=operation_id,
            scope=LedgerScope(
                user_id=scope["userId"], tenant_id=scope["tenantId"],
                partner_application_id=scope["partnerApplicationId"],
                issuer=scope["issuer"], scope="USER"),
            restored_resources=restored_resources,
            inventory_complete=inventory_complete)

    def _run(self, operation: Any, scope: Mapping[str, Any]):
        # A retry after a process crash reuses the active scoped freeze. It may
        # never create a second operation or issue execution for a foreign one.
        try:
            freeze = self.freezes.get(operation, scope)
        except ErasureOperationNotFound:
            freeze = self.freezes.acquire(operation, scope)
        if (freeze.operation_id != operation.operation_id
                or freeze.state != FREEZE_ACTIVE):
            raise PublicErasureLifecycleError("active erasure freeze is unavailable")
        if operation.status != "RUNNING":
            operation = self.operations.resume(operation.operation_id,
                                               context=scope)
        execution = ErasureExecutionContextV1(
            operation_id=operation.operation_id,
            user_id=operation.user_id, tenant_id=operation.tenant_id,
            partner_application_id=operation.partner_application_id,
            issuer=operation.issuer, scope=operation.scope,
            operation_version=operation.version,
            freeze_version=freeze.version, cv_id=operation.cv_id)
        kwargs = {}
        if self.quiescence_inputs is not None:
            assessment, lease, final_assessment = self.quiescence_inputs(
                operation, freeze)
            kwargs.update(assessment=assessment, lease=lease,
                          final_assessment=final_assessment)
        return self.document_integration.run(operation, execution, **kwargs)


__all__ = ["PublicErasureLifecycle", "PublicErasureLifecycleError"]
