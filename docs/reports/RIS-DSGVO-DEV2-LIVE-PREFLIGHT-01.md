# RIS-DSGVO-DEV2-LIVE-PREFLIGHT-01

**Baseline:** `e72ed9f4548f13906354bc222b2f0e5bf3c54e48`  
**Verification date:** 2026-12-01  
**Scope:** targeted read-only preflight for the existing runtime-readiness plan  
**Decision:** **NO-GO – DO NOT ACTIVATE OR RUN LIVE ERASURE**

## G06 live acceptance packet — prepared, not authorized (2026-12-03)

This section consolidates the existing DEV2 live packet; it does not authorize
execution or supersede the more recent read-only baseline below. This task
verified repository documents only. No AWS/STS query, credential use, live
invocation/test, Terraform command, mutation, deployment, erasure activation,
or pin activation was performed. Nothing in this packet establishes today's
live state. All account, resource, and state values below are retained from
dated evidence and must be freshly re-verified under separate authorization.

### Bounded proposed scope and explicit no-go boundary

The only candidate acceptance scope presently described by the evidence is a
single synthetic RIS-DEV2 lifecycle acceptance against the documented existing
synthetic subject `ris-dev2-canary-07`, its own verified issuer/tenant/partner
binding, and its own explicitly approved data only. It is not approval to
create a subject, profile, entitlement, fixture, or object. The earlier
preflight records an expired entitlement (`2026-11-26T17:40:28Z`) and an
ACTIVE `analysis-agent`, while the runtime readiness reports the Analysis
synthetic expiry also past. These are dated/stale observations, not current
facts. The current report's own 2026-12-01 read-only evidence says the public
lifecycle is unavailable, production fencing/quiescence are absent, inventory
is incomplete, and `analysis-agent`/Analysis are ACTIVE; this alone blocks
acceptance. `ats-agent` being INACTIVE does not satisfy the required condition
that both ATS and Analysis remain INACTIVE.

Candidate source/configuration is not the active deployed artifact. Existing
source and synthetic tests (including the 261-pass/326-subtest checkpoint,
public lifecycle simulations, and S3 Stubber tests) establish local contracts
only. The deployed package hashes recorded in the historical preflight cannot
be authoritatively mapped to a Git commit. Provider pin `db4f9e7` remains the
documented active pin; candidate source must not be activated or deployed by
this packet. No architecture, pin, artifact, or AWS state is changed here.

### Separate permissions required before any operational step

No command below is authorized by this document. A later task must obtain
separate, written, exact-scope approvals before even conducting the associated
live read-only preflight, and distinct approvals for each mutating/action gate:

1. **Read-only identity/baseline** — named operator, UTC window, account,
   region, profile/principal, workspace, backend bucket/key/lock table,
   state serial/lineage/version, protected-resource baseline, deployed
   Lambda/API identity, configuration, and package-to-source/artifact binding.
   Required command families, only when authorized: `aws sts get-caller-identity`,
   AWS `describe/get/list` scoped to named resources, and read-only state
   inspection. These must not be run as part of this preparation.
2. **Fixture or identity/entitlement changes** — separate data/identity owner
   and operator approval naming exact synthetic subject, tenant, partner app,
   API profile, resource/item keys, values, TTL, and cleanup. No entitlement
   grant/renewal, Cognito change, test-data create, or synthetic-expiry renewal
   is implied.
3. **Plan/apply/deployment/activation** — separate infrastructure/security
   and service-owner approvals binding exact source SHA, reproducible artifact
   SHA-256, deployed `CodeSha256`, explicit backend/state identity, saved-plan
   SHA-256, reviewed action list, and exact feature flags. A fresh plan is
   required after any input change; plan and apply/deploy/flag activation each
   require separate authorization. No `terraform init/plan/apply/destroy`,
   Lambda update/invoke, or flag change is authorized.
4. **Preview/read/export** — separately approve exact authenticated routes,
   subject/tenant scope, request hashes, expected categories, rate/count limits,
   evidence handling, and owner/cleanup. Preview is not proof of complete
   inventory and is not execution approval.
5. **Destructive erasure** — separate privacy/data owner, service owner, and
   operator approval for exact operation, categories, idempotency key, subject,
   document keys/version IDs, time window, retry policy, rollback/stop authority,
   and cleanup/evidence retention. Public integration and production fencing
   gates must first be closed; no erasure request or activation is authorized.

### Identity, inventory, and artifact gates (all presently blocked)

- Establish verified JWT `sub`, issuer/client, tenant, ACTIVE partner
  application and APIProfile owner bindings together; never infer identity from
  email or a caller-supplied field. Confirm a current, unexpired
  `ats-agent`/`analyze.job` entitlement only if that path is explicitly in the
  approved scope. Historical bindings or entitlements cannot be reused as
  current proof.
- Confirm both ATS and Analysis inactive, consent/notice conditions, and
  synthetic validity beyond the approved window. Resolve the stale Analysis
  expiry only via a separate approved action. Existing conflicting/expired
  reports require fresh observation; do not reconcile by assumption.
- Bind reviewed source SHA → deterministic bundle SHA-256 → approved deployment
  manifest → deployed package hash/configuration. Current reports explicitly
  lack authoritative source/deployed-hash equivalence. Stop if any link is
  missing, stale, or mismatched; a candidate pin/hash is not the active pin or
  deployment.
- Bind the reviewed plan to the same exact source, provider lock, backend,
  workspace and state version; inspect every action. Any delete, replacement,
  protected/shared resource action, unexplained drift, or changed state is STOP.
