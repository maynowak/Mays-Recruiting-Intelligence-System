# RIS-DSGVO-FINAL-ACCEPTANCE-06A

**Baseline:** `849f9a42d1ff7e355002dc4a2ea23fc881d188c9`
**Target:** `ris-dev2`, account `262370457690`, region `eu-central-1`
**Requested state serial:** `79`
**Mode:** final execution-gate preparation; read-only
**Decision:** **STOP — DSGVO LIVE EXECUTION APPROVAL REQUIRED**

## Evidence reused and read-only boundary

This checkpoint reuses the DSGVO master and
`RIS-DSGVO-DEV2-LIVE-PREFLIGHT-01.md` from `849f9a4`, plus the already verified
targeted live preflight from this session. No broad discovery, test rerun,
Terraform operation, Lambda invocation, queue receive, data correction,
redrive, entitlement write, test-data creation, or AWS mutation was performed.
No credentials, token values, payloads, or personal data were read or recorded.

Live data below is deliberately limited to WorkItem keys/statuses, catalog
status, deployed Analysis configuration, and approximate SQS attributes. The
WorkItem scan was not a transactional snapshot; queue counts are approximate.

## A — Open WorkItem / DLQ reconciliation

The targeted read-only WorkItem status scan observed 15 rows: 11 `COMPLETED`,
2 `DEAD_LETTER`, 1 `RUNNING`, and 1 row with no `status`. The work queue and
dispatch queues showed zero visible/in-flight messages; `ris-dev2-dev-dlq`
showed approximately one visible message. No message body was received.

| Current WorkItem | Current status | Existing evidence reconciliation | Classification |
|---|---|---|---|
| `work-eb1185ecc14c889a` | status absent; damaged marker-only row | `RIS-DEV2-DISPATCH-DLQ-REDRIVE-12.md`, `RIS-DEV2-WORKITEM-PERSISTENCE-FIX-13.md`, and `RIS-DEV2-CANARY-RECOVERY-18.md` bind it to synthetic Order `ord_676668fe5ab468284ed7fcf2`. WorkItem has only `workId` + `enqueuedAt`; one earlier redrive had already been performed. | Historical synthetic, damaged; no repair/redrive authorized |
| `work-2c26e835ee8fee7c` | `RUNNING` | `RIS-DEV2-CANARY-FORENSICS-19B.md` and `RIS-DEV2-WORKITEM-RECOVERY-DESIGN-19E.md` bind it to synthetic order `ord_a566f415ef9d77720cd97cd4`, correlation `corr-canary-07-02`. Forensics verifies claim-without-execution; subsequent RUNNING deliveries are suppressed. No safe native stale-RUNNING recovery exists. | Historical synthetic, unresolved; no retry/reset authorized |
| `work-lc11-direct` | `DEAD_LETTER` | `RIS-AGENT-LIFECYCLE-11.md` maps it to the synthetic `ris-dev2-lifecycle11` lifecycle test, denied for missing entitlement; that report records the test run's cleanup and terminal accounting. Current row remains in the targeted scan. | Historical synthetic test row, terminal; cleanup ownership/action not inferred |
| `e2e-ats-3af7ce08bd99` | `DEAD_LETTER` | No exact identifier match was found in the existing reports/auditlog reviewed for this continuation. The `e2e-ats-` prefix is not ownership evidence. | **UNKNOWN**; cannot certify synthetic-only |

The current single approximate Work DLQ message cannot be tied to a specific
WorkItem without receiving/inspecting its body. Historical reports 12/13/18
and 20A2 record prior synthetic DLQ activity, but that does **not** prove the
currently visible message is the same message. Therefore the evidence does not
establish that *all* open state is exclusively historical synthetic test data:
three WorkItems have matching historical synthetic records; one is UNKNOWN;
the DLQ message is unbound. No receive, retry, redrive, correction, or cleanup
was attempted. Preserve all four records and the queue pending a separately
authorized owner/recovery decision.

## B — DSGVO live-acceptance gate

The targeted live state still fails the required safety preconditions:

- Agent catalog: `ats-agent=INACTIVE`, `analysis-agent=ACTIVE`.
- Analysis Lambda is `Active` / `LastUpdateStatus=Successful`; its
  `ANALYSIS_SYNTHETIC_MODE=true` configuration names the canary identity and
  has `ANALYSIS_SYNTHETIC_EXPIRES_AT=2026-11-26T17:40:28Z`, now expired.
- The nine erasure controls recorded in the existing live preflight remain off:
  operation repository, write freeze, S3 phase repository, S3 execution, S3
  quiescence, upload-ticket ledger, upload cutover, ApplicationV1 erasure, and
  privacy-receipt journal.
