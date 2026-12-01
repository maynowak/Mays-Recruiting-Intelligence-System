# RIS-DSGVO-DEV2-PREACCEPTANCE-02

**Date:** 2026-12-01  
**Baseline:** `cf3050b`; implementation checkpoints through `7edfd51` on `feature/ris-mo-dsgvo-integration-05`  
**Verdict:** **PARTIAL / BLOCKED** — G01 DynamoDB Local evidence and part of G02 are complete; the exact-pin XRepo privacy contract and required security gate remain blocked. DEV2 live acceptance and RIS-DEV handoff are not authorized.  
**Safety:** Mays provider remains pinned at `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` (`db4f9e7`); nine active agent evidence packages retained; ATS/Analysis `INACTIVE`. No AWS/DEV2 mutation, activation, auth/Cognito change, RIS-DEV change, Main merge, or destructive/live test occurred.

## Executive outcome

The existing Ubuntu CI workflow now starts an ephemeral DynamoDB Local service and ran the original integration module with **39 passed, 0 failed, 0 errors, 0 skipped**. All calls were explicitly pinned to loopback `127.0.0.1:8000`, with dummy test credentials, isolated `ris-r07g0-ci-*` table names, empty AWS config/credentials, and no AWS endpoint override. JUnit XML, JSON totals, and complete console output are retained in final run [`46604216263`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46604216263).

Two of the six old planned-case skips were stale as statements that inspect/read projection and metadata export did not exist; both now have executable assertions. The receipt journal repository itself has append-only/idempotent semantics and separate passing unit tests, but the original planned case also called out missing R08-A2 receipt emission from CRUD, which remains a real integration gap. Three further end-to-end gaps remain: preview-only erasure, durable idempotency/checkpoint resume wired to the public lifecycle, and complete partner-profile/S3-version deletion.

Reproducibility was deterministic: two clean Ubuntu builds matched each other and the same three hashes were reproduced locally on Windows. The failure was a stale expected worker-bundle digest, pinned before subsequent worker-source changes. The Unified Runner’s expected SHA-256 is now `f78745f8a27701ed6f5747498e12743a718ba255f4b9f07f023c237394101862`; the existing workflow confirms `worker_bundle_matches_baseline: true`.

The provider-pin failure is not cleared: exact pin `db4f9e7` queries privacy orders by subject GSI key and counts two rows belonging to distinct consumers, whereas the RIS cross-repository contract requires the authenticated consumer’s own row. This is a genuine owner-scope mismatch at the pinned provider. No pin change, test weakening, or RIS-side alternate privacy architecture was introduced. The Security QA remains FAIL; findings are classified below, not suppressed or treated as dismissals.

## G01 — GitHub Ubuntu CI / DynamoDB Local

| Evidence | Result |
|---|---|
| Existing workflow | `.github/workflows/mays-compatibility-qa.yml`; added only an ephemeral `amazon/dynamodb-local:2.5.4` service and a bounded test/evidence step. No separate workflow or installer was added. |
| Test selection | Existing `tests/integration/test_partner_profile_dynamodb_local.py`; all 39 original tests. |
| Run | `46604216263`, source `7edfd5106cc9dc3d8019f71595cbe59bed6701af`, Ubuntu, Python 3.14.10. |
| Machine-readable result | `tests=39`, `passed=39`, `failures=0`, `errors=0`, `skipped=0`, `status=PASS`; table prefix `ris-r07g0-ci-46604216263-1`. |
| Full results | Workflow artifact `ris-mays-compatibility-qa-7edfd5106cc9dc3d8019f71595cbe59bed6701af`, files `results/dynamodb-local-junit.xml`, `results/dynamodb-local-summary.json`, and `results/dynamodb-local-console.txt`. Artifact downloaded locally under `%TEMP%\opencode\RIS-DSGVO-DEV2-PREACCEPTANCE-02-final-evidence-7edfd51`. |
| Isolation | Test endpoint is `http://127.0.0.1:8000`; endpoint guard rejects non-loopback hosts. AWS endpoint overrides are empty, config/credentials files are empty, metadata access is disabled, and repository support supplies only a static local-test key. Tests create and delete only their namespaced local tables. |

