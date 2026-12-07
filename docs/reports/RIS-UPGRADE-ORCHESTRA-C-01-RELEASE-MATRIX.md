# RIS-UPGRADE-ORCHESTRA-C-01 — Consolidated Release Matrix

**Upgrade checkpoint:** `951bfed` · **Baseline:** `0903cbe` · **Consolidated
DSGVO master:** `feature/ris-mo-dsgvo-integration-05` at
`cd72d3bb9ad20319335bb82fb0989133ac52d5f0` · **Disposition:** `LOCAL CONTRACTS
VERIFIED / CONTROLLED LIVE ACCEPTANCE NOT YET AUTHORIZED`.

The [DSGVO Master Orchestration Status](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/blob/feature/ris-mo-dsgvo-integration-05/docs/privacy/DSGVO-MASTER-ORCHESTRATION-STATUS.md#cross-workstream-consolidation--orchestra-c--b03b07-2026-12-07)
is authoritative for privacy decisions, existing work-package IDs and owner
assignments. This matrix is its upgrade-gate supplement, not a second privacy
roadmap. Master checkpoint `cd72d3b` reconciles this upgrade checkpoint and
the distinct evidence populations below.

This matrix consolidates B03–B07 and the authoritative R08 privacy master.
It is a prerequisite tracker, not a legal decision, AWS inventory, deployment
approval, or evidence that any live step ran. All live evidence must be freshly
collected from owner-authorized systems and bound to the exact execution.

## Cross-branch evidence boundary

- Candidate 922 (`0.1.0-alpha.2`, exact Mays source
  `922e7e9873550b4e2a08e847230a57d94c03f4e7`) is a registered upgrade
  candidate, not the active runtime/builder pin. Candidate MAYS_MODULE,
  XREPO_CONTRACT (140 tests + 4 subtests) and XREPO_E2E (39/39) evidence is
  candidate-specific. The current active pin remains
  `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`; candidate PASS neither validates
  nor activates that pin.
- Preserve the distinct skip ledgers: DSGVO hosted `RIS_NATIVE` at
  `83eeee3202678509ef079f4b040087a2eb9772ab` reported 3,475 pass / 0 fail /
  89 skips / 459 subtests and remains BLOCKED; the upgrade baseline `0903cbe`
  reported 3,376 pass / 145 skips / 455 subtests, classified in
  `RIS-UPGRADE-ORCHESTRA-C-01-SKIP-CLASSIFICATION.md`. A subsequent upgrade
  local run reports 3,380 pass / 145 skips / 455 subtests. Different source
  SHAs, runners, populations and skip policies mean these totals are not
  additive or interchangeable; none is a cross-branch shared PASS. The upgrade
  145 remain 63 Mays source/module, 39 DynamoDB Local, 13 Windows POSIX, 11
  parser runtime, 8 credential-gated, 6 planned privacy, 4 saved-plan and 1
  CloudFront OAC finding. The DSGVO 89 remain exactly as recorded by its own
  hosted run; no skips are promoted.
- Reuse an evidence artifact only if RIS SHA, Provider/candidate SHA, generated
  artifact digest, test contract/selection and retained report identity match
  the evidence being asserted. Ubuntu POSIX 52/52 at `49b2aa3` is reusable only
  for unchanged trust-anchor source/tests; Windows POSIX skips are not a
  contrary result and neither proves live IAM. XRepo/Candidate, native RIS,
  active-pin and Pipeline synthetic results remain separate profiles.
- Keep the master decisions binding: legal basis, retention/legal holds, full
  erasure, backup/PITR restore reconciliation and third-party transfer remain
  open. Existing no-additional-CMK/no-WAF/no-new-paid-resource direction is
  preserved; this is owner risk direction, **not** remediation or scanner PASS.
  Existing IDs (`DSGVO-02`–`DSGVO-07`, Task D,
  `RIS-GH-SECURITY-REMEDIATION-05`,
  `RIS-MAYS-ORDERS-PROVIDER-OWNER-CHANGE-REQUEST-01` and
  `CR-MO-PRIVACY-ANONYMIZE-COVERAGE-02`) and their owners stay in the master;
  see its B03–B07 lifecycle matrix for detailed STOP/release conditions.

| Gate / phase | Local contract/evidence | Required live evidence / owner action | Current status / stop condition |
|---|---|---|---|
| B03 source/candidate | Pinned source, CodePipeline stage/artifact contracts; local tests | Owner confirms exact source SHA, connection/repository/branch, isolated Mays checkout SHA, original tests, generated-module build, XRepo contract and E2E artifacts | **BLOCKED** until same-candidate provenance-valid PASS artifacts and owner runtime/account/backend inputs exist |
| Baseline skips | `RIS-UPGRADE-ORCHESTRA-C-01-SKIP-CLASSIFICATION.md` classifies all 145; none promoted | Supply missing local DynamoDB endpoint, Mays checkout, POSIX runner and optional parser runtime only where those tests are in the live acceptance scope; live-credential checks require separate authorization | **CLASSIFIED, NOT CLEARED**; CloudFront OAC finding remains a security skip, not PASS |
| Protected infrastructure | Terraform plan guards, `installer.ris.is_plan_safe`, shared-infra guard, external Identity contract, exact saved-plan checks | Owner supplies protected-resource baseline and exact account/region/workspace/state lineage+serial; review full plan and prove no protected/shared/Identity/DNS/ACM/CloudFront replacement or mutation | **BLOCKED**; local static/ synthetic tests do not establish live protected-resource state |
| B04 restore/Identity | Archive/manifest/hash, scope/count and idempotent restore validation; Cognito mutation excluded | Approved immutable backup SHA and manifest; target config, role/trust, exact backend/state references, current Identity references, deletion-ledger/restore reconciliation approval; successful owner-authorized staging preflight | **BLOCKED** until owner evidence and approvals; any hash, identity, scope or state mismatch is STOP |
| B05 maintenance/delta | Hash-bound OLD maintenance evidence contract; fence/drain/delta/reconcile code; partner switch remains manual | OLD and separately owned Mays-Orders complete writer/worker/mapping/queue inventories; fence and drain evidence (including CloudTrail evidence/required timeout age); final snapshot and maintenance evidence hashes; unresolved deletion count zero; exact final-reconcile approval | **BLOCKED**; missing inventory, nonzero unresolved deletion, stale evidence, or target writes not paused is STOP |
| Partner switch / B06 | Local synthetic acceptance suite and static pipeline contract; rollback CLI tests | Partner owner changes existing `RIS_API_BASE_URL` manually to approved exact URL; fresh V2 health, external Identity unchanged, target-runtime fence/drain proof, consistent row/document/result read-back; exact candidate artifacts | **BLOCKED**; local/synthetic consent, erasure, integration or security PASS is not live or legal acceptance |
| DSGVO legal basis / purposes | Privacy inventory is `SPECIFIED / REVIEW REQUIRED`; legal decision package is technical only | Privacy/Legal owner decision for P-01–P-12 as applicable: legal basis, special-category/CV basis, purposes/transparency, processor/role and transfer scope, DPIA screening, access/export and consent validity | **BLOCKED**: P-02/P-04/P-06/P-12 explicitly BLOCKED; other listed decisions REVIEW REQUIRED/OPEN; no legal approvals recorded |
| Retention / erasure / backups | Capability contract and B06 tests describe bounded current capability | Approved per-data-class durations and deletion ledger; complete erasure scope including partner/profile descendants, S3 object versions/delete markers, Cognito, receipts, backups/PITR; restore reconciliation and exception/legal-hold policy | **BLOCKED**: current G5 is partial; backup/PITR and full physical purge are not proven. Never claim complete erasure from synthetic tests |
| Third-party data transfer | B03/B05 isolate Mays boundary; approval prompts reference privacy master | Owner/Legal identifies actual recipients and data categories (AWS, Jobsearch, AI providers, Orders as applicable), regions/transfers, processor terms/DPA and required transfer mechanism, and approves exact live data flow | **BLOCKED** pending scope and approvals; do not infer transfer authorization from module or test success |
| V2 write release | Exact plan verifier and conditional durable WorkItems marker precede Terraform apply; after marker, simple OLD rollback is prohibited | Fresh owner/legal/privacy approvals for actual scope; current target config/state; B06 PASS artifact; exact reviewed write-release plan and manual approval; marker/runtime verification | **NOT RUN / BLOCKED**. If marker exists or marker creation may have succeeded, STOP; do not switch simply back to OLD—reconcile separately |
| B07 OLD cleanup | Default-disabled; exact KEEP/REMOVE inventory, shared-resource protections, preconditions, exact destroy-plan verification and post-apply checks | Explicit B07 enablement; OLD account/role/backend/state/source SHA/config; exact owner-confirmed inventory; KEEP transfer receipts; per-resource V2 dependency, privacy, retention/backup/legal clearance and costs; completed write-release evidence; explicit rollback-window closure; exact-plan approval | **NOT RUN / NOT AUTHORIZED**. No Destroy is in scope. Any unclear resource/data disposition blocks cleanup |

## Binding privacy-master interpretation

`docs/privacy/RIS_PRIVACY_DATA_INVENTORY_V1.md`,
`docs/privacy/RIS_PRIVACY_CAPABILITY_CONTRACT.md`,
`docs/reports/RIS-PRIVACY-R08-GATE-B-ORCH-01-LEGAL-DECISIONS.md` and the
matching evidence matrix remain authoritative. The inventory says legal bases,
retention, backup/PITR, restore reconciliation, full S3 version purge and live
deployment are open. R08 scope excludes or does not yet fully handle Cognito,
some partner-profile descendants, S3 versions, backups and receipts. No
seven-year backup-contract statement is a receipt-retention approval. Technical
PASS does not close these decisions.

## Overall decision

Local static and synthetic lifecycle contracts can support preparation for a
controlled acceptance **only after** the owner supplies and resolves every
applicable blocker above. At this checkpoint those owner inputs and legal
decisions are absent, so the status is **not ready to start live acceptance**.
 No AWS mutation, Pipeline execution, Destroy, or Main merge was performed.

## Existing consent contract as B03–B07 data

The consent and legal status is maintained in the existing master and its
[`RIS-PRIVACY-R08-GATE-B-ORCH-01-LEGAL-DECISIONS.md`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/blob/feature/ris-mo-dsgvo-integration-05/docs/reports/RIS-PRIVACY-R08-GATE-B-ORCH-01-LEGAL-DECISIONS.md).
Jobsearch is the user-facing source; its reviewed source was
`e77ee94405a2f914157e0c3bb9fc430f7496dbcd`, not deployed-state evidence. The
three existing purposes and exact text version/hash pairs are catalogued there.
Upgrade evidence must preserve grant/withdraw/regrant status and append-only
history, purpose, RIS notice version, Jobsearch text version/hash, timestamps,
Art. 9 proof where present, and owner binding. Restore reconciliation must
apply withdrawal and erasure state before serving restored personal data. Do
not infer consent from UI state, remap/rewrite historical versions, or require
re-consent merely for unchanged technical migration. A substantive purpose,
text, recipient or legal-basis change is a controller decision and blocks the
affected write/processing gate until resolved. Local synthetic tests are not
proof of deployed enforcement or legal validity; no consent flag is activated
by this matrix.

## Targeted remaining decisions — retention, restore and DEV2 preparation

The master’s [targeted closure checkpoint](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/blob/feature/ris-mo-dsgvo-integration-05/docs/privacy/DSGVO-MASTER-ORCHESTRATION-STATUS.md#remaining-decisions-and-dev2-synthetic-pre-acceptance--targeted-closure-2026-12-07)
is authoritative for the detailed source/config discrepancies and owner
proposals. B03–B07 must preserve existing shorter technical windows and must
not implement a retention proposal without owner approval. Specific source
facts to carry into evidence review: WorkItems write 30-day epoch TTL while a
historical matrix says 90 days; log defaults are 14 days while old prose
proposes 30; SQS is 14 days; Analysis temporary jobs are one day; document S3
has no object/version expiry (one-day incomplete-MPU abort is not document
retention); receipts and deletion ledger have no TTL; R08 PITR defaults off.
These are checked-in-source observations, not live AWS configuration.

**Restore/erasure:** reuse existing C1A/C1B and S3 fencing/reconstruction
evidence; do not reopen those tests wholesale. The separate upgrade restore
path now strictly validates embedded ledger IDs, refuses duplicate/conflicting
evidence, filters tombstoned resources before staging import, and the existing
B05 delta/reconcile chain retains prior tombstones and fails unresolved deletes
closed. B05 final reconciliation blocks withdrawn→granted replay and can resume
idempotently after synthetic interruption. B06's existing pipeline consumes
the final reconcile result before partner acceptance/write release. These are
local contracts; no AWS read/write or live restore was performed. The RIS
public C1A/C1B path still does not instantiate the durable ledger, activation
and PITR default off, and a required/blocked reconciliation result is not itself
a serving gate. Thus B04 archive restore remains staging-only; B05 final
reconciliation and B06 acceptance remain STOP until fresh, complete source
evidence and owner approvals are provided. No second ledger is proposed.

**DEV2 synthetic pre-acceptance:** prepared only; not run and not authorized.
Reuse the existing RUNTIME-READINESS runbook, with fresh owner approval,
deployment/state hashes, synthetic-only isolation and cleanup/rollback owner
required before any live step. Historical 2026-12-01 DEV2 evidence is not
current. The sequence remains preview → execute under separate approval →
checkpoint/restart/resume → inspect/negative-identity → verified cleanup, with
unsupported inventory reported incomplete. RIS-DEV acceptance and Jobsearch
acceptance are separate later gates; no evidence transfers between them.

**Local-only focused evidence:** upgrade restore/reconcile/delta/pipeline tests
completed **26 passed**; existing deletion-ledger, recovery, C1A/C1B and S3
contracts completed **49 passed**. No AWS calls were made. This proves only
local synthetic contracts and does not establish current ledger freshness,
close the RIS public-runtime integration or authorize DEV2.

Provider evidence remains open: the RIS repository review did not locate
executed DPAs/SCCs or a deployment-bound enabled-provider map for AWS,
Vercel/Jobsearch, Mays-Orders and external AI/job APIs. This is not a claim that
contracts do not exist elsewhere. Obtain current provider-owner evidence before
real-data transfer or upgrade approval. The supplied GDPR and AI Act EUR-Lex
URLs returned no readable text in this review; the master records those exact
official references and the access limitation. BDSG §38 is cited with the
required headcount/activity determination still pending.