- `RIS-DSGVO-DEV2-LIVE-PREFLIGHT-01.md` documents that the public lifecycle
  builder fails closed; the available fenced S3 adapter is local/test-only;
  durable production fencing/quiescence/upload evidence is not wired. Deployed
  Lambda package hashes are not bound to an approved source/artifact manifest.
- Existing privacy evidence records additional incomplete public erasure
  integrations and unresolved identity/owner gates. Local tests (including the
  preserved **261 passed / 326 subtests** evidence) are not live erasure proof.

So the feature-flag changes below are **not independently sufficient** to
authorize execution. The runtime package and acceptance tests must first exist,
be reviewed, and have deployment provenance verified. Do not execute a live
erasure or test identity changes on the basis of this preparation report.

### Bundled owner-approval request — prepared, NOT GRANTED

This packet requests a single bounded window covering the listed preparation,
deployment/activation, synthetic acceptance, and immediate test-data cleanup.
It does not itself authorize any of them. Missing values or a failed
precondition means STOP.

```text
Request: RIS-DSGVO-FINAL-ACCEPTANCE-06A — bounded synthetic ris-dev2 acceptance
Account / region / project-workspace: 262370457690 / eu-central-1 / ris-dev2
State: s3://ris-dev2-tf-state-dev/env:/ris-dev2/dev/terraform.tfstate
Expected serial / lineage: 79 / a0bd361d-5cd1-a207-a8c0-e6888f0be082
Approval window (UTC): ____________________ through ____________________
Named AWS operator / principal: _______________________________________
Privacy + data owner approver(s): _____________________________________
Security/runtime reviewer: ____________________________________________

Approved source commit: ____________________
Reviewed artifact SHA-256 and expected deployed Lambda CodeSha256: ______
Exact test suite/command and expected test-data allowlist: ______________
Synthetic subject/tenant/partner reference (secure channel; no raw IDs here):
  ______________________________________________________________________
Required test entitlement, if any:
  agent/capability ______________  validFrom UTC __________ validUntil UTC ________
  explicit acknowledgement that current foundation seed is user/tenant/agent
  scoped (not APIProfile- or one-use-scoped), lacks DynamoDB TTL, and requires
  separately reviewed removal after expiry: [ ] accepted [ ] rejected
  If the approved test requires Analysis entitlement/use, stop: that conflicts
  with the required Analysis-INACTIVE condition and must be re-scoped explicitly.

Explicitly approved actions for this window:
  [ ] implement/review/package the already-designed production lifecycle
      integration and durable fencing/quiescence evidence; no new architecture
  [ ] prepare/review a fresh exact-target plan; record its SHA and resource diff
  [ ] set the `analysis-agent` catalog entry to INACTIVE and
      `ANALYSIS_SYNTHETIC_MODE=false`; preserve the deployed Analysis Lambda
      infrastructure (no delete); preserve ATS INACTIVE; no Analysis
      entitlement/use unless separately named above
  [ ] create only the named, time-limited synthetic entitlement, if required
  [ ] enable only these exact erasure controls after the approved runtime is
      deployed and the reviewed plan proves scope:
      ERASURE_OPERATION_REPOSITORY_ENABLED
      ERASURE_WRITE_FREEZE_ENABLED
      ERASURE_S3_PHASE_REPOSITORY_ENABLED
      ERASURE_S3_EXECUTION_ENABLED
      ERASURE_S3_QUIESCENCE_ENABLED
      ERASURE_UPLOAD_TICKET_LEDGER_ENABLED
      ERASURE_UPLOAD_CUTOVER_ENABLED
  [ ] keep ERASURE_APPLICATIONS_ENABLED=false and
      PRIVACY_RECEIPT_JOURNAL_ENABLED=false for this C1A/C1B scope
  [ ] run the existing reviewed DSGVO synthetic live-E2E selection only
  [ ] verify exact subject ownership, phase receipts/checkpoints, S3 version
      handling, final inspect, and all allowlisted test-data cleanup
  [ ] remove the temporary entitlement and synthetic fixture only after
      post-test evidence is captured and cleanup is separately reviewed

Rollback / stop owner and exact procedure: ______________________________
Evidence custodian and retention period: _________________________________
Decision: [ ] APPROVE this exact bounded package [ ] REJECT [ ] DEFER
Approver / role / timestamp / approval reference: _________________________
```

This request is not yet execution-ready: no source/artifact SHA or scheduled
window was selected; no production builder/fencing implementation is evidenced;
the required suite's exact live selection and its allowlisted fixture cleanup
must be attached before approval. Do not guess the test entitlement agent or
capability. An owner may narrow or decline the packet; silence is not consent.

## C — Required sequence and separate teardown gate

1. Reconcile/close the unknown WorkItem and bind the DLQ message through an
   owner-authorized recovery review. Do not use the historical retry/redrive
   procedures as authorization.
