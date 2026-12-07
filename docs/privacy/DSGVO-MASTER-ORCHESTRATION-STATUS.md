# DSGVO Master Orchestration Status

## RIS-DSGVO-UPGRADER-HANDOFF-01 — 2026-12-07

**Handoff baselines:** DSGVO `f2d4fa9f8cec8ca7351a3da71b4e6c93938c7bf6`;
Upgrade `65e16d0a7deb79e55ff64d129d58a2f0f54a9819`. This is a documentation
handoff to the existing Orchestra C B03–B07 and installer; it adds no privacy
implementation or parallel lifecycle.

- **Environment boundary:** DEV2 is currently uninstalled (lineage
  `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial 88, zero resources); its
  state/lock infrastructure and tagged CloudTrail archive remain. `ris-dev-old`
  is a distinct, populated source installation on its own state (lineage
  `f8d2714f-ff09-433d-1f87-0074d2c735d4`, serial 12, 261 managed instances).
  Existing `upgrade/config.json` defines OLD → DEV2; do not reinterpret OLD as
  DEV2 or create a parallel target installation. Current resource/cost drivers,
  last read-only check, absent live-test window, and unassigned cleanup owner /
  deadline are captured in
  [`RIS-DEV2-INSTALLATION-RECONCILIATION-01`](../reports/RIS-DEV2-INSTALLATION-RECONCILIATION-01.md).
- **Required DSGVO runtime code:** the implementation checkpoint is
  `89dd45b` (durable deletion-ledger runtime closure), included in DSGVO
  baseline `f2d4fa9`. The upgrade candidate must contain this exact implementation
  or demonstrate source-equivalent behavior against the same contracts; this is
  a code requirement, not a request to reimplement DSGVO or to cherry-pick in
  parallel. Preserve the existing durable-ledger C1A/C1B resource-digest
  evidence, fail-closed pre-serving restore/recovery gate, consent state/history
  and purpose/version/hash/owner bindings, tombstone filtering, and withdrawn
  consent/erasure reconciliation. Keep existing test reports and evidence
  artifacts immutable and provenance-bound. Mays-Orders remains outside the RIS
  deletion ledger.
- **Existing orchestration only:** use Upgrade's current B03–B07 pipeline,
  `upgrade/config.json`, release matrix, operator runbook, and existing installer
  / backup / restore / reconcile adapters. No new ledger/table, consent
  mechanism, installer, retention policy, or bespoke DEV2 workflow. B03–B06
  remain gated by exact candidate evidence, owner-approved source/snapshot and
  backend, protected-resource inventory, external Identity references,
  Privacy/Legal and transfer decisions, full writer fence/drain and restore
  reconciliation. B07 remains separately authorized and default-disabled.
- **Target requirements:** DEV2 is an empty destination, not a source of
  recoverable data. Before any future plan, owners must identify and approve the
  exact account/region/profile, backend bucket/key/lock table/workspace, target
  state lineage/serial and protected-resource baseline. Current empty DEV2 state
  is a hard stop for applying an existing-installation upgrade procedure; do
  not restore or import state to make it appear installed. Obtain exact,
  independently verified target external Cognito pool/ARN/issuer/human-client/
  M2M-client references and owner approval; preserve OLD identity and do not
  create users or mutate Cognito. Separately decide ownership and retention of
  the tagged DEV2 archive bucket (no lifecycle rule was found). No target plan,
  install, activation, restore, or cleanup is authorized by this handoff.
- **Separate provenance escalation:** the Dec-5 DEV2 destroy report says
  blocked/not applied; CloudTrail records DEV2 delete events on Dec 6 by
  `devnemo`. The responsible approving operator/resource owner must reconcile
  the exact approval, execution and archive disposition in the existing change
  record. Actor attribution is not approval. Keep this issue separate from the
  OLD→DEV2 upgrade decision; no inferred authorization or historical evidence
  rewrite.

**Stop status:** target installation and live acceptance are NOT AUTHORIZED.
No AWS mutation, migration, State recovery, activation, cleanup or Main merge
occurred. Named live-test window and cleanup owner/deadline remain unresolved.

## DEV2 installation/state reconciliation — 2026-12-07

The follow-up read-only reconciliation supersedes the earlier statement that
DEV2 serial/lineage were still unknown. Exact DEV2 state content now verifies
lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial **88**, zero resource
blocks/instances/outputs, latest object version modified `2026-12-06T08:00:51Z`.
DEV2 is currently **uninstalled**, with its state bucket/lock table and a
DEV2-named CloudTrail archive bucket retained (tags identify `Owner=ris-dev2`,
`Purpose=cloudtrail-90-day-archive`; no lifecycle rule was found). The DEV2
trail is absent. CloudTrail Event History records table/queue/user-pool
deletions on Dec 6 by
`devnemo`, after the Dec-5 Phase-A report explicitly said its 274-destroy plan
was blocked and not applied. The checked-in evidence does not establish a
matching approval/apply record; this is an owner/operator provenance gap, not
proof of authorization.

The current `ris-dev-old` resources are **not a renamed or migrated DEV2
installation**. Upgrade `config.json` explicitly defines OLD as source and DEV2
as target. OLD has its own backend/state and presently parses as lineage
`f8d2714f-ff09-433d-1f87-0074d2c735d4`, serial **12**, 258 managed blocks / 261
instances, including embedded Mays-Orders; the OLD trail is actively logging.
State-ownership boundaries are clear, but named human data/resource ownership,
archive disposition, DEV2 destroy authorization, cleanup owner/deadline and
live-test window remain unverified. Cost Explorer tag attribution returned no
OLD groups; account-wide Dec 1–6 service charges (~USD 0.543, including tax and
Cost Explorer fee) cannot be allocated to either project. No state was changed,
restored, imported or migrated; no cleanup or RIS-DEV action occurred. Full
chronology, backend tuples, current resource counts and limitations:
`docs/reports/RIS-DEV2-INSTALLATION-RECONCILIATION-01.md`.

## DEV2 final read-only preflight — 2026-12-07

At DSGVO `89dd45b` / Upgrade `65e16d0`, the explicitly approved read-only
identity was confirmed as account `262370457690`, principal
`arn:aws:iam::262370457690:user/devnemo`, region `eu-central-1`. The fresh
preflight **cannot establish the current DEV2 deployment**: historical agent
Lambda, API, deletion-ledger table, Cognito pool, named IAM role, tagged
resources and CloudFormation stacks were not found. The state bucket and lock
table remain, but only state-object metadata was read; serial/lineage and live
resource correspondence remain unknown. No state payload or customer data was
read. Account-wide Cost Explorer returned charges but cannot attribute them to
DEV2. The CloudTrail archive and state/lock infrastructure are not cleanup
targets under this check.

**Disposition: NO-GO; no synthetic acceptance approval packet is executable.**
Current deployment hashes/configuration, ledger table, deployed pre-serving
gate/flags, effective S3 IAM, synthetic identity/ownership/consent and cleanup
owner/window are unverified. The source-level ledger/gate closure recorded
below is not deployed-state evidence. Do not infer either that the environment
was destroyed or that it remains safe to use. First reconcile the intended
installation and backend/state lineage with its owner; do not run Terraform
against inferred state. No AWS mutation, activation, Terraform, API invocation,
identity/consent action, erasure, cleanup or RIS-DEV operation occurred. Full
read-only findings and exact stop conditions: `docs/reports/RIS-DSGVO-DEV2-FINAL-PREFLIGHT-01.md`.

## Cross-workstream consolidation — Orchestra C / B03–B07 (2026-12-07)

**This is an addendum to the existing master and its existing DSGVO work
packages, not a parallel privacy roadmap.** The source branches were verified
locally and against their tracking refs at consolidation time:

| Source | Branch HEAD | Scope and evidence boundary |
|---|---|---|
| DSGVO leading branch | `feature/ris-mo-dsgvo-integration-05` — `b6e309ec7cf136d5ed8c2dfcb41d4a01c66e2340` (also `origin/feature/ris-mo-dsgvo-integration-05`) | Existing master, privacy inventory/capability contract and prior G01–G06 / R01–R06 decisions. Working tree clean at check. |
| Upgrade branch | `feature/ris-upgrader-old-f4-reuse` — `951bfed` (also `origin/feature/ris-upgrader-old-f4-reuse`) | Orchestra C B03–B07 release matrix, operator runbook, skip classification and local pipeline contracts. Upgrade checkpoint `951bfed`; working tree clean at check. |

This is documentation/evidence reconciliation only. No branch merge, cherry-pick
of implementation, provider-pin change, AWS operation, Pipeline execution,
feature activation, or Destroy is performed. The upgrade source is linked as
the branch-pinned [upgrade release matrix](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/blob/feature/ris-upgrader-old-f4-reuse/docs/reports/RIS-UPGRADE-ORCHESTRA-C-01-RELEASE-MATRIX.md)
and [operator runbook](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/blob/feature/ris-upgrader-old-f4-reuse/docs/runbooks/RIS-UPGRADE-ORCHESTRA-C-01-OPERATOR-RUNBOOK.md).
This master remains authoritative for privacy policy and legal
decisions; the upgrade matrix is subordinate and must link back to this
checkpoint after it is committed.

### Evidence and provenance reconciliation

- **Candidate 922 is not the active Provider pin.** Candidate source is
  `922e7e9873550b4e2a08e847230a57d94c03f4e7` (`0.1.0-alpha.2`); its exact
candidate MAYS_MODULE, XREPO_CONTRACT (**140 + 4 subtests**) and XREPO_E2E
(**39/39**) records remain candidate-specific. The current integrated/runtime
Mays-Orders pin is still
  `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`. Candidate evidence does not
  activate or attest the active pin, and no pin is changed here.
- **Artifacts require their own provenance.** Candidate checkout SHA, RIS
  source SHA, generated module/ZIP SHA-256, test-selection/contract SHA and
  retained report/artifact identity must agree. Reuse an earlier result only
  when the exact tested source and relevant inputs/contracts are unchanged;
  otherwise record it as historical and rerun through the existing isolated
  producer/validator. Do not mix RIS, Provider and XRepo source paths or claim a
  common PASS from different branch heads.
- **The 89 and 145 skips are distinct populations.** The DSGVO master records
  hosted `RIS_NATIVE` at `83eeee3202678509ef079f4b040087a2eb9772ab` as
  **3,475 pass / 0 fail / 89 skip / 459 subtests**, BLOCKED; exact Candidate
  XRepo and MAYS_MODULE evidence are separate profiles. The upgrade baseline
  `0903cbe` full RIS suite records **3,376 pass / 145 skip / 455 subtests**;
  its classification is in
  `../reports/RIS-UPGRADE-ORCHESTRA-C-01-SKIP-CLASSIFICATION.md`. A later
  upgrade-branch local run reports **3,380 pass / 145 skip / 455 subtests**.
  These counts come from different SHAs, runners, test populations and skip
  policies: they are not additive, interchangeable, or a shared PASS. The 145
  are explicitly classified as 63 Mays-source/module, 39 local-DynamoDB, 13
  Windows POSIX, 11 optional parser runtime, 8 credential-gated, 6 planned
  privacy capability, 4 saved-plan and 1 CloudFront OAC finding. The 89 stay
  intact under the DSGVO branch's exact hosted report/policy; no exclusions or
  skips are converted into passes by this reconciliation.
- **POSIX evidence is SHA- and contract-bound.** The master retains Ubuntu
  `tests/test_ris_admin_credentials.py` 52/52 PASS at source `49b2aa3` and
  documents the later 89-skip Native run. The upgrade Windows run's 13 POSIX
  skips are not a contrary result. Reuse Linux evidence only for unchanged
  source/test contracts; it does not prove unrelated native tests or live IAM.
- DynamoDB Local evidence, where exact run-bound (for example 39/39 in the
  cited Ubuntu workflow), is separate from tests skipped when
  `RIS_TEST_DYNAMODB_ENDPOINT` is unset. XRepo 922 evidence is separate from
  RIS-native and active-pin profiles. Pipeline synthetic contracts prove
  local wiring/fail-closed behavior, not an executed Pipeline or live
  infrastructure. Scanner findings remain findings: risk direction on CMK,
  WAF or paid resources is not remediation and never a scanner PASS.

### Privacy-aware upgrade lifecycle — existing B03–B07 gates

The following links existing upgrade gates to existing master decisions and
owners; it does not change the lifecycle design or authorize execution.

| Existing work item / decision | Data classes | Accountable owner(s) already identified in the master | Technical state / evidence | Open decision or evidence | Upgrade phase and STOP / release condition |
|---|---|---|---|---|---|
| `DSGVO-02`, `DSGVO-02A`; legal decisions `P-01`–`P-12` | Identity, CV/special-category data, profiles/search, applications, receipts, consent, audit, processors, backups | RIS Privacy coordinator; named service/data owners and Privacy/Legal make the decisions | Decision package is explicitly technical; inventory is `SPECIFIED / REVIEW REQUIRED`; no legal approval recorded | Purpose, lawful basis, Art. 9 assessment where applicable, transparency, consent validity, DPIA screening, controller/processor roles and transfer mechanism | B03 preconditions and B06 live approval: STOP unless the applicable written decisions identify exact scope and owners; local consent/erasure tests are not legal approval |
| Existing **Task D** in this master | UserProfile, CV/document bytes + metadata/versions, Jobsearch, WorkItems, idempotency/cursor, credentials/APIProfiles, entitlements, receipts, logs/queues, CloudTrail, backups/PITR/state | RIS product/privacy/legal; Mays-Orders/provider; data/audit; platform/privacy owners (as recorded in Task D) | Source addendum §R04/Task D reconciles source behavior; operational TTLs are not legal periods | Approve/amend class-specific duration, purpose end, deletion owner, legal-hold exceptions, deployed-state verification; WorkItems' 30-day epoch TTL is asynchronous, receipts have no TTL, S3 versions/backups persist outside G5 | B03/B04/B05/B06/B07: STOP on unclassified data or absent retention/disposition decision; cleanup requires per-resource evidence and clearance |
| `DSGVO-02C`; `RIS-MAYS-ORDERS-PROVIDER-OWNER-CHANGE-REQUEST-01`; `CR-MO-PRIVACY-ANONYMIZE-COVERAGE-02` | AgentOrder input/description, result/WorkItem payload, provider Orders/results and owner linkage | RIS/Orders contract owners; Mays-Orders provider owner; RIS Orders Reader | Provider ownership and consumer boundary remain binding; exact active pin is unchanged; candidate evidence is separately provenance-bound | Provider-side purpose, recipient/region, retention, subject-rights/deletion evidence and any lawful anonymization decision; RIS cannot claim provider deletion | B03 candidate provenance, B05 fence/drain, B06 transfer approval, B07 KEEP/REMOVE: STOP if a provider-owned writer/data class or transfer is unknown; no blanket Orders/WorkItem deletion |
| `DSGVO-03` and `DSGVO-04` | RIS privacy capability, consent/receipt and erasure operation/checkpoints; identity/owner binding | RIS Ecosystem; RIS domain/runtime/privacy owners; RIS Privacy coordinator | Existing typed contracts, verified subject/tenant/partner/issuer checks, C1A/C1B-v2 bounded local tests; shared service-role threat boundary as recorded in master | Do not widen scope or claim IAM-independent owner identity; full public erasure, Cognito, partner descendants and receipt policy remain incomplete/open | B04 restore Identity, B05 final reconciliation, B06 acceptance: STOP on identity/owner mismatch, incomplete categories or missing erasure evidence; no new identity architecture authorized |
| `DSGVO-05`, `DSGVO-06`, `DSGVO-07` | Candidate package evidence, original tests, generated module, RIS/provider/XRepo results | Agent owners/Factory; RIS QA; RIS/provider/security/privacy reviewers | Reuse existing installer/evidence producers and `scripts/unified_tests.py`; Candidate 922 profile results and active-pin results remain separate | Reproduce exact source/artifact provenance; resolve existing blocked Native/security/provider gates; run only authorized live checks separately | B03 CandidateEvidence through B06: STOP on stale/missing artifact, mismatch or failed/blocked required profile; no profile is substituted by another |
| `RIS-GH-SECURITY-REMEDIATION-05`; R02/R03 and existing owner worksheets | Credential candidates; Documents, Root Data, Analysis, CloudTrail, Health State/Public | RIS Security/package owners; issuer/credential owners; resource/data owners; health/network/security reviewers | 17 original Gitleaks IDs remain unresolved; eight Trivy HIGH findings remain open in the cited master evidence | Preserve binding no-additional-CMK/no-WAF/no-new-paid-resource direction and existing conditional decisions. Risk acceptance is owner risk evidence, not scanner clearance; exact-head scan and resource/payload/live evidence remain as recorded | B03/B06/B07: STOP if finding state is represented as PASS, owner disposition absent, or live resource/data scope is unknown; no scanner suppression implied |
| `B03`–`B04` (upgrade package IDs) | Source package, installed resources, Identity, backup snapshot, restored personal data | Upgrade source/target owners and existing Identity/data owners | Local plan/restore contracts and exact hashes only; no live execution | Owner-supplied source/account/backend/role, protected-resource baseline, approved snapshot SHA, target identity references and deletion/restore reconciliation | STOP before plan/apply/restore for any hash/state/account mismatch, protected-resource change or identity mutation |
| `B05` | OLD writers/workers/queues/mappings, final snapshot, deleted subjects and partner binding | OLD owner; separately owned Mays-Orders owner; V2 owner; partner operator; deletion/data owner | Maintenance/delta/final-reconcile code and artifacts are locally tested; partner config is manually operated, not Pipeline-mutated | Complete hash-bound writer/worker/queue/mapping inventory and fence/drain proof; unresolved deletion count zero; approved final snapshot; actual partner URL approval | STOP on unknown writer, stale fence, nonzero unresolved deletion, writes not paused, failed reconciliation or unapproved data transfer |
| `B06` | Partner/CV/document/completed-result read-back, consent and security evidence | Partner operator; V2 technical owner; Privacy/Legal and data owners | Local synthetic acceptance/read-back groups; not live acceptance or legal approval | Fresh target health/runtime/Identity evidence, candidate artifacts, owner approvals and transfer/retention clearance | STOP unless every required artifact/group and owner/legal decision for actual live scope is independently PASS/approved |
| V2 write-release boundary within `B05`/`B06` | All V2 data becoming writable; deletion/consent state | V2 owner; partner operator; Privacy/Legal approver; change/rollback owner | Exact-plan verifier and conditional durable WorkItems marker precede Terraform apply; local only | Fresh approved narrow plan, exact state, complete B06 and legal/transfer references; marker/runtime verification | Before marker, only an explicitly verified pre-write rollback to exact OLD endpoint is possible. At/after marker—or if marker outcome is uncertain—STOP; simple OLD rollback is prohibited; separately approved data reconciliation required |
| `B07` | OLD Terraform resources and persistent data, backups, KEEP/REMOVE set | OLD resource/data owners; V2 dependency owner; Privacy/Legal; cleanup/change approver | Default-disabled exact-scope cleanup plan/apply/verify contracts only; no Destroy or live cleanup | Exact OLD state/source/config and address inventory; KEEP transfer receipts; REMOVE owner/V2/privacy/retention/backup clearance; cost evidence; rollback-window closure | STOP unless each resource/data disposition is explicitly approved and exact saved plan is approved. No Destroy is authorized by this checkpoint |

**Overall remains BLOCKED / NO-GO for live DSGVO acceptance.** Local evidence
establishes only its exact source, selection and synthetic contracts. Pending
legal basis, retention/legal holds, complete erasure and deletion-ledger scope,
backup/PITR restore reconciliation, provider transfer/retention, exact candidate
provenance and live owner evidence remain blockers; no gate is waived.

**Temporary-environment handoff:** no AWS read was performed for this
documentation-only consolidation. The DEV2 runtime state cited in existing
master entries is historical (2026-12-01), not a current inventory. No live
test window, current outstanding-resource/cost check, or cleanup owner/deadline
was supplied or verified here; do not infer that an ephemeral environment is
absent or cleared.

## Legal-decision preparation — P-01–P-12 and existing Jobsearch consent (2026-12-07)

The existing [R08 Legal Decision Package](../reports/RIS-PRIVACY-R08-GATE-B-ORCH-01-LEGAL-DECISIONS.md)
is the decision record; this section is its master-level status and upgrade
handoff, not a second roadmap. It contains purpose-separated, non-binding
operator proposals, status classes and official-source references. No legal
basis, notice, retention period, DPIA outcome, DPO conclusion or release is
approved by this consolidation.

### Consent contract evidence, boundaries and remaining gaps

Jobsearch is the user-facing source of the existing consent declarations. The
reviewed Jobsearch checkout was branch `feature/ris-analysis-parser-cli-04`,
HEAD `e77ee94405a2f914157e0c3bb9fc430f7496dbcd`; this is source evidence, not
proof of the deployed app or the exact historical consent-deployment SHA.
Existing declarations are:

| Purpose | Existing text / version evidence | Product scope and basis question | Current evidenced state |
|---|---|---|---|
| `application-storage` | Jobsearch `application-storage-consent-2026-11-07-v4`, SHA-256 `8722aed9fa78e5ee49c2b5e5a031bfd53a7109bf625dfb0e0c99743fd82443c7`, client constant `DRAFT`; policy link/version 1.1 | Applicant-managed application records/status/history/notes. Explicit Art. 9 declaration is included for special-category data supplied in applications. Text excludes CV bytes/prompts/provider payloads and says there is no approved general retention period. Decide whether the core tracker is actually necessary for a requested contract or is optional consent-based storage; determine separate valid Art. 9 condition where applicable. | RIS notice `application-storage/1.0` has a limited-pilot approval reference in source, but Jobsearch v4 text is marked candidate/DRAFT and its BFF requires exact server text mapping and explicit configured approval. No general activation/legal approval inferred. |
| `cv-storage` | Jobsearch `cv-storage-consent-2026-11-08-v1`, SHA-256 `2fe65fd158a3a2953cf3869ff864aae626971012d68cfb8849db84e04579d036`, client constant `APPROVED`; policy 1.1 | Separate durable CV PDF and metadata storage; explicit Art. 9 statement; storage expressly separate from AI processing; future access/download/use/delete; no finite period in text. Assess Art. 6 and Art. 9 separately, exact categories and retention. | RIS notice `cv-storage/1.0` has a limited beta-pilot reference. Approval labels are recorded technical/operator state, not independent legal opinion or proof of deployment. |
| `search-profile-storage` | Jobsearch `search-profile-storage-consent-2026-11-08-v2`, SHA-256 `75919c8bc219c938bdd2452a8bf02955997d1336ba2ca716bc691dd54eaa7ef6`, client constant `APPROVED`; policy 1.2 | Separate manual/CV/ATS search-profile storage; profile CRUD does not itself call AI; later AI/ATS use and possible provider transmission have separate terms. Assess contract necessity/optional basis and separate AI purpose/recipients. | RIS notice `search-profile-storage/1.0` has a limited-pilot reference; not general activation or approval of downstream AI use. |
| `analysis-processing` | RIS `analysis-processing/1.0` is DRAFT; no equivalent Jobsearch storage text identified in this review | CV/job/ATS/comparison/AI processing and external provider calls must be separated by actual product path; storage consent is not analysis or provider consent. | No grantable production basis/text proven; STOP pending purpose, Art. 6/9, recipient/transfer, notice and product-path decisions. |

These are not all “contract” terms: the declarations say “Ich willige ein” and
assert Art. 9(2)(a), while the actual Art. 6 basis remains a controller decision.
Keep consent separate from (i) contract necessity under Art. 6(1)(b), which
only covers processing objectively necessary for the requested service, and
(ii) privacy-notice acknowledgement, which records delivery/reading and is not
itself a lawful basis. The existing declaration links to the Jobsearch privacy
notice (`public/legal/datenschutz.md` / `.html`); its exact rendered content,
version, completeness and current deployed bytes remain to be reconciled with
actual purposes, recipients, retention and rights.

**Existing technical flow (no parallel architecture):** Jobsearch BFF owns the
notice mapping; client cannot choose RIS version/hash; it checks verified
access-token identity and server-side allowlisting, keeps partner credential
server-only, re-loads RIS notice catalog immediately before grant, and fails
closed on non-approved/mismatched text or notice, missing config, or denied
user. Application/CV grants require separate explicit Art. 9 checkbox; profile
storage does not assert Art. 9. RIS persists purpose, status, notice version,
timestamps/version and append-only grant/withdraw/regrant history, including
external text version/hash and special-category proof where applicable.
Existing synthetic tests cover no grant and withdrawn status blocking gated
writes; consent/enforcement rollout flags are default-off. This proves only
the tested code paths, not all downstream processing or deployed enforcement.
Withdrawal blocks new gated writes, not existing-data reads/exports/deletes and
is not physical erasure. No unauthenticated production smoke or local PASS
establishes consent validity or actual production state.

**Upgrade invariant for B03–B07:** preserve, by verified owner and purpose,
NOT_GRANTED/GRANTED/WITHDRAWN status; complete immutable grant, regrant and
withdrawal history/timestamps; RIS purpose and notice version; exact Jobsearch
text version/hash; special-category proof/categories; schema/event identity;
and any linked policy-version evidence. Compare source/target counts and
integrity evidence before V2 writes. Restore must reconcile withdrawals and
erasure records before restored data is served, and must never resurrect a
withdrawn grant or erased subject. Never infer GRANTED from UI/session state,
rewrite historical purpose/version, or ask for renewed consent solely due to a
technical upgrade if purpose, text, recipient and legal conditions are
unchanged. A substantive purpose/text/recipient/basis change requires a
controller decision on fresh notice and, where legally required, fresh consent
before the changed processing. STOP on missing or conflicting ledger evidence.

The full P-01–P-12 proposals, classifications, Art. 6/9 separation, retention
and provider questions, ROPA/notice/DPIA/DPO actions, and official sources with
access date are in the linked Legal Decision Package. Key official sources
include GDPR Arts. 5–9, 12–22, 24–25, 28, 30, 32, 35–37, 44–49; EDPB
Guidelines 05/2020; BDSG §§ 26, 38; AGG § 15(4); BGB § 195; and Regulation (EU)
2024/1689 Art. 6/113 and Annex III point 4(a). Exact application remains
owner/specialist review; no blanket external-lawyer approval requirement is
asserted. DPO assessment depends on documented headcount and statutory
activity triggers; no such evidence was supplied. AI high-risk classification
depends on intended purpose and Annex III scope, not merely the presence of AI.

## Remaining decisions and DEV2 synthetic pre-acceptance — targeted closure (2026-12-07)

**Baselines:** this branch `3f11d64`; upgrade branch `05d07ff`. Source review
was limited to existing R08/retention/restore contracts, RIS Terraform/runtime
and reports; no AWS read was performed. Historical DEV2 read-only evidence is
from 2026-12-01 and is not current state. Do not treat DEV2 as currently clean
or eligible for live action.

### Reused evidence — do not reopen without a concrete delta

- **Consent:** retain Jobsearch-owned declaration text, hashes, purpose
  registry, version mapping, Art. 9 proof, grant/withdraw/regrant history and
  synthetic enforcement evidence already recorded above and in the Legal
  Decision Package. No new dialog, registry or contract is proposed.
- **Identity/ownership:** retain verified Cognito issuer+subject, tenant,
  partner/APIProfile, owner-context and operation/freeze bindings, together
  with the existing negative tests (foreign tenant/owner, body spoof, stale
  fence). The shared Lambda service-role boundary and its known limitations
  remain as previously documented; no new IAM owner architecture is requested.
- **Encryption/security:** retain existing private S3, SSE-S3, S3 versioning,
  public-access blocks, scoped document-key permissions, presigned access and
  CloudTrail integrity/source evidence. No new CMK, WAF or paid resource is
  proposed. Source configuration and local tests are not current deployed-state
  proof. Existing open exact-head scanner/owner dispositions remain separate;
  do not call the 17 credential candidates or eight Trivy HIGH findings closed.
- **C1A/C1B:** reuse local synthetic preview → execute → persisted checkpoint
  → reconstructed resume → inspect, plus paginated S3 versions/delete-markers,
  owner-prefix/fence checks, metadata-after-object ordering and partial/unknown
  outcomes. These work packages are not reopened. Current source now composes
  the production fenced adapter and durable quiescence path behind opt-in flags;
  deployed IAM/flags/artifact and complete production inventory are not verified.
  Existing public inventory
  explicitly marks credentials, API profiles, WorkItems, S3 versions, system
  records and receipts unsupported/incomplete; these categories must not be
  represented as empty or globally erased.

### Retention proposal for operator decision (no configuration change)

Periods below are proposal ceilings/clocks for owner approval, not legal
retention duties or deployed settings. Preserve the existing shorter technical
windows; a TTL is asynchronous cleanup, not immediate erasure. Start the clock
at the named event, and apply an exception only through the separate legal-hold
rule below.

| Data class | Proposed operator rule | Existing source/config fact and discrepancy | Decision / owner |
|---|---|---|---|
| Account/Cognito + UserProfile | Keep account identifiers while account/service is active; promptly delete or de-identify after verified closure unless a specific documented hold applies. No generic two-year post-closure rule. | `user-profile` table has TTL on `expiresAt`; no current UserProfile `expiresAt` writer was found in the reviewed Lambda source. Historical matrix says 2 years, but this is not implemented/legal approval. Cognito deletion is outside current G5 completion. | Approve fields, closure trigger, any minimal hold record and owner; Identity + Privacy/Product. |
| CV bytes, metadata and search profiles | Keep only while the user-selected purpose remains active; review inactivity at 12 months as a proposed review point, not automatic deletion authority; at purpose end delete metadata and every referenced S3 version/delete marker unless a specific hold applies. | Partner profile items have no TTL. Documents bucket versions objects; source lifecycle only aborts incomplete multipart uploads after 1 day—no object/version expiration rule. | Approve purpose-end event, inactivity rule, orphan grace period and exception; Document/Product + Privacy. |
| Jobsearch history | Retain up to 12 months from last meaningful activity only if needed for user-visible history; otherwise shorter; then erase. | Source inventory identifies TTL but duration/write format/coverage need confirmation; do not infer applied TTL or deployed state. | Product owner to approve shorter/no-history alternative and event. |
| Applications/status/follow-up | Keep while user requests this tracker; review after 12 months inactivity; delete on user request/purpose end except documented claim hold. No automatic blanket statutory period. | Application table has TTL enabled on `expiresAt`, but no verified writer/period is established in the current retention evidence; Jobsearch text says no approved general retention period. | Product + Privacy decide user-facing retention and whether optional storage consent applies. |
| WorkItems/results | Preserve the existing 30-day operational TTL for duplicate-suppression/recovery; remove/minimize terminal payload at expiry where semantics permit. Cancel/minimize nonterminal payload when purpose ends; do not shorten in a way that breaks idempotency without owner-tested replacement. | Runtime `_create_work` writes epoch `expiresAt` at 30 days; DynamoDB TTL is enabled. Historical `DATA_RETENTION_MATRIX.md` says 90 days: source/docs discrepancy; use current 30-day source as the shorter proposal, not 90. TTL deletion is asynchronous. | Confirm class/payload, terminal processing and duplicate-suppression need; Runtime/Product. |
| Idempotency/cursors | Keep existing 24-hour idempotency and 15-minute cursor windows; no extension. | Existing contract and expiry checks define 24 h / 15 min. | Preserve; technical owner confirms tests remain applicable. |
| Privacy/erasure receipts and deletion ledger | Keep only minimal evidence for an owner-approved bounded period, with access restriction and separate hold handling; do not select indefinite or seven years by default. | Receipt/deletion-ledger tables have no TTL by design; production receipt/ledger flags default false. Seven-year ledger retention is an unapproved proposal, not an implemented policy. | Privacy + Audit/Legal set period and scope before enabling persistence. |
| CloudWatch logs | Preserve the current shorter 14-day source defaults where declared; minimize personal payload and shorten further if feasible. Do not expand to 30 days merely to match historical prose. | Root Lambda default is 14 days; Analysis and agent transport sources also declare 14 days. Some modules parameterize retention. Deployment overrides/current AWS state not checked. | Operations + Security/Privacy verify each deployed log group and approve exceptions. |
| SQS/DLQ | Keep the existing 14-day maximum; minimize payload and use shorter period where operationally safe. | Queue default `1209600` seconds (14 days); this is a source default, not live verification. | Queue/runtime owner confirms payload and deployed settings. |
| CloudTrail | 90-day hot period is a candidate only if audit purpose and necessity are documented; archive/expiry must be separately bounded and approved. Do not cite this as a universal statutory period. | Existing sources/docs refer to 90 days; checked-in CloudTrail bucket has no verified object-expiry evidence in this review. Current AWS lifecycle not checked. | Audit/Security owner supplies exact data class, lifecycle and legal basis/hold decision. |
| Analysis temporary jobs | Preserve the existing 1-day cleanup window; do not lengthen. | Terraform passes `job_retention_days = 1`; runtime enablement/deployed expiry not checked. | Analysis owner confirms temporary payload and failure cleanup. |
| Backups/PITR and Terraform state | Decision proposal: cap recoverable personal-data window at 30 days where the selected service supports it; choose the shorter period if feasible. Separate state-file retention from data backup. Before restored service is available, reconcile deletion and consent withdrawal state and re-erase/restrict affected resources. | `r08_pitr_enabled` defaults false; relevant Terraform PITR blocks are opt-in. No approved backup expiry/restore integration or current live PITR state is evidenced. Historical “30 days PITR” and newer 35-day example are proposals only; prefer 30-day ceiling and do not enable PITR here. | Platform + Privacy approve recovery window, actual service schedule, ledger durability/retention and restore gate. |
| Mays-Orders/provider-held data | No RIS period proposed. Require provider owner to state purpose, categories, retention, rights route and deletion/hold behavior. | Separate service boundary; RIS result queue contract proves a possible data flow, not current receipt, provider retention or deletion. | Orders provider/data owner; no blanket RIS cleanup. |

**Statutory exceptions are not a general retention schedule.** A legal hold
must name the legal claim/duty, data and subject scope, owner, start/review/end
date, access restriction, and release/deletion action. Keep tax/accounting
records only where the actual record and controller duty require it; do not
apply a blanket “tax/audit” hold to CVs or all account data. AGG §15(4)'s
two-month assertion deadline for specified claims and BGB §195's regular
three-year limitation period do not automatically prescribe system retention;
claim type, commencement, suspension and statutory exceptions must be assessed
by the responsible owner. No evidence supports a universal statutory CV or
application-retention period.

### Runtime deletion-ledger integration — source/test closure (2026-12-07)

At DSGVO baseline `4ac9ec4`, the public C1A/C1B composition did not instantiate
the existing durable ledger. The runtime now injects `DurableDeletionLedger`
into the existing profile/document erasure executors when
`DELETION_LEDGER_ENABLED` and the existing lifecycle gates are explicitly true.
Each supported resource is recorded as PRESENT before destructive work and
conditionally advanced to ABSENT only after deletion is verified; resource
digests are part of deterministic ledger IDs so multiple same-type descendants
in one operation do not conflict. Replay after an already-completed mark is
idempotent. Interrupted/failed erasure leaves PRESENT evidence and blocks
restore reconciliation. Existing resource types are reused, with
`PROFILE_RESOURCE` added for profile descendants and recognized by the B04
restore/delta tombstone filters. Mays-Orders remains outside this RIS ledger and
service boundary.

`PublicErasureLifecycle.pre_serving_restore_gate` now routes the complete
restored inventory through the injected durable ledger and returns only a
complete CLEAN reconciliation; absent ledger wiring or any error raises STOP.
The existing restore reconciliation now paginates a strongly consistent,
table-scoped ledger scan rather than trusting the eventually consistent GSI;
missing evidence, incomplete PRESENT rows, malformed/stale versions, unknown
inventory, duplicate/conflicting IDs and restored tombstoned resources stop.
The pre-serving recovery `PROMOTION_GATE` requires a CLEAN reconciliation with
an explicit complete-inventory attestation. IAM `Scan` is narrowly scoped to
the existing deletion-ledger table. This is source/test wiring only:
`DELETION_LEDGER_ENABLED` and PITR remain default-off, and no deployment or
activation occurred. No new ledger table, installer or consent mechanism was
introduced. A restored erased item requires reconciliation; promotion cannot
proceed until it is no longer present and a fresh complete reconciliation is
CLEAN.

**Synthetic verification at this checkpoint:** affected RIS groups — public
C1A/C1B lifecycle, durable/local ledger, recovery promotion gate, S3 fencing,
and the scoped IAM contract — **61 passed**. Upgrade B04/B05/B06 restore,
reconcile, delta and pipeline groups — **29 passed**. The previously reported
75 tests remain covered within these reruns; total here is 90 passed, with no
AWS calls. These do not prove deployed flags/IAM, complete live inventory or
current DEV2 state.

**Upgrade-path implementation checkpoint:** the separate B04/B05/B06 path now
reuses the archive deletion ledger as a staging filter, rejects duplicate or
conflicting ledger IDs, refuses a final delta that drops prior tombstones, and
keeps final reconciliation ahead of partner acceptance/write release. Final
reconciliation also blocks a same-key consent transition from withdrawn to
granted and is replayable after a synthetic interruption. These remain local
upgrade contracts; they do not prove the export is current or authorize staging
promotion. Runtime source wiring is now implemented and synthetically tested;
fresh owner-bound deployment and ledger evidence remain blockers.
Upgrade branch checkpoint: `feature/ris-upgrader-old-f4-reuse` at
`46ea55218adf64bab9517a0420c8470f34dca117` (current focused rerun: 29 passed;
no AWS calls). No live temporary-environment status read was performed for
this task; DEV2's last documented read-only evidence is
2026-12-01 and is stale for any current acceptance. There is no live test window
or cleanup authorization in this checkpoint.

### Provider and transfer status — source-evidenced, not contract-cleared

- **RIS internal path:** API Gateway/Lambda → DynamoDB/SQS/S3/CloudWatch/
  CloudTrail is internal service communication within the RIS deployment
  boundary. AWS remains an external infrastructure provider to the controller;
  region in code is not proof of contracting, live location or transfer
  safeguards.
- **Jobsearch:** separate application and identity boundary. Existing HTTPS
  server-side BFF to RIS is a cross-service transfer; Jobsearch hosting (Vercel)
  and any enabled cache/email/job-source/AI integration are separate provider
  relationships. Code/config shows capability, but this review has no verified
  deployed environment/provider enablement or executed DPA/subprocessor/transfer
  package.
- **Mays-Orders:** separate operator/service boundary; RIS has a configured
  result-queue transport capability. Treat it as service-to-service data
  sharing, not as “internal RIS” and not automatically as a third-country
  transfer. Actual receipt, account/region, role allocation, provider terms,
  retention and deletion evidence remain with the provider owners.
- **AI and job APIs:** configuration-driven Jobsearch/ATS/parser/provider paths
  are not equivalent to proof of an enabled endpoint or a completed transfer.
  For each actually enabled path, record fields sent, endpoint/operator, region,
  training/retention, deletion, subprocessor list and transfer mechanism before
  real-data approval. Existing ATS/Analysis inactive/synthetic boundary stays
  binding.

The RIS privacy register contains no executed AWS, Vercel, Jobsearch or
Mays-Orders DPA/SCC artifact in the reviewed source set. This means
**provider-evidence missing from this repository review**, not that no contract
exists elsewhere. Obtain current executed terms, subprocessor lists,
processing locations and (where applicable) transfer impact/SCC or adequacy
evidence from procurement/provider owners. Do not infer a third-country
transfer solely from vendor name, and do not infer no transfer from an EU
region setting.

### Remaining blockers and gated synthetic DEV2 preparation

| Blocker | Class / owner | Closure evidence | Gate disposition |
|---|---|---|---|
| Approve per-class periods, legal-hold triggers/review, lawful bases and payload scope; resolve documented source-vs-proposal deviations above | OWNER_DECISION_REQUIRED — Product/data owners + Privacy/Legal + Audit | Signed decision in existing inventory/decision package; no configuration change implicit | STOP before retention/cleanup mutation, live processing or B07 REMOVE |
| Verify deployed durable-ledger C1A/C1B wiring and pre-serving restore gate; resolve remaining complete-inventory and source/artifact proof | DEPLOYMENT_EVIDENCE_REQUIRED — RIS runtime/privacy + platform | Source closure is implemented; fresh exact-SHA, IAM/flag/table state, complete owner inventory and authorized pre-serving rehearsal required | STOP before restore promotion, lifecycle activation or production erasure claim; B04–B06 and runtime source contracts are locally tested only |
| C1B deployed authorization and complete category inventory remain unproven; source role still lacks the owner-bound `s3:ListBucketVersions` path | TECHNICAL_EVIDENCE_REQUIRED — RIS runtime/platform | Existing DEV2 readiness report's explicit IAM boundary; reviewed deployed role/package plus complete owner-scoped inventory | STOP; do not switch default-off gates |
| Current DEV2 deployment state, synthetic-only isolation, source/package hash, owners/window and rollback/cleanup responsibility | TECHNICAL_EVIDENCE_REQUIRED + OWNER_DECISION_REQUIRED — DEV2 operator/release owner | Fresh owner-authorized read-only preflight and exact approval artifact; historical 2026-12-01 run cannot substitute | STOP; no AWS calls were made in this task |
| Executed DPAs/subprocessor and actual deployment/transfer map for AWS, Vercel/Jobsearch, Mays-Orders and enabled external providers | PROVIDER_EVIDENCE_REQUIRED — procurement/provider/service owners | Current signed documents + exact enabled endpoint/payload/location map + applicable transfer mechanism | STOP before real-data transfer or upgrade approval |
| Existing Gitleaks 1–17 owner/issuer correlation and eight Trivy HIGHs/exact-head scan disposition | TECHNICAL_EVIDENCE_REQUIRED / OWNER_DECISION_REQUIRED — Security + credential/resource owners | Existing worksheets and scanner evidence; preserve binding no-CMK/no-WAF/no-new-paid direction | Remain open; do not relabel risk acceptance as scanner PASS |

**DEV2 synthetic pre-acceptance is PREPARED, NOT RUN / NOT AUTHORIZED.** Reuse
the existing `RIS-DSGVO-DEV2-RUNTIME-READINESS-01.md` runbook and existing C1A/
C1B synthetic suite; do not create an installer or new architecture. Before
any later live synthetic step, separately require named owner/operator/window,
exact account/region/workspace/state and deployed SHA, protected-resource
baseline, confirmed synthetic-only identity/data, all flags still off until
approved, and named cleanup/rollback owner/deadline. Then run preview first;
prove no mutation, `inventoryComplete=false` for unsupported domains, fail
closed missing-ledger behavior, deletion/withdrawal restore reconciliation,
resume/idempotency, S3 versions/delete markers before metadata removal, foreign
identity denial and final fixture cleanup. Any unknown category, real data,
hash/state mismatch, active/unapproved Analysis path, or uncertain cleanup is
STOP. Local synthetic tests may be run without AWS but cannot substitute for
the later DEV2 live synthetic acceptance.

**Fresh DEV2 read-only preflight packet prepared for a later authorized task:**
the 2026-12-01 observations remain historical; no account/profile lookup or
current temporary-resource/cost check was run here. Before a live preflight,
obtain a named operator's explicit read-only scope and UTC window, then verify
the caller/account/region, installation/workspace/backend/state lineage and
serial, protected-resource baseline, deployed Lambda/API identity, package
`CodeSha` ↔ reviewed source/bundle SHA, and current runtime flags without
changing them. Read only the exact existing deletion-ledger table's status,
scoped IAM actions (including table-only strongly consistent Scan), and C1A/C1B
flag values; do not invoke routes, run Terraform, create fixtures, renew
entitlements, or alter flags. Record all outstanding DEV2 resources/cost
drivers, the named live-test window, cleanup owner/deadline and last read-only
observation. Any unavailable identity/state, hash mismatch, unknown resource,
unexpected active analysis/ATS path, enabled unapproved execution flag, missing
ledger permission/evidence, or absent cleanup owner is STOP. This packet
prepares only the read-only preflight; it does not authorize synthetic runtime
acceptance, erasure, deployment, activation or cleanup.

**Next acceptance sequence:** (1) obtain fresh owner-authorized DEV2 read-only
preflight and verify exact deployment/ledger state; (2) obtain the remaining
operator/privacy/provider decisions and separate synthetic-acceptance approval;
(3) perform DEV2 synthetic acceptance as a separate task;
(4) perform RIS-DEV acceptance separately with its own owner approval and
baseline; (5) Jobsearch acceptance is separately owned by its repository and
deployment owner. No cross-environment evidence, main merge, provider pin,
configuration activation or destroy is transferable by this document.

**Official-source access check (2026-12-07):** the two supplied EUR-Lex URLs
for GDPR CELEX `32016R0679` and AI Act CELEX `32024R1689` returned no readable
text in the web retrieval; no article-level legal conclusion is based on that
failed retrieval. They remain the designated primary-source references:
<https://eur-lex.europa.eu/legal-content/DE-EN/TXT/?from=de&uri=CELEX%3A32016R0679>
and <https://eur-lex.europa.eu/legal-content/DE/ALL/?uri=CELEX%3A32024R1689>.
BDSG §38 text was retrieved from the official German legislation portal:
<https://www.gesetze-im-internet.de/bdsg_2018/__38.html>. Its DPO assessment
still needs operator headcount/activity facts; no general appointment
conclusion is made.

## R01–R06 final delivery checkpoint — base `5c920ec` (2026-12-04)

**Overall: BLOCKED for consolidated acceptance; no gates are waived.** G01/G02 and local G06 development remain closed; this checkpoint does not reopen them. No runtime change was needed.

### R01 — Candidate 922 module profile and QA reconciliation

- **Completed on Ubuntu:** workflow [`47402108902`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47402108902) ran only `MAYS_MODULE` against exact RIS source `5a893f3252cc29af54eef655bbe93ae5a6b6d75e` and detached Candidate 922 `922e7e9873550b4e2a08e847230a57d94c03f4e7`. Python 3.14.10; candidate provenance VERIFIED; expected RIS worker-bundle SHA matched. **Profile PASS, 0 failures, 0 skips:** Lambda **600**, module builder **149** (including symlink rejection), installer **81**, seed tools **28**, Cognito backup **2**; each group PASS. Machine-readable result is in retained artifact `candidate-922-mays-module-5a893f3252cc29af54eef655bbe93ae5a6b6d75e` (30-day CI retention). This resolves the prior Windows `WinError 1314`; no code workaround was made. An initial Ubuntu attempt lacked Terraform/bundle prerequisites and was BLOCKED; the successful rerun provisioned Terraform 1.17.0 and built the declared bundle before executing the unchanged profile.
- Reconcile with existing exact-candidate evidence: wrapper contract and backend-free Terraform fmt/init/validate pass; XRepo Contract **140 + 4 subtests**, E2E **39/39** pass; Native hosted `47381458342` is **3,472/0/89** and remains BLOCKED by skips. These are separate groups; the Ubuntu `MAYS_MODULE` profile itself is complete and PASS, but none substitutes for another profile or for consolidated acceptance. Skips/live checks remain unchanged.

### R02 — Gitleaks cases

The retained exact-run worksheet assigns owners/systems for IDs 1–17 (machine credentials; P17 lifecycle; R08; Mays-Orders roundtrip; DEV2 canary/identity; ATS transport; Jobsearch API credential/APIProfiles; P22 product admin; integration-evidence provenance). Existing lifecycle records correlate **0/17** findings to a specific issued credential or fixture; IDs 12–15 require the Jobsearch credential owner, and ID 17 still requires source/path provenance. Thus all 17 remain **UNRESOLVED**—not presumed valid, invalid, expired or revoked. Do not query/test values or rotate without owner/issuer evidence and authority. Existing contextual dispositions for later IDs 18–19 do not close IDs 1–17.

### R03 — Trivy findings

Keep all eight HIGH findings open: six `AWS-0132` (Documents, Root Data, Analysis Jobs, CloudTrail bucket, Health State, Health Public), `AWS-0015` CloudTrail encryption and `AWS-0011` Health Public WAF. Evaluate them against existing SSE-S3, public-access blocks, scoped roles/prefixes, HTTPS/presign, OAC/static allowlisted health projection, CloudTrail delivery restrictions and integrity validation. The owner direction remains no-CMK/no-WAF/no-new-paid resources; it is risk acceptance, not remediation or scanner clearance. Remaining class evidence: document bytes/key/read path and version retention; Root Data payload classes/consumers; Analysis PII presence and failure/version cleanup; CloudTrail identifiers/retention; Health IDs/source and actual public projection. No application-level encryption or deployed-state proof is inferred.

### R04 — Retention proposals for joint product/privacy decision (NOT APPROVED)

Proposed starting rules below are decision inputs, not legal advice, configured TTLs or approvals. Product/privacy/legal must set the lawful purpose/basis, periods, exceptions and owner before implementation. Apply deletion at the end of purpose plus any documented legal hold; keep backups isolated and expire on a separately approved schedule.

| Data store/class | Proposed rule for decision | Existing fact / decision owner |
|---|---|---|
| Cognito identity and UserProfile | Keep while account is active; on verified account closure revoke sessions and erase profile promptly, with only a narrowly documented legal-hold record retained. | UserProfile TTL is a mechanism without universal 2-year policy; RIS identity/privacy owner. |
| CV bytes, metadata, search profiles (DynamoDB/S3 versions) | Keep while user account and matching purpose are active; on withdrawal/closure erase profile and all referenced object versions/delete markers, except explicitly linked active applications/legal hold. Propose review at 12 months inactivity; do not auto-delete until approved. | No finite document-version lifecycle; RIS product/privacy and document owner. |
| Jobsearch history | Propose 12 months after last activity, then erase; shorter period if not needed for user-facing history. | TTL enabled but duration/write format/coverage need owner confirmation. |
| WorkItems | Preserve existing 30-day operational TTL proposal for duplicate suppression; erase terminal payload at expiry (not merely rely on async TTL); cancel and minimize non-terminal payload when purpose ends. | Producers write numeric epoch expiry after 30 days; product/privacy must approve content class and interval. |
| Cursor / idempotency rows | Keep only for operational windows: cursor 15 minutes; idempotency 24 hours; ensure payload is minimized and TTL is not an authorization check. | Source operational windows, not legal approval. |
| Credentials/APIProfiles, entitlements, partner applications | Revoke immediately at expiry/offboarding; erase secret-bearing material promptly after revocation, retaining only minimal non-secret audit evidence for an approved period. | Issuer/partner owner sets actual lifecycle and legal basis. |
| Privacy receipts | Propose 1 year for minimal pseudonymous proof, then erase; never store raw personal payload/secret. | No TTL; production journal remains disabled pending owner/legal approval. |
| CloudWatch logs / SQS | Propose 30-day logs and 14-day queue/DLQ maximum, with PII minimization and shorter periods where feasible. | Some logs 14 days, others variable; queue default 14 days; confirm deployed groups/DLQ. |
| CloudTrail | Propose 90-day hot retention, then approved archive/expiry only where audit purpose/legal basis requires it; minimize or pseudonymize identifiers where feasible. | 90 days in source/docs; audit owner must attest data class and live config. |
| Backups/PITR and Terraform state | Propose a documented bounded recovery window (product decision, e.g. 35 days for backups) and scheduled expiry; exclude personal payload from state where feasible, tightly restrict state and reapply erasure after restore. | Current backup/PITR expiry and restore reconciliation not established; platform/privacy owner. |
| Mays-Orders orders/results | No RIS-side period proposed: Mays-Orders/provider owner must publish its class-specific schedule, subject-rights path and lawful retention; RIS remains a consumer. | Separate service boundary; no provider-side erasure is established. |

### R05 — Exact-source Security QA

Existing `RIS Security QA` run [`47396407961`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47396407961) scanned exact source `9d8b8a0e85864b89b68c83a06699db19bdd9bc0d`. Aggregate result **FAIL**: CodeQL completed successfully with 346 non-security-severity alerts (primarily unused imports/locals and other hygiene); the retained SARIF contains no alert with a security severity. Bandit reported 2,311 findings, including two HIGH `B103` findings in intentional credential-permission negative-test fixtures; pip-audit reported no advisories. Gitleaks reported 20 matches; the current retained SARIF metadata also identifies a worksheet/documentation hit at `docs/reports/RIS-GITLEAKS-CREDENTIAL-OWNER-DECISIONS-17.md:318`, which is not owner/issuer evidence and closes none of the original 17 cases. Trivy reported the eight HIGH findings listed above. These results remain finding-bearing/failed; no values were copied and no finding is cleared or suppressed. The scan SHA predates this delivery head `83eeee3202678509ef079f4b040087a2eb9772ab`; it is not exact-head security evidence. No actionable production-code defect was established by the reviewed findings, so no source remediation is justified. The exact-source Native-only run [`47412350223`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47412350223) is separate and does not constitute a security scan.

### R06 — Consolidated acceptance / DEV2 preparation

Technically recorded: prior G01/G02; local G06; reusable POSIX trust-anchor evidence 52/52 from Ubuntu run `47343966045` (unchanged trust-anchor source); Candidate 922 `MAYS_MODULE` Ubuntu PASS, XRepo, and Native evidence. Exact-head Native-only run [`47412350223`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47412350223) at `83eeee3202678509ef079f4b040087a2eb9772ab` completed with Candidate provenance VERIFIED, **3,475 PASS / 0 FAIL / 89 SKIP / 459 subtests / 0 collection errors**; profile remains BLOCKED by the unchanged skip gate. Remaining blockers include the failed security run at older source `9d8b8a0` (no exact-`83eeee3` full security scan) and unresolved 17 credential mappings (owner action). Product/privacy decisions: retention schedule and data-class/Orders-provider coverage. Live-only: installed IAM/S3 version purge/reinventory, deployed data/lifecycle state, and eight AWS-only checks; require separate authorization. Optional IAM-independent per-owner isolation remains defense-in-depth, not a reproduced G06 defect. No AWS mutation, pin activation, deployment, or Main merge.

## Current acceptance reconciliation — requested base `e76b181`

**Disposition: bounded C1A/C1B-v2 technical evidence is sufficient for the in-scope local path; overall DSGVO/production acceptance remains BLOCKED, not PASS.** This reconciles evidence and decisions only; it does not change architecture, scope, gates, or live state.

### Technically completed

- **G06:** Treat the shared Lambda execution role as the existing service trust boundary. API Gateway/Cognito and the RIS erasure service bind the request to the durable operation/freeze; the operation supplies tenant/user/partner/issuer; C1B selects that owner's `CVDocument` references; per-action fencing precedes version inventory/deletion; concrete versions/delete markers are re-inventoried before metadata release. IAM source is restricted to the Documents bucket and document-key shape. The 72 focused tests include the four-field cross-owner negative matrix, foreign-prefix rejection, stale-fence rejection, unreferenced-key rejection, and incomplete-delete behavior. **No concrete cross-owner bypass is shown by the reviewed source/tests under this service-role threat model.** An IAM-independent per-owner identity would be defense-in-depth, not a demonstrated C1A/C1B defect or current acceptance requirement. No live IAM/S3 proof is implied.
- **G03 evidence:** hosted `RIS_NATIVE` run `47381458342` at `adac2c5` had **3,472 pass / 0 fail / 89 skip / 459 subtests**, Candidate 922 provenance VERIFIED; its profile remains BLOCKED by the unchanged skip gate. Exact Candidate 922 XRepo Contract **140 pass + 4 subtests / 0 fail / 0 skip** and XRepo E2E **39/39** are VERIFIED. Existing candidate module wrapper evidence verifies the 16-input/26-output/IAM contract and backend-free Terraform fmt/init/validate; it is local contract evidence, not a claim that a hosted Candidate-922 `MAYS_MODULE` profile passed. Current focused C1A/C1B/S3/public lifecycle/G06/document tests: **72 passed**. C1A/C1B-v2 scope remains unchanged: inactive ATS/Analysis/parser and four `if_present` saved-plan cases are excluded only from this erasure acceptance; skips stay skips, ATS/Analysis stay inactive.
- **G04 POSIX trust-anchor tests:** reuse hosted run `47343966045` at `49b2aa3`: all 52 `tests/test_ris_admin_credentials.py` cases passed on Ubuntu, including POSIX ancestor/symlink tests. The later `e76b181` delta does not modify that trust-anchor code; this evidence remains applicable. Do not list POSIX execution as an open blocker.

### Actual local security / evidence blockers

- **G03 overall Native profile:** still BLOCKED by 89 skips and missing profile prerequisites/context; classify them against C1A/C1B-v2 and resolve only in-scope requirements through their existing owners. No skip can be counted as PASS. The 8 AWS-only nodes remain NOT RUN pending live approval.
- **G04 exact-source security status:** latest recorded full security run is `47343921662` at `49b2aa3`, not `e76b181`; it reported an overall FAIL (Bandit 2,301 findings, Gitleaks 20 SARIF alerts, Trivy 8 HIGH, CodeQL job success, pip-audit 0 advisories). No fresh exact-`e76b181` scan is recorded, so current aggregate scanner status is unverified. Keep all raw alerts visible; do not infer the 17 owner-sensitive Gitleaks matches are usable credentials or close them without the existing owner/issuer/fixture evidence. The eight Trivy findings remain scanner-open under the binding no-CMK/no-WAF/no-new-paid decision; that risk decision is not scanner clearance. No new source-level defect was identified in this reconciliation.

### Outstanding product / privacy decisions

- Approve lawful basis and class-specific retention/deletion schedules in `RIS_PRIVACY_DATA_INVENTORY_V1.md`. Orders and authorized result retrieval belong to Mays-Orders; RIS WorkItems can contain opaque personal input/results and retain terminal data for duplicate suppression. Their 30-day TTL is operational/asynchronous, not legal approval or immediate erasure. No blanket Orders or WorkItem deletion is proposed.
- Confirm Mays-Orders/provider-side retention and subject-rights coverage for RIS-originated Orders/results, plus data-owner classification of CV/document, profile/search/application, log/audit, receipt and backup data. No RIS-side provider erasure is established by this task.

### Live-only acceptance

Separate owner/operator authorization and current deployed-state verification are required for installed IAM behavior, S3 version purge/reinventory against real resources, production freeze/cutover/erasure flags, and the eight AWS-only checks. No plan, apply, activation, deletion, or deployment is authorized here.

### Optional future security improvement

Independent per-owner IAM credentials/tags could reduce impact if trusted application code or the shared Lambda role is compromised. Under the existing service-role trust boundary plus verified owner/fence checks, this is additional isolation, not a concrete vulnerability established by the current C1B path; no new authorization architecture is proposed.

## Historical checkpoints retained for audit (not current disposition)

**Final consolidation at requested base `5382555` (2026-12-04): NOT READY / NO-GO.** Existing G06 correction is accepted as source-only: C1B uses the verified erasure operation/freeze and owner-scoped `CVDocument` references; S3 list-version and delete-version IAM grants are restricted to document-key shapes. The 55 earlier focused tests are preserved. Added explicit negative coverage for mismatches in each owner binding (`user`, `tenant`, `partner application`, `issuer`); current focused C1A/C1B/S3/public lifecycle/IAM/document suite: **72 passed**. Existing S3 adapter tests also reject a foreign prefix before any request, stale fences before S3 calls, and incomplete deletes; C1B rejects unreferenced keys. This verifies the application authorization path in local synthetic tests, **not an IAM-independent per-owner boundary**: the shared Lambda role can address any matching document key if application fencing is bypassed. No independent identity architecture is authorized. No live/deployed verification.

**G03 evidence against approved C1A/C1B-v2 scope:** hosted Native run `47381458342` at exact `adac2c5`: **3,472 passed / 0 failed / 89 skipped / 459 subtests**, Candidate 922 provenance VERIFIED; profile remains BLOCKED by the unchanged skip gate. Exact Candidate 922 XRepo evidence: Contract **140 passed + 4 subtests / 0 failed / 0 skipped** and E2E **39/39**, provenance VERIFIED. Scope-relevant focused erasure tests now pass 72/72 locally. Therefore the erasure-specific test evidence is positive, but the aggregate Native/acceptance gate is not PASS. Preserve all skips; C1A/C1B-v2 excludes inactive ATS/Analysis/parser requirements and four `if_present` saved-plan fixtures only. ATS/Analysis must remain inactive; eight AWS-only checks remain for separately authorized Live acceptance.

**G04 and retention:** no further source-level security finding was proven safely remediable within this scope. Existing security closure remains BLOCKED: Gitleaks IDs 1–17 need owner/issuer/fixture evidence (0/17 closed); all eight Trivy HIGH findings remain open under the binding no-CMK/no-WAF/no-new-paid decision; POSIX checks and a fresh exact-head scanner run remain outstanding. Retention inventory is reconciled to source, not approved by law: Orders are Mays-Orders-owned; WorkItems may store PII in opaque input and results and retain terminal data for duplicate suppression, with operational 30-day TTL (asynchronous, not legal approval); CVDocument metadata and referenced S3 versions use the existing bounded C1B path; UserProfile/search/job/application records, logs/audit, receipts and backups retain the per-class review gaps in `RIS_PRIVACY_DATA_INVENTORY_V1.md`. No blanket Orders/WorkItem deletion is authorized or implemented.

**Remaining C1A/C1B-v2 acceptance criteria:** (1) exact-source supported Linux/Python 3.14 Native run with the approved isolated Mays context and unchanged skip policy; (2) classify remaining Native skips against v2 and resolve any in-scope failures only through owning contracts; (3) owner disposition and exact-head security evidence for G04; (4) data-owner/legal approval of class-specific retention and provider-side Orders/result handling; (5) separate operator/owner approvals and authorized live/deployed verification before erasure can be called production-ready. No AWS mutation, pin activation, deployment, Main merge, new resource, or broad deletion occurred.

**Bounded blocker continuation (2026-12-04; workflow source `62f03b71`): NOT READY / NO-GO.** G03 fix `b4bfb69` makes the Native-only Ubuntu job verify exact registered Candidate 922 provenance only; `MO_ORDERS_SRC` stays empty for Native processes. Hosted run `47365002293`: Candidate 922 provenance VERIFIED, but RIS_NATIVE **3,441 passed / 21 failed / 89 skipped / 459 subtests**; profile remains FAIL/BLOCKED. Failures are in Addition/agent-body/package-evidence, worker profile/entitlement, order-result forwarding, and a bundle-manifest digest check; see uploaded `RIS_NATIVE.json`. No skip-policy change or failure suppression. G04 focused changes harden XML parsing with `defusedxml` and make legacy S3 document erasure fail closed; relevant tests 57/57 pass. Focused Bandit has no B314; 52 LOW remain. The source retention addendum identifies WorkItem ISO `expiresAt` versus DynamoDB epoch TTL mismatch and owner/legal approval gaps. G06 presents three options and recommends evaluating Cognito Identity Pool-issued owner-bound credentials, but that architecture/resource is not approved or implemented; keep `s3:ListBucketVersions` denied. All 17 Gitleaks cases and eight Trivy HIGH findings remain open. No AWS/credential action, deployment, pin activation, paid resource, Main merge, or gate/skip change. See G04 closure report, G06 owner IAM review, and privacy inventory addendum.

**Latest checkpoint — G03/G04/G06 final remediation integration (2026-12-04; tested RIS source `49b2aa37e082f1bf4c95650785f29a395ee1d315`): NOT READY / NO-GO.** Three isolated workgroup commits were reviewed and integrated separately: G03 `f90b134` (Addition evidence regenerated by the existing producer), G04 `e16a8b9` (verification blockers documented; no unsafe closure), and G06 `41a2ae4` (independent IAM owner binding unavailable; retain fail-closed deny). Candidate 922 remains exact and verified; local `XREPO_CONTRACT` passed **140 + 4 subtests, 0 failed/skipped**, and `XREPO_E2E` passed **39, 0 failed/skipped**, with provenance VERIFIED. Active Orders pin remains `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`. On integrated source `41a2ae4`, `RIS_NATIVE` passed **3,406 / failed 0 / skipped 142 / 459 subtests**, but is BLOCKED. Exact-source Ubuntu/Python 3.14.10 CI on `49b2aa3` (`47343966045`) passed all 52 `tests/test_ris_admin_credentials.py` cases, including POSIX ancestor/symlink checks, and reached **3,459 passed / 0 failed / 89 skipped / 459 subtests**; Native remains BLOCKED because exact pinned Mays provenance is absent and 89 context/platform skips remain. Separately, exact-source security workflow `47343921662` completed on `49b2aa3`: CodeQL and pip-audit passed (0 dependency vulnerabilities), while the overall gate failed; Bandit reported 2,301 findings, Gitleaks 20 SARIF alerts, and Trivy 8 HIGH findings. These findings are not cleared; no secret values were copied into the repository. Addition's hash-bound evidence requires LF checkout bytes; `.gitattributes` pins LF for its evidence/report, and focused dependent routing/worker tests passed **173/173**. G04 still needs owner/lifecycle/data-retention dispositions for all 17 original Gitleaks candidates and all eight Trivy HIGHs. G06 remains open: the shared role/self-assumed tags cannot provide an IAM-independent owner identity; `s3:ListBucketVersions` stays denied. C1A/C1B v2 acceptance is **NOT READY**. No AWS mutation, credential operation, deployment, active pin change, paid resource, or Main merge occurred. Local exact reports are `docs/reports/dsgvo-ris-native-final-remediation.json`, `docs/reports/dsgvo-xrepo-contract-922-final-remediation.json`, and `docs/reports/dsgvo-xrepo-e2e-922-final-remediation.json`; hosted run artifacts remain attached to [Native run 47343966045](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47343966045) and [security run 47343921662](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47343921662). Detailed G06 options are in `RIS-DSGVO-G06-OWNER-IAM-REVIEW-01.md`.

**Latest checkpoint — controlled Orders reintegration Phase 2 (2026-12-04; RIS `81acac1`):** target `feature/ris-mo-dsgvo-integration-05` was fast-forwarded from `8e87289883e232b64bd1a9df9ee81b47c10d58b0` to verified integration `81acac15e2fd1db59bd87477ec61615125935597` using `--ff-only`. Backup `dae1d9c309c14e6e23a30c93c799fd4e5420dd5f` remains unchanged and was not a merge input. QA candidate is `922e7e9873550b4e2a08e847230a57d94c03f4e7` (`mo-ris-dsgvo-integration-05` / `0.1.0-alpha.2`); its exact source/artifact provenance is verified. The active runtime/builder pin remains `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`.

The candidate module was regenerated through the existing RIS candidate wrapper from the exact clean candidate checkout; manifest source is `922e7e9…`, copied Lambda ZIP SHA-256 matches `26bef41399a9692433728a343a6005ff1e3d6ba776a7fc57fff39539aebd555d`, and the wrapper's 16-input/26-output/IAM contract plus Terraform fmt, backend-free init and validate passed. On the resulting RIS HEAD, `XREPO_CONTRACT` passed **140 tests + 4 subtests, 0 failed/skipped** and `XREPO_E2E` passed **39, 0 failed/skipped**, both with candidate provenance VERIFIED. Exact reports: `docs/reports/dsgvo-xrepo-contract-922-phase2.json` and `docs/reports/dsgvo-xrepo-e2e-922-phase2.json`. This supersedes the prior candidate-specific `0709a7e` missing-`owner_assertion` XRepo result only: Candidate 922 contains `owner_assertion.py`, and the bound XRepo contract test passes. It does not activate that candidate or change the runtime pin.

**Overall DSGVO remains NOT READY / NO-GO.** These integration results do not close G06's owner-bound version-list permission, G04's 17 unresolved credential findings/eight Trivy HIGH findings and data-class/retention evidence, outstanding live/owner approvals, or the blocked aggregate Native gate. C1A/C1B acceptance criteria v2 remain in force; ATS/Analysis stay inactive and skipped/unrun tests are not PASS. No AWS mutation, credential operation, deployment, erasure activation, active pin change, paid resource, or Main merge occurred. Phase 3 may continue only against the existing master orchestration and actually remaining DSGVO tasks.

## Task D — retention proposals and remaining product decisions (2026-12-05)

Reuse the store-specific proposals in R04 and the source reconciliation in
`RIS_PRIVACY_DATA_INVENTORY_V1.md`; do not create a second retention schedule.
The outstanding decisions are approvals/classifications, not evidence that
existing mechanisms or already-proposed periods are absent:

- RIS product/privacy/legal owner: approve or amend each applicable R04 purpose,
  lawful basis, period, exception/legal-hold rule, and deletion owner for
  identity/UserProfile, documents and profiles, Jobsearch history, WorkItems,
  credentials/entitlements, receipts, logs/queues, CloudTrail, and
  backups/PITR/state. Specifically attest actual payload classes and write/TTL
  coverage for UserProfile, Jobsearch, WorkItems and operational rows; document
  versions have no finite lifecycle period, receipts have no TTL, and backup
  restore reconciliation is not established. These are the remaining RIS-side
  ungoverned retention details; do not infer approval from operational TTL or
  configured source values.
- Mays-Orders/provider owner: supply the provider-side Orders/results purpose,
  class-specific retention/deletion schedule, subject-rights route and evidence
  for RIS-originated data. RIS has no provider-side erasure authority or
  established provider deletion evidence.
- Data/audit owners: classify identifiers and approve the proposed CloudTrail
  hot-retention/archive rule; platform/privacy owner to approve bounded
  backup/PITR and Terraform-state handling and restore-time reapplication of
  erasure. Confirm deployed configuration separately where the proposal relies
  on it.

Existing 15-minute cursor, 24-hour idempotency, 30-day WorkItem, two-hour
Analysis application TTL/one-day backup lifecycle, 14-day queue default, and
configured log periods describe operational controls only; they are not new
retention gaps or legal approvals. Preserve lifecycle flags, TMP-S3, idempotency,
WorkItem behavior, and transport deadlines. No new architecture or lifecycle
change is authorized by this decision bundle.

**Phase 3 / G05 local acceptance precheck (2026-12-04; base `79fe394`): NOT READY / NO-GO.** G03 Native rerun after supported bundle generation: **3,386 passed / 20 failed / 139 skipped / 459 subtests**, provenance BLOCKED because exact pinned Mays checkout/context is absent. Report binds isolated runner source `7fcca5bb2164ccf0123016318f38011cfcfc08d7`, documentation-only relative to `79fe394` (runtime/test sources unchanged). Two evidence failures plus 18 dependent Addition/worker/order execution failures remain; current Addition package evidence is stale/missing and the fail-closed privacy gate rejects execution. Existing audit documents the bootstrap cycle; no unapproved test-only permit or evidence fabrication is acceptable. Exact JSON: `docs/reports/dsgvo-ris-native-7fcca5b-diagnostic.json`; focused C1A/C1B/public-lifecycle tests 22/22 pass. G04 made bounded source progress in the existing RIS credential authorization path, but POSIX checks (16 Windows skips), exact-source scanner run, all 17 Gitleaks owner decisions, eight Trivy HIGH findings, and data-class/retention approvals remain open. G06 is **not integrated**: review of `e0f57a1` found its shared Lambda role can self-assume while supplying arbitrary owner session tags; those application-supplied tags do not establish an independently trusted IAM owner boundary. Existing deny/fail-closed behavior is retained. Root Terraform `fmt -check -recursive` and `validate` pass locally with existing provider deprecation warnings; this does not establish G06 authorization. Candidate 922 XRepo evidence remains valid and reused. G05 is prepared only as this local precheck; acceptance criteria are unmet. Details: `RIS-DSGVO-G03-NATIVE-QA-CHECKPOINT-2026-12-04.md`, `RIS-G04-SECURITY-CLOSURE-01.md`, and `RIS-DSGVO-CONTROLLED-ORDERS-REINTEGRATION-02-EXECUTION_LOG.md`.

**G04 source remediation checkpoint (2026-12-04):** hardened the existing RIS
admin authorization trust-anchor path against symlinked files/ancestors and
group/other-writable ancestor directories; focused Windows tests: 36 passed /
16 platform skips.
POSIX-specific verification and a fresh exact-source scanner run remain
pending. This does not resolve any owner-only Gitleaks/Trivy issue or change
NO-GO; see `RIS-G04-SECURITY-CLOSURE-01.md` and security triage.

### Historical pre-integration checkpoint (2026-12-03)

**Final recheck at RIS task HEAD `9425dcf`: NOT READY / NO-GO.** G02 fix `f7fd7b0` could not be safely transplanted onto registered candidate `0709a7e`: histories diverge at `9627eb2`, with overlapping order-service/privacy changes. The then-registered candidate remained 15 PASS / 1 ERROR; no new candidate SHA or pin activation. G06 kept `s3:ListBucketVersions` denied because the shared role had no owner-bound IAM context. G04 closed 0/17 original credential findings; eight Trivy HIGH findings and owner data-class/retention evidence remained open. Criteria v2 remained in force; Native remained BLOCKED and excluded/skipped tests were not PASS. Common focused RIS tests: 70 passed; Terraform fmt/init/validate passed with deprecation warnings. Details and exact manual owner asks are in the final section of `RIS-DSGVO-DEV2-LIVE-PREFLIGHT-01.md`. No AWS mutation, credential operation, deployment, erasure, active pin change, or Main merge.

**Final Completion Orchestrator — Lean Product Acceptance (2026-12-03; branch `feature/ris-mo-dsgvo-integration-05`):** G01 Orders parity remains complete; no new Orders version. Exact-node QA runs tested RIS code baseline `c4e09bb3e2194730a66692930e6b7ff4b5791f80` against registered Mays candidate `0709a7e99c07dc3e69f5e1138fb97cfdc4f997b9`: MODULE_BUILD [`47141313931`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47141313931) **9/9 PASS**, XREPO_E2E [`47141313994`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47141313994) **39/39 PASS**, XREPO_CONTRACT [`47142007854`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47142007854) **15 PASS / 1 ERROR / 0 SKIP**. The exact registered candidate still lacks `owner_assertion`. A separate provider task branch `f7fd7b09cbabf1b230ffa0feb366028a931d61d7` implements the owner-approved verifier and atomic existing-table idempotency; 11 focused tests + 251 Lambda tests and the exact RIS contract node pass against that branch. It is not integrated or active; current registered-candidate result remains 15/1 and no pin was activated. Eight LIVE IDs remain NOT RUN. The original Native run remains 3,444/0/89 BLOCKED. **C1A/C1B acceptance criteria v2 (approved by explicit owner instruction at `d0f6b7b`):** parser/ATS/Analysis (while ATS/Analysis remain inactive) and four `if_present` saved-plan fixtures are out of current erasure acceptance scope, with no functional/security dependency identified in reviewed evidence. All 13 parser and four plan skips remain visible; tests and aggregate Native gate are unchanged (still BLOCKED). Any separately approved deployment still needs fresh plan/hash review. See Acceptance-11 for versioned criteria and boundaries; this scope approval does not authorize a live test, plan, apply, deployment, erasure, or gate/skip-policy change.

G04: worksheet action groups remain open; lifecycle evidence correlates zero of Gitleaks 1–17; all eight Trivy findings remain open, no-CMK/no-WAF/no-new-paid is binding, and no application-side PII encryption is evidenced. Owner-side issuer correlation/rotation and data-class attestations remain pending; no Gitleaks candidate is closed. G06 permission correction `987f962` adds only cutover-table `dynamodb:GetItem`; removes shared-role `s3:ListBucketVersions` because the current shared-role context cannot bind the runtime-derived tenant/user prefix to IAM. The offline regression now checks owner-prefix construction and confirms version listing remains absent. Versioned erasure remains fail-closed; least-change disposition is to retain the deny absent an already-supported owner-bound IAM identity, rather than grant a wildcard. Linux builder run [`47154717356`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47154717356) at task source `3ede06e` passed the full pinned `ris-dev2` build, fmt, isolated init and validate; focused builder tests 18 passed. Final integrated RIS source combined acceptance: **70 focused tests passed** (builder/root contracts, G06 IAM, upload-race/quiescence), plus root Terraform fmt/init/validate passed with provider deprecation warnings. Runtime changes are test-only; the code remains fail-closed for legacy/direct PUT, `COMPLETING`, and unknown MPU outcomes. DEV2 is **NOT READY / NO-GO**: G02 verifier branch is not integrated/active, trusted JWKS/issuer/audience configuration is not deployed; G06 owner-bound version-list permission remains absent; G04 credential/data-class owners remain open; seven DEV2 approvals are not granted. No live/AWS mutation, rotation, pin activation, deployment, erasure, or Main merge.

**RIS-DSGVO security-decision and QA checkpoint (2026-12-03): owner decision recorded; all security gates still FAIL.** Binding direction: no new WAF, no additional CMKs and no additional paid AWS resources; incremental resource cost is $0/month, existing service usage costs are unchanged. Existing transport TLS, S3 SSE-S3, scoped authorization, OAC/CloudFront isolation and CloudTrail delivery/integrity are source/historical evidence only; no application-side PII encryption implementation was found in the tracked runtime. Data owners must identify the exact existing encryption routine/commit/key custody/read path for each claimed data class or explicitly confirm TLS + SSE-S3 + authorization is the accepted basis for CVs, Root Data and Analysis payloads; CloudTrail identity retention and health-content schema are separate owner checks. Hosted run `47107311920` on `72b73ab` executed local DynamoDB tests 39/39; candidate RIS_NATIVE improved from 128 to **89 skipped** (3,441 passed, 0 failed) after passing the loopback endpoint, but remains BLOCKED. Exact candidate XRepo 135/0, E2E 39/0 and module/build groups passed. The integrated active-pin baseline remains 134/1. Security QA remains FAIL with 2,605 alert rows: Bandit 2,235 (B103 fixtures retained, exit 1), CodeQL 343 (job passed), Trivy 8 HIGH, Gitleaks 19, pip-audit 53/0. Gitleaks ID19 is a verified synthetic local test marker; ID18 is documentation prose false-positive, and both raw findings remain. The 17 original credential candidates still need owner dispositions. No suppression, AWS change, deployment, pin change, erasure activation or Main merge. Parser artifact, profile-scoped skip-policy, optional plan fixture, live AWS test and data-class evidence actions are detailed in the Acceptance-11 owner report.

**Acceptance 11 owner decision/cost addendum (2026-12-03; `3fb5dd7`): CONTROLLED CANDIDATE REVIEW APPROVED; DSGVO/provider acceptance BLOCKED.** The RIS release/provider owner approved review of the existing alpha.2 candidate only; the active old-pin owner-scope defect remains separately FAIL and no pin change or gate exception is approved. Gitleaks IDs 1–17 are individually triaged in the consolidated packet, but all 17 remain unresolved absent owner-authored synthetic/revoked/rotation proof. Proposed KMS least-cost layout is four CMKs per environment (private documents, root data, analysis jobs, CloudTrail/audit) with S3 Bucket Keys; published fixed key fees estimate $4/month per environment/$8 combined plus usage, existing-object migration and data-dependent costs. Health State/Public each have a conditional 90-day SSE-S3 risk-acceptance proposal only after data-owner confirms aggregate non-personal content. Public Health WAF likewise has a conditional no-WAF option with compensating controls, or minimal estimate of ~$7/month/env + $0.60/million requests through 2027-01-31. Bandit B103 fixture tests remain unchanged; formal policy classification awaits Security QA. Exact commit `3fb5dd794dadbe3ba84c6ffdb47518eb801071b1` has no Hosted run; dispatching current workflow would run full gate, so targeted verification remains open and no full UPGRADE_GATE was initiated. See [`MAYS-XREPO-DSGVO-CANDIDATE-ACCEPTANCE-11-OWNER-APPROVALS.md`](../reports/MAYS-XREPO-DSGVO-CANDIDATE-ACCEPTANCE-11-OWNER-APPROVALS.md). No AWS change, apply, pin movement or erasure activation.

**Acceptance 11 blocker-resolution update (2026-12-03; branch continuation from `a320006`): STILL BLOCKED / OWNER DECISIONS REQUIRED.** A verified runner/config correction now forwards only an explicit valid loopback DynamoDB Local endpoint into isolated RIS child jobs; arbitrary endpoints remain stripped and the network guard remains enforced. Focused runner tests: 10 passed; Linux profile verification is pending, so do not claim the 39 integration skips in RIS_NATIVE are resolved yet. Candidate/Bundle verification stays intact. The active-pin owner-scope failure remains a distinct known-baseline FAIL under the existing provider-upgrade contract; candidate XRepo passes, but the RIS release/provider owners must decide whether to authorize candidate upgrade review while the active pin stays unchanged. Consolidated decisions for existing Gitleaks rows 1–17, KMS findings, WAF, Bandit fixture classification and the known dependency-audit PASS are in [`MAYS-XREPO-DSGVO-CANDIDATE-ACCEPTANCE-11-OWNER-APPROVALS.md`](../reports/MAYS-XREPO-DSGVO-CANDIDATE-ACCEPTANCE-11-OWNER-APPROVALS.md). No owner decision is presumed. Full UPGRADE_GATE is deferred until these approvals and residual technical prerequisites are resolved; no pin change, AWS mutation, activation or erasure.

**Candidate Acceptance 11 continuation (2026-12-03): BLOCKED — exact-head hosted gate completed, acceptance denied.** Run `47085170052` tested RIS HEAD `dea2fab20ad0bdc299a9a06e9a184c41f824f019` against exact Orders alpha.2 `0709a7e99c07dc3e69f5e1138fb97cfdc4f997b9`; candidate provenance VERIFIED. Worker baseline matches actual/expected digest `4704cb5ba658e0d0a88c303503634ae4fbe7038472a94c6d634b0e4e8520b83f`; all three bundles reproduced in independent clean clones, and DynamoDB Local passed 39/39. Candidate groups PASS: Lambda 593, Module Builder 134, installer 81, seed tools 28, Cognito backup 2, candidate XRepo Contract 135 + 4 subtests, XRepo E2E 39, RIS builder contract 60, generated artifact 9. Remaining candidate blockers: RIS_NATIVE 3,400 passed / 0 failed / 128 skipped / 459 subtests (all skips unexpected). Separate integrated baseline also fails XRepo Contract 134/1 at the active-pin scoped-owner test; candidate contract passes. Security QA fails Bandit/dependency-audit job, Gitleaks, and Trivy; CodeQL passes. Existing Gitleaks owner decisions and Trivy KMS/WAF decisions remain unresolved; no suppressions, gate weakening, AWS mutation, activation, or erasure. Active Orders pin `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` unchanged. The post-run documentation commit requires a fresh exact-HEAD gate; no acceptance claim is authorized.

**Current checkpoint — RIS-DSGVO-REPOSITORY-BOUNDARY-FIX-01 (2026-12-02): target test fixed; native suite has no failures, unified gate remains BLOCKED.** The receipt factory/journal imports were moved out of `PartnerProfileRepository` into `jobsearch/privacy_receipt_adapter.py`; the prepared receipt Put remains part of the same DynamoDB transaction as the profile write. Focused boundary + receipt transaction tests: **55 passed**. Python 3.14 `RIS_NATIVE`: **3,391 passed, 0 failed, 137 skipped, 459 subtests**, no collection errors. The test `test_repository_module_has_no_agent_or_model_import` passes. The unified runner reports BLOCKED because Windows-scoped skips are marked unexpected and the current worker zip differs from the runner's baseline `f78745f…`; these gates were not changed. All nine package evidence/report pairs were refreshed and verified against the final bundle; each integrity status is PASS. Final `--bundle all` is reproducible with hashes worker `4704CB5BA658E0D0A88C303503634AE4FBE7038472A94C6D634B0E4E8520B83F`, analysis `B3FAD4EB2DF8C857A91E22B4F086C8A5AD2565B27C8CD6D4B7FB47E0381207DC`, reader `86C0DCC75D0330B9D667D9DEFA4D2F57D6FA2AE8DA374C75A444869171AF8097`. Hence STOP — RIS_NATIVE VERIFIED is not claimed. No AWS mutation, activation, pin change, or Main merge.

**06D continuation — C checkpoint:** the partner CV API preserves the response DTO while using durable multipart ticket IDs under the ledger gate; direct PUT remains a compatibility path only while the gates are off. See the 06D final C/D evidence below; runtime reconciliation and D builder wiring have since been added locally. No AWS action; flags remain off.

**06D continuation — D checkpoint:** production composition now wires the existing operation/freeze/profile/ticket/cutover/phase repositories, persistent 960-second quiescence lease and production S3 version adapter behind all explicit flags. Owner MPU inventory is paginated, aborted/re-listed for bounded reconciliation, includes orphan sessions, and is rechecked after final S3 inventory. `UPLOAD_CUTOVER_ID` is Terraform-configurable but defaults blank; erasure flags default false. Focused 06D integration: 118 passed. Terraform local init/validate/fmt passed; bundles rebuilt twice identically (agent `E47DA9D3ADA021B93A18770EC6035293CE9E1E07FB2B682B5737E302529568F1`, analysis `37C20EAECEBE3BCDD5519D28C1768826E43DC01ABD8E1ED0B693BCBBC3B98F0F`, reader `86C0DCC75D0330B9D667D9DEFA4D2F57D6FA2AE8DA374C75A444869171AF8097`). Full regression is not green in this environment (missing Python 3.15 `moto`/`requests`; excluding those modules 3,235 passed, 60 failed, 176 skipped, 459 subtests; Python 3.14 lacks pytest). Do not claim STOP-ready or request live approval until full tests pass in supported 3.14 environment. No AWS mutation or activation; ATS WorkItem and unbound DLQ remain untouched.

**06D-QA addendum:** dependency setup and nine-package evidence refresh are complete. Supported Python 3.14 native and pinned XRepo results, classifications, exact remaining failures and final bundle hashes are in the current checkpoint and 06A report. Focused result is 121 passed. The two remaining contract failures predate/outside A–D; keep this checkpoint blocked and execution flags off.

**Current checkpoint — RIS-DSGVO-PRODUCTION-WIRING-06C (2026-12-02): BLOCKED — production wiring not implemented; live approval not ready.** Continuation and exact blockers are recorded in [`RIS-DSGVO-FINAL-ACCEPTANCE-06A.md`](../reports/RIS-DSGVO-FINAL-ACCEPTANCE-06A.md). Reused 06B and branch `feature/ris-mo-dsgvo-integration-05`, start `6e5c74d`; no AWS operations. The exact unmet prerequisites are: (1) ticket table has only `resourceId` PK and no owner-scoped query; ledger has no list-by-owner, and direct presigned PUTs lack durable in-flight action tracking/bounded completion after ticket expiry; (2) `UploadCutoverRepository` cannot read persisted cutover evidence; (3) no runtime source proves active S3 uploads are zero. Existing freeze only blocks new ticket registration; it cannot prove an already authorized PUT is finished. No local S3 implementation was promoted and no architecture/schema/protocol was invented. Refreshed all nine stale active synthetic package evidence/report pairs through existing isolated `privacy-evidence` routine; package material suite: 3 passed. Focused erasure suite: 45 passed. Broad privacy/R08/profile/API run: 248 passed, 326 subtests, no failures. Bundles reproducible; agent bundle SHA-256 `A1CE676AC6EB908B0DC7BD28C99F0F2F35F279E429A271CD6046821E6429248D`. Exact existing synthetic route sequence and blocked live packet are documented. ATS entitlement not required. `e2e-ats-3af7ce08bd99` and unbound DLQ remain separate ownership gates; no retry/redrive/correction. No AWS mutation, activation, Terraform, `ris-dev`, destroy, provider pin change, or Main merge.

**Previous checkpoint — RIS-DSGVO-FINAL-ACCEPTANCE-06A (2026-12-02):** read-only execution-gate preparation based on `849f9a4`; no broad discovery. Targeted WorkItem status scan saw 11 COMPLETED, 2 DEAD_LETTER, 1 RUNNING, and 1 status-less row; one approximate visible message remains in the Work DLQ. Existing reports bind three WorkItems to historical synthetic runs, but `e2e-ats-3af7ce08bd99` has no report match and the current DLQ message was not read; therefore it is **not proven** that all open state is exclusively historical synthetic. No receive, redrive, retry, repair or deletion. Fresh targeted runtime evidence: ATS catalog INACTIVE; Analysis catalog/Lambda ACTIVE, synthetic mode true with expired `2026-11-26T17:40:28Z`; erasure flags remain off. Production public lifecycle/fencing wiring is still absent per the reused runtime-readiness evidence, so flags alone cannot enable acceptance. Bundled owner-approval request was prepared but NOT GRANTED. 261 passed / 326 subtests was historical offline evidence, not live acceptance. No AWS mutation, invocation, Terraform, `ris-dev` action, cleanup or Main merge. Required sequence: close open-item identity/recovery gate → approved runtime/readiness and DSGVO E2E → separate approved `ris-dev2` teardown → only then prepare the protected `ris-dev` upgrade.

**Current checkpoint — RIS-DSGVO-DEV2-LIVE-PREFLIGHT-01 (2026-12-01):** baseline `e72ed9f`; report [`RIS-DSGVO-DEV2-LIVE-PREFLIGHT-01.md`](../reports/RIS-DSGVO-DEV2-LIVE-PREFLIGHT-01.md); existing readiness report updated with link. Read-only AWS identity verified as account `262370457690`, region `eu-central-1`, profile `default`, principal `devnemo`; `TF_WORKSPACE=ris-dev2`. Canonical DEV2 state is serial **79**, lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, 288 state entries/291 instances, last modified Nov 28; the lock table and erasure stores are ACTIVE, operation/phase tables currently report 0 items. Existing canary user `ris-dev2-canary-07` and active tenant-matched Partner/APIProfile binding are present; prior 04 test identity is absent. Documents bucket versioning is Enabled. Erasure feature flags remain false; route exists but deployed `ris-dev2-dev-agent` package hash `UHvBfbny7gky5C3gOaUIqz8B47srVRDqefLlT5WzpY0=` is not mapped to this Git SHA. **NO-GO:** live `ats-agent` is INACTIVE, but `analysis-agent` and its Lambda are ACTIVE; Analysis synthetic mode remains true with expired configured expiry. No activation/deactivation, AWS mutation, Terraform, data creation, invoke, credential use, or `ris-dev` action occurred. Minimal runtime gap is production builder + production-grade durable fencing/quiescence binding; existing tables and basic IAM permissions are already present. The report includes a bundled approval template marked NOT GRANTED. Prior **261 tests / 326 subtests** evidence is preserved, not rerun. Mays pin `db4f9e7` remains unchanged.

**Current checkpoint — RIS-DSGVO-DEV2-RUNTIME-READINESS-01 (2026-12-01):** baseline `b49c69f`; report [`RIS-DSGVO-DEV2-RUNTIME-READINESS-01.md`](../reports/RIS-DSGVO-DEV2-RUNTIME-READINESS-01.md). Review found the existing versioned S3 adapter already handles continuation markers, versions/delete markers, explicit `VersionId` deletion, prefix ownership, and before-action fencing; C1B scopes it to owned document keys and delays metadata release; durable C1A/C0F checkpoints already support resume. The concrete gap was AWS Botocore contract coverage, now added with offline Stubber tests for pagination, delete markers, foreign-prefix/stale-fence rejection, and partial S3 error propagation: **5 passed**. Focused selection **103 passed / 326 subtests / 0 skipped**; expanded preserved selection **261 passed / 326 subtests / 0 skipped**, including the previous 256-test set. No production adapter was found: current adapter remains `local_only`, public builder remains fail-closed, and no AWS calls or activations occurred. Report includes a gated DEV2 synthetic-data live-acceptance runbook; it is not authorization. Mays-Orders provider request and Gitleaks owner decisions stay separate.

**Current checkpoint — RIS-DSGVO-DEV2-PUBLIC-LIFECYCLE-01 (2026-12-01):** baseline `d43b5d6`; code checkpoint `fc0dea4`; report [`RIS-DSGVO-DEV2-PUBLIC-LIFECYCLE-01.md`](../reports/RIS-DSGVO-DEV2-PUBLIC-LIFECYCLE-01.md). Focused local synthetic selection: **256 passed / 0 skipped / 326 subtests**, zero failures. Existing 228-test evidence was preserved and rerun. Public preview now inventories supported scoped categories (partner profiles/CV metadata, UserProfile, ApplicationV1), reports unknown reads as UNKNOWN, and explicitly lists unsupported categories. Execute/resume/inspect route modes reuse existing durable operation/freeze repositories and C1A/C1B components. Synthetic public-route proof covers preview → execute → process interruption after persisted checkpoint → repository reconstruction/resume → inspect; also foreign access, body spoofing, replay, same-subject parallel execute, partial/incomplete status, S3 versions/delete markers, and CRUD receipt rollback for create/update/delete. **Production remains BLOCKED:** lifecycle builder fails closed because current fenced S3 adapter is local/test-only; all operation/freeze/S3/quiescence/upload/receipt production flags remain disabled. No AWS/DEV2 mutation, activation, Jobsearch federation, RIS-DEV change, provider-pin change, or Mays/Gitleaks handoff change. Preserved DynamoDB Local evidence remains unchanged.

**Current checkpoint — RIS-DSGVO-DEV2-PREACCEPTANCE-03 continuation (2026-12-01):** baseline `9ff9ea4`; tested commits `8705665` (preview), `644791a` (C1A/C1B synthetic tests), and `771e329` (atomic CRUD receipt emission). Report: [`RIS-DSGVO-DEV2-PREACCEPTANCE-03.md`](../reports/RIS-DSGVO-DEV2-PREACCEPTANCE-03.md). Verdict **PARTIAL / BLOCKED**. Affected local synthetic privacy/profile selection: **228 passed / 0 skipped / 4 subtests**, zero failures. Public preview is non-mutating and inventory-incomplete. The formerly skipped cases execute; synthetic C1A resume and C1B version/hierarchy coverage do not establish public erasure wiring. Atomic receipt puts are integrated into profile create/update/delete transactions and synthetic create transaction shape is tested; production receipt flag remains false and legal/retention references remain `REVIEW_REQUIRED`. Public durable operation/checkpoint resume and public C1A/C1B erasure remain open. Provider request [`RIS-MAYS-ORDERS-PROVIDER-OWNER-CHANGE-REQUEST-01.md`](../reports/RIS-MAYS-ORDERS-PROVIDER-OWNER-CHANGE-REQUEST-01.md) is prepared for the exact-pin `db4f9e7` consumer-scope defect; no provider code/pin changed. The 17 Gitleaks findings now have a row-by-row no-secret owner decision sheet at [`RIS-GITLEAKS-CREDENTIAL-OWNER-DECISIONS-17.md`](../reports/RIS-GITLEAKS-CREDENTIAL-OWNER-DECISIONS-17.md); all decisions remain pending. Preserve unaffected hosted evidence `46604216263`: DynamoDB Local 39/39; XREPO_E2E 39/39; bundles reproducible; OAC file 10/10. No live DEV2 approval/operator was supplied; no live acceptance or erasure performed. Jobsearch identity/owner remains separate RIS-DEV STOP. ATS/Analysis INACTIVE; no AWS mutation, activation, RIS-DEV change, Main merge, or provider upgrade.

**Current checkpoint — RIS-DSGVO-DEV2-PREACCEPTANCE-02 (2026-12-01):** report [`RIS-DSGVO-DEV2-PREACCEPTANCE-02.md`](../reports/RIS-DSGVO-DEV2-PREACCEPTANCE-02.md), baseline `cf3050b`, checkpoints through `7edfd51`. G01 DynamoDB Local in existing Ubuntu workflow run `46604216263`: original module **39 passed / 0 failed / 0 skipped**, loopback-only, full JUnit/JSON/console artifact retained. Two of six planned Privacy skips were stale (inspect/read projection and metadata export) and now execute; four real gaps remain: R08-A2 CRUD receipt emission, public erasure preview, wired durable resume/idempotency, and partner-profile/S3-version completeness. Exact pin `db4f9e7` owner-scope XRepo remains FAIL (134 passed/1 failed); `inspect_subject` counts same-subject rows across consumers. Bundle reproducibility PASS across two independent Ubuntu builds and local Windows; refreshed only stale expected worker digest to `f78745f8…`, CI now matches. Security gate remains FAIL (2,512: Bandit 2,148; CodeQL 339; Trivy 8 HIGH; Gitleaks 17; pip-audit 0 vulnerabilities); classified in report, no suppressions. OAC proof preserved and local test 10/10. CI: RIS_NATIVE BLOCKED (3,364 passed/132 skipped/459 subtests), MAYS_MODULE/MODULE_BUILD/XREPO_E2E PASS; FULL BLOCKED. DEV2 live state NOT VERIFIED; synthetic live approvals prepared only. Jobsearch identity/owner decision remains separate STOP for RIS-DEV. Nine active evidence packages retained; ATS/Analysis INACTIVE; no AWS mutation, activation, RIS-DEV change, Main merge, or provider upgrade.

**Current checkpoint — RIS-DSGVO-DEV2-PREACCEPTANCE-01 (2026-12-01):** consolidated report [`RIS-DSGVO-DEV2-PREACCEPTANCE-01.md`](../reports/RIS-DSGVO-DEV2-PREACCEPTANCE-01.md). Verdict **BLOCKED**: local `RIS_PRIVACY` Unified Runner PASS (12 groups, no skips); focused privacy/consent/export/erasure run 121 passed / 45 skipped (39 required DynamoDB Local + six unresolved planned capability cases). Docker/Java/WSL unavailable. Existing Ubuntu QA run `46599048389` on `fe0ba39` supplied POSIX evidence and passed MAYS_MODULE, MODULE_BUILD, XREPO_E2E, but RIS_NATIVE remains BLOCKED (3,360 passed / 135 skipped / 455 subtests), XREPO_CONTRACT fails 1 (134 passed), FULL fails, worker-bundle reproducibility is mismatched and mandatory security scan failed (2,506 findings / 17 Gitleaks detections). Pinned privacy-owner mismatch is isolated: `inspect_subject` counts same-subject rows across consumerIds, contradicting expected owner-scoped count; provider pin remains `db4f9e7`. Corrected OAC test now targets wired `health_public` module (targeted 1/1; file 10/10); hosted workflow predates this edit. DEV2 live state NOT VERIFIED; owner-bound synthetic evidence not authorized. G03 handoff STOP pending CI/owner/data gaps and named approvals. Nine active evidence packages retained; ATS/Analysis INACTIVE; no AWS mutation, activation, DEV2 change, or Main merge.

**Current checkpoint — RIS-JOBSEARCH-DSGVO-FINAL-07 (2026-12-01):** baseline `c3b1b9d`; see [`RIS-JOBSEARCH-DSGVO-FINAL-07.md`](../reports/RIS-JOBSEARCH-DSGVO-FINAL-07.md). Opaque-token regression uses deterministic distinct 32-byte CSPRNG fixtures while asserting two production `secrets.token_bytes(32)` calls and all secrecy checks; targeted test 1/1 PASS. Diagnostic verbose replay individually accounts for all 144 skips: 39 required local-DynamoDB integration tests unexecuted; 96 context/host-scoped omissions (55 Mays/XRepo, 11 parser while ATS/Analysis inactive, 9 generated module, 8 credential-gated AWS, 13 Windows); 6 privacy gaps, 2 absent plan fixtures, and 1 OAC security finding. `RIS_NATIVE` remains BLOCKED; exact node inventory and remedies are in FINAL-07 §5. Concrete RIS-pool federation/account-link plus canonical owner mapping contract awaits named identity/data/privacy owner approval; erasure remains STOP. Existing DOSSIER §§8/11 live workflow/template reused; not authorized or run. Nine active evidence packages retained; ATS/Analysis INACTIVE; pin `db4f9e7` unchanged; no AWS mutation or Main merge.

**Current checkpoint — RIS-JOBSEARCH-DSGVO-CLOSURE-06 (2026-11-30):** baseline `d1cdfe7`; code/test checkpoint `70eb15c`; see [`RIS-JOBSEARCH-DSGVO-CLOSURE-06.md`](../reports/RIS-JOBSEARCH-DSGVO-CLOSURE-06.md). Reader drift is resolved as intentional: preserved RIS-DEV2 ZIP matches its recorded `f08dfff` snapshot; test/build tooling verify/reproduce that historical artifact without substituting current source. Jobsearch erasure has a concrete but approval-gated resolution: existing kernel route can only be reused after RIS-issued token/account-linking plus verified canonical-owner binding; neither exists in current configuration, so erasure remains STOP. Final corrected-source `RIS_NATIVE`: **3,350 passed / 1 failed / 144 skipped**, Mays provenance VERIFIED; one crypto-random short-substring test failed in the full run and passed isolated rerun, so native status remains BLOCKED and no further full run was made. Nine active package evidence sets retained; ATS/Analysis INACTIVE; pin `db4f9e7` unchanged; no AWS mutation/auth configuration change/activation/Main merge.

**Current checkpoint — RIS-JOBSEARCH-DSGVO-CLOSURE-05 (2026-11-30):** authoritative baseline `82c3c6e`, current branch checkpoint recorded in [`RIS-JOBSEARCH-DSGVO-CLOSURE-05.md`](../reports/RIS-JOBSEARCH-DSGVO-CLOSURE-05.md). Nine active synthetic package privacy evidence sets were renewed through the existing installer and load successfully; affected RIS groups + package-material test pass (48); focused consent/CV/ApplicationV1/inspect/export/erasure suites pass (146); Jobsearch BFF syntax and repository contract checks pass (11). Jobsearch erasure remains STOP: dedicated pool is incompatible with kernel authorizer and existing lifecycle owner queries are not issuer scoped. Reader ZIP/source drift remains a separate QA blocker and the historical ZIP is preserved. Controlled live acceptance is planned only; not authorized or run. Mays pin `db4f9e7` unchanged; ATS/Analysis INACTIVE; no AWS operation, activation, enforcement change, Jobsearch edit, or Main merge. Closure-04 result counts remain historical; Closure-05 did not rerun full `RIS_NATIVE`.

**Version:** 5.6
**Updated:** 2026-11-30
**RIS-JOBSEARCH-DSGVO-CLOSURE-04:** authoritative checkpoint at RIS base `0595e51`, code commit `7b4260f`; report [`RIS-JOBSEARCH-DSGVO-CLOSURE-04.md`](../reports/RIS-JOBSEARCH-DSGVO-CLOSURE-04.md). Active Mays pin `db4f9e7` retained; builder contract split and active/candidate builds plus backend-free Terraform validation pass. Addition evidence refreshed through the existing verifier. Latest `RIS_NATIVE` is BLOCKED (3,326 passed / 26 failed / 144 skipped); package evidence remains fail-closed and preserved RIS-DEV2 reader artifact/source drift is unresolved. Existing `/me/erasure` route approved for local validation only; Jobsearch dedicated Cognito issuer mismatch means STOP until compatible verified-token/owner binding is demonstrated. CV max-50 pagination and complete/partial account export remain separate Jobsearch P1 handoffs. ATS/Analysis INACTIVE, enforcement OFF; no AWS mutation, activation, pin change, Jobsearch edit, provider development in RIS, or Main merge.
**RIS-JOBSEARCH-DSGVO-CLOSURE-04:** authoritative checkpoint at RIS base `0595e51`, code commit `7b4260f`; report [`RIS-JOBSEARCH-DSGVO-CLOSURE-04.md`](../reports/RIS-JOBSEARCH-DSGVO-CLOSURE-04.md). Active Mays pin `db4f9e7` retained; builder contract split and active/candidate builds plus backend-free Terraform validation pass. Addition evidence refreshed through the existing verifier. Latest `RIS_NATIVE` is BLOCKED (3,323 passed / 29 failed / 144 skipped); package evidence remains fail-closed and preserved RIS-DEV2 reader artifact/source drift is unresolved. Existing `/me/erasure` route approved for local validation only; Jobsearch dedicated Cognito issuer mismatch means STOP until compatible verified-token/owner binding is demonstrated. CV max-50 pagination and complete/partial account export remain separate Jobsearch P1 handoffs. ATS/Analysis INACTIVE, enforcement OFF; no AWS mutation, activation, pin change, Jobsearch edit, provider development in RIS, or Main merge.
**RIS-JOBSEARCH-DSGVO-CLOSURE-03:** local privacy checkpoint recorded in [`RIS-JOBSEARCH-DSGVO-CLOSURE-03.md`](../reports/RIS-JOBSEARCH-DSGVO-CLOSURE-03.md). Consent current-state/history export and honest partial status for separately downloadable CV bytes are implemented; focused suites pass (149 tests; privacy/erasure subset 53). Partner erasure route/auth contract awaits explicit approval; Jobsearch preview/export/pagination changes are handed off; exact-pin Mays builder remains blocked by missing provider inputs; `RIS_NATIVE` remains BLOCKED (3,333 passed / 17 failed / 144 skipped, with stale generated-module provenance). No Jobsearch edits, AWS mutation, activation, pin/provider change, or Main merge.
**Implementation baseline:** `feature/ris-dsgvo-compliance-01` @ `8ba8696ab3db811b91d85fba64e458469b78be0b`; draft PR #19 is open/unmerged.
**Latest completed consolidated security report:** source `8ba8696ab3db811b91d85fba64e458469b78be0b`; run `46300604314`; 2,433 findings (Bandit 2,087; CodeQL 338; Trivy 8), reports complete, Gate FAIL. pip-audit exit 0; CodeQL/Gitleaks passed; Bandit/Trivy remain finding-bearing. No finding is dismissed.
**Hosted bootstrap:** Historical exact-head Ground Zero run `46266124912` verified the Addition bootstrap. After the synthetic package changes rebuilt `terraform/lambda.zip`, Addition evidence was renewed locally (43 tests, 0 skips/deselections; source-input commit `16baf2c…`; artifact SHA `2f3a255f…`). All eight isolated package jobs, Addition bootstrap and Terraform static validation passed at run `46272959675` (exact source `23989d9…`). After the documentation-only refresh, exact-head Ground Zero run `46273082011` is in progress.
**Evidence portability:** Filewise comparison proved the previous difference was CRLF checkout conversion across 17 unique bound files; normalized local bytes reproduce hosted `dd4ea60f…`. Shared versioned digest normalizes only CRLF→LF; unsafe/missing inputs fail closed.
**Security source change:** two unused imports removed from `mocks/jobsearch_server.py`; `py_compile` passed. Import smoke was blocked by missing local `requests` dependency.
**Orders pin constraint:** `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` — immutable for this orchestration.
**Candidate adoption 09A:** BLOCKED, not accepted. Exact Mays candidate `0.1.0-alpha.1` @ `ae24b696da17cff0d0896577c9f1857853bcec8b` remains registered only as `upgrade_candidate`; active builder/runtime pin remains `db4f9e7`. Original candidate artifact checks pass 9/9 and remain preserved. RIS-owned invocation/evidence corrections were committed; focused affected RIS groups pass (80 passed, 1 scope skip). The affected Mays recheck verifies provenance; Lambda 587/587, seed tools 28/28, and Cognito backup 2/2 pass, while Builder remains FAIL (Unified 68 passed/19 failed/47 errors; direct guarded originals 121 passed/13 failed) and installer remains BLOCKED (80 passed/required Terraform validation skipped after guarded `terraform init -backend=false` failed). Seven provider-owned change requests and cause classification are in [`../reports/RIS-MO-DSGVO-ADOPTION-09A-REMEDIATION-01.md`](../reports/RIS-MO-DSGVO-ADOPTION-09A-REMEDIATION-01.md). Full `UPGRADE_GATE` has not been rerun; no candidate acceptance, pin change, AWS operation, or deployment is implied. See [`../reports/RIS-MO-DSGVO-ADOPTION-09A.md`](../reports/RIS-MO-DSGVO-ADOPTION-09A.md) and original run [`../reports/RIS-MO-DSGVO-ADOPTION-09A-UPGRADE-7941833.json`](../reports/RIS-MO-DSGVO-ADOPTION-09A-UPGRADE-7941833.json). 09B remains separate and conditional on a future real-person-data scope.
**MO-RIS-DSGVO-IMPLEMENTATION-03 Package A:** implemented on isolated branch `feature/ris-mo-dsgvo-owner-subject-03` @ `dec6fdb519f9c6798b855c7b74c8ff00bbc81572`; 41 focused tests and synthetic cross-repository contract passed against comparison source `80f340b61d6f3e3f8efa3c6acdc82840c6c08f77`. Final Acceptance 04 reran the two formerly failing AgentOrder imports/tests against the actual immutable provider pin `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`: 2/2 PASS (`dispatch.py`, `result_envelope.py` both exist at pin). Overall remains PARTIAL; no legacy migration, provider pin change, AWS/deployment, legal approval, or complete DSAR claim.
**Current review base:** RIS `d8a7fffb112fc39ad839aef4a87e5722b521db1f`; Orders pin `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`; provider Main reviewed `716a16590673cdb649df414c08fc0bf7814caac7`.
**Overall:** `PARTIAL —` all nine active capability evidence packages are current under the normal loader. ATS and Analysis remain explicitly INACTIVE; Analysis manifest remains pending-approval, both contracts forbid external recipients and result delivery, and focused negative tests pass. No ATS/Analysis evidence was created; four pre-existing files remain untracked and preserved. Focused privacy/deactivation suites: 80 passed. Local RIS_PRIVACY on 8ba8696 is BLOCKED by six Reference/Dummy/eligibility regression failures; ATS, Analysis, parser, Orders and lifecycle groups pass. XRepo workflow run 46300614897 executed exact integrated Mays profiles: MAYS_MODULE and MODULE_BUILD pass; RIS_NATIVE is BLOCKED (81 passed; integration dependency unavailable); XREPO_CONTRACT fails (130 passed, 3 failed); XREPO_E2E fails (21 passed, 15 failed); FULL is blocked. Security run 46300604314 is complete but gate FAIL (2,433 findings; Bandit 2,087, CodeQL 338, Trivy 8; pip-audit exit 0; CodeQL/Gitleaks pass). No compliance, release, or live-state conclusion is implied.

**Historical Closure 07 checkpoint (RIS `b9c861d`; Mays candidate `22b94c7`, superseded):** At that time the reports recorded local/synthetic owner approval and a temporary `RIS-MO-OWNER/1` implementation; this is withdrawn, not current. Mays used a disabled-by-default IAM route and atomic order/`jti`/idempotency transaction; RIS used a synthetic resolver, assertion builder and SigV4 service auth. The associated Mays 593-test and RIS/XRepo 59-test / 5-cross-repo results belong only to that temporary candidate. Remaining Package B/C details in the historical checkpoint and the original Addition synthetic evidence are not changed by this correction. No AWS mutation, provider pin change, deployment or main merge was made. See Evidence Reconciliation 09 below for current pin-based evidence and boundaries.

> **Correction — Evidence Reconciliation 09 (2026-11-30):** The first three
> sentences above describing an implemented/current `RIS-MO-OWNER/1` provider
> route and owner approval are historical and superseded. Mays reverted the
> three owner-assertion commits; the route/contract is **WITHDRAWN / NOT
> CURRENT**. The 593/59/5 figures are evidence from that temporary candidate
> and are not current acceptance results. Consolidated Mays code baseline is
> `dc4d4a3` (later docs-only checkpoint `8af486e`); active integrated pin
> remains `db4f9e7`. The exact-pin
> `XREPO_CONTRACT` rerun passed 134, with 4 subtests, provenance verified;
> generated module evidence remains BLOCKED because its manifest says
> `c0b39d4`. Native privacy inspect/export/erase already exist at the active
> pin, but ledger and expanded anonymization exist only in the consolidated
> candidate (default-off; no approved retention). See
> [`../reports/RIS-MO-DSGVO-EVIDENCE-RECONCILIATION-09.md`](../reports/RIS-MO-DSGVO-EVIDENCE-RECONCILIATION-09.md).

## Capability Migration 05 — approved synthetic implementation

Owner approval is limited to local and Hosted-CI synthetic verification. It does not authorize real ATS calls, real-data processing, or real `ORDER_RESULT` delivery. The existing `OrdersPort`, provider pin, provider ownership, consent/entitlement/tenant/resolver/lifecycle controls and projections remain unchanged. No AWS mutation, provider upgrade, Main merge or deployment is in scope.

| Package | Local implementation and evidence | Hosted / remaining state |
|---|---|---|
| Reference + Dummy A/B | Bounded Reference `message` (≤256 chars), `count` (0–1000), `probe` (≤64); unbounded input `data` rejected. Dummy probe bounded to 64 chars and registration requires explicit `RIS_ENVIRONMENT=dev|test`. `ORDER_RESULT` forbidden. Manifest-selected tests passed and normal loader accepted all three regenerated evidence sets; each evidence/report pair was committed separately. | Isolated Hosted jobs PASS at runs `46272812732` and exact-source `46272959675`; current docs-only-head run `46273082011` in progress. |
| CV + Job Parser | CV inline text contract bounded to 100,000 chars and remains synthetic-only; the contract records that real CV can only arrive through the existing Analysis-authorized reference resolver. Job accepts only `title` (≤256) and `descriptionPlain` (≤100,000). Parser manifest selection: 20 passed; normal local evidence generation succeeded for both. `ORDER_RESULT` forbidden. | Isolated Hosted jobs PASS at runs `46272812732` and exact-source `46272959675`; current docs-only-head run `46273082011` in progress. Real data remains disabled/unapproved. |
| Orders Create/Cancel/Status | Existing port/provider contracts and pin `db4f9e7…` unchanged; `ORDER_RESULT` forbidden. All three complete manifest test selections passed; evidence generated and each pair committed independently. | Isolated Hosted jobs PASS at runs `46272812732` and exact-source `46272959675`; current docs-only-head run `46273082011` in progress. No provider call was made; synthetic port only. |
| ATS + Analysis | ATS contract now explicitly forbids result/`ORDER_RESULT` fields and ATS eligibility is inactive; Analysis is unchanged. No external ATS call was made. Prior ATS/Analysis package evidence/report artifacts remain preserved and unchanged. | No fake evidence, evidence borrowing, runtime gate bypass, or scanner suppression is permitted. No Hosted evidence for ATS/Analysis. |

## ATS transport removal checkpoint — `RIS-ATS-REMOVE-HTTP-CLIENT-01`

ATS remains `PARTIAL` and disabled, not completed or activated. `ATSHttpClient`, its fallback transports, and ATS endpoint allowlisting were removed; the shared `requests` dependency and shared HTTP features were retained. Registry eligibility now rejects ATS before execution. Focused ATS suites passed (59 passed, 9 subtests); outbound-network negatives and the no-result pipeline path are covered. The four existing ATS/Analysis evidence/report artifacts were preserved unchanged; no ATS/Analysis evidence was generated. Terraform, providers, AWS, Main merge, and deployment were not changed or run. Historical live-E2E reports remain historical only. Security review, exact-head Hosted validation, and other orchestration gates remain open.

**Evidence preservation:** the original 20 non-Addition evidence/report files matched the preserved backup before regeneration. Eight packages (16 files) have now been regenerated by the ordinary installer verifier; the ATS/Analysis four reports remain unchanged. Addition evidence was refreshed only because the deterministic worker bundle changed; its isolated bootstrap passed locally. All eight Hosted jobs independently regenerated the same package evidence paths and accepted each through the normal loader; Hosted Terraform validation passed. The exact-current-head workflow after this documentation refresh remains in progress.

## Package graph

```text
DSGVO-01 Discovery (COMPLETE)
          |
          v
DSGVO-02 / 02A decisions and technical review (COMPLETE AS PROPOSAL)
           |
           v
DSGVO-02B Provider integration alignment (historical review)
           |
           v
DSGVO-02C Order data boundary (CURRENT; PARTIAL)
           |
           v
RIS Ecosystem privacy contract & Unified QA design (CURRENT; REVIEW GATE)
   |             |                 |                  |
   v             v                 v                  v
DSGVO-03       DSGVO-04          DSGVO-05           DSGVO-06
Provider       RIS privacy       XRepo integration   Unified privacy
contract       adapter           tests               QA
compliance     (depends on 03)   (depends on 03/04)  (depends on 03-05;
   \             |                 /                implementation awaits 03-05)
    \____________|________________/________________/
                         |
                         v
                  DSGVO-07 synthetic XRepo acceptance
                  (only after 03–06 implementation and approvals)
```

Interpretation (v2.3): A–E are ecosystem-centered workstreams; F depends on stable contracts/selectors from them. Provider privacy stays provider-owned, RIS reuses existing privacy orchestration/resolvers, and the existing Unified Test runner is extended rather than duplicated. DSGVO-07 reviews exact-SHA implementation evidence, not live acceptance/deployment. Separate legal and operational approvals remain outside this technical design.

## Ownership and work-package ledger

| Package | Repository / accountable owner | Scope | Depends on | Current state |
|---|---|---|---|---|
| DSGVO-01 | RIS / Privacy coordinator | Discovery, evidence index and plan | — | COMPLETE, documentation |
| DSGVO-02 | RIS docs / Privacy coordinator; decisions by named service and legal owners | Decision register, proposed subject identity contract, follow-up tickets, contract/migration/test plans | DSGVO-01 | DOCUMENTATION COMPLETE; technical recommendation ready; owner/legal decisions OPEN |
| DSGVO-02A | RIS coordinator; parallel read-only reviews A–D | Identity architecture, Orders paths, RIS capabilities, QA inventory | DSGVO-02 | COMPLETE AS REVIEW; recommendation unapproved |
| DSGVO-02B | RIS coordinator; Mays-Orders provider reviewed read-only | Pin/Main capability and evidence matrix, adapter gaps, provider CR drafts | 02A | READY FOR REVIEW; no implementation |
| DSGVO-02C | RIS coordinator | Actual AgentOrder/result producers, storage/lifecycle, existing privacy flow and provider-CR need | 02B | PARTIAL; content boundary and terminal/provider data coverage remain unresolved |
| A / DSGVO-03 | RIS Ecosystem | Typed capability contract, descriptor, Eligibility and direct-execution gate | 02C | IMPLEMENTED; synthetic tests green; shipped capabilities blocked pending evidence |
| MO-RIS-DSGVO-IMPLEMENTATION-03 / Package A | RIS Orders Reader | Additive `MOPrivacyOwnerV1` subject linkage on authenticated retail and AgentOrder POSTs; verified JWT-only identity derivation | Approved task scope | IMPLEMENTED; focused direct-path negatives and Mays service contract tested; legacy rows, broader DSAR closure and deployment proof remain open |
| B / DSGVO-05 | Agent owners / Factory | Manifest + original-test/build evidence binding and invalidation | A | Evidence pipeline exists; historical Addition reference is stale for the IMPLEMENTATION-05 candidate. Current regeneration BLOCKED by 2 required Addition original-test failures; all eleven current package evidences must be regenerated after cycle resolution. |
| C / DSGVO-04 | RIS domain/runtime/privacy owners | Capability input/result policy and resolver integration | A + owner-approved policy | PARTIAL; typed input/result/ORDER_RESULT runtime gates tested for Addition; generic retention and unclassified capabilities remain open |
| D | RIS runtime/privacy owners | Existing fence, erasure and lifecycle integration | C policy stable | PARTIAL; atomic result-write fence check plus RUNNING/attempt CAS and fenced replay suppression implemented; synthetic races 3 pass, fence/erasure suites 34 pass. External ORDER_RESULT delivery is not atomic; retention unresolved |
| E | RIS/Orders contract owners | Synthetic JWT identity proof, provider originals and CR disposition | A/C + identity decision | PARTIAL; exact clean Orders pin restored; originals 240 and JWT-focused 53 pass. Pin unchanged; historical worker SHA differs and inventory delta remains unverified |
| F / DSGVO-06 | RIS QA | `RIS_PRIVACY`, existing groups, exact SHA/artifact provenance | A–E selectors/evidence | PARTIAL; on `8ba8696`, local `RIS_PRIVACY` remains BLOCKED by six Reference/Dummy/eligibility regressions (ATS, Analysis, parser, Orders and lifecycle groups pass). Exact-head XRepo run `46300614897`: MAYS_MODULE and MODULE_BUILD PASS; RIS_NATIVE BLOCKED (81 passed, 0 failed; worker bundle differs from recorded baseline); XREPO_CONTRACT 130/3 FAIL; XREPO_E2E 21/15 FAIL; FULL BLOCKED. Hosted compatibility QA has not accepted unified functionality. |
| DSGVO-07 | RIS/provider/security/privacy reviewers | Review exact-SHA implementation evidence; separately gate live/legal acceptance | A–F complete | NOT STARTED / NOT AUTHORIZED |
| RIS-GH-SECURITY-REMEDIATION-05 | RIS Security / package owners | Bandit, CodeQL, Trivy, Gitleaks, pip-audit; root-cause remediation; exact-SHA consolidated reports | Existing security baseline and safe package tests | Exact implementation source `5905598`; run `46261650913`: 2,491 findings (Bandit 2,135; CodeQL 348; Trivy 8), reports complete, B310=0. CodeQL/Gitleaks/pip-audit succeeded; Bandit/Trivy and gate failed. One Bandit B105 and one CodeQL repeated-import row were removed without suppressions; remaining rows stay visible. Two HIGH B103 fixtures remain as documented in triage. |
| CodeQL unused-import cleanup | RIS security / mock owner | Remove two unused imports reported at `mocks/jobsearch_server.py:11,15` | Exact run `46249906432` on SHA `ab8d45d5db01a94f85b48cc2313b1d0c53b7fb76` | Two CodeQL findings removed (354→352); `py_compile` and `git diff --check` pass. Import smoke blocked because local `requests` dependency is unavailable; full reports complete but security gate remains FAIL. No runtime/Privacy package or evidence files changed. |
| CodeQL test-import cleanup | RIS security / API-profile test owner | Remove unused `ProfileNotFound` import from `tests/test_api_profiles.py` | Candidate follows exact report `46249906432` | Focused suite: `python -m pytest tests/test_api_profiles.py -q` — 60 passed. Exact-candidate scanner validation pending; no privacy evidence or runtime source changed. |
| Bandit/CodeQL health-publisher fail-closed | RIS security / health publisher owner | Replace silent broad-exception skip for malformed allowlisted health state with explicit invalid-state tracking; avoid publishing aggregate `OK` if any allowed component is malformed/future-dated | Exact report `46249906432` identified Bandit B112 and unused `HealthState`; focused test protects a healthy+malformed mixed input | `tests/test_health_publisher.py`: 2 passed; `git diff --check` passed. Exact-SHA scan pending. Package evidence files were not inspected or changed; any bundle-bound evidence must be revalidated after bootstrap approval. |
| CodeQL test unused-import cleanup | RIS security / health publisher owner | Remove the `boto3` import reported unused in `tests/test_health_publisher.py` by exact scan `46251636530` | Exact run `46255117989` on SHA `4395e4d164143cf38ad6e8a8d74820076c012204` | Import removed; focused suite: 2 passed; CodeQL total decreased by one (349→348); all reports complete, overall security gate remains FAIL. |
| Resource-specific security/privacy evidence | RIS resource owners / security reviewers | Record exact IaC/runtime protections, data/purpose questions, retention/deletion limits, queue use and source-vs-live-state boundaries for scanner resources | Exact source review at `112f723`; Trivy inventory run `46251636530` | Source evidence annex added to [`../security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md`](../security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md). Owner, retention, payload/subject linkage and live-state evidence remain open; no AWS queries or risk acceptance inferred. |
| Bandit/CodeQL health contract import cleanup | RIS security / health owner | Remove unused `Optional` import from `agents/health/contract.py` | Exact run `46255500946` on SHA `cea597c4b67c731cdb215ea675291c910aaf93a3` | Health-focused suites: 33 passed, 1 skipped; syntax compile and `git diff --check` passed. CodeQL decreased 348→347; reports complete; gate remains FAIL. No evidence package regenerated. |
| Bandit B103 adversarial fixture review | RIS Security / Admin CLI owner | Investigate the two HIGH findings at `tests/test_ris_admin_credentials.py:159,273` | Exact run `46255500946`; production checks at `tools/ris_admin/credentials.py:81–97,167–184` | Root cause: intentional `0666` trust-anchor file and `0777` output-directory fixtures test fail-closed rejection; temp root is private and each mode is restored in `finally`. Windows skips these POSIX-mode tests; POSIX coverage remains to be verified. Keep scanner rows and tests; no suppressions or weakening. |
| SQS-SSE-SQS source alignment | RIS Terraform / queue owners | Align five queues with confirmed SSE-SQS target | Local-only source alignment already implemented and validated at `112f723`; no repeat implementation requested | Source sets SSE-SQS on all five; latest exact scan reports zero SQS Trivy rows. No plan/apply/AWS query. Queue-owner payload/use, deployed-state and risk-acceptance evidence remain open. Do not re-resolve providers; earlier isolated generated-module 6.74.0 resolution is recorded, root lock stayed 6.67.0. |
| Addition evidence bootstrap | RIS agent factory / Addition owner | Resolve producer-test → runtime eligibility → final-evidence cycle without provisional evidence authorizing runtime | User approved local and CI implementation | **LOCAL + HOSTED BOOTSTRAP PASS.** Addition original selection: 43 passed, zero skips/deselects/xfails/xpasses; evidence independently validated and normal loader accepts it. Run `46265766009` passes bootstrap and Terraform static checks; hosted digest/artifact match local. Latest input commit provenance awaits post-fix full-history run `46266124912`. Runtime eligibility remains fail-closed; other package evidence preserved. |
| Evidence-bootstrap boundary | RIS agent factory / Security reviewer | Maintain isolated test-only activation; verify exact-head/full-history CI and continue adversarial review | User-approved implementation directive | Local adversarial tests PASS; exact-head hosted bootstrap PASS. CI now fetches complete history because provenance lookup requires path history; run `46266124912` is the exact verification for that correction. Ordinary verifier rejects test-only authority. |
| Agent privacy-contract migration | RIS agent owners / Factory | Migrate capabilities to mandatory Privacy Contract, package-bound Build Evidence and eligibility; reuse existing RIS privacy functions/provider capabilities | A–C and approved synthetic scope | PARTIAL; nine active packages are normal-loader current. ATS and Analysis remain independently open functional-development tasks and disabled; their pre-existing artifacts remain untouched, and no new evidence was generated. No real-data enablement. |
| Unified privacy QA | RIS QA / Mays-Orders provider owners | Reuse `scripts/unified_tests.py` and existing profiles; exact pin/provenance; continue RIS_NATIVE, provider/module and XRepo profiles | A–E and current package evidence | BLOCKED; local `RIS_PRIVACY` and hosted XRepo run `46300614897` report the six general eligibility regressions and XRepo profile failures described above. Do not claim complete Unified QA. |

## Shared quality constraints

- Preserve existing RIS/Orders/Jobsearch public and internal integration contracts unless separately versioned and approved.
- Reuse native implementations and original test suites; new tests supplement rather than replace them.
- Any historical-data migration requires separately approved, dry-run/read-only discovery first, then an explicit migration/backfill plan, idempotency, rollback and audit evidence. No migration executes in this orchestration.
- Do not hand-edit generated Terraform modules. Do not change the Orders source pin or silently upgrade any clone.
- Keep privacy status per work package: a blocker in Orders subject linkage blocks DSAR completeness claims and DSGVO-04/07, but does not prevent independent policy/CI design documentation.
- Tests prove technical properties only. No legal basis, consent validity, DPIA conclusion, retention approval, deployment or live-data approval is inferred from green tests.

## Checkpoint history

### Candidate Acceptance 11 — 2026-12-03

Registered exact Mays source `0709a7e99c07dc3e69f5e1138fb97cfdc4f997b9` as
`upgrade_candidate` / `0.1.0-alpha.2`; historical alpha.1 references remain
intact and integrated runtime pin `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`
is unchanged. Exact hosted run `47079866991` verified candidate provenance and
generated module artifact; candidate Lambda/Builder/installer/seed/Cognito and
XRepo groups all PASS (counts above). Overall `UPGRADE_GATE` remains BLOCKED by
RIS_NATIVE's 128 unexpected skips, worker bundle baseline mismatch, and
independent integrated-baseline/security job failures. It is not candidate
acceptance or upgrade authorization. No AWS, deployment, activation, or Main
merge. See
[`../reports/MAYS-XREPO-DSGVO-CANDIDATE-ACCEPTANCE-11-RIS-EXECUTION_LOG.md`](../reports/MAYS-XREPO-DSGVO-CANDIDATE-ACCEPTANCE-11-RIS-EXECUTION_LOG.md).

| Version | State | Evidence |
|---|---|---|
| 1.0 | Orchestration graph/ownership ledger established; DSGVO-02 active | This file; commit recorded in Git history |
| 1.1 | DSGVO-02 decision package and draft XRepo identity contract complete; 03–07 work orders prepared; stop gate active | [`DSGVO-02-DECISIONS-AND-CONTRACT.md`](DSGVO-02-DECISIONS-AND-CONTRACT.md); commit recorded in Git history |
| 1.2 | Identity architecture investigation complete; persistent opaque mapping recommended for decision; no contract approved | [`DSGVO-02A-TECHNICAL-CONTRACT-REVIEW.md`](DSGVO-02A-TECHNICAL-CONTRACT-REVIEW.md), section A |
| 1.3 | Orders write paths, GSI2 coverage, anonymization gap and native test changes reviewed; no implementation | [`DSGVO-02A-TECHNICAL-CONTRACT-REVIEW.md`](DSGVO-02A-TECHNICAL-CONTRACT-REVIEW.md), section B |
| 1.4 | RIS erasure components, missing XRepo adapters, coverage and minimal extension plan reviewed | [`DSGVO-02A-TECHNICAL-CONTRACT-REVIEW.md`](DSGVO-02A-TECHNICAL-CONTRACT-REVIEW.md), section C |
| 1.5 | Native suites/CI, synthetic catalog, isolated runners and SHA provenance reviewed | [`DSGVO-02A-TECHNICAL-CONTRACT-REVIEW.md`](DSGVO-02A-TECHNICAL-CONTRACT-REVIEW.md), section D |
| 2.0 | A–D consolidated; persistent opaque mapping recommended over default HMAC; DSGVO-03…07 work orders updated; decision stop gate active | [`DSGVO-02A-TECHNICAL-CONTRACT-REVIEW.md`](DSGVO-02A-TECHNICAL-CONTRACT-REVIEW.md), consolidated recommendation |
| 2.1 | Provider pin/Main aligned; provider functions/evidence distinguished from RIS adapter gaps; 03–07 recentered on contract compliance and reuse; stop before implementation | [`DSGVO-02B-PROVIDER-INTEGRATION-REVIEW.md`](DSGVO-02B-PROVIDER-INTEGRATION-REVIEW.md) |
| 2.2 | AgentOrder/result source paths inspected; input/result payloads can be stored and transported; existing RIS privacy flows reused; provider CR scope corrected; boundary remains PARTIAL | [`DSGVO-02C-ORDER-DATA-BOUNDARY-AND-LIFECYCLE.md`](DSGVO-02C-ORDER-DATA-BOUNDARY-AND-LIFECYCLE.md) |
| 2.3 | Ecosystem capability privacy contract, agent evidence/build binding, payload/result boundary, lifecycle and `RIS_PRIVACY` profile prepared for implementation review; no implementation authorization | [`RIS-DSGVO-ECOSYSTEM-ORCHESTRATION-01.md`](RIS-DSGVO-ECOSYSTEM-ORCHESTRATION-01.md) |
| 2.4 | A implemented with fail-closed Eligibility/direct execution; existing capability regression fixtures expose missing declarations/evidence; B–F remain pending and DSGVO-02C remains PARTIAL | [`RIS-DSGVO-ECOSYSTEM-IMPLEMENTATION-01-EXECUTION.md`](RIS-DSGVO-ECOSYSTEM-IMPLEMENTATION-01-EXECUTION.md) |
| 2.5 | B installer/build evidence pipeline complete for Addition synthetic math capability; exact source/contract/test-report/artifact provenance recorded; all other agent capabilities remain fail-closed | [`RIS-DSGVO-ECOSYSTEM-IMPLEMENTATION-01-EXECUTION.md`](RIS-DSGVO-ECOSYSTEM-IMPLEMENTATION-01-EXECUTION.md) |
| 2.6 | C typed runtime boundaries added; Addition evidence refreshed; RIS_PRIVACY local groups pass and unavailable Provider groups explicitly block; synthetic Orders JWT tests do not claim Provider verification | [`RIS-DSGVO-ECOSYSTEM-IMPLEMENTATION-01-EXECUTION.md`](RIS-DSGVO-ECOSYSTEM-IMPLEMENTATION-01-EXECUTION.md) |
| 2.5 | Exact Orders pin recovered; RIS_PRIVACY PASS with provider originals/JWT tests; XREPO_CONTRACT PASS; platform/dependency/ATS and artifact-review blockers recorded; no pin or review-baseline change | [`RIS-DSGVO-ECOSYSTEM-IMPLEMENTATION-01-EXECUTION.md`](RIS-DSGVO-ECOSYSTEM-IMPLEMENTATION-01-EXECUTION.md), IMPLEMENTATION-03 checkpoint |
| 2.6 | IMPLEMENTATION-04 baseline `e186df5` retained; atomic write-time fence/CAS and replay suppression added; all required profile groups executed and failures/blockers recorded; six capability policy questions submitted for owner review; candidate ZIP reproducible twice but not approved; overall PARTIAL | [`RIS-DSGVO-ECOSYSTEM-IMPLEMENTATION-01-EXECUTION.md`](RIS-DSGVO-ECOSYSTEM-IMPLEMENTATION-01-EXECUTION.md), IMPLEMENTATION-04 checkpoint |
| 2.7 | Security work packages consolidated; binding architecture targets recorded; 13 Trivy findings mapped to required risk evidence; technical target, owner risk acceptance and implementation approval separated; exact-SHA security report complete but finding gate remains failed | Security extension below; [`../security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md`](../security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md); [`../security/RIS-GH-SECURITY-ORCHESTRATOR-01-AUDIT.md`](../security/RIS-GH-SECURITY-ORCHESTRATOR-01-AUDIT.md) |
| 2.8 | Added exact Terraform source references and remaining resource/use/live-state proof requirements for all 13 Trivy rows; prepared, but did not implement, a five-queue SSE-SQS proposal; documented a test-only evidence-bootstrap boundary proposal requiring owner/security approval. Overall remains PARTIAL. | [`../security/RIS-SQS-SSE-SQS-CHANGE-PROPOSAL-01.md`](../security/RIS-SQS-SSE-SQS-CHANGE-PROPOSAL-01.md); [`RIS-DSGVO-EVIDENCE-BOOTSTRAP-BOUNDARY-PROPOSAL-01.md`](RIS-DSGVO-EVIDENCE-BOOTSTRAP-BOUNDARY-PROPOSAL-01.md); no Terraform/AWS operation performed. |
| 2.9 | Started a narrowly scoped CodeQL unused-import remediation in the test-only Jobsearch mock. Python syntax compilation and whitespace validation pass; exact-candidate scanner report is pending. No privacy runtime, evidence, Terraform or AWS state changed. | Exact-source review and focused check; scanner evidence to be appended for the committed candidate. |
| 3.0 | Consolidated exact run `46249906432` for SHA `ab8d45d`; reports complete with 2,470 findings (Bandit 2,105; CodeQL 352; Trivy 13), gate FAIL. The two-import CodeQL cleanup is evidenced; import smoke remains locally dependency-blocked. Overall status remains PARTIAL. | [`../security/RIS-GH-SECURITY-ORCHESTRATOR-01-AUDIT.md`](../security/RIS-GH-SECURITY-ORCHESTRATOR-01-AUDIT.md); exact run artifact `ris-security-qa-ab8d45d5db01a94f85b48cc2313b1d0c53b7fb76`. |
| 3.1 | Removed one CodeQL-reported unused import from API-profile tests; focused suite passes 60/60. Exact-candidate scanner report is pending; status remains PARTIAL. | `tests/test_api_profiles.py`; focused pytest run; new exact-SHA scanner result pending. |
| 3.2 | Health publisher now records malformed allowlisted source state and fails the aggregate closed; added mixed valid/malformed negative test. Focused suite passes 2/2; exact-candidate security scan pending. Status remains PARTIAL. | `agents/health/publisher.py`; `tests/test_health_publisher.py`; package-bound Build Evidence remains subject to current bootstrap blocker. |
| 3.3 | Applied approved local-only SSE-SQS source alignment to all five RIS queues; root Terraform formatting and validation pass. No plan/apply or AWS mutation. Queue-owner evidence and formal risk records remain open. Isolated generated-module validation selected AWS provider 6.74.0; root lock unchanged at 6.67.0; documented as a guardrail deviation. | [`../security/RIS-SQS-SSE-SQS-CHANGE-PROPOSAL-01.md`](../security/RIS-SQS-SSE-SQS-CHANGE-PROPOSAL-01.md); `terraform/modules/sqs/main.tf`; no apply. |
| 3.4 | Consolidated exact scan `46251636530` for SHA `112f723`; 2,464 findings (Bandit 2,107; CodeQL 349; Trivy 8), reports complete, Gate FAIL. Five SQS alerts from the prior scan are absent with the SSE-SQS source; remaining eight Trivy findings stay open. Began one-import CodeQL cleanup; focused tests pass, scan for its candidate pending. Overall PARTIAL. | [`../security/RIS-GH-SECURITY-ORCHESTRATOR-01-AUDIT.md`](../security/RIS-GH-SECURITY-ORCHESTRATOR-01-AUDIT.md); run `46251636530`; `tests/test_health_publisher.py`. |
| 3.5 | Added source-bound resource evidence for six S3 buckets, CloudTrail, CloudFront and five SQS queues, including retention/deletion gaps and required owner/live-state proof. No owner acceptance or AWS state inferred. Overall PARTIAL. | [`../security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md`](../security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md), “Current exact-SHA resource evidence checkpoint”; scan baseline `112f723` / run `46251636530`. |
| 3.6 | Consolidated exact scan `46255117989` for SHA `4395e4d`; 2,463 findings (Bandit 2,107; CodeQL 348; Trivy 8), reports complete, Gate FAIL. The unused-import cleanup reduced CodeQL by one; focused test passes 2/2. Resource source evidence is documented; owner/live-state acceptance remains open. Overall PARTIAL. | [`../security/RIS-GH-SECURITY-ORCHESTRATOR-01-AUDIT.md`](../security/RIS-GH-SECURITY-ORCHESTRATOR-01-AUDIT.md); [`../security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md`](../security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md); run `46255117989`. |
| 3.7 | Removed one unused health-contract import; Health suites pass 33 with 1 skipped, syntax check passes. Resource-specific source evidence remains documented; owner/live-state proof remains outstanding. | `agents/health/contract.py`; `tests/test_health_*.py`; exact scan consolidated in v3.8. |
| 3.8 | Consolidated run `46255500946` on SHA `cea597c`: 2,462 findings (Bandit 2,107; CodeQL 347; Trivy 8), reports complete, Gate FAIL. Causally reviewed two HIGH B103 test fixtures; they remain visible, with Windows execution skipped. Synced SQS state and prioritized bootstrap. Overall PARTIAL. | [`../security/RIS-GH-SECURITY-ORCHESTRATOR-01-AUDIT.md`](../security/RIS-GH-SECURITY-ORCHESTRATOR-01-AUDIT.md); [`../security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md`](../security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md); run `46255500946`. |
| 3.9 | Implemented and locally verified isolated bootstrap; Addition selection passed 41/41. At this checkpoint Hosted CI had not yet run; see subsequent portability checkpoints. | Historical: source `f951f62`; evidence `e3d3c80`; security run `46262279231`. |
| 4.0 | Hosted isolated Addition bootstrap and Terraform static checks PASS in run `46263408224` on `9a84921`; invalid job-level `runner.temp` expressions fixed; draft PR #19 remains open/unmerged; uploaded artifacts = 0. Packagewise selections recorded without regenerating non-Addition evidence. Security delta from `46255500946` to `46262279231` reviewed as net +29 causal alerts; no demonstrated injection vulnerability or suppression; security gate remains FAIL. Unified privacy QA and unapproved package evidence remain blocked. | Hosted run `46263408224`; security triage; draft PR #19. |
| 4.1 | Filewise source-digest comparison established line-ending-only difference: 17 unique inputs, identical Git blobs after CRLF→LF normalization, matching repository-relative ordering and all `100644` modes; normalized local digest reproduces hosted `dd4ea60f…`. Implemented a versioned platform-stable digest, fail-closed root/file validation, resolved absolute Git command paths, and four owner decision bundles; regression/Addition reruns and exact-SHA scanner validation pending. Overall PARTIAL. | [`RIS-DSGVO-EVIDENCE-BOOTSTRAP-BOUNDARY-PROPOSAL-01.md`](RIS-DSGVO-EVIDENCE-BOOTSTRAP-BOUNDARY-PROPOSAL-01.md); [`RIS-DSGVO-AGENT-PRIVACY-IMPLEMENTATION-04-APPROVAL.md`](RIS-DSGVO-AGENT-PRIVACY-IMPLEMENTATION-04-APPROVAL.md). |
| 4.2 | Local Addition evidence: 43/43, no skips/deselections/xfails/xpasses; normal loader PASS; source digest `ee65bbf…`, artifact `146f712c…`, source-input commit `915ae2c…`. Hosted run `46265766009` passed bootstrap + Terraform static and matched digest/artifact on exact PR head, but shallow history reported HEAD for sourceCommit. Full-history workflow correction `db74a1a` was then verified. Exact security run `46265757607` on `77acfc2`: 2,488 findings (Bandit 2,133; CodeQL 347; Trivy 8), reports complete, gate FAIL; targeted B607/import findings absent. Twenty non-Addition evidence/report hashes remain unchanged. Four owner policy packages documented; unified privacy remains blocked; overall PARTIAL. | Boundary proposal; approval package; security audit/triage; runs `46265766009`, `46265757607`, `46266124912`. |
| 4.3 | Full-history exact-head Hosted verification `46266124912` PASS: Addition bootstrap and Terraform static; source-input commit `915ae2c…`, digest `ee65bbf…`, artifact SHA `146f712c…` all match local. Evidence portability/provenance acceptance complete for Addition. No security rescan was run for workflow/docs-only follow-up; latest security gate remains FAIL at run `46265757607`. Non-Addition evidence remains unchanged and owner policies/unified privacy remain blocked; overall PARTIAL. | Ground Zero run `46266124912`; security run `46265757607`; draft PR #19. |
| 4.4 | Consolidated four capability-policy approval packages with concrete technical recommendations and only missing owner/legal/operational decisions; no contracts/evidence regenerated pending approval. Parallel security hygiene: removed the exact-scan CodeQL unused `re` import from `installer/agent_lifecycle.py`; focused suite 25 passed; exact run `46270084107` confirms CodeQL 347→346 and zero remaining unused-import alert at that path. Overall inventory 2,487 (Bandit 2,133; CodeQL 346; Trivy 8), complete reports, gate FAIL. Addition bootstrap remains verified; 20 prior non-Addition evidence/report files are preserved. Overall PARTIAL. | [`RIS-DSGVO-AGENT-PRIVACY-IMPLEMENTATION-04-APPROVAL.md`](RIS-DSGVO-AGENT-PRIVACY-IMPLEMENTATION-04-APPROVAL.md); security run `46270084107`; `tests/test_agent_lifecycle.py`. |
| 4.9 | ATS and Analysis remain explicitly INACTIVE; Analysis contract forbids external recipients and result delivery, manifest remains pending-approval. No ATS/Analysis evidence generated; four pre-existing files preserved. Nine active package evidence sets pass the normal loader; focused negative/regression tests pass 80/80. Local RIS_PRIVACY remains BLOCKED by six unrelated Reference/Dummy/eligibility regressions. Exact-head hosted XRepo run `46300614897`: MAYS_MODULE/MODULE_BUILD PASS; RIS_NATIVE BLOCKED (81 passed; bundle baseline mismatch); XREPO_CONTRACT 130/3 FAIL; XREPO_E2E 21/15 FAIL; FULL BLOCKED. Exact-head Security run `46300604314`: complete 2,433-row report (Bandit 2,087; CodeQL 338; Trivy 8), pip-audit exit 0, CodeQL/Gitleaks pass, Bandit/Trivy and gate fail. Status remains PARTIAL; no compliance or complete Unified QA claim. | Commit `8ba8696`; local report `ris-dsgvo-active-scope-qa-07-8ba.json`; hosted run `46300614897`; security run `46300604314`; four preserved untracked ATS/Analysis evidence/report files. |
| 5.0 | Package A implements versioned `MOPrivacyOwnerV1` on both authenticated RIS direct order writes. Verified-subject/consumer derivation and GSI2 linkage pass a local cross-repository contract against Mays comparison source `80f340b`; integrated provider pin `db4f9e7` unchanged. Existing legacy-unbound 404 behavior retained; no backfill, deployment, legal closure or full-suite claim. | [`MO-PRIVACY-OWNER-V1.md`](MO-PRIVACY-OWNER-V1.md); [`../reports/MO-RIS-DSGVO-IMPLEMENTATION-03-PACKAGE-A.md`](../reports/MO-RIS-DSGVO-IMPLEMENTATION-03-PACKAGE-A.md); cross-repository synthetic test. |
| 5.1 | Final Acceptance 04 reviewed Packages A/B/C against exact baselines. The two import-failing E2E cases pass against actual pin `db4f9e7`; prior failure used comparison `80f340b`. A/B/C are conditionally contract-compatible only; Package A fake ledger does not test B persistence, B is absent from the integrated pin/installer source, C does not activate retention. Legacy migration/restore and live acceptance are prepared but not executed. | Mays feature branch report `docs/reports/MO-RIS-DSGVO-FINAL-ACCEPTANCE-04.md` (`feature/mo-dsgvo-final-verification-01`); [`../reports/MO-RIS-DSGVO-IMPLEMENTATION-03-PACKAGE-A.md`](../reports/MO-RIS-DSGVO-IMPLEMENTATION-03-PACKAGE-A.md). |
| 5.2 | Closure 07: provider delegation remains blocked pending identity-resolver and signed-assertion approval. AgentBody repeat regression and unchanged-input checks pass under the isolated Addition bootstrap; exact manifest evidence refreshed (102 passed). RC4 tag/candidate/deployment-version distinction recorded; no Mays source or active pin changed. | [`../reports/RIS-MO-DSGVO-IDENTITY-CLOSURE-07.md`](../reports/RIS-MO-DSGVO-IDENTITY-CLOSURE-07.md); RIS evidence source `3195816`; Mays identity contract tests 31 passed on `c0b39d4`. |

### Final Acceptance 04 — package dependencies and stop state

- Package A's isolated branch is exactly three commits ahead of its common base
  `ed17bf6b712ff58c8722eb92f11fa79bb839c764`, which is the current
  `feature/ris-dsgvo-compliance-01` HEAD. Its changes are additive to that base,
  but no merge/cherry-pick is performed here. Review the nine-file diff and
  preserve the existing `MOPrivacyOwnerV1` contract/tests/report.
- Before claiming DSAR closure: confirm the actual Orders API JWT subject is the
  data subject (or obtain a provider-owned service-to-subject binding); add a
  RIS adapter using existing privacy orchestration with action scope, partial/
  timeout semantics and no blind retry; resolve Legal/data-owner decisions;
  migrate only verified legacy mappings under separate approval; integrate
  Package B into a separately approved provider version and installer contract;
  then run exact-SHA synthetic XRepo and restore-reconciliation acceptance.
- Package C is a local policy calculator only. Retention duration/start-event
  decisions remain open. The compact decision matrix, dry-run migration and
  live-stack acceptance prerequisites are in the linked Final Acceptance 04
  report. No main merge, live action, AWS mutation, ledger activation or provider
  pin change is authorized.

## Binding technical architecture targets — do not reopen

These are confirmed target decisions, not options for another selection round:

| Area | Confirmed target | Rationale / source status | Separate residual status |
|---|---|---|---|
| S3 | SSE-S3 (`AES256`); CMK only for demonstrated additional protection need | Terraform source configures SSE-S3; customer-managed keys add key/IAM, operations and cost obligations and do not replace authorization or tenant isolation. Per-bucket proof below and in security triage. | Per-resource safeguards and owner risk evidence remain open; keep Trivy findings visible. |
| SQS / DLQ | SSE-SQS; no blanket CMK | Target is fixed. Current source sets `sqs_managed_sse_enabled = true` for all five queues, matching the sibling agent-transport module. This is local source/configuration evidence only; no plan or live AWS query. | The local-only source change is complete; queue/resource-use evidence, owner risk record and deployed-state verification remain open. The five historical Trivy rows are absent from exact scans `46251636530`, `46255117989` and `46255500946`; none is dismissed. |
| CloudTrail | SSE-S3, log-file integrity validation and restricted bucket access | Existing Terraform specifies SSE-S3, log validation, multi-region management events and restricted S3 delivery/read access. | Preserve the Trivy finding; source evidence is not live-state evidence. |
| CloudFront `health_public` | No additional AWS WAF; static public health presentation only | Terraform source: HTTPS redirect, GET/HEAD, private SSE-S3 origin, OAC SigV4, distribution-scoped `s3:GetObject`, no query/cookie forwarding, zero TTL. | **ARCHITECTURE DECISION CONFIRMED — OWNER RISK ACCEPTANCE PENDING.** Request-volume/cost and public-information risks are documented; `AWS-0011` stays open. |
| Privacy / Mays-Orders | Reuse existing RIS privacy functions and Mays-Orders provider capabilities; no privacy requests as `AgentOrders` | Preserve provider ownership and pin; reuse RIS erasure/fence/resolver paths, not a duplicated provider engine. | `DSGVO-02C` remains PARTIAL on subject linkage, content boundary, terminal-data lifecycle and provider coverage. |
| Agent standard | Privacy Contract + package-bound Build Evidence are mandatory for every agent capability | Existing Eligibility remains fail-closed; the isolated bootstrap permit is accepted only in its explicit pytest process and is not evidence. | Addition now has verified package-bound evidence. Only the Addition synthetic-reference policy is approved; other package policies remain blocked and received no regenerated evidence. |

No architecture decision alone authorizes implementation, Terraform changes, AWS mutation, provider/pin upgrades, deployment or release. Formal owner risk acceptance and implementation approval are distinct from the confirmed target. No scanner finding is dismissed by an architecture decision.

## Trivy finding-to-decision and required risk-evidence register

The historical Trivy inventory had 13 findings; latest exact scan `46255500946` on SHA `cea597c` reports 8. The five historical SQS findings are absent after source alignment; none is dismissed. This register preserves their historical resource proof needs and maps remaining findings to targets. Detailed controls remain in [`RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md`](../security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md). Terraform source is configuration evidence, not proof of deployed AWS state.

| Finding / resource | Confirmed target | Required risk evidence | Formal risk acceptance | Implementation approval |
|---|---|---|---|---|
| `AWS-0132` S3 `data` (`terraform/main.tf:419–448`) | SSE-S3 | `AES256` 432–440, versioning 425–430, public-access block 442–448; validate bucket policy/access and data purpose/retention. | Data/resource owner to confirm evidence and record residual CMK-control risk. | No change for target; no AWS mutation. |
| `AWS-0132` S3 `jobs` (`terraform/modules/analysis_runtime/main.tf:61–100`) | SSE-S3 | Encryption 76–84, public-access block and one-day lifecycle 87–100; verify runtime enablement, payload, role scope. | Analysis/data owner confirmation and residual-risk record. | No change for target. |
| `AWS-0132` S3 `trail` (`terraform/modules/cloudtrail/main.tf:19–56`) | SSE-S3 | Encryption 48–56, ACL ownership 27–33, public-access block and delivery policy 63–130. | Audit/security owner confirmation and residual-risk record. | No change for target. |
| `AWS-0132` S3 `documents` (`terraform/modules/documents/main.tf:7–52`) | SSE-S3 | Encryption/versioning/public-access block 10–40; verify tenant isolation, presigned-URL authorization/lifetime, CORS and stored content. | Document/data and privacy owner confirmation. | No change for target. |
| `AWS-0132` S3 `health_state` (`terraform/modules/health_plane/main.tf:6–33`) | SSE-S3 | Encryption, versioning and public-access block; verify contents and writer/publisher scope. | Health-plane/security owner confirmation. | No change for target. |
| `AWS-0132` S3 `public_presentation` (`terraform/modules/health_public/main.tf:1–57`) | SSE-S3 | Encryption/public-access block 1–29; OAC and distribution-restricted bucket policy 31–57; review public fields. | Publication/privacy owner confirmation of content and residual risk. | No change for target. |
| Historical `AWS-0135` SQS `work_queue` (`terraform/modules/sqs/main.tf:3–19`) | SSE-SQS | Source now sets SSE-SQS and redrive 13–16. This alert is absent from run `46251636530` on SHA `112f723`; verify payload/use, producer/worker IAM and deployed setting independently. | Queue/runtime owner evidence and residual-risk record remain open; no live state queried. | Source was changed in the previously authorized local-only step; no plan/apply. |
| Historical `AWS-0135` SQS `dlq` (`terraform/modules/sqs/main.tf:21–28`) | SSE-SQS | Source now sets SSE-SQS and 14-day retention; this alert is absent from run `46251636530`. Verify payload, redrive operation and least-privilege incident access. | DLQ/privacy owner evidence and retention-risk record remain open; no live state queried. | Previously authorized local-only source change; no plan/apply. |
| Historical `AWS-0135` SQS `agent_cv_queue` (`terraform/modules/sqs/main.tf:30–43`) | SSE-SQS | Source now sets SSE-SQS and redrive 37–40; alert absent from run `46251636530`. Verify CV payload minimization, producer/consumer scope and use. | Runtime/data owner evidence remains open; no live state queried. | Previously authorized local-only source change; no plan/apply. |
| Historical `AWS-0135` SQS `agent_ats_queue` (`terraform/modules/sqs/main.tf:45–58`) | SSE-SQS | Source now sets SSE-SQS and redrive 52–55; alert absent from run `46251636530`. Prove actual use (triage says unused), payload and IAM if used. | Queue owner evidence and use-status confirmation remain open. | Previously authorized local-only source change; no plan/apply. |
| Historical `AWS-0135` SQS `agent_match_queue` (`terraform/modules/sqs/main.tf:60–73`) | SSE-SQS | Source now sets SSE-SQS and redrive 67–70; alert absent from run `46251636530`. Verify payload, consumer scope and actual use. | Queue/runtime owner evidence remains open; no live state queried. | Previously authorized local-only source change; no plan/apply. |
| `AWS-0015` CloudTrail trail (`terraform/modules/cloudtrail/main.tf:134–149`) | SSE-S3 + integrity + restricted access | Multi-region management events/log validation 134–149; destination SSE-S3 and delivery policy in trail bucket lines 48–130; verify delivery and integrity operationally. | Audit/security owner confirmation and residual CMK-control record. | No change for target. |
| `AWS-0011` CloudFront `health_public` (`terraform/modules/health_public/main.tf:31–96`) | No additional WAF | OAC/bucket scope 31–57; static distribution, HTTPS, GET/HEAD, no query/cookie and zero TTL 59–96; prove public content and operational cost monitoring. | **PENDING:** named health/public owner approval; Security/network review; date and review trigger. | No WAF/Terraform change authorized; reassess before public-scope expansion. |

The user-fixed S3/SQS/CloudTrail choices are not reopened in this table. Source alignment and scanner disappearance do not establish deployed settings or close owner-risk records. For all resources, source evidence and owner risk records do not imply live AWS verification.

## Consolidated continuation queue

Continue independent tracks in parallel where test/source boundaries permit. Reuse linked reports rather than copying them. For each completed package, record focused validation and exact commit/push; scanner-bound changes need complete same-SHA coverage.

| Track | Next bounded action | Exit proof / stop condition | Approval distinction |
|---|---|---|---|
| Security remediation | Continue causal Bandit/CodeQL packages only; latest exact SHA `cea597c` / run `46255500946`: 2,462 findings (Bandit 2,107; CodeQL 347; Trivy 8), reports complete, B310=0; Bandit/Trivy and gate failed. The two HIGH B103 cases were traced to deliberate negative-test fixtures; retain tests and visible alerts. | Focused tests, commit/push, complete exact-SHA Bandit, CodeQL, Gitleaks, pip-audit, Trivy and consolidated evidence. | Architecture decisions fixed; resource owner-risk records remain separate. Results historical to cited SHA. |
| SQS source alignment | **Already implemented locally and validated** in commit `112f723`; see [`RIS-SQS-SSE-SQS-CHANGE-PROPOSAL-01.md`](../security/RIS-SQS-SSE-SQS-CHANGE-PROPOSAL-01.md). | No reimplementation, provider resolution, plan, apply or AWS query. Continue only queue payload/use, owner-risk and deployed-state evidence. Latest exact scans report no SQS Trivy rows; this is not live-state proof. | Source-change step is complete; do not treat scanner disappearance as owner acceptance or deployment verification. |
| Addition evidence bootstrap | **LOCAL PASS; implementation complete**; record at [`RIS-DSGVO-EVIDENCE-BOOTSTRAP-BOUNDARY-PROPOSAL-01.md`](RIS-DSGVO-EVIDENCE-BOOTSTRAP-BOUNDARY-PROPOSAL-01.md). | Source commits `f5f1dd4`, `7b5d7c1`, `9c66d95`, `5905598`, `f951f62`; evidence `e3d3c80`. Original manifest selection: 41 passed, zero skip/deselect/xfail/xpass; signing occurs inside the isolated test runner; independent bindings and normal-loader verification passed. CI workflow job added; hosted execution pending. | No productive Eligibility/runtime change or plugin in the 118-entry ZIP. Existing evidence was backed up/hash-checked; other package files untouched. |
| Agent migration | Regenerate only packages with already-approved capability policies; keep unapproved capabilities fail-closed. | Addition (`math.add`) has current source/contract/test/build provenance. No regeneration for the other ten packages. | Existing approval record identifies Addition synthetic reference only; other capability-specific decisions remain outstanding. |
| Unified privacy QA / Provider | Reuse `scripts/unified_tests.py`; preserve Orders pin `db4f9e7…`; isolate RIS, provider and XRepo jobs; distinguish BLOCKED from FAIL/PASS. | `RIS_PRIVACY` on source `f951f62`: overall BLOCKED. Addition/privacy/fence/parser/provider groups passed; Reference/Dummy (23), ATS (8), Analysis (17) and package-material (1) failures remain while their policies/evidence are unapproved. Mays provenance VERIFIED; historical worker bundle SHA mismatch flagged. | No policy approval inferred from tests; no AWS/Terraform changes or deployment. Other requested profiles remain open. |
| Owner risk acceptance | Route prepared CloudFront record and resource evidence to accountable owners; record sign-off only when actually supplied. | Named owner, scope, residual risks, date, reviewer and review/expiry captured; findings stay visible. | Actual missing owner approval, not a re-selection of confirmed architecture. |

Overall remains `PARTIAL` until complete source-bound technical proof and separately required owner/legal/release approvals exist. Do not mark compliance or live deployment state from test or Terraform-source evidence alone.

## Stop gate

Implementation is active under explicit authorization. The approved test-only bootstrap has been implemented locally and in CI configuration; local original Addition tests pass and its final evidence verifies normally. Hosted CI execution remains pending. `RIS_PRIVACY` still blocks on unapproved Reference/Dummy/ATS/Analysis policies/evidence and the historical worker-bundle SHA discrepancy; other unified profiles remain open. The atomic write-time fence and result replay suppression are implemented and tested synthetically, but external delivery remains a separate non-atomic boundary. CV/Job and Orders capability policy approvals remain open. DSGVO-02C remains `PARTIAL`. No AWS/Terraform action, deployment, provider/pin change, Main merge, real-data processing, legal retention or operational approval occurred.
