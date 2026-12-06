# O-RIS-UPGRADER-A — E06 OLD Plan Readiness

**Status:** READY FOR OWNER APPROVAL — no live backend init, Terraform plan,
apply, or live test has been run. Local-only `terraform init -backend=false`
and validation were performed.

| Item | Value |
|---|---|
| Source branch | `feature/ris-upgrader-old-f4-reuse` |
| OLD source | `9cbaeb9650f5552e449966500e9ccad04fa5c79c` |
| Mays Orders pin | `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` |
| Account / region observed read-only | `262370457690` / `eu-central-1` |
| Target workspace/project | `ris-dev-old` |
| Proposed state key | `env:/ris-dev-old/dev/terraform.tfstate` |

## E06.1 — Backend inventory and proposal

Read-only inspection found no `ris-dev-old` state object in either existing
backend bucket. The state-key prefix is compatible with the installer's
`workspace_key_prefix = "env:"` contract.

Existing candidates:

| Candidate | Observed safeguards / state | Assessment |
|---|---|---|
| `ris-dev2-tf-state-dev` + `ris-dev2-tf-lock` | S3 versioning enabled, SSE-S3 (`AES256`), all four Block Public Access settings enabled; DEV2 state exists; PAY_PER_REQUEST lock table | Technically supports a separate key, but shares DEV2 backend ownership and has no bucket tags. Not the preferred isolated OLD backend. |
| `ris-agent-tf-state-dev` + `ris-agent-tf-lock` | Same S3 safeguards; RIS-Agent state exists; bucket tagged `Project=ris-agent`; PAY_PER_REQUEST lock table | Do not use for OLD: cross-project ownership coupling. |

**Recommended, subject to G00:** create a dedicated OLD state bucket
`ris-dev-old-tf-state-dev` and lock table `ris-dev-old-tf-lock` in
`eu-central-1`, with S3 versioning, SSE-S3, Block Public Access, and project
tags. Use key `env:/ris-dev-old/dev/terraform.tfstate`, workspace
`ris-dev-old`, and explicit backend inputs. This requires approval because it
creates backend resources. No backend resource has been created.

Lower-cost alternative, only if backend ownership approves the coupling: use
the DEV2 bucket/table with the OLD-only key above. This also requires G00
approval and explicit confirmation from the DEV2 backend owner. No backend
choice is presumed approved.

## E06.2 / E06.3 — Overlay and transport contract

`installer/project-configs/ris-dev-old.json` is the proposed non-secret
overlay. It selects managed identity and Mays Orders, disables OAuth/custom
domain, enables RIS dispatch and managed Orders result transport, and leaves
document browser origins empty. It intentionally does not contain static
resource IDs, queue URLs, role ARNs, secret values, callback domains, or
credentials.

With the dispatch wiring change in `terraform/main.tf`:

- RIS dispatch queue URL and ARN come from the `agent_transport` module;
- managed Mays handler role ARN is the dispatch producer role;
- that queue URL is passed to the Mays handler via
  `additional_environment.ORDER_DISPATCH_QUEUE_URL`;
- result queue URL/ARN and HMAC secret ARN come from the pinned Mays module;
- the RIS Lambda role is the managed result producer role;
- enabling managed transport explicitly enables the result-queue permissions
  and result contract; secret material is not copied into Terraform inputs.

The focused regression test `tests/test_old_managed_orders_result_wiring.py`
passes (4 tests). The Mays module was regenerated from the exact pinned source;
its builder formatting, `terraform init -backend=false`, and `terraform
validate` checks pass. Root `terraform fmt -check -recursive`,
`terraform init -backend=false`, and `terraform validate` also pass. Validation
reported provider deprecation warnings (including DynamoDB `range_key`); these
are existing warnings, not plan/apply authorization.

## Resource-protection boundary

The overlay does not set DNS, ACM, external Cognito references, OAuth callback
URLs, or a Cognito custom domain. The managed identity mode is intended to
create OLD-owned identity resources, not adopt or modify existing pools. At
GA1, the reviewed plan must still be rejected if it proposes any action on
RIS-DEV, V2, existing Cognito pools/clients, DNS, ACM certificates, or
production domains. Any unexplained replacement, delete, or cross-project
reference is a stop condition.

The Mays builder prints a historical permissions-boundary ARN in account
`240571105849`; that ARN is not supplied to the generated module by the RIS
root configuration and must not be copied into this account's overlay. If
account policy requires a boundary, obtain the correct OLD-account ARN and
approval before planning; otherwise review the resulting IAM actions at GA1.

## E06.4 — Cost, window, operator, cleanup proposal

