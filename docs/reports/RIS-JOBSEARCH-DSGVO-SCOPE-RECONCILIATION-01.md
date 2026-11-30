# RIS-JOBSEARCH-DSGVO-SCOPE-RECONCILIATION-01

**Decision: BLOCKED — local RIS contracts/tests are not evidence of current Jobsearch integration or live readiness.**

**Scope:** read-only reconciliation of the existing RIS implementation, contracts, tests, and recorded evidence, plus a narrow local catalog correction to keep Analysis disabled. No AWS access/mutation, Jobsearch checkout/pin change, deployment, main merge, installer work, or Mays-Orders provider remediation.

## Evidence boundaries

| Evidence class | What is established | What it does not establish |
|---|---|---|
| Current RIS source/tests | Consent, CV, ApplicationV1, privacy inspection/export, and erasure code paths have focused local coverage. Results below are local only. | Correct deployed Lambda/API behavior, production Jobsearch compatibility, legal approval, or data-retention compliance. |
| Historical live reports | `RIS-CONSENT-RELEASE-05.md` records RIS-DEV consent routes and `APPLICATION_CONSENT_ENFORCED=false`; `RIS-JOBSEARCH-PARTNER-INTEGRATION-16-HANDOFF.md` records empty partner/profile/credential stores and a blocked binding; `RIS-CONSENT-DEPLOYMENT-UNBLOCK-03/04.md` records later no-apply gates and absent rollout env values. | A fresh present-day environment check. These reports have different dates/scopes and must not be combined into a current-live claim. |
| Historical Jobsearch reports | `JM-RIS-PRIVACY-RG09-PRODUCTION-RELEASE-04-REPORT.md` says the privacy-policy release changed neither consent enforcement nor ApplicationV1. Earlier integration reports describe local Jobsearch BFF/consent work. | Current Jobsearch source, current deployment, or authenticated consent/application/access/erasure E2E. |

The Jobsearch clone named by `installer/mays-jobsearch-clone.pinned.json` is absent. Its recorded pin is `29d8b730bb0660d48d1ba774c773e88d9aa7142e`; historical production evidence names a later Jobsearch merge (`2aed1c3a31cd6b91ebf2e4174e0c3353cffc2181`). `installer/jobsearch_api_contract.py check` cannot run without its configured source checkout. The source/pin relationship is unresolved; no pin was silently changed.

## Reconciliation

| Area | Current RIS contract/code and local evidence | Release implication |
|---|---|---|
| Consent | `docs/contracts/CONSENT-V1.md` defines dual auth (Jobsearch access JWT plus server-held `X-Api-Credential`), partner/profile/tenant checks, and consent status/grant/withdraw/history. `jobsearch/consent_contract.py` derives identity server-side and implements notice lifecycle. Application purpose is `application-storage`; local gate tests cover fail-closed behavior when enforcement is enabled. | `APPLICATION_CONSENT_ENFORCED` defaults false (`terraform/variables.tf`) and recorded live evidence also says false. Notice state is not itself legal approval; release requires approved notice/purpose and an authorized rollout decision. Live authenticated grant/withdraw and write-denial behavior are unverified. |
| CV storage | CV document create is gated on `cv-storage` when `CV_STORAGE_CONSENT_ENFORCED=true`; route tests preserve reads/deletes while blocking create without consent. Search-profile persistence has its own consent gate/tests. | Both flags default false in runtime behavior, and neither `CV_STORAGE_CONSENT_ENFORCED` nor `SEARCH_PROFILE_STORAGE_CONSENT_ENFORCED` is wired in `terraform/modules/lambda/main.tf`. Thus tests demonstrate conditional gates, not active deployment enforcement. Notice/legal basis and deployed behavior remain release blockers. |
| Applications | ApplicationV1 contracts/repository implement owner-scoped create/list/update/export and CV-reference validation; consent enforcement covers write paths conditionally. Local application, security, E2E-harness, and privacy suites pass. | Historical consolidation says deployment is BLOCKED; authenticated Jobsearch-to-RIS BFF/credential binding is not verified. Live write denial without consent, ownership isolation, and full Jobsearch UI round-trip remain open. |
| Access / export | RIS privacy inspection and ApplicationV1 export paths are locally exercised; access is expected to be authenticated and owner-scoped. | No current authenticated live access/export E2E or proof that the deployed Jobsearch UI presents a complete, usable export. Historical evidence is not a current acceptance test. |
| Erasure | `POST /me/erasure` has resumable, idempotent local orchestration and resource-specific deletion paths, including application partitions and owned CV documents. | Local tests do not prove live completion across all stores, S3 object versions, backups/PITR, queues, or external Jobsearch copies. Privacy receipt journal/repository and durable erasure operation controls are explicitly disabled in Terraform; retention/recovery reconciliation is an independent blocker. |
| Partner boundary | Handoff contract requires credential attachment in a trusted server-side broker; browser must not hold/persist the partner credential. | Historical partner handoff reports empty registry/profile/credential stores. Fresh authorized binding and authenticated BFF E2E are prerequisites; do not provision credentials as part of this task. |