- Obtain a complete identity-scoped inventory and approved retention/legal
  decisions. Current preview intentionally reports unsupported categories and
  `inventoryComplete=false`; credentials, API profiles, work items, S3
  versions, system records and privacy receipts are not established empty.
  The dated preflight found the public builder unavailable and production
  fencing/quiescence absent. Subsequent tracked source adds a production
  composition and lease; see the source/test reconciliation below, including
  the remaining cutover-read IAM gap. Neither source nor local tests establish
  current deployed behavior or complete live inventory.

### Runtime source/test reconciliation at G06 baseline `d13835e`

This is a tracked-source comparison at exact starting revision
`d13835e274290e37ad4b66a48c305a36486c0369`, not a live check. The implementation
commits below are ancestors of that revision. They post-date the 06C/06D
blockers in `docs/reports/RIS-DSGVO-FINAL-ACCEPTANCE-06A.md`; those historical
statements that the builder/production lease were absent are superseded for
source status only. No deployment, runtime configuration, account state, or
approval is inferred. Overall decision remains **NO-GO**.

| Historical blocker | Current tracked source at `d13835e` | Test evidence / disposition |
|---|---|---|
| Public lifecycle builder absent/fail-closed | **Composition implemented in source; operational wiring remains incomplete.** `lambda/handler.py::_build_public_erasure_lifecycle` (introduced `fc0dea4`, completed in `0db896b`) composes operation/freeze/profile/ticket/cutover/phase/lease/S3 components only when all seven flags and required table/bucket/cutover IDs are present. It still returns `None` when a gate/config/client/composition is unavailable. At the reviewed source, the cutover read IAM gap below can prevent the composed path from successfully reading its required evidence. | `tests/test_public_erasure_lifecycle.py::test_production_builder_stays_disabled_without_all_explicit_gates` and `::test_production_builder_composes_existing_components_without_live_calls` test default-off and no-network composition; they do not invoke AWS IAM. **Not live/deployed proof.** |
| Durable quiescence/active-upload proof absent | **Implemented in source, with bounded semantics; not live-state proof.** `agents/ecosystem/privacy_s3_erasure.py::DynamoDBS3QuiescenceLeaseStore` persists a conditional lease in the phase table; `lambda/handler.py::quiescence_inputs` serializes reconciliation, strongly enumerates owner tickets, reconciles controlled MPUs, checks cutover, and re-assesses after inventory. Unknown/completing tickets, unproven cutover, and direct-PUT-era tickets without controlled MPU evidence block. | `tests/test_r08_c0f_s3_erasure.py` covers lease restart/exclusion/takeover and S3 quiescence; `tests/test_public_erasure_lifecycle.py` covers composition and lifecycle flows. **Locally test-backed; production persistence/concurrency not exercised against deployed DynamoDB.** |
| Upload-ticket owner ledger/list absent | **Implemented in source.** `agents/ecosystem/privacy_upload_ticket.py::UploadTicketLedgerRepository.list_by_owner` performs bounded, paginated strongly consistent base-table scans under matching active USER/CV freeze checks and exact user/tenant/partner/issuer filters; Terraform adds table-scoped `dynamodb:Scan` (`terraform/modules/lambda/main.tf::lambda_upload_ticket_ledger`). | `tests/test_r08_c0f_2c_upload_ticket.py` (historical checkpoint: 6 passed); current focused run below includes it. **Test-backed against local fakes, not deployed table/IAM proof.** |
| Upload cutover write-only/no configured identity | **Implemented in source.** `agents/ecosystem/privacy_upload_cutover.py::UploadCutoverRepository.get` uses `ConsistentRead=True`, validates configured immutable ID and stored evidence; Terraform `upload_cutover_id` defaults blank and is required when opt-in flag is true (`terraform/variables.tf`). | `tests/test_r08_c0f_2d_cutover.py` (historical checkpoint: 5 passed); current focused run includes it. **No live cutover record/evidence verified.** |
| Direct presigned PUT and late in-flight upload race | **Partially closed in source, legacy path remains fail-closed.** `lambda/documents.py` controlled CV upload creates an MPU and persists its private ID before issuing UploadPart URL; completion transitions through `COMPLETING`, commits observed part and handles replay; reconciliation aborts/re-lists owner MPUs. Legacy `/me/documents` direct PUT contract remains unchanged; legacy tickets with no controlled MPU, unresolved `COMPLETING`, unknown MPU outcomes, and incomplete cutover evidence block quiescence. Expiry is not proof. | `tests/test_secure_documents.py`, `tests/test_partner_cv_document_api.py`, `tests/test_r08_c0f_2c_upload_ticket.py`, and `tests/test_r08_c0f_s3_erasure.py` cover synthetic/fake paths. **Not proof that all historical grants/transfers in DEV2 are enumerated or terminal.** |
| S3 versioned adapter classified local-only | **Production adapter implemented in source.** `agents/ecosystem/privacy_s3_erasure.py::ProductionFencedS3VersionedAdapter` sets `local_only=False`; `_build_public_erasure_lifecycle` supplies `verify_durable_fence`, which reloads operation/freeze/phase before each list/delete and refreshes the exact tenant/user prefix. Explicit version IDs, markers, re-inventory and S3-before-metadata ordering remain. Base `FencedS3VersionedAdapter` remains local/test-only. | `tests/test_r08_c0f_s3_erasure.py` and `tests/test_r08_c0f_s3_botocore_stubber.py` cover adapter/fence/version semantics; public builder test asserts production adapter classification. **Stubber/fake tests are not deployed S3 evidence.** |
| Flags/IAM scope not wired/known | **Source permission corrected, version-list path now deliberately fail-closed.** Seven root/module flags default false. Ticket `Scan` remains scoped to the ledger ARN; lease permissions target the phase table; multipart abort/list-parts target `tenant/*`; multipart listing retains its `s3:prefix` condition. Integrated commit `987f962` adds only `dynamodb:GetItem` alongside `PutItem` on `var.upload_cutover_table_arn`. It removes `s3:ListBucketVersions` from the shared Lambda role because the role has no IAM context to bind the runtime-dynamic owner prefix; `s3:ListBucket` remains for the distinct legacy document-delete path. Consequently, production version enumeration cannot be authorized by the current role: keep C1B/erasure flags off until the existing owner-bound version-list requirement is safely met and reviewed. No broad wildcard or prefix claim is made. | `tests/test_g06_iam_scope.py`: 14 targeted tests passed; the read is scoped to the cutover table and version listing is absent. Live role/flags remain unknown. The pinned builder source at `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` defines the expected `iam_handler_role_name`; the ignored generated module was stale and has been refreshed. Builder `--check` passes, and focused builder/root-contract tests pass (24). Root `terraform fmt -check -recursive`, `terraform init -backend=false`, and `terraform validate` now pass (validate emits provider deprecation warnings). The builder regeneration command itself exited at its temporary-directory fmt step with `WinError 2`; therefore a complete clean builder invocation is not claimed. No AWS call or mutation. **Runtime permission defect partly corrected; versioned-erasure path remains blocked.** |

