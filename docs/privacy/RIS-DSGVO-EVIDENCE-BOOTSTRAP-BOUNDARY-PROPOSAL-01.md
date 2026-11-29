# RIS-DSGVO-EVIDENCE-BOOTSTRAP-BOUNDARY-PROPOSAL-01

**Status:** `PROPOSAL ONLY — NOT APPROVED OR IMPLEMENTED`
**Historical failure candidate:** RIS commit `71a2a85015d0dfd9e0ed2227e0d334d5351beea8` (IMPLEMENTATION-05; see execution report)
**Overall privacy status:** `PARTIAL`; this proposal authorizes no capability or runtime execution.

## Verified cycle

The two required original Addition tests—`test_executes_through_existing_agent_body` and `test_body_routes_by_capability_without_agent_id`—exercise a normal `AgentBody` execution path. That path requires package-bound final privacy evidence before the handler executes. The installer’s `generate_privacy_evidence` stage, in turn, only writes final test report/evidence when those original selected tests pass. On the cited candidate those two tests fail, the prior Addition evidence is stale, and the other ten capability packages cannot yet obtain current package-bound evidence. The runtime remains correctly fail-closed.

Relevant implementation boundaries:

- Producer: `installer/agent_install.py::generate_privacy_evidence`; stage caching/invalidation in `run_stage` and `_stage_fingerprint`.
- Verifier: `agents/ecosystem/local_privacy.py::load_local_privacy_material`.
- Contract and eligibility: `agents/ecosystem/privacy_contract.py::validate_capability_privacy` and `agents/ecosystem/eligibility.py::check_eligibility`.
- Runtime admission: `agents/agent_body/executor.py::AgentExecutor.execute`.
- Original acceptance tests: `tests/test_addition_agent.py::TestAdditionRegistration` (the two tests named above).

Exact prior outcomes are historical, not current acceptance: `docs/privacy/RIS-DSGVO-ECOSYSTEM-IMPLEMENTATION-01-EXECUTION.md`, IMPLEMENTATION-05 continuation, records the Windows candidate failures and Ubuntu run `46185254678` profile outcomes. No tests were run for this proposal.

## Candidate boundary for review

Consider a distinct **test-only activation attestation** scoped to a disposable isolated test process, never provisional package evidence:

1. Build the deterministic artifact and calculate source, manifest, contract, selected-test, artifact, and candidate-commit digests before the test run.
2. Run the complete, unmodified original Addition test selection in a disposable job/process. A harness may activate only that test run using a narrowly scoped attestation bound to those exact digests.
3. Keep the attestation mechanism outside the deployable artifact, package evidence, normal registry loader, and ordinary runtime configuration. It must not be accepted by `load_local_privacy_material`, `validate_capability_privacy`, `check_eligibility`, or normal runtime admission.
4. Require every selected original test to pass; zero omitted, deselected, skipped, xfailed, or xpassed required tests. The harness must not edit package files or write final evidence while the tests are running.
5. Only after the test process exits successfully, write final evidence from that exact run and bind it to the same source, contract, selection, artifact, and commit digests. Independently verify all bindings before normal eligibility can accept it.
6. Prove with negative tests that missing, stale, mismatched, replayed, or test-only attestations are rejected by the normal runtime verifier, and that no test activation survives process teardown.

This is a design candidate, not a selected or approved solution. Its safety depends on proving that the test-only path cannot be transferred into runtime/deployment authorization. If that isolation cannot be enforced at an independent trust boundary, stop and keep the bootstrap blocked. The cross-repository handoff tests additionally require the existing job-scoped `MO_ORDERS_SRC`; never combine that environment with RIS-native jobs.

## Decision and authorization requested

The only new decision in this proposal is whether to approve the test-only activation/attestation trust boundary for detailed implementation and adversarial test design. Approval must identify the boundary owner and require proof that the ordinary runtime verifier cannot consume test-only authorization. This request does not reopen the confirmed Privacy Contract, package-bound evidence, fail-closed eligibility, existing privacy functions, provider ownership, or Orders pin.

| Gate | State |
|---|---|
| Privacy Contract + package-bound final evidence | **CONFIRMED STANDARD; mandatory.** |
| Ordinary runtime eligibility | **MUST REMAIN FAIL-CLOSED.** |
| Test-only activation boundary | **PROPOSED; owner/security approval pending.** |
| Implementation or test changes | **NOT AUTHORIZED by this proposal.** |
| Addition evidence regeneration / eleven-package migration | **BLOCKED pending approved safe boundary and passing original tests.** |
| Current technical acceptance | **PARTIAL; no profile PASS inferred from historical reports.** |
