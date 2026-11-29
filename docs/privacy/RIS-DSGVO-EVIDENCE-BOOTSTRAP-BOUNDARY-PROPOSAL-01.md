# RIS-DSGVO-EVIDENCE-BOOTSTRAP-BOUNDARY-PROPOSAL-01

**Status:** `APPROVED FOR IMPLEMENTATION; LOCAL + HOSTED BOOTSTRAP VERIFIED; SOURCE-COMMIT PROVENANCE RECHECK IN PROGRESS`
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
| Current technical acceptance | **Local Addition bootstrap PASS: 43/43; zero skip/deselect/xfail/xpass. Hosted Ground Zero CI run `46265766009` passed bootstrap and terraform-static on exact PR head `77acfc2`; hosted digest `ee65bbf…` and artifact SHA `146f712c…` match local. The shallow checkout reported HEAD rather than the latest bound-input commit; full-history correction is being checked in run `46266124912`. `RIS_PRIVACY` remains BLOCKED for unapproved packages.** |

## Implementation and verification record

- Bootstrap implementation: `f5f1dd4`; pytest import-path correction: `7b5d7c1`; teardown isolation: `9c66d95`; permit-lifecycle tightening: `5905598`; verified Addition Build Evidence/report: `baeb685` (all pushed to `feature/ris-dsgvo-compliance-01`).
- The installer passes only unhashed binding data to the isolated `scripts/unified_test_process.py` child. That test-runner process creates its ephemeral HMAC key and one-run permit, bound to committed manifest/contract/source/test selection, plugin digest, artifact digest, test IDs and candidate commit. The pytest plugin verifies bindings and the test-process PID, then applies only an in-memory test-process patch for the two original Addition AgentBody tests. The installer parent never holds the permit or key. Ordinary Eligibility and `load_local_privacy_material` do not read or accept the permit; tests assert missing/manipulated/stale/mismatched/reused permits fail and teardown restores runtime symbols.
- Installer snapshots every existing package evidence/report before test execution, requires a verified HEAD or supplied backup-manifest match before replacing evidence, rejects changes during the run, independently verifies candidate bindings after all tests pass, atomically installs report then evidence, and confirms acceptance through the ordinary loader. Existing unapproved package evidence was not changed.
- Current Addition run: **43 passed**, no skipped, deselected, xfailed or xpassed tests; source-input commit `915ae2cca71eccd7ce0993b54952a8c475136d39`; source SHA `ee65bbfabb17c1924942a28d4c6896b389e50bf9f135d55d64db758e66875554`; artifact SHA `146f712c2c99ca201c055b80075af87bdfd99b3ad433d757fc3b81b985fc0501`; normal loader PASS. The deterministic ZIP contains 118 entries and excludes tests and the bootstrap plugin. `eligibility.py` and productive runtime paths were not modified.
- CI workflow job `addition-privacy-bootstrap` uses read-only repository permissions, no AWS credentials, and no evidence/artifact upload. PR checkout is pinned to the exact head. Hosted run [46265766009](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46265766009) on `77acfc2` passed bootstrap and `terraform-static`; hosted source digest and artifact SHA exactly match local. Its shallow Git history caused the `sourceCommit` field to report HEAD instead of the newest commit touching bound inputs. Workflow correction `db74a1a` sets `fetch-depth: 0`; run `46266124912` is verifying accurate history-based provenance. Draft PR [#19](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/pull/19) remains open and unmerged.
- Unified profile `RIS_PRIVACY` on source `f951f62` is **BLOCKED**: Addition-related and unrelated privacy/fence/provider groups passed, but 23 Reference/Dummy, 8 ATS, 17 Analysis runtime tests and one all-package material assertion failed because their policies/evidence remain unapproved/currently unavailable. The report also flags the generated worker bundle as differing from the historical expected SHA; this is not deployment approval. No other package evidence was regenerated.
- Exact-source security run `46262279231` for `f951f62828dcd9fa2d596ac2d62a351b4562be4f`: reports complete; 2,491 findings (Bandit 2,135; CodeQL 348; Trivy 8); `Gate FAIL`. CodeQL/Gitleaks/pip-audit passed; Bandit/Trivy report findings. Counts match the preceding implementation scan; no suppressions or dismissals.
- Portability investigation of the previous digest: the identical 17 unique source/manifest/contract/test files (18 manifest entries because `agents/ecosystem/registry.py` is listed twice) were compared file-by-file against `git show HEAD:<path>` Git-blob bytes. Checkout CRLF conversion affected `agent-installations/addition-agent/manifest.yaml`, `agents/addition_agent/{agent.py,registry.py}`, `agents/agent_body/executor.py`, `agents/ecosystem/{eligibility.py,registry.py}`, `agents/runtime/pipeline.py`, `installer/agent_install.py`, `lambda/build_zip.py`, `scripts/unified_test_process.py`, and `tests/test_addition_agent.py`; each became byte-identical after CRLF→LF normalization. The other six inputs (Addition privacy contract and package test, `agents/ecosystem/{local_privacy.py,privacy_contract.py}`, and `tests/{test_privacy_bootstrap_boundary.py,test_privacy_capability_boundary.py}`) already matched raw Git-blob bytes. All 17 Git modes were `100644`; relative-POSIX ordering and the unique-file set were identical. Normalized local bytes yielded exactly prior hosted digest `dd4ea60f7bf4c4c72ec82cc484ff676ad3fdf7a3f49b1cb81827ec52855b4333`. A versioned shared digest now binds sorted unique relative paths and all file bytes after only CRLF→LF normalization. Other byte changes remain significant; out-of-root or missing inputs fail closed.
- Current platform-stable digest is shared by the installer producer, normal evidence loader, and isolated pytest bootstrap. It binds sorted unique repository-relative POSIX paths and file bytes after CRLF→LF normalization only; content edits remain significant and missing/out-of-root inputs fail closed. Adversarial digest tests cover CRLF/LF equivalence, ordering, duplicate paths, content sensitivity, and out-of-root rejection. Focused suite: 18 passed.
- Other ten package manifest selections were run independently with network disabled and no evidence generation: CV parser 4 passed/13 manifest-scoped deselected; Dummy A/B 5 passed each; Job parser 3 passed/14 manifest-scoped deselected; Orders cancel/create/status 48 passed plus 5 subtests each; Reference 20 passed; ATS 8 failed/11 passed; Analysis 17 failed/26 passed. These runs do not approve policies. The twenty non-Addition evidence/report files remain hash-verified against the preserved backup.
