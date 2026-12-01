# RIS-DSGVO-DEV2-PREACCEPTANCE-01

**Date:** 2026-12-01  
**Branch / baseline:** `feature/ris-mo-dsgvo-integration-05` / `fe0ba39d5f7310cf8ae1f19a8bc3dcd86a8fd067`  
**Verdict:** **BLOCKED — technical pre-acceptance is incomplete; no RIS-DEV handoff or live authorization.**  
**Safety:** provider pin `db4f9e7` retained; nine active evidence packages preserved; ATS/Analysis remain `INACTIVE`. No AWS mutation, activation, DEV2 change, credential/auth configuration change, Main merge, or live test was performed.

## Executive result

The existing local privacy Unified Runner passed. The focused privacy/consent/export/erasure run also passed its executable tests, while retaining all six planned capability skips and 39 DynamoDB Local skips. The existing Ubuntu QA workflow ran on the baseline commit and provided POSIX and pinned-profile evidence, but the overall run failed. It cannot certify the subsequent OAC test correction because it ran before that uncommitted edit. A local OAC assertion now checks the actual `health_public` module and passes; the former test inspected the unrelated private health-state module and skipped.

G01 therefore remains **BLOCKED**: DynamoDB Local was unavailable locally (no Docker, Java, or WSL), two mandatory pinned CI profiles failed, and the post-correction hosted rerun has not been performed. G02 remains **NOT ACCEPTED**: available deployment records are historical and do not establish current live state; owner-bound synthetic live privacy checks are not authorized. G03 remains **STOP** pending the approvals and verified Jobsearch-to-RIS owner binding documented in FINAL-07.

## G01 — Alternative checks and evidence

| Check | Result / evidence | Reconciliation |
|---|---|---|
| Existing `RIS_PRIVACY` Unified Runner | **PASS**, 12 groups, zero failed/skipped; machine-readable evidence at `%TEMP%\opencode\RIS-DSGVO-DEV2-PREACCEPTANCE-01-RIS_PRIVACY.json`. | Reused `scripts/unified_tests.py`; Mays provenance verified against `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`. This is local privacy evidence, not live/deployment acceptance. |
| Focused privacy/consent/export/erasure set | **121 passed, 45 skipped**. The skips comprise six planned capability tests and 39 DynamoDB Local integration tests; pytest reasons were retained in the execution output. | Existing implementation tests pass; planned gaps and local persistence tests remain unresolved, not accepted passes. |
| DynamoDB Local | **BLOCKED / NOT RUN**. The JAR exists at `%TEMP%\opencode\r07a\tools\dynamodb-local`, but `java`, Docker, and WSL are unavailable. The 39 existing cases refuse to guess an endpoint. | No substitute endpoint, AWS DynamoDB, skip removal, or test exclusion was used. Run those same tests in an approved local/CI environment with a loopback-only endpoint. |
| Planned privacy tests | **Six remain unresolved**. Receipt isolation/public read projection and CRUD emission are not established by the current contracts; inspect/export paths and lifecycle tests exist, but the placeholders also demand preview semantics and partner-profile/S3-version erasure that the code does not establish end-to-end. | Preserved all six skips in `tests/test_privacy_capability_planned.py`; did not manufacture executable passes or weaken gates. |
| OAC security test | Corrected `tests/test_health_security.py` to assert the existing OAC, distribution, S3 policy/source ARN, public-access block and root-module wiring in `terraform/modules/health_public/main.tf`. **Targeted: 1 passed; file: 10 passed.** | Prior skip was a test-location defect: it examined `health_plane`, which owns private state, instead of the separately wired public-presentation module. This code correction has not yet been rerun in hosted CI. |
| POSIX / pinned QA | Existing workflow run [`46599048389`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46599048389), on baseline `fe0ba39`. POSIX execution occurred; `MAYS_MODULE`, `MODULE_BUILD`, and `XREPO_E2E` passed. | `RIS_NATIVE` BLOCKED: 3,360 passed / 135 skipped / 455 passing subtests. `XREPO_CONTRACT` failed: 134 passed, 1 failed. `FULL` failed as a result. Machine-readable artifacts downloaded under `%TEMP%\opencode\RIS-DSGVO-DEV2-PREACCEPTANCE-01-evidence`. |
| Reproducible bundle / security QA | CI reported the two independent worker bundle hashes did **not** match the recorded expected baseline. Reusable Security QA failed its mandatory scanner gate; Gitleaks reported detections and the security report recorded 2,506 findings / 17 Gitleaks detections. | Findings and bundle reproducibility are independent open gates; no scanner finding was suppressed or dismissed. Inspect exact SARIF/report artifacts before remediation. |
| Plan fixture | `%TEMP%\opencode\mo-plan.json` absent. | Existing dry-run synthetic plan tests remain distinct; no captured real-plan evidence is claimed. |

### Pinned XRepo privacy-owner contract failure