The unchanged Unified `RIS_NATIVE` profile still reports its separate local-environment skips because its process-isolation layer deliberately strips `RIS_TEST_DYNAMODB_ENDPOINT`. Do not reinterpret that profile’s skips as the above integration tests failing: the independent existing-module run is complete PASS. Its remaining skips are still unexpected profile evidence and are shown separately in the CI results.

## G02 — Six planned Privacy cases reconciled

| Planned case | Finding / action | Result |
|---|---|---|
| Receipt identity isolation | `PrivacyReceiptJournal` scopes reads by user, tenant, partner application, and issuer; existing journal tests and the local-DynamoDB suite cover scoped retrieval. Replaced the stale placeholder with executable checks for each identity dimension and empty cross-scope listing. Public inspect/export exposes a receipt category when the journal is available; runtime journal writes remain fail-closed/off unless explicitly enabled and CRUD emission is not claimed. | **PASS locally** for existing scoped journal contract; does not establish production receipt emission/activation. |
| Receipt journal append-only / CRUD emission | The repository exposes conditional insert/get/list and no update/delete methods; `tests/test_privacy_receipt_journal.py` passes replay, conflict, unchanged-record and concurrent-append checks. However R08-A2 does not wire receipt emission into CRUD handlers, as the original skip reason states. | **Repository PASS; integration GAP remains skipped.** The placeholder was restored as an explicit CRUD-emission gap rather than mislabeling repository semantics as end-to-end completion. |
| Machine-readable minimal export | Existing `/v1/partner/me/privacy/export` implementation traverses profile pages, returns structured categories, and explicitly reports CV file bytes as not included; existing route test verifies no embedded URLs/presigned data. Replaced skip with that executable route-level acceptance test. | **PASS locally** for metadata shape/minimization; export can still be partial when receipt journal/storage is unavailable and is not full file-content export. |
| Erasure preview does not mutate | Public `/me/erasure` directly executes lifecycle steps; request mode is not a preview-only path. | **GAP — remains skipped.** |
| Erasure execute idempotent and resumable | Individual stores/repository have terminal/idempotency/checkpoint primitives and unit tests, but a durable operation key/checkpoint-resume is not wired end-to-end through the public erasure lifecycle. | **GAP — remains skipped.** |
| Erasure covers partner profiles and S3 versions | Current lifecycle does not establish complete partner-profile erasure or enumerate/delete all object versions. | **GAP — remains skipped.** |

Focused local execution after reconciliation: **58 passed, 4 skipped, 4 subtests passed** across the planned-case, receipt-journal, privacy-inspection, Unified-runner isolation, and OAC test modules. Existing `RIS_PRIVACY` Unified Runner remained PASS (12 groups, no skips; latest local JSON `%TEMP%\opencode\RIS-DSGVO-DEV2-PREACCEPTANCE-02-RIS_PRIVACY.json`). The four remaining skips are explicit product/contract gaps, not stale markers; repository append-only semantics remain actively covered by the separate journal unit suite.

## G03 — CI regressions and security classification

### Pinned XRepo owner scope

In run `46604216263`, exact source provenance was verified against `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`. `XREPO_CONTRACT` remains **FAIL, 134 passed / 1 failed / 4 subtests passed**, at `TestMaysPrivacyOwnerContract::test_ris_fixture_is_discoverable_and_scoped_by_pinned_mays_service`. The synthetic fixture indexes two rows under one subject but with different consumer IDs. Pinned `OrderService.inspect_subject` queries subject GSI2 and counts both; expected owner-scoped count is one. Export/erase in the same fixture also require owner isolation. This needs a provider-owned correction under an explicitly approved source change; this task did not change provider code or pin and did not relax the contract. **XRepo acceptance remains blocked.**

### Bundle reproducibility

The CI artifact confirms deterministic builds for all bundles (each pair matches):

| Bundle | SHA-256 |
|---|---|
| `terraform/lambda.zip` | `f78745f8a27701ed6f5747498e12743a718ba255f4b9f07f023c237394101862` |
| `terraform/analysis-lambda.zip` | `efa6aeda1176d03188ce595c414475cff722f423c25d06e5c26225abb47d5248` |
| `lambda/dist/orders-reader.zip` | `86c0dcc75d0330b9d667d9defa4d2f57d6fa2ae8da374c75a444869171af8097` |