## Release blockers (priority order)

1. **P0 — source and environment identity:** obtain the authorized current Jobsearch source/release SHA and reconcile it against the recorded installer pin; verify which RIS environment and deployed Lambda/API are in scope. Current evidence is stale/incomplete.
2. **P0 — partner authentication/binding:** establish, through an approved process, active partner application/API profile and server-side credential binding; verify the BFF keeps credentials off the browser and uses the intended Jobsearch JWT. Historical handoff reports this blocked. No credential values belong in this report.
3. **P0 — consent enforcement and notice approval:** agree the purpose/version and legal/product approval; then explicitly decide rollout settings. Application writes currently default to unenforced. Validate authenticated grant/withdraw/history and verify writes return the contracted denial when consent is absent/withdrawn before enabling real processing.
4. **P0 — CV and search-profile enforcement:** decide and wire the two currently absent Lambda environment flags through approved infrastructure configuration; demonstrate the deployed gates before durable CV/profile writes are enabled. This report does not activate them.
5. **P1 — end-to-end application/access tests:** run authorized authenticated Jobsearch BFF-to-RIS tests for create/list/detail/export, owner/tenant isolation, consent-required writes, and user-visible access flow against the identified deployment.
6. **P1 — erasure and retention proof:** reconcile every in-scope store, S3 versions, backup/PITR restore, queues, receipts, and external copies; establish retention/legal policy and run authorized resumable erasure/reconciliation evidence. Current Terraform keeps durable receipt/operation paths disabled, and historical RG-10 is BLOCKED.

## Narrow Analysis catalog correction

`terraform/modules/dynamodb/main.tf` seeded `analysis-agent` as `ACTIVE` although the runtime descriptor is `INACTIVE` and the user constraint is to keep Analysis disabled. The existing seed test exposed this mismatch (`ACTIVE != INACTIVE`). The seed is now `INACTIVE`, and its test asserts it is non-executable; ATS remains `INACTIVE`. This is a source/config correction only, **not applied** to AWS. Focused catalog/entitlement tests are recorded in the checkpoint; deployment would require separate authorization and plan review.

## Local verification

- Consent/CV/ApplicationV1/privacy/erasure focused set: **319 passed, 322 subtests passed**.
- Additional search-profile/CV/privacy-inspection/erasure/ApplicationV1 E2E-harness set: **63 passed**.
- Before the seed correction, catalog/entitlement set: **37 passed, 1 failed**, specifically the Analysis status mismatch described above. Re-run after correction is required before checkpoint acceptance.
- Jobsearch contract snapshot check: **blocked** because the configured source checkout is absent.
- No AWS calls, apply, deployment, or Jobsearch clone/pin mutation performed.

## Outcome

`RIS-JOBSEARCH-DSGVO-SCOPE-RECONCILIATION-01` is **COMPLETE AS A SOURCE/EVIDENCE RECONCILIATION, NOT AS A RELEASE ACCEPTANCE**. Jobsearch release remains **BLOCKED** pending the prioritized evidence and decisions above. Preserve ATS and Analysis as disabled; do not infer live readiness from local tests or historical reports.