2. Complete code/artifact review and the specific bounded owner approvals
   above. Confirm Analysis inactive, synthetic mode coherent, and any grant's
   exact bounded window. Keep `ris-dev` untouched.
3. Only after approval: exact-target plan review, approved deploy/activation,
   existing DSGVO live-E2E, read-only result verification, and test-data
   cleanup. A failed/incomplete E2E is not acceptance.
4. Only after successful acceptance and a separate explicit infrastructure
   destroy approval: use the existing RIS installer destroy path, verify
   exact account/workspace/backend/state identity and plan, then residual-audit
   state/resources. Shared backend, other workspace history, foreign and
   production resources are protected.
5. Prepare the `ris-dev` upgrade only after `ris-dev2` teardown is complete;
   keep `ris-dev` persistent and do not include it in any destroy plan.

**Current disposition:** acceptance blocked; teardown not authorized or ready;
`ris-dev` remains protected. No Terraform plan/destroy was run.

## Validation and boundaries

Documentation-only checkpoint. No tests were rerun; the 261/326 evidence was
reused as historical offline evidence, not elevated to live acceptance. No
AWS mutation, invocation, queue receive/redrive, data correction, entitlement
change, feature-flag change, Terraform command, cleanup, `ris-dev` action, or
Main merge occurred.

## 06B implementation-completion continuation — 2026-12-02

**Disposition: BLOCKED — NOT READY FOR DSGVO LIVE ACCEPTANCE APPROVAL.** The
expected branch/HEAD was confirmed as `feature/ris-mo-dsgvo-integration-05` /
`f175e3060f2be239eaab680f390015d63177e188`; initial worktree was clean. The
required `AGENTS.md`, auditlog, master, and this report were read/reused.

### Wiring assessment

No production composition was added. Inspection confirmed that the intended
composition is available for existing DynamoDB operation/freeze repositories,
`ProfileOnlyErasureExecutor`, `DocumentErasureIntegration`, and
`S3ErasurePhaseRepository`; however it cannot safely be wired as a live route
using the existing providers:

- `FencedS3VersionedAdapter.local_only` is explicitly true. Its injected
  `before_action` callback is not, by itself, a production fencing guarantee
  across a call to S3.
- `InMemoryS3QuiescenceLeaseStore` is the only present lease implementation;
  process-local locking cannot exclude concurrent Lambda workers or survive
  restart. No existing durable production lease provider was found.
- The upload-ticket ledger and cutover contracts provide evidence and
  transitions, not an atomic production quiescence lease or an S3-side fence.
  Fabricating a provider or relabeling the local adapter would weaken the
  documented safety contract and violate the no-new-architecture constraint.

Therefore `_build_public_erasure_lifecycle()` remains fail-closed. No feature
flag can safely enable it. A production provider/binding must be reviewed and
approved as a prerequisite; this report does not propose a new design.

### Local verification and artifacts

- Focused wiring/regression command:
  `python -m pytest tests/test_public_erasure_lifecycle.py tests/test_r08_c0f_s3_erasure.py tests/test_r08_c0f_2d_cutover.py tests/test_r08_c0f_2c_upload_ticket.py tests/test_r08_c1a_profile_only_erasure.py tests/test_r08_c1b_document_erasure_integration.py tests/test_r08_c0f_s3_botocore_stubber.py -q`
  — **45 passed**.
- Broader local privacy/R08/profile/API selection, after correcting the stale
  OpenAPI assertion to the existing request-body contract (PowerShell-expanded
  `tests/test_privacy_*.py`, `tests/test_r08_*.py`,
  `tests/test_partner_profile_write_freeze.py`,
  `tests/test_p20_api_contract_consistency.py`) — **246 passed, 2 failed,
  326 subtests passed**. Both failures are package-material tests whose
  declarations/evidence are absent in this checkout. They were not altered or
  excluded. The historical 261/326 result was not reproduced; the
  preserved report does not record its exact file/argument list, so no claim is
  made that this run is equivalent.
- `python lambda/build_zip.py --bundle all` completed twice with identical
  outputs. Local full bundle SHA-256 values:
  - `terraform/lambda.zip` —
    `A1CE676AC6EB908B0DC7BD28C99F0F2F35F279E429A271CD6046821E6429248D`
  - `terraform/analysis-lambda.zip` —
    `9B0D9BED3EF3E97AA95C9A60F896DD73795B17A7DB74107A03050B99A2F7B925`
  - `lambda/dist/orders-reader.zip` —
    `86C0DCC75D0330B9D667D9DEFA4D2F57D6FA2AE8DA374C75A444869171AF8097`
  These are local build outputs only; no deployed artifact identity is inferred.

