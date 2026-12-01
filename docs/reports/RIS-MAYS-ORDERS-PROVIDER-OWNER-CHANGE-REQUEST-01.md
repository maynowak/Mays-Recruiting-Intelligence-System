# RIS-MAYS-ORDERS-PROVIDER-OWNER-CHANGE-REQUEST-01

**Request date:** 2026-12-01  
**Consumer:** RIS `feature/ris-mo-dsgvo-integration-05`  
**Provider:** Mays-Orders, active immutable pin `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` (`db4f9e7`)  
**Status:** **OPEN — provider-owner implementation and source review required.** This is a handoff, not a provider source change, pin update, or RIS acceptance.

## Defect

The exact-pin XRepo test `TestMaysPrivacyOwnerContract::test_ris_fixture_is_discoverable_and_scoped_by_pinned_mays_service` fails because `OrderService.inspect_subject` selects rows by the subject GSI but does not additionally scope/count by the authenticated consumer identity. The synthetic fixture has two rows with the same subject and distinct consumers. The method reports two; the RIS contract expects one result for the authenticated consumer. The corresponding export and erase expectations also require the same consumer boundary.

Latest evidence is hosted Ubuntu run [`46604216263`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46604216263), exact pin verified: XREPO_CONTRACT **134 passed / 1 failed / 4 passing subtests**. No provider source was edited in RIS.

## Requested provider change

Provider owner: implement owner-scoped privacy operations in the pinned provider's original service/repository contract, using the authenticated consumer identity supplied by the existing integration context. Preserve existing public method signatures where possible; do not infer ownership from email or subject alone. If the provider cannot establish a unique consumer-owner binding, fail closed rather than returning/deleting across consumers.

Required regression fixture: seed two orders for one subject under distinct consumer IDs. Under consumer A, inspect/export returns only A's record; erase mutates only A's record and leaves consumer B unchanged. Repeat symmetrically for B, and cover absent/ambiguous ownership as fail-closed. Include a negative test proving same-subject rows cannot cross the consumer boundary. Run the provider's original tests and the RIS XREPO_CONTRACT/XREPO_E2E profiles against the exact candidate SHA.

## Acceptance / release boundary

1. Provider owner supplies reviewed source commit and original-test evidence.
2. RIS validates the exact candidate checkout with `UPGRADE_GATE`, generated-module contract, XREPO_CONTRACT, and XREPO_E2E; current integrated-pin results do not count as candidate acceptance.
3. Keep active pin `db4f9e7` unchanged until a separate explicit upgrade approval. Do not copy provider implementation into RIS or weaken the contract.

**No provider development, pin change, Main merge, or live operation is authorized by this request.**
