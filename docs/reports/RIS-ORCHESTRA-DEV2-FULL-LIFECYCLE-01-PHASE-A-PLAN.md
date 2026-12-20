# RIS-ORCHESTRA-DEV2-FULL-LIFECYCLE-01 — Phase A destroy plan

## Status: approval and safety blocked — no apply

This is the read-only Phase A destroy-plan evidence. It is **not an approval**
and the saved plan must not be applied. No managed AWS resource, Terraform
state, data, credential, or logging configuration was changed. The plan used
and released Terraform's normal transient backend lock.

| Binding | Verified value |
|---|---|
| Repository branch / starting HEAD | `feature/ris-mo-dsgvo-integration-05` / `1839258f6bb17916481da3e58eb052625a2c862a` |
| AWS identity | profile `default`, account `262370457690`, principal `devnemo` |
| Region / workspace | `eu-central-1` / `ris-dev2` |
| Backend | S3 `ris-dev2-tf-state-dev`, key `env:/ris-dev2/dev/terraform.tfstate`, lock table `ris-dev2-tf-lock` |
| State | lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial **79**, 274 managed resources |
| Terraform destroy plan | `%TEMP%\opencode\ris-dev2-destroy-phaseA-20261205.tfplan` |
| SHA-256 / size | `73bad7ec4cdfce25ab4ee67b82313b87664f7ff5eaa8d244eca743eda25a29f2` / 256,766 bytes |
| Plan shape | **0 add / 0 change / 274 destroy / 0 replace** |

The plan was produced using the existing `TerraformRunner.plan(destroy=True)`
path and the current RIS checkout/configuration. It proposes deleting the
DEV2-managed RIS resources, including the embedded `module.mays_orders[0]`,
CloudTrail, Cognito, API Gateway, CloudFront/Health Public, Lambda/IAM, SQS,
DynamoDB, and S3. Terraform bootstrap state bucket and lock table were not in
this project state and are not in the 274-resource plan. State discovery found
no separate `orders/env:/ris-dev2-mays-orders/` state. No Phase A apply was run.

## Safety gates

The existing installer checks were applied without override:

- `is_plan_safe`: **BLOCKED** — deleting the DEV2 Cognito resource server is a
  protected action. The same plan also deletes a CloudFront distribution,
  another strictly protected action. This guard has no approved DEV2-destroy
  exception in the current lifecycle; no code or gate change was attempted.
- Shared-infrastructure guard: **BLOCKED** — `aws_s3_bucket.data` requires a
  separate purpose/content/deployed-consumer review. No
  `--shared-teardown-intent` was inferred from this task request.
- The plan hash is evidence for review only. Changes to source, state, or
  cleanup preparation require a fresh plan and hash before any later approval.

## Secret- and content-free live data inventory

Counts below are metadata only. No S3 object key/body, DynamoDB item, Cognito
username, credential, or SQS message body was read.

| DEV2 asset | Read-only observation | Destruction concern |
|---|---|---|
| Root Data `ris-dev2-dev-data` | Versioning enabled; **0 versions / 0 delete markers** | Terraform wires the bucket ARN into IAM and Lambda S3 permissions. Empty now does not establish purpose or deployed-consumer safety; the existing shared guard blocks it. |
| Documents | **0 versions** | No object data observed in version inventory. |
| Analysis Jobs | **0 versions** | No object data observed in version inventory. |
| Health State | **0 versions** | No object data observed in version inventory. |
| Health Public | **2 versions** | Static public health projection; contents were not read. |
| CloudTrail | **11,825 versions**, trail currently logging; most recent delivery observed 2026-12-05 | These are account audit records. Terraform's plan does not enumerate or archive object versions. Destroy requires an explicit retention disposition and existing approved archive target or explicit deletion approval. |
| 19 RIS DynamoDB tables | Approx. **29 items** by DynamoDB `ItemCount` metadata | Includes nonzero APIProfiles (5), entitlements (2), offers (1), partner applications (2), work items (15), and agent catalog (4). Counts are estimates; record classification/synthetic-only status is unverified. |
| Mays-Orders table | Approx. **13 items** | Content/classification unverified. |
| Cognito pools | DEV2 pool estimate **1 user**; Mays-Orders pool estimate **0** | No usernames or profiles inspected; test-only identity status must be confirmed before deletion. |
| DEV2 SQS | One visible message in `ris-dev2-dev-dlq`; other checked queues 0 visible/in-flight/delayed | Message body not read; disposition needed before deleting the queue. |

## Approval/safety inputs needed to resume Phase A

1. Data-owner confirmation that the nonzero DynamoDB records and DEV2 test user
   are synthetic/disposable, and approval to destroy those DEV2-scoped records.
2. Explicit disposition for the one DLQ message and two Health Public object
   versions.
3. CloudTrail owner/security decision to archive the 11,825 versions to an
   already-approved destination or authorize their permanent deletion; any
   stop-logging/empty-bucket step needs its own concrete plan and approval.
4. Evidence-backed purpose and deployed-consumer review for Root Data, plus an
   approved way to preserve/delete it consistent with the existing shared
   infrastructure guard.
5. An existing supported authorization path for the protected Cognito and
   CloudFront destroys. The current installer refuses these actions
   unconditionally; the guard was not bypassed or changed.

Until these gates are resolved, Phase A destroy is not executable. Candidate
922 remains QA-only and no provider pin was activated. Phases B–D and all live
acceptance tests remain NOT RUN; `RIS-DEV` was not targeted. No Main merge.