### Acceptance suite, fixture, entitlement and runtime scope

The exact local wiring gate is the focused command above. The existing
synthetic route test covers authenticated `preview → execute → interrupted
checkpoint → resume → inspect`, operation replay, foreign-owner denial,
parallel exclusion, partial status, and S3 versions/delete markers. For a
future live synthetic run, the exact route sequence is:

1. Authenticated `POST /me/erasure?mode=preview` for one dedicated synthetic
   user bound to the approved tenant, partner application, and issuer; verify
   all supported counts plus explicit unsupported/unknown categories.
2. `POST ...?mode=execute` with one fresh idempotency key and only the synthetic
   owner's fixture set; verify the persisted operation/freeze/S3 phase and
   partial result. Do not execute if any ownership or inventory is unknown.
3. Resume that same operation ID after the separately approved restart
   checkpoint, replay execute once to verify idempotence, and inspect as the
   same owner; verify versions/delete markers are gone before metadata release.
4. Read-only verify the allowlisted fixture and clean up only those fixtures
   under separate explicit approval. Do not use any existing canary,
   `e2e-ats-3af7ce08bd99`, or any DLQ payload as a fixture.

This is the existing route-level suite and test contract, **not an executable
live test script**. No exact live fixture IDs or owner approvals were supplied.
Erasure itself has no ATS/Analysis entitlement requirement: authorization is
the verified Cognito caller plus active tenant/partner binding. Do not create
an agent entitlement for this test. Any separate ATS flow is out of this scope.

Required future runtime/config changes, only after an approved production
adapter exists: keep ATS INACTIVE; set `analysis-agent` catalog status to
INACTIVE and `ANALYSIS_SYNTHETIC_MODE=false` (keep its Lambda infrastructure);
then, only for the approved acceptance window, enable the existing operation
repository, write freeze, S3 phase repository, S3 execution, S3 quiescence,
upload-ticket ledger, and upload-cutover gates. Keep
`ERASURE_APPLICATIONS_ENABLED=false` and
`PRIVACY_RECEIPT_JOURNAL_ENABLED=false` for the C1A/C1B scope. These are
proposed values, not actions taken; without production fencing/quiescence they
must all remain disabled.

### Approval and ownership gates

The 06A form is **not an executable approval packet**: the exact source SHA and
artifact-to-deployment mapping, named operator/approvers, bounded UTC window,
exact synthetic fixture allowlist, rollback/stop owner, and production adapter
are absent. The local bundle hashes above do not resolve deployed artifact
provenance. No signature or approval was fabricated. Approval should not be
requested until the production provider and regression failures are resolved
and reviewed.

`e2e-ats-3af7ce08bd99` and the unbound DLQ message remain a separate ownership
gate; neither was retried, received, redriven, corrected, or cleaned. No AWS
operation, activation, Terraform plan/apply/destroy, `ris-dev` change, or Main
merge occurred. **STOP.**

## 06C production-wiring implementation — 2026-12-02

**Result: production wiring NOT IMPLEMENTED; production approval remains
blocked on the concrete prerequisites below.** Start HEAD was `6e5c74d` on the
requested feature branch. `AGENTS.md`, the auditlog and DSGVO master were read;
the 06B assessment above was carried forward. No AWS call or mutation was made.

### Concrete missing production prerequisites

1. **No complete active-upload inventory:**
   `terraform/modules/dynamodb/main.tf` defines
   `aws_dynamodb_table.upload_ticket_ledger` with only the `resourceId` hash
   key and no owner/scope index. `UploadTicketLedgerRepository` offers
   `get(ticket_id)`, not a strongly consistent list/query by user+tenant+
   partner+issuer. The per-document ID convention does not prove that there
   are no orphan/legacy ticket rows. The route has a direct presigned S3 PUT;
   ledger status is created before signing and only advanced to COMPLETED
   after a separate completion request. There is no durable “PUT in progress”
   registration, no abort/wait protocol, and no configured upper bound proving
   a transfer that began before URL expiry cannot finish after final inventory.
   A freeze blocks new ticket registration, not a previously issued direct S3
   request. Consequently a final empty inventory is not a sound quiescence
   proof.
2. **No runtime cutover-proof reader:** `UploadCutoverRepository.save()` is
   versioned, but has no `get`/consistent-read operation and no configured
   approved cutover ID. The public lifecycle therefore cannot load and
   validate the persisted all-path/legacy-ticket/active-action evidence before
   erasure.
3. **No production quiescence source:** the current
   `S3QuiescenceAssessment.active_actions` must be known zero, but no current
   runtime repository provides that fact. `activeActionsKnownZero` in a saved
   cutover evidence record is historical/operator evidence, not a live action
   counter. A DynamoDB lease alone would serialize erasure workers; it cannot
   observe a direct S3 PUT already in flight.