Focused offline selection executed for this reconciliation:
`python -m pytest tests/test_public_erasure_lifecycle.py
tests/test_r08_c0f_s3_erasure.py tests/test_r08_c0f_2c_upload_ticket.py
tests/test_r08_c0f_2d_cutover.py tests/test_secure_documents.py -q` —
**56 passed**. It uses local fakes/stubbers; no live services. This does not
replace or claim the earlier broad suite or the historical 261/326 checkpoint.
No live `POST`, Terraform command, AWS/STS access, flag activation, fixture,
erasure, pin, deployment, or Main merge occurred.

G06 permission correction at integrated commit `987f962` ran
`python -m pytest tests/test_g06_iam_scope.py -q` — **14 passed**. The first
root validation attempt was blocked by a stale ignored generated Mays-Orders
module missing `iam_handler_role_name`. The pinned builder source
`db4f9e79980443de1cd3d5b688a33c0cf0eb771f` contains that required output. After
refreshing the generated module, `python -m installer.build_mays_orders_module
--check` passed; `tests/test_build_mays_orders_transport_outputs.py` and
`tests/test_terraform_consent_deployment_unblock.py` passed (**24 passed**).
Root `terraform fmt -check -recursive`, `terraform init -backend=false`, and
`terraform validate` then passed; validate emitted deprecation warnings. Note:
the builder `--force` invocation did not complete successfully because its
temporary-directory Terraform fmt step returned `WinError 2`; no full builder
success is claimed. No generated module or Orders source was hand-edited, and
no AWS operation occurred.

#### Effect on the seven owner-approval scopes

Approvals remain **MISSING / NOT GRANTED**. The source work changes prerequisites
and review material, not the approval authority or operation boundaries:

| Approval | Precise adjustment based on current source | Still required / dependency |
|---|---|---|
| Release/operator | Add reviewed implementation revision and exact test-backed source scope to the request; do not state that production fencing is absent in source. | Named operator, UTC window, fresh read-only identity/state/artifact preflight, and separate authorization per read/action remain required. |
| Data/identity | No scope reduction or substitution. Existing subject/bindings are dated evidence only. | Named synthetic owner, issuer/tenant/partner/APIProfile binding, fixture allowlist and any creation/cleanup approval remain separate; no entitlement is needed for erasure itself. |
| Privacy/legal | No change. Source partial/unsupported inventory does not make purpose, lawful basis, retention or receipt decisions. | Approve exact categories, treatment of unresolved/unsupported categories, retention and evidence handling before destructive acceptance. |
| Security/runtime | Replace obsolete prerequisite wording “implement production adapter/durable lease” with “review `ProductionFencedS3VersionedAdapter`, durable lease/fence, multipart reconciliation, and test evidence; verify deployed code and live IAM/flags.” Resolve/review the source cutover-table `GetItem` omission before runtime use, and review the still bucket-wide `ListBucketVersions` grant alongside the table-scoped Scan and constrained MPU permissions. Keep all seven flags false until separately approved activation. | This review depends on exact artifact/deployment mapping and fresh live configuration/IAM evidence. The source permission gap requires correction and regression evidence; no approval or live proof is implied by tests. |
| Artifact/infrastructure | Bind the now-current candidate source and deterministic artifact to a fresh reviewed plan/deployment; prior hashes/plans cannot be reused as approval for this source. Include any reviewed IAM correction and its exact plan action set; no saved plan may be reused after a change. | Separate approvals for plan, apply/deploy, and activation; current task ran no Terraform command. |
| Service/budget | No change to external processor, SKU, price, or outbound-request boundaries. C1A/C1B erasure acceptance needs no ATS/Analysis entitlement or external request. | Any future separate ATS/Analysis or processor path requires its own approval and cannot be inferred from this erasure packet. |
| Cleanup/rollback | No change; implementation is destructive and erasure is not reversible. | Named independent verifier and exact approved fixture/object/version identifiers, stop/recovery procedure, and separate cleanup authorization remain required. |

