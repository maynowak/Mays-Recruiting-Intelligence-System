# RIS-DEV2-TEARDOWN-PREPARATION-02

## Status: preparation only — destroy plan blocked, no approval or apply

This review uses `RIS-DEV2-TEARDOWN-PREPARATION-02` as a traceable preparation
reference only. It is not a Destroy approval, data-deletion authorization, or
authorization to change shared infrastructure. No AWS resources or data were
mutated; no pin was activated and no Main merge was made.

## Verified context and plan-only result

| Binding | Verified value |
|---|---|
| Starting HEAD / branch | `4495925aef82fb5b58963db233ddcc8cc7194b5a` / `feature/ris-mo-dsgvo-integration-05` |
| AWS | profile `default`, account `262370457690`, region `eu-central-1` |
| Workspace / backend | `ris-dev2`; `ris-dev2-tf-state-dev`, key `env:/ris-dev2/dev/terraform.tfstate`, lock table `ris-dev2-tf-lock` |
| State | lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial **79**, 271 managed resource records |
| Invocation | Existing `python -m installer.ris ... --shared-teardown-intent RIS-DEV2-TEARDOWN-PREPARATION-02 --no-composite --plan-only destroy` path |
| Saved plan | `%TEMP%\opencode\ris-dev2-prep02-plan-workdirs\ris-dev2\dev\terraform\ris-dev2-destroy.tfplan` |
| SHA-256 / size | `3fe1db02b8e3b901848cd427975b038e4de3f5f9b597fde7d505d60eb6aaee73` / 257,556 bytes |
| Planned shape | **0 add / 0 change / 274 delete / 0 replace** |
| Result | **BLOCKED** by `is_plan_safe`: `module.mays_orders[0].module.cognito[0].aws_cognito_user_group.staff` delete is outside the bounded DEV2 Cognito exception. The command returned nonzero before the shared-infrastructure guard; this is not a guard-passing or approval-ready plan. |

The recorded plan scope includes `aws_s3_bucket.data`, 15 Cognito-addressed
deletes, 2 CloudFront-addressed deletes, and 35 deletes under
`module.mays_orders`. These are address counts, not approval of any deletion.
`--no-composite` avoids a separate Orders component teardown; it does not omit
the embedded Mays-Orders resources in the RIS state. Terraform's normal
transient backend lock was used. No plan was applied.

## Evidence-led current data disposition

All live data checks were read-only and limited to counts, tenant/status/date
metadata, or infrastructure configuration. No Cognito identifier/attributes,
DynamoDB item bodies, SQS message body, S3 object keys/bodies, or CloudTrail
event contents were emitted.

| Asset | Current observation and historical evidence | Disposition status |
|---|---|---|
| DynamoDB (19 RIS tables plus embedded Mays-Orders) | 42 rows total: APIProfiles 5, entitlements 2, partner applications 2, offers 1, agent catalog 4, WorkItems 15, Orders 13; remaining scanned tables 0. Tenant metadata has DEV2/test markers on APIProfiles, entitlements, partner applications, and most WorkItems. One WorkItem lacks tenant metadata; offers and Orders lack `tenantId`; agent catalog rows are Terraform-seeded. | Not all rows are proven disposable from tenant names alone. Historical synthetic evidence covers specific earlier test records, not every current row. Owner must classify the 15 WorkItems (especially tenantless row), offer, four seeds, and all current Orders rows or explicitly authorize disposal by table/category. |
| Mays-Orders | 13 rows: 11 `PENDING`, 2 `CONFIRMED`; 10 dated Nov 18, one Nov 25, one Nov 26, one Nov 28, 2026. Historical synthetic-only classification covers the older 10 only. | Three newer rows lack matching synthetic-only evidence; disposition required for all 13, with explicit confirmation for the newer three. |
| Cognito | Current DEV2 pool estimate confirmed by `list-users`: 1 enabled, confirmed user. No identifier or attributes were emitted. Historical TEST-IDENTITY-04 demonstrates a synthetic account was created and later cleaned up; other historical evidence records a synthetic identity/profile. It does not bind the currently present account to those identities. | Owner must confirm the current identity is synthetic and disposable. The planned Mays-Orders Cognito group deletion is separately blocked by installer safety guard and is not authorized by this reference. |
| DEV2 DLQ | Current queue attributes: 1 visible, 0 in-flight, 0 delayed. Historical dispatch/DLQ evidence documents a synthetic test message and a redrive, but does not establish that the currently visible message is the same message. | Queue/data owner must disposition the currently visible message without exposing its body. |
| Health Public | `ris-dev2-dev-health-public`: 2 versions, 0 delete markers, 1,004 bytes; versions dated Nov 16 and Dec 5. Historical reports describe Terraform-generated Health Public artifacts but do not bind these exact current versions. | Confirm the current versions are reproducible disposable projections or authorize deletion. |
| CloudTrail | `ris-dev2-cloudtrail-262370457690`: 11,853 versions, 0 delete markers, 23,675,123 bytes; Nov 16–Dec 5; no expiry lifecycle. `ris-dev2-trail` is active, multi-region, management-events-only with recent successful delivery. A second active multi-region `ris-agent-trail` has the same management-event selector class and recent delivery. Neither captures data events. | Proposed interim disposition: **preserve all existing DEV2 trail versions in place; do not configure expiry or delete** until the CloudTrail owner/security approver names an approved archive destination/retention period or explicitly authorizes permanent deletion. The other trail's ongoing management-event coverage does not prove historical log duplication or replace a retention decision. Bucket deletion is not an adequate disposition for versioned history. |
| Root Data S3 | `ris-dev2-dev-data`: 0 versions and 0 delete markers; no bucket policy, replication, access points, access logging, or lifecycle configuration observed; one ACL grant. Repository/runtime review found no runtime caller, but Terraform still wires the bucket ARN into DEV2 Lambda/IAM permissions. | No external/shared dependency was discovered in the reviewed configuration, but this is not sufficient proof to delete: retained IAM wiring and the existing unconditional guard remain. Keep the current Root Data guard unchanged; owner must confirm purpose/consumer disposition and an approved supported handling path. |
| Other S3 | Documents, Analysis Jobs, Health State: 0 versions each (historical/current evidence). | No object versions found in those inventories; included bucket/resource deletes still require the overall plan gates. |

## Remaining owner decisions and gates

1. **Data owner:** confirm disposability or specify preservation for the
   current DynamoDB records, including tenantless/non-tenant-scoped rows and
   all 13 Orders rows (particularly the three newer rows); confirm current
   Cognito identity is synthetic; disposition the current DLQ message and two
   Health Public versions.
2. **CloudTrail owner/security approver:** approve the interim preservation
   proposal and a concrete retention/archive destination and period, or
   explicitly authorize permanent deletion of the 11,853 existing versions.
   No logging stop, lifecycle change, archive, or object deletion is authorized.
3. **Root Data owner / installer safety gate:** document the bucket purpose and
   actual deployed consumers; retain the bucket unless an approved path
   consistent with the existing unconditional guard is established. This
   review did not reopen installer development.
4. **Plan gate:** the currently generated plan is blocked by a Cognito user
   group in the embedded Mays-Orders module. Do not bypass the guard. A fresh
   plan through the existing supported path is required only after the actual
   scope is safe and all dispositions are approved; any such plan needs a new
   hash/state/scope review.

Stop here. No concrete Destroy approval is given or requested by this report.
