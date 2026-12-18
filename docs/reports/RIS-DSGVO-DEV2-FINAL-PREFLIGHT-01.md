# RIS-DSGVO-DEV2-FINAL-PREFLIGHT-01

**Observation:** 2026-12-07 (UTC; AWS Cost Explorer data through 2026-12-07)  
**Repository baselines:** DSGVO `89dd45b13a0a89b0fe3be1f16d3c809cb3fd8f68`;
Upgrade `65e16d0a7deb79e55ff64d129d58a2f0f54a9819`  
**Approved read-only scope:** account `262370457690`, principal
`arn:aws:iam::262370457690:user/devnemo`, region `eu-central-1`  
**Decision:** **NO-GO — current DEV2 identity/deployment cannot be established**

## Boundary and actions

The operator explicitly confirmed the account/principal/region for this
read-only preflight. AWS CLI `2.38.5` and configured region `eu-central-1`
were observed; `GetCallerIdentity` returned the account and principal above.
Only AWS read operations were made. No Terraform command, state download,
resource data read, route invocation, identity/consent lookup, object listing,
mutation, deployment, activation, deletion, or RIS-DEV operation was performed.
The two repositories started at their requested baselines and were clean and
synchronized with their respective remote branches.

## Current observations

| Check | Current read-only result | Consequence |
|---|---|---|
| Historical agent Lambda `ris-dev2-dev-agent` | `GetFunctionConfiguration`: `ResourceNotFoundException`; `ListFunctions` returned no function with `ris-dev2` in its name | No deployed package hash, environment flags, or execution-role ARN can be compared to source |
| Historical HTTP API `r95qvhg2p3` | No matching API in API Gateway v2; route lookup returned `NotFoundException`; no matching REST API | Route and integration are not currently verified |
| Historical deletion-ledger table `ris-dev2-dev-deletion-ledger` | `DescribeTable`: `ResourceNotFoundException`; the DEV2-filtered table list contains only `ris-dev2-tf-lock` | No deployed ledger table/configuration to verify |
| Historical Cognito pool `eu-central-1_OYN9QiHc5` | `DescribeUserPool`: `ResourceNotFoundException`; no pool name containing `ris-dev2` returned | Synthetic subject, ownership, current consent, and feature/identity bindings are **unknown**, not absent by proof |
| DEV2-named IAM role | `ListRoles` returned no role with `ris-dev2` in its name | Actual S3 IAM policy cannot be inspected or safely attributed to a deployment |
| DEV2 CloudFormation stacks / resource tags | No matching stacks; exact `project=ris-dev2, environment=dev2` tag query returned no resources | No stack/tag inventory corroborates the former environment |
| Terraform backend bucket | `ris-dev2-tf-state-dev` exists; region `eu-central-1`; versioning enabled. State object `env:/ris-dev2/dev/terraform.tfstate` last modified `2026-12-06T08:00:51Z`, version `l7a1251EZR2l6HZks6bJvH9lKQo5vONT`, length 8,708 bytes | Object metadata is not state serial/lineage or proof that the old deployment still exists. State contents were deliberately not downloaded/read |
| Terraform lock table | `ris-dev2-tf-lock` is `ACTIVE`, service-reported item count 2 | Shared lock table remains; items were not read and are not evidence of live DEV2 runtime |
| S3 buckets | Name-filtered list returned only `ris-dev2-cloudtrail-archive-262370457690` (created Dec 5) and the state bucket (created Oct 28) | CloudTrail archive retention boundary is preserved; no document bucket was returned by this filter. No objects/versions were listed |
| AWS costs | Cost Explorer account-wide, not attributable to DEV2: Nov 7–Dec 1 and Dec 1–Dec 7 service groups returned CloudTrail, CloudWatch, S3, Secrets Manager, SQS, DynamoDB, Lambda, API Gateway, Cost Explorer, and tax charges | Account-wide costs exist; they cannot be assigned to DEV2 from this query. Cost Explorer itself reports $0.04 in Dec 1–7. No resource-level cost attribution or cleanup owner was established |