### Three organizational approval packages — proposal, NOT GRANTED

These packages group the seven existing owner approvals for routing and review;
they do not merge approval authority. Each mutating or destructive operation
still needs its own explicit action approval.

| Package | Existing approval owners included | Scope / dependency | Explicitly separate authorization still required |
|---|---|---|---|
| **A — Testbereitstellung** | Release/operator; data/identity; artifact/infrastructure; service/budget | Identify the exact source/harness/artifact, approved test subject and owner bindings, test window, budget ceiling and cleanup identifiers. Start with read-only baseline and offline/hosted non-LIVE regression evidence. Any current identity, state, entitlement or deployed-hash evidence must be freshly verified before use. | Creating/changing a subject, fixture, entitlement, data, or deployed artifact is not granted by package A; each requires its own scoped approval. |
| **B — DSGVO Live-Abnahme** | Release/operator; data/identity; privacy/legal; security/runtime; artifact/infrastructure; service/budget | Only after package A readiness, complete inventory/legal decisions, deployed source/artifact binding, both ATS and Analysis inactive, reviewed runtime/IAM scope, and every technical blocker closed. The current absence of `s3:ListBucketVersions` means the versioned erasure path remains blocked. | Read-only live checks, any deployment, each flag activation, external request/cost, and destructive erasure each require distinct explicit approval. This package itself authorizes none. |
| **C — Cleanup und Upgrade** | Cleanup/rollback; release/operator; data/identity; artifact/infrastructure | Only after successful package B and verified result. Enumerate exact synthetic fixture/object/version IDs, independent verifier, evidence retention and recovery/stop procedure. RIS-DEV upgrade follows DEV2 acceptance and separately approved cleanup/teardown. | Fixture deletion, infrastructure destroy/teardown, and RIS-DEV upgrade are separate approvals with fresh exact plans/state/artifact review; no action is implied by package C. |

All seven source approvals remain **MISSING / NOT GRANTED**. Packages are an
organizational grouping only; one bundled signature cannot authorize every
action across all three phases.

The independent `e2e-ats-3af7ce08bd99` WorkItem and unbound DLQ ownership gate,
the observed Analysis ACTIVE mismatch in dated evidence, incomplete category
inventory, no authoritative deployed-hash mapping, and absent owner decisions
remain hard stops. Their current live status is **unknown** because this task
performed no live query. Do not treat this source reconciliation as readiness,
approval, or an executable live test plan.

### Rollback, cleanup, and stop conditions

There is no approved rollback or cleanup operation in this packet. Never
auto-rollback, retry a create/execute, redrive, recover, delete, or change
visibility. A later authorization must specify a recovery owner and exact
permitted inverse action; erasure is irreversible and cannot be treated as
rollback. Cleanup approval must enumerate only created synthetic fixture IDs,
object keys and explicit version IDs, with a second-person verification and
redacted evidence policy. Stop immediately for identity/tenant/owner mismatch,
unknown or incomplete inventory, a changed account/backend/state/artifact,
unexpected resource or plan action, ACTIVE ATS/Analysis, expired/missing
entitlement or synthetic validity, missing approval, ambiguous request/result,
any real-person data, foreign key/version, unknown S3 outcome, drift, timeout,
or unapproved charge/external request. Preserve state and escalate; do not
attempt cleanup unless separately authorized.

### Missing owner decisions — placeholders, NOT GRANTED

| Approval | Required owner and exact decision | Status |
|---|---|---|
| Release/operator | Named operator, role, UTC window, exact live read-only and later action boundaries | **MISSING** |
| Data/identity | Synthetic subject/issuer/tenant/partner/APIProfile binding; identity and fixture create/cleanup scope | **MISSING** |
| Privacy/legal | Purpose, lawful basis, category coverage, retention, receipt/ledger, evidence and DSAR decisions | **MISSING** |
| Security/runtime | Production fencing/quiescence approval; review of S3 prefix/IAM scope; ATS and Analysis inactive gate | **MISSING** |
| Artifact/infrastructure | Source→artifact→deployment evidence, backend/state baseline, exact plan hash/actions, and per-step plan/apply/deploy/activation approval | **MISSING** |
| Service/budget | External processor approval, test SKU/price semantics, explicit maximum charge and any outbound synthetic request | **MISSING** |
| Cleanup/rollback | Named independent verifier, exact fixture/version identifiers, allowed cleanup and recovery procedure | **MISSING** |

No single bundled approval can substitute for the distinct approvals above.
Blank fields, stale evidence, or changed state mean NO-GO. The AI audit log
and reports remain historical evidence; do not edit the central audit log or
DSGVO master as part of this packet. Proposed concise master update: “G06
prepared the existing DEV2 live preflight packet at
`RIS-DSGVO-DEV2-LIVE-PREFLIGHT-01.md`; preparation only, no live actions;
DEV2 remains NO-GO pending the seven owner gates listed there.”

## Read-only boundary

Only AWS describe/get/list/read operations were used. No Terraform init, plan,
apply, deploy, invoke, test-data creation, identity mutation, S3 object listing,
feature-flag change, or AWS write was performed. No DynamoDB item values outside
the known synthetic canary's binding metadata were read; no credential, token,
password, client secret, or email was requested or emitted. The 261-test /
326-subtest evidence at `e72ed9f` remains preserved and was not rerun or changed.

## Current installation identity and state