The sole `XREPO_CONTRACT` failure is `TestMaysPrivacyOwnerContract::test_ris_fixture_is_discoverable_and_scoped_by_pinned_mays_service`, against the verified active provider pin `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`. The synthetic fixture has two rows with the same `SUBJECT#<sub>` index key but different `consumerId`s. The test expects inspect/export/erase to count and affect only the row owned by the authenticated consumer. At the pinned implementation, `OrderService.inspect_subject` queries GSI2 by subject and projects order IDs, then reports the count without filtering by `consumerId`; the fake table consequently returns both subject-index rows, violating expected `affectedRecords == 1`. This is a genuine subject-versus-owner scoping contract mismatch, not a test setup/CI environment issue. The provider pin and test were not changed to conceal it. Provider-owner resolution and a fresh exact-pin XRepo run are required.

The workflow artifact metadata also reports `worker_bundle_matches_baseline: false` (hosted hash `f78745f8…`, expected `507bc17d…`). Although POSIX checks themselves executed, artifact reproducibility remains unresolved. Run `RIS_NATIVE` and `XREPO_CONTRACT` again after the OAC fix and only after the owner-scoping and reproducibility issues have been resolved at their proper owner boundaries.

## G02 — DEV2 privacy and deployment reconciliation

Existing DEV2 deployment, final-live-acceptance, and privacy-release reports are historical records. They are not fresh evidence of current deployment, API configuration, artifact hashes, flags, or data state. No read-only AWS verification was performed in this task, so current live state is **NOT VERIFIED**.

The existing synthetic test plan covers identity/partner ownership, privacy inspect/export/erasure, idempotency, consent, CV storage, and ApplicationV1. Local contract tests are not a substitute for partner-authorized DEV2 evidence. The prior identity-isolation report records that no authorized partner context was available; Jobsearch erasure remains STOP. Before any live checks, the named identity, data/privacy owners and operator must approve the synthetic identity/data, environment, operation scope, preview/execute decision, time window, cleanup and evidence handling. Reuse the existing dossier §§8/11 and installer/upgrade workflow; no new installer is proposed.

| Theme | Current evidence state | Live operation needed? |
|---|---|---|
| Inspect/export and identity ownership | Local implementations/tests exist; no current authorized partner-bound DEV2 run. | Yes, only after partner owner binding and explicit approval. |
| Erasure and idempotency | Local lifecycle tests cover ordering, partial failure and repeat behavior; complete owner-scoped partner-profile/S3-version coverage is not established. | Yes for approved synthetic end-to-end verification, but implementation/owner-contract gaps must first close. |
| Consent, CV storage, ApplicationV1 | Local contract suites were exercised; no current live deployment or synthetic account proof. | Live verification only if the approved release evidence cannot be established locally; no mutation/activation is authorized here. |
| Nine agent packages / provider | Preserve existing nine active evidence packages and exact pin `db4f9e7`; ATS/Analysis stay inactive. | No additional package generation or activation authorized. |

## G03 — RIS-DEV handoff gates

**No release candidate is prepared or authorized.** Keep using the existing installer and upgrade procedure only after all technical and owner gates pass. Before handoff:

1. Resolve the pinned Mays privacy owner-scope mismatch without changing provider pin absent approval; rerun pinned XRepo contract and E2E profiles.
2. Resolve reproducible bundle mismatch and required security-gate findings; rerun the existing hosted workflow at the corrected source SHA.
3. Execute the 39 DynamoDB Local integration tests in a supported local/CI environment; reconcile all six privacy placeholders against approved executable contracts.
4. Obtain fresh, read-only DEV2 artifact/deployment verification; then run only specifically approved synthetic partner-bound checks.
5. Obtain named RIS Cognito/identity, Jobsearch identity, RIS data-owner, privacy/DSAR-owner, and live-operator decisions for `RIS-JOBSEARCH-OWNER-BINDING/1`. Keep Jobsearch Cognito pool/client/domain unchanged. No token issuer exception or email-only identity link.
6. Prove complete canonical-owner category inventory and fail-closed handling before any destructive operation; keep erasure STOP until verified owner mapping and approval exist.
7. Prepare the exact RIS-DEV release candidate using the existing installer/upgrade path, with review of saved plan and artifact hashes; no apply, activation, or Main merge without separate explicit approval.

## Evidence and checkpoint

- Hosted workflow: `46599048389`, head `fe0ba39d5f7310cf8ae1f19a8bc3dcd86a8fd067`; evidence downloaded to `%TEMP%\opencode\RIS-DSGVO-DEV2-PREACCEPTANCE-01-evidence`.
- Local privacy runner JSON: `%TEMP%\opencode\RIS-DSGVO-DEV2-PREACCEPTANCE-01-RIS_PRIVACY.json`.
- Local OAC tests: `python -m pytest tests/test_health_security.py -q --tb=short` — 10 passed.
- The earlier 144-skip inventory remains in `RIS-JOBSEARCH-DSGVO-FINAL-07.md` §5; this report supplements it and does not replace its inventory.
- No fresh AWS/DEV2 evidence, live test, deployment, activation, or Main merge is represented by this report.