`GetCostAndUsage` is account-wide and its partial current-period data is not a
DEV2 cost estimate. It is not evidence that the remaining S3 buckets or lock
table are safe to remove. The CloudTrail archive is protected by its existing
retention boundary.

## Deployment, ledger, gate, IAM, identity and approval disposition

- **Deployment/artifact:** historical Lambda/API IDs do not resolve. There is
  no current Lambda `CodeSha256`, runtime configuration, role, or API route to
  compare to reviewed source. The Terraform object timestamp/version do not
  prove a state serial, lineage, or deployment artifact mapping. No state was
  fetched. This is a hard stop, not permission to find or substitute another
  resource by guesswork.
- **Ledger and pre-serving gate:** the reviewed source at the DSGVO baseline
  contains the durable-ledger integration and fail-closed complete-inventory
  `pre_serving_restore_gate`, with execution gates default-off. This is source
  evidence only. No live Lambda, ledger table, deployed gate, flags, or
  pre-serving integration was found to verify; no restore/serving test was run.
- **S3 IAM:** no current DEV2 Lambda role was found, so its effective policy and
  `s3:ListBucketVersions` permission cannot be checked. The pre-existing source
  security finding remains binding: a shared role cannot safely scope dynamic
  owner prefixes merely because application code supplies a prefix. Do **not**
  prepare a grant or policy diff from stale role/bucket assumptions. Keep the
  path blocked pending an independently verified deployment and the already
  documented owner-bound IAM decision.
- **Synthetic identity, ownership, consent and flags:** the historical user
  pool is absent by ID and no matching pool name was returned. No user, partner
  row, API profile, consent or entitlement was read. Lambda flags are
  unavailable because the Lambda is absent. All these current values are
  **unknown**; historical values are not reused. No identity or consent changes
  are proposed.
- **Resources, costs and cleanup:** the state bucket, lock table and named
  CloudTrail archive are confirmed present. Other runtime resources from the
  historical report were not confirmed. Costs are account-wide only. No named
  live-test window, cleanup owner/deadline, exact disposable-resource list, or
  cleanup approval was provided or inferred. No cleanup is authorized.
- **Bundled synthetic pre-acceptance approval:** **not ready to request as an
  executable package**. Before reconsideration, the platform/state owner must
  establish the intended current DEV2 installation, exact current state
  identity/serial/lineage and resource inventory without exposing secrets; the
  deployment owner must provide exact API/Lambda/role/table identities and
  source→artifact→deployment hashes; security must verify effective IAM and
  decide the owner-bound version-list blocker; data/privacy owners must freshly
  verify the synthetic subject, ownership, consent/notice, validity and exact
  approved categories; runtime owners must verify the deployed pre-serving
  gate and all flags; and named operator/cleanup owner, UTC window, budget
  ceiling, stop/recovery and cleanup boundaries must be approved. Each mutation,
  deployment, flag activation, destructive test and cleanup still requires its
  own exact-scope approval.

## Stop conditions and next allowed step

Do not invoke the API, create/renew synthetic identity or entitlement, change
consent, deploy, alter flags/IAM, run Terraform, erase data, or clean up. Do not
infer that DEV2 has been destroyed just because named resources are missing.
Preserve the backend bucket, lock table, and CloudTrail archive. The next step
is an owner-led reconciliation of the intended DEV2 installation and its
current backend/state lineage, using a separately approved read-only scope if
additional account/resource reads are required. If state or ownership remains
ambiguous, stop and escalate; do not run `terraform plan` against an inferred
backend.

**Last read-only check:** 2026-12-07, AWS account/principal/region and the
read-only resource queries documented above. **Temporary-environment status:**
DEV2 runtime is unverified; named historical resources are not found; state
bucket/lock table and CloudTrail archive remain. **Cleanup:** blocked; owner,
deadline and live-test window not established. **RIS-DEV:** not queried or
changed.