| Check | Live/read-only result |
|---|---|
| AWS profile / principal | `default` / `arn:aws:iam::262370457690:user/devnemo` |
| Account / region | `262370457690` / `eu-central-1` |
| `TF_WORKSPACE` | `ris-dev2` |
| Backend bucket / region | `ris-dev2-tf-state-dev` / `eu-central-1` |
| State object | `env:/ris-dev2/dev/terraform.tfstate` |
| State object last modified | `2026-11-28T12:40:38Z` |
| State serial / lineage | `79` / `a0bd361d-5cd1-a207-a8c0-e6888f0be082` |
| State entries / instances | `288` / `291` |
| Lock table | `ris-dev2-tf-lock`, `ACTIVE` |

This is materially newer than retained documents that report serial 25/36 or
an empty state. Those are historical and are not the current baseline. The
local `terraform/main.tf` is a partial backend with key `terraform.tfstate`
and a `mays-ris-tf-lock` default; it does not itself describe this live DEV2
backend. No Terraform initialization was attempted. Any future Terraform
operation must receive an independently reviewed explicit DEV2 backend
configuration and must re-verify the state version/serial first.

## Deployment and protected-infrastructure comparison

API Gateway `r95qvhg2p3` contains `POST /me/erasure`, an `AWS_PROXY` integration
to Lambda `ris-dev2-dev-agent` (payload 2.0). The live Lambda is `Active`,
`LastUpdateStatus=Successful`, runtime `python3.14`, last modified
`2026-11-27T16:10:14Z`, package `CodeSha256`:
`UHvBfbny7gky5C3gOaUIqz8B47srVRDqefLlT5WzpY0=`. Analysis and parser package
hashes are `J2tORCAnIWfdMsWQ1tur7UAIckpwkeTYZQTVRE/iaxA=` and
`+3Qfsl580pIypDpjE3puKoyg6UjMLv32dkuHeRGfMBo=` respectively. Lambda exposes
package hashes, not the originating Git commit; no authoritative deployment
manifest maps these hashes to this repository's `e72ed9f` or another source
SHA. Therefore source/deployed-code equivalence is **unverified**.

Read-only protected-resource checks matched current state to live descriptions:

- Health CloudFront `E9L6M5A0AD7LH`: `Deployed`, enabled; OAC
  `E36K3RAOQ5R68H`, SigV4, signing always.
- DEV2 managed Cognito pool `eu-central-1_OYN9QiHc5` exists. The former 04
  test pool `eu-central-1_K3dkdSipZ` no longer exists. Mays-Orders pool
  `eu-central-1_GInnOix9P` remains a separate state resource.
- Document bucket `ris-dev2-dev-documents`: versioning `Enabled`, all four
  public-access-block settings true, default SSE-S3 (`AES256`). No object
  versions or keys were enumerated.
- `installer/mays-orders-builder.pinned.json` remains pinned to
  `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` (`db4f9e7`). No pin or
  `ris-dev` resource was changed or queried.

The cross-account protected `ris-dev` identity was not queried; this preflight
does not claim its live status. No broad drift plan was run.

## Existing synthetic identity and binding

The existing synthetic canary identity is present in the current DEV2 pool:

- Cognito username `ris-dev2-canary-07`: `CONFIRMED`, enabled; its `sub` and
  `custom:tenant_id` match the known synthetic binding.
- Partner application `ris-dev2-canary-07`: `ACTIVE`, tenant
  `ris-dev2-canary-07`; API profile `aprof_cdbd3b6f803744bf` is `ACTIVE`,
  owner is that synthetic `sub`, with matching tenant, partner application,
  and pool issuer. Its dedicated Cognito client exists and has no explicit
  authentication flows.
- Its historical USER entitlement expired at `2026-11-26T17:40:28Z`. It is
  not a valid entitlement for a new canary and must not be reused or renewed
  without separate authorization.
- Current approximate DynamoDB counts: partner applications 2, API profiles 5,
  credentials 0, partner profiles 0, UserProfile 0, ApplicationV1 0. A
  projection-only registry scan returned exactly one ACTIVE app row and its
  `CLIENT#` reservation. DynamoDB `ItemCount` values are approximate, not a
  strongly consistent proof of emptiness.
- Historical 04 identity `ris-dev2-e2e-04-111714` was verified absent by its
  cleanup report; its pool is absent now. No replacement identity or data was
  created for this preflight.

## Runtime tables, S3, flags, and activation blockers

The following target tables are `ACTIVE`; the service-reported item counts for
the erasure/phase tables are zero:

| Runtime store | Table | Status / approximate count |
|---|---|---|
| Operation/checkpoints | `ris-dev2-dev-erasure-operations` | ACTIVE / 0 |
| S3 phase ledger | `ris-dev2-dev-s3-erasure-phases` | ACTIVE / 0 |
| Partner profile and freeze guards | `ris-dev2-dev-partner-profiles` | ACTIVE / 0 |
| Privacy receipts | `ris-dev2-dev-privacy-receipts` | ACTIVE / 0 |
| Upload ticket ledger | `ris-dev2-dev-upload-ticket-ledger` | ACTIVE / 0 |
| Upload cutover | `ris-dev2-dev-upload-cutover` | ACTIVE / 0 |