These are not solved by renaming or enabling the local S3 adapter. To proceed
without weakening the contract, the existing upload path needs a reviewed,
durable and enumerable action-lifecycle contract (including handling of
already-issued/legacy tickets and bounded completion), and the current
approved cutover evidence must be readable by the runtime. No schema/index,
upload protocol, or new architecture was invented in this checkpoint.

### Completed and verified local work

- Used the existing `python -m installer.agent_install --agent <package>
  --stage privacy-evidence --force` routine to regenerate stale package-bound
  reports/evidence against the deterministic agent artifact. It passed for
  `addition-agent`, `dummy-a-agent`, `dummy-b-agent`, `cv-parser-agent`,
  `job-parser-agent`, `orders-create-agent`, `orders-status-agent`,
  `orders-cancel-agent`, and `reference-agent`. Evidence loader now accepts all
  packages; `python -m pytest tests/test_privacy_package_material.py -q`:
  **3 passed**. Each refreshed package evidence/report pair was committed and
  pushed as a separate tested step.
- Focused erasure route/S3/C1A/C1B/cutover/upload/Botocore selection:
  **45 passed**. Broader PowerShell-expanded privacy/R08/profile/API selection:
  **248 passed, 326 subtests passed**, zero failures/skips. The historical
  `261/326` number is not claimed: the prior report does not preserve its exact
  selector, and this explicit broader command yields 248 tests.
- `python lambda/build_zip.py --bundle all` completed reproducibly; final
  local agent artifact SHA-256 remains
  `A1CE676AC6EB908B0DC7BD28C99F0F2F35F279E429A271CD6046821E6429248D`.
  Analysis bundle: `9B0D9BED3EF3E97AA95C9A60F896DD73795B17A7DB74107A03050B99A2F7B925`;
  reader bundle: `86C0DCC75D0330B9D667D9DEFA4D2F57D6FA2AE8DA374C75A444869171AF8097`.
  Bundles are local ignored outputs; deployed SHA/provenance is not established.

### Live test and approval disposition

The requested exact live test remains the existing authenticated synthetic
`preview → execute → interrupted durable checkpoint → restart/resume → replay
→ inspect` route sequence, exercising the same single synthetic owner and
versioned S3 objects/delete marker; negative cases are foreign operation,
parallel execute, unavailable/unknown quiescence evidence, and partial/unknown
S3 outcomes. The local process interruption is after persisted C1A progress,
not an injected interruption during an S3 delete.
No live script is runnable yet because the runtime cannot produce trustworthy
active-upload/cutover evidence. Erasure requires no ATS/Analysis entitlement;
do not grant one. Keep the 06A runtime recommendations (ATS inactive, Analysis
catalog inactive and synthetic mode false, erasure flags disabled until all
providers are reviewed and separately approved). The 06A bundled approval
form remains **not executable/not ready for signature** until the three
prerequisites above, source-to-deployment artifact mapping, fixture allowlist,
named approvers/operator, bounded window and rollback owner are supplied.

The 45 passing local tests exercise the existing in-memory quiescence fake,
phase-repository restart contracts, concurrency/freeze behavior, ticket expiry
assessment, and synthetic partial/unknown S3 results. They do **not** prove a
production DynamoDB lease survives process restart, lease expiry/reacquisition,
or production builder wiring; those cases remain unimplemented and unclaimed.

The `e2e-ats-3af7ce08bd99` WorkItem and unbound DLQ message remain a separate
ownership gate; no retry, receive, redrive, correction or cleanup. No AWS
mutation, activation, Terraform plan/apply/destroy, provider pin change,
`ris-dev` action, or Main merge occurred. STOP.

## 06D targeted contract extension — A/B checkpoint — 2026-12-02

Start: branch `feature/ris-mo-dsgvo-integration-05`, HEAD `4a35d6a`.

- **Ticket owner enumeration:** added `UploadTicketLedgerRepository.list_by_owner`.
  It requires the operation's matching ACTIVE durable freeze, performs a
  strongly consistent, paginated base-table scan with exact user/tenant/partner/
  issuer filters, validates each returned owner in application code, ignores
  non-ticket idempotency markers, sorts by ticket ID, and fails closed at the
  configured work bound. Registration is already transactionally excluded by
  the same USER/CV freeze checks. Added only `dynamodb:Scan` on the existing
  upload-ledger table. This deliberately avoids an eventually consistent GSI
  being treated as complete owner evidence.
- **Cutover recovery:** added `UploadCutoverRepository.get()` using
  `ConsistentRead=True`, validates the configured immutable `UPLOAD_CUTOVER_ID`,
  decodes evidence after repository/process reconstruction, and rejects missing,
  mismatched, malformed, or invalid stored records. Save also rejects a
  different configured identity.
