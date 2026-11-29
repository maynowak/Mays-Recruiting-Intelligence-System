# RIS-DSGVO-EVIDENCE-BOOTSTRAP-BOUNDARY-PROPOSAL-01

**Status:** `APPROVED FOR IMPLEMENTATION; LOCAL PATH VERIFIED; CI RUN PENDING`
**Historical failure candidate:** RIS commit `71a2a85015d0dfd9e0ed2227e0d334d5351beea8` (IMPLEMENTATION-05; see execution report)
**Overall privacy status:** `PARTIAL`; approval authorizes only the isolated test boundary and does not approve additional capability policies or runtime execution.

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
| Test-only activation boundary | **APPROVED for local and CI implementation by `RIS-DSGVO-EVIDENCE-BOOTSTRAP-IMPLEMENTATION-01`.** |
| Implementation or test changes | **AUTHORIZED within the constraints above; no productive eligibility/runtime changes.** |
| Addition evidence regeneration / eleven-package migration | **Addition regeneration verified locally. Other packages remain blocked unless their capability policies are approved.** |
| Current technical acceptance | **Local bootstrap PASS: 41/41 selected tests; zero skip/deselect/xfail/xpass. `RIS_PRIVACY` remains BLOCKED for unapproved packages. CI workflow execution pending.** |

## Implementation and verification record

- Bootstrap implementation: `f5f1dd4`; pytest import-path correction: `7b5d7c1`; teardown isolation: `9c66d95`; permit-lifecycle tightening: `5905598`; verified Addition Build Evidence/report: `baeb685` (all pushed to `feature/ris-dsgvo-compliance-01`).
- The installer passes only unhashed binding data to the isolated `scripts/unified_test_process.py` child. That test-runner process creates its ephemeral HMAC key and one-run permit, bound to committed manifest/contract/source/test selection, plugin digest, artifact digest, test IDs and candidate commit. The pytest plugin verifies bindings and the test-process PID, then applies only an in-memory test-process patch for the two original Addition AgentBody tests. The installer parent never holds the permit or key. Ordinary Eligibility and `load_local_privacy_material` do not read or accept the permit; tests assert missing/manipulated/stale/mismatched/reused permits fail and teardown restores runtime symbols.
- Installer snapshots every existing package evidence/report before test execution, requires a verified HEAD or supplied backup-manifest match before replacing evidence, rejects changes during the run, independently verifies candidate bindings after all tests pass, atomically installs report then evidence, and confirms acceptance through the ordinary loader. Existing unapproved package evidence was not changed.
- Addition run: **41 passed**, no skipped, deselected, xfailed or xpassed tests; source commit `f951f62`; source SHA `a6debd19…`; artifact SHA `bc0d6fcf…`; normal loader PASS. The deterministic ZIP contains 118 entries and excludes tests and the bootstrap plugin. `eligibility.py` and productive runtime paths were not modified.
- CI workflow job `addition-privacy-bootstrap` is implemented in `.github/workflows/ci-cd.yml` with read-only repository permissions, no AWS credentials, and no evidence/artifact upload. It has not run: there is no PR for this feature branch, and the workflow is configured only for pushes to `main` or pull requests targeting `main`. No CI PASS is inferred.
- Unified profile `RIS_PRIVACY` on source `f951f62` is **BLOCKED**: Addition-related and unrelated privacy/fence/provider groups passed, but 23 Reference/Dummy, 8 ATS, 17 Analysis runtime tests and one all-package material assertion failed because their policies/evidence remain unapproved/currently unavailable. The report also flags the generated worker bundle as differing from the historical expected SHA; this is not deployment approval. No other package evidence was regenerated.
- Exact-source security run `46262279231` for `f951f62828dcd9fa2d596ac2d62a351b4562be4f`: reports complete; 2,491 findings (Bandit 2,135; CodeQL 348; Trivy 8); `Gate FAIL`. CodeQL/Gitleaks/pip-audit passed; Bandit/Trivy report findings. Counts match the preceding implementation scan; no suppressions or dismissals.