**Planning envelope (proposal, not a quote or hard cap):** one four-hour
synthetic run, two synthetic users/partners, at most 12 CVs / 4 CVSP / 12 ATS,
at most 200 HTTP requests, a few MB of S3, and no NAT, VPC endpoints, EC2, or
RDS. Historical R07 sizing estimated below USD 2 expected and below USD 5
conservative for a similarly bounded run. That estimate is not validated for
OLD and is not an enforced ceiling. November 2026 Cost Explorer data is
account-wide and cannot attribute charges to OLD. Any approval should state a
USD 5 proposed spend ceiling and acknowledge that budget alarms are alerts,
not hard stops; pause and inspect spend if the run exceeds the envelope.

For decision comparison, linear time-scaling of that historical envelope gives
less than USD 2 expected / less than USD 5 conservative per four-hour test
window, and less than USD 12 expected / less than USD 30 conservative per
24-hour equivalent. These daily figures are arithmetic extrapolations, not a
fresh AWS quote; fixed and usage-dependent charges may not scale linearly. The
new dedicated backend's retained state storage/requests are not separately
priced in this estimate. Keep the environment only for the approved
four-hour window and complete cleanup the same day. If it cannot be cleaned up,
stop the run and request a new owner-approved budget/window rather than relying
on the daily extrapolation.

**Proposed test window:** Tuesday, 2026-12-08, 10:00–14:00 CET
(09:00–13:00 UTC). Backup slot: Wednesday, 2026-12-09, 10:00–14:00 CET.
These are proposals; calendar availability is unverified. Require a pre-run
plan-hash approval and immediate manual stop on scope, cost, or test-data
deviation.

**Cleanup proposal / deadline:** complete review and OLD-only cleanup by
Tuesday, 2026-12-08, 16:00 CET (14:00–16:00 CET cleanup execution proposed,
after the primary test window).
If the backup test slot is used, move cleanup deadline to Wednesday,
2026-12-09, 16:00 CET. The named cleanup owner must review and explicitly
approve the destroy plan. Remove only OLD-owned
resources. Empty versioned OLD buckets including versions and delete markers;
verify no OLD state/lock remains before deleting the dedicated backend. Never
delete shared backends, RIS-DEV/V2 resources, existing Cognito/DNS/ACM/domain
resources, or resources with uncertain ownership. Record a post-cleanup
inventory and final cost review.

## G00 — Consolidated owner decision table

| Decision | Proposal for approval | Owner decision |
|---|---|---|
| Backend | Dedicated `ris-dev-old-tf-state-dev` bucket + `ris-dev-old-tf-lock` table, `eu-central-1`; key `env:/ris-dev-old/dev/terraform.tfstate`; workspace `ris-dev-old`; S3 versioning, SSE-S3, Block Public Access, project tags; explicit state locking | Approve / reject / alternate: ______; backend owner: ______ |
| Budget | < USD 2 expected / < USD 5 conservative per 4h test; < USD 12 / < USD 30 linear-equivalent per 24h. Approve USD 5 test-window spend ceiling with manual stop; not a hard AWS limit. Dedicated-backend retained storage/requests not separately priced. | Approve / adjust: ______ |
| Operator | One named AWS operator owns account/profile/workspace verification, plan-hash gate, test execution, and immediate stop authority | Name: ______ |
| Cleanup | Named cleanup owner reviews/approves destroy plan; operator executes only that approved OLD-only cleanup; same-day inventory and cost check | Owner: ______; approval path: ______ |
| Primary window | Tue 2026-12-08, 10:00–14:00 CET (09:00–13:00 UTC) | Approve / alternate: ______ |
| Backup window | Wed 2026-12-09, 10:00–14:00 CET; cleanup by 16:00 CET | Approve / alternate: ______ |
| Cleanup deadline | Tue 2026-12-08, 16:00 CET for primary slot; Wed 2026-12-09, 16:00 CET for backup | Approve / adjust: ______ |
| Approval | No new AWS resources without owner approval; no Main merge, Apply, or pipeline work in this gate | Approver/name/date: ______ |

**READY FOR OWNER APPROVAL.** Until the owner fills and approves the decision
fields above: **STOP**. Do not initialize a live backend, create a Terraform
plan, apply, run a live synthetic test, or create backend/resources.

## Deferred installation notes for Main consolidation

- The dispatch producer role and queue URL must remain output-wired for
  managed Mays Orders; do not restore static `ris-dev.json`-style transport
  references in project overlays.
- Builder execution on Windows required an explicit `TERRAFORM_EXE` path to
  avoid Chocolatey shim resolution; this is a local tool invocation issue,
  not a Terraform/backend change.
- Before any future A05, build Lambda bundles per `AGENTS.md`; local-only root
  formatting, init, and validation are already clean apart from existing
  provider deprecation warnings.