- Verification: upload-ticket file **6 passed**; cutover file **5 passed**;
  `terraform fmt -check -recursive` passed. No AWS call. A/B are local
  repository contract changes only; multipart lifecycle, production builder,
  and live use are not yet claimed.

## 06D controlled upload contract — C checkpoint — 2026-12-02

Continuation start: `feature/ris-mo-dsgvo-integration-05`, expected HEAD
`b49e864`; A/B were reused without reimplementation.

- Added controlled one-part multipart upload helpers to `lambda/documents.py`.
  The existing CV upload response fields remain unchanged; under the durable
  ledger gate, its `uploadUrl` signs `UploadPart` and the private S3 upload ID is
  durably attached to the owner-scoped ledger ticket before the URL is returned.
  The public client still PUTs bytes and calls the existing authenticated
  completion route. The route transitions the ticket to `COMPLETING` (freeze
  condition checks included), completes only the sole S3-observed part ETag,
  verifies object metadata, and then marks the ticket `COMPLETED`. Completion
  replay recognizes an already committed object.
- Added bounded abort/re-list S3 reconciliation helper and a ticket state that
  distinguishes controlled MPU sessions from legacy direct-PUT tickets.
  Quiescence no longer treats URL expiry as sufficient: an unreconciled
  `ISSUED`/`COMPLETING` or direct-PUT-era ticket blocks. A terminal controlled
  MPU proof remains valid even while the old part URL's expiry is in the future.
- Kept `/me/documents` legacy response/issuer behavior unchanged. The partner
  CV API shape remains compatible with Jobsearch clients; API migration notes
  were added. Added multipart IAM actions scoped to existing bucket/object ARNs
  and a one-day incomplete-MPU lifecycle safety net (not used as evidence).
- Verification: secure-documents, ticket ledger, S3-quiescence and partner-CV
  suites **78 passed**; `terraform fmt -check -recursive` passed. No AWS call.
  C runtime path is not yet enabled in Terraform; C is a local contract
  checkpoint only pending reconciliation wiring and production composition.

## 06D production composition and quiescence — D checkpoint — 2026-12-02

Continuation base: branch `feature/ris-mo-dsgvo-integration-05`, HEAD
`a85dd42` (C pushed); A/B were reused.

- Added `DynamoDBS3QuiescenceLeaseStore` over the existing S3 phase table.
  Lease acquisition is conditional, consistent reads validate ownership, and
  a lease may only be taken over after 960 seconds, exceeding Lambda's 900s
  maximum invocation time. Reconciliation itself is serialized by this durable
  lease; interrupted attempts can resume after the bounded process horizon.
- Added a production S3 version adapter requiring a durable fence callback.
  The public builder now composes existing operation/freeze/profile/ticket/
  cutover/phase repositories, the persistent quiescence lease, multipart
  reconciliation, and the scoped S3 version/delete orchestrator. Before each
  S3 list/delete call the callback consistently reloads operation, freeze and
  phase state and rejects a stale attempt. The adapter prefix is refreshed to
  the exact verified tenant/user document namespace.
- Quiescence now scans every owner MPU page and repeatedly aborts/re-lists
  sessions, including an orphan created before ticket-ID persistence. It
  persists terminal ticket reconciliation under the exact active freeze and
  re-runs ticket/MPU evidence after S3's final inventory. `COMPLETING`, unknown
  sessions, unproven cutover, and direct-PUT-era grants remain blocking. A
  terminal controlled MPU proof, not URL expiry, permits continuation.
- Added Terraform `upload_cutover_id` input validation/wiring (blank by default)
  and scoped lease/ListMultipartUpload permissions. Global erasure/upload flags
  are explicit opt-in variables with `false` defaults; cutover opt-in requires
  a non-empty ID. No apply or AWS call was performed.
- Focused upload/ticket/cutover/S3/C1A/C1B/public-lifecycle/partner-CV selection:
  **118 passed**. Terraform `init -backend=false` succeeded; `terraform validate`
  and recursive fmt succeeded with pre-existing deprecation warnings. Full
  deterministic bundle rebuild repeated twice with identical hashes:
  agent `E47DA9D3ADA021B93A18770EC6035293CE9E1E07FB2B682B5737E302529568F1`,
  analysis `37C20EAECEBE3BCDD5519D28C1768826E43DC01ABD8E1ED0B693BCBBC3B98F0F`,
  reader `86C0DCC75D0330B9D667D9DEFA4D2F57D6FA2AE8DA374C75A444869171AF8097`.