These hashes matched in two independent clean Ubuntu builds; the worker hash also matched a local Windows build. The prior expected worker hash `507bc17d…` was stale relative to current worker source; updated the existing Unified Runner pin only after reproducing the replacement value. Current CI metadata: `reproducible: true`, `worker_bundle_matches_baseline: true`.

### Security findings — relevance classification, not a waiver

Run `46604216263` Security QA remains **FAIL**, with **2,512 findings**. Scanner coverage: Bandit 2,148 (2 HIGH, 1 MEDIUM, 2,145 LOW); CodeQL 339; Trivy Terraform 8 HIGH; Gitleaks 17; pip-audit 53 dependencies / 0 vulnerabilities (PASS). Git index mode audit PASS. CodeQL produced a report; its count is alerts, not a gate success claim for each finding.

| Finding class | Count / examples | DEV2/privacy relevance and disposition |
|---|---|---|
| Bandit POSIX mode checks | 2 HIGH + 1 MEDIUM B103; the high findings are `tests/test_ris_admin_credentials.py` cases that deliberately chmod temporary fixture files/directories to `0666`/`0777` to prove authorization/output guards reject them. | Test-only behavior, not a deployed permission assignment. Keep the tests; review scanner rule/context without suppression. No direct DEV2 artifact/data exposure demonstrated. |
| Bandit low-severity heuristics | 2,145 LOW, dominated by 1,952 B101 test `assert`s; remaining reports include subprocess use, broad exception handling, token-like strings and pseudo-randomness. | Mostly test/static-analysis hygiene; runtime-relevant occurrences must be triaged at their actual source locations, particularly credential/privacy exception paths. Aggregate count alone is not evidence of exploitable DEV2 exposure. No findings dismissed here. |
| CodeQL | 339: 172 unused imports, 42 unused locals, 32 import-style, 25 empty-except, 16 cyclic-import, 13 unused globals, and other maintainability/correctness alerts. The four `py/overly-permissive-file` alerts are all in `tests/test_ris_admin_credentials.py` mode-check fixtures. | The four mode alerts are test-only. Empty-except and correctness alerts in privacy/runtime code remain candidates for source review; no evidence in this scan proves a live DEV2 issue. Report remains for full owner triage. |
| Trivy Terraform | 8 HIGH: six S3 SSE-S3 vs customer-managed KMS (`main.tf`, analysis runtime, CloudTrail, documents, health plane, health public); one CloudTrail log encryption; one CloudFront WAF absence (`health_public`). | Data-at-rest/KMS findings on document and application-storage modules are **privacy-relevant control gaps** to resolve or formally assess before real personal data. Actual DEV2 resource/config state was not checked, so findings are IaC risk signals, not proof of deployed exposure. WAF finding concerns public health presentation; OAC remains implemented and its corrected local test passes, but WAF exposure is a separate architecture/security decision. No infrastructure change authorized. |
| Gitleaks | 17 `generic-api-key` detections located in historical `docs/reports/` and `docs/reports/evidence/` records/commits. | These are not in runtime source paths in the SARIF inventory, but historical report location does not prove a value is harmless or revoked. Treat as potential exposure until a credential owner reviews the matched values out-of-band and confirms synthetic/redacted vs valid; rotate/revoke if valid. Secret values are intentionally not copied into this report. Gate remains FAIL. |
| pip-audit | 53 dependency records, zero vulnerabilities. | PASS for scanned dependency inventory only; not a substitute for the other scanners. |

No finding was suppressed, dismissed, or used to weaken a gate. Security remediation requires its own approved scope; the Trivy/KMS/WAF items can require AWS changes and are not changed here. The OAC proof is preserved: `tests/test_health_security.py` targeted OAC test **1 passed**, whole file **10 passed**; it asserts the implemented `health_public` module, root wiring, distribution, OAC reference, source-ARN policy, and public-access block.

### Existing CI profile results

For `7edfd5106cc9dc3d8019f71595cbe59bed6701af`, existing workflow evidence reports:

- `RIS_NATIVE`: **3,364 passed / 0 failed / 132 skipped / 459 passing subtests**, BLOCKED by outstanding unexpected/context-specific skips; OAC skip and two stale planned skips are gone. The separate DynamoDB Local run is PASS as above.
- `MAYS_MODULE`: all groups PASS (240 + 100 + 81 + 28 + 2 tests).
- `MODULE_BUILD`: all groups PASS (100 + 81 + 60 + 9 tests).
- `XREPO_E2E`: **39 passed**, PASS.
- `XREPO_CONTRACT`: **134 passed / 1 failed**, BLOCKED by owner-scope mismatch.
- `FULL`: BLOCKED as a consequence of native/XRepo results.
- Security QA: FAIL as classified above.