Live `ris-dev2-dev-agent` environment confirms these remain false:
`ERASURE_OPERATION_REPOSITORY_ENABLED`, `ERASURE_WRITE_FREEZE_ENABLED`,
`ERASURE_S3_PHASE_REPOSITORY_ENABLED`, `ERASURE_S3_EXECUTION_ENABLED`,
`ERASURE_S3_QUIESCENCE_ENABLED`, `ERASURE_UPLOAD_TICKET_LEDGER_ENABLED`,
`ERASURE_UPLOAD_CUTOVER_ENABLED`, `ERASURE_APPLICATIONS_ENABLED`, and
`PRIVACY_RECEIPT_JOURNAL_ENABLED`. The public lifecycle builder in the reviewed
source returns unavailable. The route and tables existing in AWS do not mean
that the public lifecycle is wired or safe to execute.

**Critical inactive-state mismatch:** live agent catalog reports `ats-agent`
`INACTIVE`, but `analysis-agent` is `ACTIVE`. The analysis Lambda is also
`Active`; `ANALYSIS_SYNTHETIC_MODE=true` remains configured for
`ris-dev2-canary-07`, with an expiry in the past (`2026-11-26T17:40:28Z`);
consent and notice approval are false. This task made no change. Consequently,
the requested “ATS and Analysis remain INACTIVE” condition is **not met** for
Analysis and is a hard stop. Do not run any analysis/canary path. Correcting
this pre-existing state requires its own authorized change and verification.

## Minimal runtime integration / change boundary

No additional DynamoDB table, document bucket, API route, or basic IAM action
was found necessary: the route, operation/phase tables, versioned bucket,
Lambda role policies for the operation/phase/profile tables, and S3
`ListBucketVersions`/`DeleteObjectVersion` actions already exist. These IAM
policies are live. The S3 bucket-level listing grant is not prefix-conditioned;
its scope must be reviewed before production activation, not widened.

The missing work is runtime safety/code, not provisioning:

1. Implement a production lifecycle builder for the existing operation
   repository, write-freeze repository, profile executor, S3 phase repository,
   C1B document integration, and the deployed Lambda's configured tables/bucket.
2. Do **not** promote the current `FencedS3VersionedAdapter`; it is marked
   local/test-only. Supply a production-grade attempt/operation/freeze fence
   and durable quiescence lease/evidence binding. The current coordinator uses
   an in-memory lease fake; all upload/cutover evidence must fail closed until
   real durable proof is wired.
3. Keep S3 deletion scoped to the verified subject document keys and retain
   explicit version IDs, delete-marker handling, re-inventory, and the existing
   S3-before-metadata ordering.
4. Package and deploy only after code review; compare the deployed Lambda hash
   with the approved artifact manifest. No Git SHA can be inferred from the
   currently deployed package hash.
5. The minimum anticipated runtime flag set, only after the production adapter
   and durable evidence sources exist, is:
   `ERASURE_OPERATION_REPOSITORY_ENABLED`, `ERASURE_WRITE_FREEZE_ENABLED`,
   `ERASURE_S3_PHASE_REPOSITORY_ENABLED`, `ERASURE_S3_EXECUTION_ENABLED`,
   `ERASURE_S3_QUIESCENCE_ENABLED`, `ERASURE_UPLOAD_TICKET_LEDGER_ENABLED`,
   and `ERASURE_UPLOAD_CUTOVER_ENABLED`. Do not enable
   `ERASURE_APPLICATIONS_ENABLED` or `PRIVACY_RECEIPT_JOURNAL_ENABLED` for this
   C1A/C1B-only acceptance. Any future code/environment release is an in-place
   Lambda update only if an independently reviewed plan confirms that exact
   scope. No new resource, IAM broadening, Cognito, CloudFront/OAC, DNS,
   Mays-Orders, ATS, Analysis, or `ris-dev` change is in scope. This is a
   future approval boundary, not a change performed here.

## Bundled approval template — **NOT GRANTED**

This template is for a later request. Every required field must be completed;
any blank, changed state, expired entitlement, or failed condition means STOP.
It does not authorize implementation/deployment now.

```text
Request: RIS-DSGVO-DEV2 synthetic erasure acceptance
Target: AWS account 262370457690 / eu-central-1 / workspace ris-dev2
State: s3://ris-dev2-tf-state-dev/env:/ris-dev2/dev/terraform.tfstate
Baseline serial/lineage: 79 / a0bd361d-5cd1-a207-a8c0-e6888f0be082
Target Lambda/API: ris-dev2-dev-agent / r95qvhg2p3 POST /me/erasure
Target data: existing synthetic subject ris-dev2-canary-07 only;
             document bucket ris-dev2-dev-documents;
             tables listed in this report only
Code commit + artifact SHA-256 + proposed Lambda CodeSha256: ______________
Approved operator/principal and execution window (UTC): ____________________
Data owner approval for named synthetic fixture create/delete: ______________
Privacy/security approval for erase execution and evidence retention: ________
Runtime activation flags explicitly authorized (list exact names): __________
IAM policy review/approval (especially S3 prefix scope): ____________________
Rollback owner and approved recovery/stop procedure: _______________________
Cleanup owner and exact synthetic object/version/profile IDs: _______________

PRECONDITIONS (each must be explicitly checked before any mutation):
[ ] fresh read-only account/region/workspace/backend/state verification matches
    this target and written approval
[ ] source/artifact/deployed SHA and Lambda integration independently verified
[ ] Analysis is INACTIVE and ATS is INACTIVE; stale Analysis synthetic mode is
    resolved under separate approval; no entitlement is reused after expiry
[ ] approved production fencing and durable quiescence/upload evidence adapter
    exists, passes offline and deployment-specific contract tests
[ ] operation/freeze/phase/upload repositories, IAM scope, and rollback are
    reviewed; feature flags remain false until approved step
[ ] exact subject ownership and synthetic-only scope verified; no real subjects
[ ] fixture creation and destructive erasure both explicitly authorized
[ ] simultaneous operator approves immediate stop for any foreign/missing key,
    unknown S3 result, incomplete inventory, drift, or ownership mismatch

Decision: [ ] APPROVE this exact bounded package  [ ] REJECT  [ ] DEFER
Approver / role / timestamp / approval reference: __________________________
```