- **Overall regression is not green and STOP is not authorized by this evidence.**
  `python -m pytest tests/ -q` could not collect: local Python 3.15 lacks `moto`
  (`mock_aws` is `None`) and `requests`. Excluding those two modules resulted in
  3,235 passed, 60 failed, 176 skipped, 459 subtests passed on the latest run.
  Failures include unrelated agent/consent/worker/profile tests and
  package-bound evidence. The package-bound refresh stopped at `dummy-a-agent`
  because its existing evidence lacks a verified HEAD/backup baseline; the
  preceding `addition-agent` local evidence changes were restored and excluded.
  Full regression must be rerun under supported Python 3.14 with project
  requirements installed. Python 3.14
  is present but pytest is not installed there. Therefore no claim of full
  local verification, no live approval request, and keep flags disabled.
- No AWS mutation, activation, provider-pin change, `ris-dev` action, or Main
  merge. `e2e-ats-3af7ce08bd99` and the unbound DLQ remain untouched. Commit/push
  for D remains pending the final code review and checks.

## 06D-QA regression remediation and evidence — 2026-12-02

QA branch/HEAD: `feature/ris-mo-dsgvo-integration-05` / `0db896b` (A–D
implementation retained; no reimplementation).

- Installed the already-declared `requirements.txt` dependencies using
  `python -m pip install -r requirements.txt`; `moto 5.2.6` and `requests`
  installed in the current Python 3.15 user environment. The project Python
  3.14 isolated QA environment also has pytest, moto and requests; native and
  XRepo profiles below were run with that Python 3.14 interpreter and the
  process-isolated unified runner. No dependency-definition change was needed.
- Refreshed and independently verified `privacy-evidence.json` plus
  `privacy-test-report.json` through `installer.agent_install --stage
  privacy-evidence --force` for all nine packages: Addition, dummy-a, dummy-b,
  CV parser, job parser, Orders create/cancel/status and reference. Every stage
  passed; all nine evidence artifacts bind to the reproducible worker bundle
  hash below, every report hash matches its evidence record, and all report
  integrity statuses are PASS. The runner's backup-manifest safeguard was used
  for sequential package refresh; no evidence or test expectation was bypassed.
- Reclassification of the earlier **60 failures** (Python 3.15 run with the two
  dependency-blocked modules excluded): 57 disappeared in supported Python
  3.14 with no product change and are runtime/environment-specific (consent,
  worker/profile, agent/order/manifest groups); 2 were stale package-bound
  evidence failures and passed after the verified regeneration; 1 is the
  pre-existing repository-import assertion below. No failure in that set
  identifies a C/D regression. The initial unfiltered collection errors for
  `test_durable_deletion_ledger.py` and `test_http_e2e_integration.py` were
  resolved by installing the declared `moto` and `requests` dependencies.
- Full process-isolated Python 3.14 `RIS_NATIVE`: **3,390 passed, 1 failed,
  137 skipped, 459 subtests passed**, no collection errors. Remaining failure:
  `tests/test_partner_profile_contract_reconciliation.py::TestNoModelOrAgentCoupling::test_repository_module_has_no_agent_or_model_import` sees the lazy
  receipt imports added by pre-existing commit `771e329` (ancestor of the A/B
  base). `jobsearch/partner_profile_repository.py` is unchanged by A–D. This is
  a stale/overbroad static contract assertion outside this task, not a C/D
  regression; no expectation was weakened.
- Pinned, process-isolated Python 3.14 `XREPO_CONTRACT`: **134 passed, 1 failed,
  4 subtests passed**, Mays provenance verified at `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`. Remaining failure:
  `tests/test_mo_privacy_owner_contract.py::TestMaysPrivacyOwnerContract::test_ris_fixture_is_discoverable_and_scoped_by_pinned_mays_service`; the
  pinned Mays `OrderService.inspect_subject` result does not meet the test's
  expected `COMPLETED`/one-record contract. This is outside the RIS A–D diff;
  the Mays checkout was not modified.
- Python 3.14 focused plan-input + package material + upload/ticket/cutover/
  quiescence/C1A/C1B/public lifecycle/partner CV selection: **121 passed**.
  No C/D product regression was found in the focused selection.
- Deterministic `--bundle all` was run twice; each pair matched. Final SHA-256:
  worker `E47DA9D3ADA021B93A18770EC6035293CE9E1E07FB2B682B5737E302529568F1`,
  analysis `37C20EAECEBE3BCDD5519D28C1768826E43DC01ABD8E1ED0B693BCBBC3B98F0F`,
  reader `86C0DCC75D0330B9D667D9DEFA4D2F57D6FA2AE8DA374C75A444869171AF8097`.
  All nine package evidence/report bindings were rechecked against this final
  worker hash.
- **STOP-ready remains unclaimed** because the native and XRepo profiles each
  retain the exact pre-existing/out-of-scope failure documented above. Erasure
  flags remain false. No AWS mutation, activation, provider-pin change, Mays
  source change, or Main merge.

