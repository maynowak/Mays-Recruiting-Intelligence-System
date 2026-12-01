# RIS-DSGVO-DEV2-LIVE-PREFLIGHT-01

**Baseline:** `e72ed9f4548f13906354bc222b2f0e5bf3c54e48`  
**Verification date:** 2026-12-01  
**Scope:** targeted read-only preflight for the existing runtime-readiness plan  
**Decision:** **NO-GO — DO NOT ACTIVATE OR RUN LIVE ERASURE**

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

## Evidence and retained boundaries

The offline readiness evidence remains `261 passed / 326 subtests / 0 skipped`
at `e72ed9f`; this read-only preflight did not rerun or replace it. The Mays
pin remains `db4f9e7`. ATS was not activated. No Analysis, erasure, Terraform,
AWS mutation, test data creation, credential issuance, provider-pin change, or
`ris-dev` action occurred. DEV2 live acceptance remains **NO-GO** until all
preconditions are met and the bundled approval is completed.