## Final integration checkpoint — 2026-12-03 (source-only; NOT READY)

- C1A/C1B acceptance criteria v2 are approved in Acceptance-11: parser/ATS/Analysis prerequisites (ATS/Analysis must remain inactive) and four historical `if_present` saved-plan fixtures are outside current erasure acceptance. The tests remain; the Native aggregate remains BLOCKED; skips/unrun checks are not PASS. A later deployment still needs its own fresh plan/hash review.
- G02 provider task branch `f7fd7b09cbabf1b230ffa0feb366028a931d61d7` implements the owner-approved RS256 assertion and atomic idempotency in the existing Orders table; 11 focused tests, 251 Lambda tests, exact RIS contract node (1 passed), Terraform format/isolated validation passed. It is not integrated into the registered provider candidate or active RIS pin. Its Cognito-JWT-protected internal route remains fail-closed until trusted JWKS, issuer and audience are supplied. No pin activation/deployment is authorized here.
- G03 Linux builder QA: hosted run [`47154717356`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47154717356), exact builder pin `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`, `ris-dev2`, Ubuntu 26.04/Python 3.14.10/Terraform 1.17.0; complete build, fmt, isolated init and validate passed. Focused builder wrapper suite: 18 passed.
- Final integrated RIS source-only test selection: `python -m pytest tests/test_build_mays_orders_transport_outputs.py tests/test_terraform_consent_deployment_unblock.py tests/test_g06_iam_scope.py tests/test_secure_documents.py tests/test_r08_c0f_2c_upload_ticket.py tests/test_r08_c0f_2d_cutover.py tests/test_public_erasure_lifecycle.py -q` — **70 passed**. Root `terraform fmt -check -recursive`, `terraform init -backend=false`, and `terraform validate` passed; validation emitted provider deprecation warnings. No backend/state/AWS access.
- Runtime change was regression evidence only: legacy direct-PUT/ISSUED, `COMPLETING`, unknown controlled-MPU outcomes and unknown owner-inventory outcomes remain non-quiescent/fail-closed. No live behavior or deployed state was tested.
- G04 remains open: Gitleaks IDs 1–17 remain uncorrelated; **0 closed**, owner issuer status/revocation evidence not supplied. All eight Trivy HIGH findings remain open, and data-class owner attestations remain pending. No credential was tested/rotated; no AWS action.

**Final status: NOT READY FOR CONTROLLED DEV2 ACCEPTANCE / NO-GO.** Reasons: G02 provider change is an unintegrated/unactivated branch; G06 still lacks safe owner-bound `s3:ListBucketVersions` authority; G04 credential/data-class evidence is unresolved; DEV2 owner approvals remain missing. This checkpoint grants no live test, flag, plan/apply, deployment, erasure, cleanup, credential operation, or Main merge.

## G06 owner-bound version-list IAM determination — 2026-12-03

- Exact result: **not expressible with the current shared Lambda execution-role context**. Runtime derives the exact `tenant/{tenant_id}/users/{user_id}/documents/` prefix from the active operation and supplies it to `ListObjectVersions`; S3 IAM evaluates the shared role's request, not that application-local prefix as an authenticated principal attribute. The current policy has no trusted tenant/user principal tag or other existing context that binds this dynamic value. A bucket ARN grant alone is bucket-wide; an `s3:prefix` wildcard that permits all tenant/user paths would not isolate one owner. Therefore no safe owner-specific `ListBucketVersions` grant is supported by existing runtime context.
- Fail-closed disposition remains: shared role has no `s3:ListBucketVersions`; adapter still supplies the runtime owner prefix, but an attempted production list is denied. Do not enable C1B/erasure on the assumption that prefix passing provides IAM authorization.
- Offline regression: `tests/test_g06_iam_scope.py` checks the tenant/user key and runtime prefix construction, and asserts the shared-role policy has no `ListBucketVersions` action while preserving the distinct legacy `ListBucket` and constrained multipart-list grants.
- Least-change remedy if owner-bound listing is required: keep the current path blocked unless the existing execution path can obtain an IAM-enforced per-owner identity (without a broad wildcard). If no such existing context is available, retain the deny and require a separately authorized architecture/security decision before adding any new mechanism. No policy widening is safe within this task's constraints.
- No AWS call, Terraform/live operation, deployment, permission grant, or feature-flag activation. DEV2 remains **NO-GO**.

### Minimal IAM/interface change prepared (NOT IMPLEMENTED)

The focused follow-up confirmed the current Lambda execution role has no
per-request trusted owner principal tag, session-tag assumption, or owner role.
The runtime's verified operation prefix is a necessary adapter input, but is
not itself an IAM identity. A role session tag set by code running under this
same shared role would not independently authenticate the owner; do not treat
it as an isolation boundary. Therefore the minimum safe design requires an
IAM principal whose owner binding is established outside caller-controlled
request fields and outside the shared role's ability to self-assert arbitrary
owners. No such principal/broker exists in the checked-in execution path.