## Repository boundary continuation — RIS-DSGVO-REPOSITORY-BOUNDARY-FIX-01

- Moved the repository's receipt assembly into
  `jobsearch/privacy_receipt_adapter.py`; `PartnerProfileRepository` now calls
  the adapter and contains no direct agent/ecosystem import. The adapter only
  prepares the same receipt and journal `Put`; the repository still submits it
  in the same DynamoDB transaction as the profile write. Disabled-by-default
  behavior and replay verification are unchanged.
- Focused boundary + receipt transaction/journal regression: **55 passed**.
  Python 3.14 `RIS_NATIVE`: **3,391 passed, 0 failed, 137 skipped, 459
  subtests**, no collection errors. The requested test
  `test_repository_module_has_no_agent_or_model_import` now passes.
- Unified runner reports the profile **BLOCKED**, not PASS: its native group
  has 137 unexpected skips and reports the pre-existing worker-bundle baseline
  mismatch (`e47da9d…` vs expected `f78745f…`). These are runner readiness
  gates, not failing native tests; no expectation or profile gate was changed.
  Therefore STOP — RIS_NATIVE VERIFIED is **not claimed** until these existing
  gates are reconciled.
- Deterministic `--bundle all` was run twice with identical results: worker
  `4704CB5BA658E0D0A88C303503634AE4FBE7038472A94C6D634B0E4E8520B83F`, analysis
  `B3FAD4EB2DF8C857A91E22B4F086C8A5AD2565B27C8CD6D4B7FB47E0381207DC`, reader
  `86C0DCC75D0330B9D667D9DEFA4D2F57D6FA2AE8DA374C75A444869171AF8097`.
  No AWS action or privacy flag activation.
- After the final worker bundle changed, all nine active package evidence and
  report pairs were regenerated through the existing installer routine and
  revalidated against worker hash `4704cb5…`; every integrity status is PASS
  and every recorded report hash matches its file. Latest `RIS_NATIVE` process:
  **3,391 passed, 0 failed, 137 skipped, 459 subtests**, no collection errors;
  unified profile remains BLOCKED by Windows-scoped skips and the configured
  bundle baseline mismatch. Latest exact report:
  `RIS-MAYS-ORDERS-UNIFIED-TESTSUITE-19F2.results.json`.

## Runtime upload-race regression evidence — 2026-12-03

- Re-read the complete repository `AGENTS.md` and `docs/AI_AUDITLOG.md` through
  EOF (line 15409) at the isolated task worktree baseline
  `d0f6b7b0cccf66bcd899f32a91bbb6ac7a63b938`, branch
  `feature/ris-runtime-erasure-safety`. Runtime path reviewed:
  `docs/architecture/RUNTIME-PATH.md`; implementation remains fail-closed and
  unchanged.
- Added focused synthetic regressions for legacy direct-PUT ticket evidence and
  `COMPLETING` ticket evidence: both are non-terminal and prevent quiescence
  (`tests/test_r08_c0f_2c_upload_ticket.py::test_legacy_direct_put_and_completing_tickets_never_prove_quiescence`).
  These assertions cover the evidence gate; they do not prove a live S3 action
  inventory or deployment behavior.
- Added unknown-result checks proving that controlled-MPU reconciliation and
  owner MPU inventory propagate uncertain S3 outcomes rather than treating
  them as empty/terminal:
  `tests/test_secure_documents.py::TestPresign::test_unknown_mpu_reconciliation_outcome_fails_closed`;
  `tests/test_secure_documents.py::TestPresign::test_unknown_owner_mpu_inventory_fails_closed`.
- Existing race/quiescence nodes retained and included in the focused run:
  `test_delayed_part_is_retried_after_abort_before_quiescence`,
  `test_owner_reconciliation_finds_orphan_mpu_and_preserves_other_owner`,
  `test_cutover_does_not_treat_expiry_as_inventory_or_action_proof`, and
  `test_production_builder_stays_disabled_without_all_explicit_gates`.
- Exact focused command:
  `python -m pytest tests/test_secure_documents.py tests/test_r08_c0f_2c_upload_ticket.py tests/test_r08_c0f_2d_cutover.py tests/test_public_erasure_lifecycle.py -q`
  — **42 passed**. No broad suite or AWS/live test was run.
- Matrix disposition: source-level regressions PASS; live/deployed quiescence
  remains **NO-GO**. Legacy direct-PUT grants and `COMPLETING` tickets stay
  blocked; unknown S3 outcomes stay unresolved; expiry is not terminal proof.
  All erasure/upload flags remain disabled. No runtime behavior, AWS state,
  deployment, Main, or provider pin changed.