Machine-readable Unified Runner results and reproducibility details are retained in the run artifact `ris-mays-compatibility-qa-7edfd5106cc9dc3d8019f71595cbe59bed6701af`; all final workflow artifacts were downloaded under `%TEMP%\opencode\RIS-DSGVO-DEV2-PREACCEPTANCE-02-final-evidence-7edfd51`.

## G04 — DEV2 evidence consolidation and authorization preparation

Existing synthetic evidence remains scoped and reusable: FINAL-07’s 144-node inventory and Jobsearch owner-approval request; prior DEV2 privacy-release, identity-isolation, application/consent/CV local tests; the nine active agent-package evidence sets; and this run’s local/CI synthetic test results. Older deployment/live-acceptance reports are historical, not proof of current artifact or live configuration. Current DEV2 deployment state, package hashes, flags, and partner-binding state are **NOT VERIFIED** in this task.

### Required DEV2 approvals and evidence (prepare only; NOT AUTHORIZED / NOT RUN)

Reuse the evidence fields and nine-step procedure in `docs/integration/RIS-MAYS-ORDERS-INTEGRATION-DOSSIER.md` §§8/11. Before any live test, the release owner must record:

1. Named environment/account, read-only operator, time window, current deployment/artifact SHA and verification source; no apply/deploy.
2. Named synthetic user `sub`, verified issuer/client, tenant, partner application and owner-binding proof; no real person data, no email-based owner inference.
3. Explicit identity/partner owner approval for inspect/export, exact request and expected category/ownership results; use existing test routes only.
4. Separate privacy/data-owner approval for any erasure preview or destructive execute, exact category scope, idempotency/retry policy, stop/cleanup owner, and evidence retention. Given the missing preview/resume/complete-category implementation and unresolved owner binding, **do not run erasure** until those gaps are closed.
5. Consent purpose/state/history, CV metadata vs file-content boundaries, ApplicationV1 ownership, and expected partial/unavailable outcomes; no CV bytes or presigned URLs copied into evidence.
6. Exact request/operation hashes, timestamps, redacted response summaries, cleanup record and evidence commit. No enabling any global erasure/consent/runtime flags as part of this acceptance.

### Separate Jobsearch → RIS-DEV auth/owner acceptance (STOP)

The Jobsearch handoff is not a DEV2 test and is not authorized by synthetic DEV2 evidence. Keep its dedicated Cognito pool/client/domain unchanged. Apply the requested decisions in FINAL-07’s `RIS-JOBSEARCH-OWNER-BINDING/1` table separately: RIS identity owner, Jobsearch identity owner, RIS credential/profile/work/document/application data owners, Privacy/DSAR owner, and a named live operator. Do not accept Jobsearch-issued JWTs at the RIS kernel erasure route; require approved federation/account-link proof to a verified RIS `sub`, complete canonical-owner category inventory, and scoped legacy-data handling before implementation or execution. No release candidate or RIS-DEV operation is prepared by this report.

## Changes and evidence checkpoints

- `1673d3b` — existing QA workflow provisions loopback-only DynamoDB Local and preserves JUnit/JSON/full console evidence.
- `ae7d496` — activated current receipt/read-projection and export assertions.
- `99e8693` — refreshed only the existing worker bundle digest after reproducibility was independently verified.
- `7edfd51` — restored the CRUD receipt-emission gap marker after distinguishing repository semantics from handler integration.
- CI run: `46604216263`, exact active Mays pin verified; G01 39/39 PASS, bundle builds reproducible, XRepo and Security remain blocked.
- Local privacy/OAC evidence: `RIS_PRIVACY` PASS; privacy focused tests **58 passed / 4 skipped / 4 subtests**; OAC file **10 passed**. Local `RIS_NATIVE` remains BLOCKED in the Windows environment by 140 unexpected skips, with 3,356 passed / 0 failed / 459 subtests and the new worker digest verified.
- No AWS mutation, activation, DEV2 or RIS-DEV change, Main merge, provider upgrade, test exclusion, or gate weakening was performed.