Prepared policy/interface contract for a separately approved existing-role
extension: pass the verified operation owner to an independently trusted
owner-bound execution identity; allow `s3:ListBucketVersions` only on the
documents bucket with exact `s3:prefix` equal to
`tenant/{tenant}/users/{user}/documents/` (plus its list delimiter semantics);
allow `s3:DeleteObjectVersion` only beneath that same owner documents object
prefix; require explicit `VersionId`; and check the durable erasure fence before
each list and delete. Missing/invalid owner binding, prefix mismatch, foreign
owner, broad prefix, or missing version id must fail before S3. Tests must prove
the IAM conditions and adapter behavior in both positive same-owner and
negative cross-owner/unscoped cases. Do not add a wildcard grant or enable the
path until an independently trusted identity source is present and reviewable.

This task makes no new role/resource, trust-policy, session-tag, or IAM
permission change because the existing role cannot securely establish that
binding. Existing version-delete operations remain narrowly scoped and
version-list remains denied. See G06 task commit `21f2f258` for the fuller
prepared regression matrix. No AWS operation or active feature change.

## G06 local implementation follow-up — 2026-12-03

- The approved local IAM/interface contract is now implemented in the existing
  Lambda execution role: only a tagged self-assumed session may list versions
  or delete exact owner-document versions. The base Lambda session has no
  `ListBucketVersions` or `DeleteObjectVersion` grant. The list grant requires
  the exact `tenant/{tenant_id}/users/{user_id}/documents/` prefix matching
  `aws:PrincipalTag/tenant_id` and `aws:PrincipalTag/user_id`; the trust and
  `AssumeRole` conditions constrain tags to those two non-empty keys and
  self-assumption by this role. No new IAM role/resource or wildcard was added.
- The runtime takes owner values only from the verified durable erasure
  operation/fence, validates each path component, acquires the tagged session
  immediately before each S3 action, and fails closed on missing/malformed
  owner context or unavailable credentials. The adapter verifies same-owner
  list filtering and rejects a foreign-owner version before delete. This is
  local source/test evidence only; it does not prove deployed IAM semantics or
  authorize activation.
- Focused offline regressions: **42 passed** across owner IAM scope, S3
  version-adapter/stubber, and document-erasure integration suites. Python
  compilation and `terraform fmt -check modules/lambda/main.tf` passed;
  `terraform init -backend=false` succeeded. Root `terraform validate` remains
  blocked by the pre-existing generated-module reference
  `module.mays_orders[0].iam_handler_role_name` in `terraform/main.tf:287`;
  module-local validation passed. No plan, AWS call, IAM mutation, deployment,
  or erasure-flag activation occurred. The previous “prepared/not implemented”
  status above records the state before this follow-up and is superseded for
  local implementation status only.

## Final orchestrator recheck — RIS `665bf8a` (2026-12-03)

- **G02 exact-candidate integration BLOCKED.** The registered provider candidate is `0709a7e99c07dc3e69f5e1138fb97cfdc4f997b9`; the tested fix is `f7fd7b09cbabf1b230ffa0feb366028a931d61d7`, whose parent is `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`. They diverge at merge base `9627eb2f43087ab07dd7cc98a21febca142cb3b6`. Both contain overlapping order-service changes; candidate includes privacy/order and atomic erasure-ledger behavior. No transplant/reimplementation was made because safe compatibility with the registered candidate contract could not be established. Candidate tests remain **15 PASS / 1 ERROR**; the error is not waived. Fix-branch tests do not transfer to the registered candidate. No candidate SHA, pin, or activation was produced.
- **G06 BLOCKED, fail-closed:** shared role still has no per-owner IAM context for `s3:ListBucketVersions`; offline scope tests preserve the deny. Remedy within current constraints: retain denial. Any new owner-bound IAM mechanism requires a separate explicit security/architecture decision.
- **G04 BLOCKED on direct owner evidence:** exact original Gitleaks IDs **1–17: 0 closed**; all eight Trivy HIGH findings remain open. No credential was tested or changed. Manual evidence is limited to direct fixture-rejection or issuer-side status from the named owners in `RIS-GITLEAKS-CREDENTIAL-OWNER-DECISIONS-17.md`; listed data-class/retention attestations also remain owner-pending. No-CMK/no-WAF/no-new-paid remains binding.
- C1A/C1B criteria **v2 remain approved and unchanged**. Parser/ATS/Analysis prerequisites while inactive and four saved-plan fixtures remain excluded only from current erasure acceptance; tests remain, skips/unrun are not PASS, and the Native aggregate/skip policy remain unchanged (**Native BLOCKED**).
- One-time common source-only verification after G04/G06 task commits: seven focused files **70 passed**; root Terraform `fmt -check -recursive`, `init -backend=false`, `validate` passed with deprecation warnings. No backend/state/AWS/live operation.

**Final decision: NOT READY FOR CONTROLLED DEV2 ACCEPTANCE / NO-GO.** Mandatory blockers are G02 exact-candidate integration and candidate verification; G06 owner-bound version-list authorization (or continued disabled/fail-closed path); G04 direct credential-owner and data-class evidence; and separately required DEV2 approvals/current live evidence. No pin activation, AWS mutation, deployment, erasure, credential operation, or Main merge occurred.

## Evidence and retained boundaries

The offline readiness evidence remains `261 passed / 326 subtests / 0 skipped`
at `e72ed9f`; this read-only preflight did not rerun or replace it. The Mays
pin remains `db4f9e7`. ATS was not activated. No Analysis, erasure, Terraform,
AWS mutation, test data creation, credential issuance, provider-pin change, or
`ris-dev` action occurred. DEV2 live acceptance remains **NO-GO** until all
preconditions are met and the bundled approval is completed.
