# RIS-DEV2-EXACT-PLAN-ACCEPTANCE-01

**Date:** 2026-12-13  
**Mode:** read-only exact-plan review; no pipeline run, plan generation,
approval, IAM mutation, or apply  
**Branch/base:** `integration/ris-upgrade-candidate-01` / `2f84396`  
**Review result:** **NOT READY FOR EXACT-PLAN APPROVAL** — material runtime and
least-privilege findings below. This report does not approve the plan.

## Plan identity and boundary

| Field | Verified value |
|---|---|
| CodePipeline | `ris-upgrade-b01`, V1 |
| Pipeline execution | `3fc3b712-e09a-4ad6-8b80-4e3c03b55607` |
| Plan CodeBuild | `ris-upgrade-b01-plan:f8857f3d-9184-4305-a4c3-93f9adc810b0` |
| Exact-plan approval action | `e84b557a-2990-470a-b510-323f0e246d37`, still pending |
| Saved-plan SHA-256 | `4480007a4791e24abd51658204a95804256dc9bd22c29b01fd6062fddf26b0e3` |
| Manifest SHA-256 | `2bf63ddeaa0516001517e49e2e9900d7d2b97734f1a4ef660c03756b5dc514b3` |
| Source revision / S3 version | `55e66db9e59b51fd05331b76a71fce1bff935f99` / `x33pBNrgDNQu0vPR_nVRrv2F68IKRjVM` |
| Account / region / workspace | `262370457690` / `eu-central-1` / `ris-dev2` |
| State baseline in manifest | approved-empty inventory; lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial `88` |
| Saved-plan shape | 178 create / 0 update / 0 delete / 0 replace; two data reads |

SHA-256 was recomputed from the already-saved local plan. Terraform 1.17.0
read-only JSON rendering agreed with the plan manifest. Live CodePipeline still
shows Approval `InProgress` and Apply not started. The plan was not recreated.

## RESOURCES — all 178 creates grouped by AWS service

| AWS service | Creates | Breakdown / exact scope |
|---|---:|---|
| API Gateway v2 | 76 | 1 HTTP API, 2 JWT authorizers, 1 Lambda integration, 71 routes, 1 stage |
| CloudFront | 2 | 1 distribution (`PriceClass_All`, zero TTL) and 1 S3 OAC |
| CloudWatch / EventBridge | 16 | 1 dashboard, 7 standard metric alarms, 4 Lambda log groups, 2 EventBridge rules, 2 targets |
| DynamoDB | 23 | 19 on-demand tables and 4 `agent_catalog` seed items |
| IAM | 27 | 4 roles, 21 inline policies, 1 managed policy, 1 attachment |
| Lambda | 7 | 3 functions, 1 SQS event-source mapping, 3 Lambda permissions |
| S3 | 22 | 5 buckets, 5 public-access blocks, 5 encryption configurations, 3 versioning configs, 1 lifecycle config, 1 CORS config, 1 bucket policy, 1 object |
| SQS | 5 | 4 standard queues and 1 DLQ |
| **Total** | **178** | plus two read-only `aws_iam_policy_document` data sources |

Named application storage/compute resources:

- Buckets: `ris-dev2-dev-data`, `ris-dev2-dev-analysis-jobs`,
  `ris-dev2-dev-documents`, `ris-dev2-dev-health-state`,
  `ris-dev2-dev-health-public`.
- Queues: `ris-dev2-dev-ats-queue`, `ris-dev2-dev-cv-queue`,
  `ris-dev2-dev-match-queue`, `ris-dev2-dev-work-queue`, `ris-dev2-dev-dlq`.
- DynamoDB tables: `agent-catalog`, `agent-state`, `api-profiles`,
  `applications`, `consents`, `credentials`, `deletion-ledger`, `entitlements`,
  `erasure-operations`, `jobsearches`, `offers`, `partner-applications`,
  `partner-profiles`, `privacy-receipts`, `s3-erasure-phases`, `upload-cutover`,
  `upload-ticket-ledger`, `user-profile`, `work-items`, all prefixed
  `ris-dev2-dev-`.
- Lambda functions: `ris-dev2-dev-agent`, `ris-dev2-dev-health-writer`,
  `ris-dev2-dev-health-publisher`. There is **no** analysis Lambda function
  create in this plan.

Every action is a create; no existing resource is updated, deleted, or replaced.
Read-only live inventory found no matching DEV2 application S3 buckets, queues,
DynamoDB tables, Lambda functions, API, alarms/dashboard, EventBridge rules,
log groups, or matching CloudFront distribution. The target backend, lock
table, external identity, pipeline resources, and CloudTrail archive are not
resource actions in this application plan.

### Frozen architecture and protected-resource checks

- Five S3 encryption resources specify `AES256` (SSE-S3); five SQS queues use
  SQS-managed SSE with no customer KMS key. No KMS key resource is planned.
- The Plan project expects SSM type `String`; live metadata returned `String`.
  This external parameter is read by the Plan buildspec, not created in this
  application plan.
- No Cognito, CloudTrail, WAF, Mays-Orders, or KMS-key resource action appears.
  The two API JWT authorizers are new API Gateway resources using the approved
  external identity reference; they do not mutate Cognito.
- Mays-Orders remains disabled/not managed by this plan; no Mays-Orders
  resources appear.
- **Scope item:** a new CloudFront distribution and OAC are in the 178 creates.
  They are not mutations of the existing distribution, but must be explicitly
  covered by the owner’s scope because CloudFront/OAC is a protected boundary.
- `agent_catalog` seed values set `analysis-agent`, `jobsearch-agent`, and
  `reference_agent` ACTIVE; `ats-agent` is INACTIVE. Use synthetic test inputs
  only and do not exercise external ATS/production integrations.

## IAM — review of all 29 IAM-related entries

The 29 entries comprise 27 IAM mutations plus two policy-document data reads
(`lambda_dynamodb` and `lambda_s3`). Those data-source reads grant no IAM
permissions. The source also defines an unused `lambda_sqs` helper with
`Resource="*"`, but that helper is not evaluated in this plan and is not
attached to a created role; it is not an effective grant. The 27 mutations are:

### 4 roles, 21 inline policies, one managed policy and attachment

| # | Planned IAM entry | Policy content / target | Least-privilege assessment |
|---:|---|---|---|
| 1 | `module.analysis_runtime.aws_iam_role.analysis` | Lambda service trust | Role is created although analysis compute is disabled and no function is planned; dormant identity. |
| 2 | `module.analysis_runtime.aws_iam_role_policy.analysis` | Logs create/write on `arn:aws:logs:*:*:*`; `s3:GetObject` on documents `tenant/*`; temporary jobs bucket Get/Put/Delete on `jobs/*` | Overbroad log scope; role has no planned Lambda consumer. Remove/gate or justify before approval. |
| 3 | `module.iam.aws_iam_role.lambda_role` | Lambda service trust; used as health-writer role | Role consumer has no `HEALTH_BUCKET` environment variable; see blocking finding IAM-1. |
| 4 | `module.iam.aws_iam_role_policy.lambda_policy` | Logs wildcard; work-items Get/Put/Update/Query/Delete; all-object Get/Put/Delete on data bucket | Not least privilege for the health-writer consumer; the health-writer needs the private health bucket, not work-items/data bucket. |
| 5 | `module.health_plane.aws_iam_role.health_publisher` | Lambda service trust | Dedicated role; consumer is planned publisher Lambda. |
| 6 | `module.health_plane.aws_iam_policy.health_publisher` | Health bucket GetObject/ListBucket; exact public `public-status.json` PutObject; logs on `/aws/lambda/*` in account/region | Narrow the list prefix to `components/`, object reads to required component paths, and logs to the publisher log group. |
| 7 | `module.health_plane.aws_iam_role_policy_attachment.health_publisher` | Attaches entry 6 to entry 5 | Attachment itself is exact; it carries entry 6’s broader grants. |
| 8 | `module.lambda.aws_iam_role.lambda_execution` | Lambda service trust; execution role for agent | Trust is service-scoped; no permissions boundary is set in the plan. |
| 9 | `lambda_consents` | DDB Get/Put/Query/TransactWrite on consents table | Table-scoped; Query/transaction use should be retained only for live consent paths. |
| 10 | `lambda_deletion_ledger` | DDB Get/Put/Scan on deletion-ledger table | `DELETION_LEDGER_ENABLED=false`; the grant is dormant and Scan is table-wide. |
| 11 | `lambda_documents` | S3 Get/Put/Delete/multipart on `documents/tenant/*`; bucket list/version actions, some prefix-conditioned; DeleteObjectVersion on document paths | Bucket/path scoped, but spans all tenants; ownership isolation is application-level. Review the tenant-wide delete/version grants. |
| 12 | `lambda_dynamodb_applications` | DDB Put/Get/Query/Delete/TransactWrite on applications table and owner GSI ARN | Split table-only writes from index Query; non-index actions on index ARN are unnecessary/ineffective noise. |
| 13 | `lambda_dynamodb_entitlements_admin` | DDB TransactWrite/Put/Scan/Delete on entitlements table | Table-scoped, but Scan is unrestricted across the table; current idempotency lookup uses Scan. Risk acceptance or a keyed lookup/index is needed. |
| 14 | `lambda_dynamodb_jobsearch` | DDB Put/Get/Query/Delete on jobsearches table and indexes | Save/get/delete are scoped; packaged `JobSearchRepository.list_by_user()` calls table `Scan`, which this policy omits. Handler catches the denial and returns an empty list. Do not paper over this with table-wide Scan; implement a tenant/user-keyed Query/GSI or accept the function gap. |
| 15 | `lambda_dynamodb_partner_profiles` | DDB Put/Get/Query/Delete/Update/TransactWrite on partner-profiles table and indexes | Broad CRUD/transaction set across profiles; application tenant/owner checks are not IAM-enforced. |
| 16 | `lambda_dynamodb_partner_registry` | DDB Query on client GSI; GetItem on base partner-applications table | Read-only and resource-split as intended; narrowest policy in this group. |
| 17 | `lambda_dynamodb_platform` | DDB user-profile CRUD/BatchGet/TransactWrite; agent-catalog read/Scan; entitlements read | Table/index scoped; UserProfile Delete/transaction and catalog Scan need operation-level justification. |
| 18 | `lambda_dynamodb_product` | DDB API-profile Get/Query/Put/Update; offers Get/Scan/Put/Update; credentials Get/Query/Scan/Put/Update | Table/index scoped; offers/credentials Scan is broad and is shared by the runtime role. |
| 19 | `lambda_dynamodb_work` | DDB work-items Put/TransactWrite/ConditionCheck/Get/Update/Query/Delete/BatchGet on table/index | Broad but may be needed by the worker lifecycle; each write/delete/scan-like access requires an evidenced call path. |
| 20 | `lambda_erasure_operations` | DDB Get/Put/TransactWrite on erasure-operations table | `ERASURE_OPERATION_REPOSITORY_ENABLED=false`; dormant grant. |
| 21 | `lambda_logs` | Logs CreateLogGroup/CreateLogStream/PutLogEvents on `arn:aws:logs:*:*:*` | Wildcard across accounts/regions/log groups. Precreated group permits narrowing to exact group/streams; CreateLogGroup likely unnecessary. |
| 22 | `lambda_privacy_receipts` | DDB Put/Get/Query on privacy-receipts table/indexes | Table/index scoped; runtime journal is disabled, so write/query use needs explicit justification. |
| 23 | `lambda_s3` | S3 Get/Put/Delete on every object in `ris-dev2-dev-data` | No packaged Python reference or environment variable for this data bucket was found; appears unused and is an unnecessary broad grant pending proof. |
| 24 | `lambda_s3_erasure_phases` | DDB Get/TransactWrite on s3-erasure-phases table | `ERASURE_S3_EXECUTION_ENABLED=false`; dormant grant. |
| 25 | `lambda_sqs_send` | SQS Send/Receive/Delete/GetQueueAttributes on only `ris-dev2-dev-work-queue` | Resource is exact. Receive/Delete/attributes support the event-source mapping; justify SendMessage call path separately. |
| 26 | `lambda_upload_cutover` | DDB Get/Put on upload-cutover table | `ERASURE_UPLOAD_CUTOVER_ENABLED=false`; dormant grant. |
| 27 | `lambda_upload_ticket_ledger` | DDB Get/TransactWrite on upload-ticket-ledger table | `ERASURE_UPLOAD_TICKET_LEDGER_ENABLED=false`; dormant grant. |
| 28 | two `aws_iam_policy_document` data reads | `lambda_dynamodb` and `lambda_s3` helper documents | Data reads only; no policy attachment or effective grant. The separate unused SQS helper is not in the 29 plan entries. |

### Blocking IAM/runtime findings

**IAM-1 — health writer is miswired (blocking).** The packaged health-writer
handler defaults `HEALTH_BUCKET` to literal `test-bucket`; the planned Lambda
has no environment block setting `HEALTH_BUCKET`. Terraform instead supplies
the generic `module.iam` role. That role grants work-items and data-bucket
access, not `s3:PutObject` to the planned `ris-dev2-dev-health-state` bucket.
Expected result: health writes fail or target an unintended bucket, while the
role retains unrelated DDB/S3 grants. The code writes keys
`components/cloudwatch_alarm/<alarm>.json`; a corrected dedicated writer role
would need only `s3:PutObject` on that exact prefix plus log-stream writes on
the exact writer log group. No such correction is in this plan.

**IAM-2 — publisher cannot publish a healthy component from the planned
writer.** The writer emits component type `cloudwatch_alarm`; publisher
`HEALTH_ALLOWLIST` is `api,lambda,dynamodb` and filters that type out. It will
report no valid components even if S3 permissions are repaired. This is a
functional contract mismatch and a policy-scope issue; no fix is included.

**IAM-3 — unneeded permissions/resources for disabled features.** The plan
creates table policies for deletion ledger, erasure operations/S3 phases,
upload-ticket ledger and upload cutover while their corresponding runtime
feature flags are false. The analysis role/policy/jobs bucket/log group also
exist although no analysis Lambda is planned. Remove or gate these only in a
separately reviewed source change; this task did not mutate source or replan.

**IAM-4 — wildcard logs and broad object/table actions.** Three inline policies
grant logs across `*` account/region/group; health publisher grants logs to
all Lambda groups within the account/region. The data-bucket S3 policy has no
code consumer found. Product and entitlement policies include table-wide Scan;
document object access covers all tenants. These are not cleared as
least-privilege merely because the resource ARNs are environment-specific.

**RUNTIME-1 — JobSearch list is under-authorized.** The active seeded
`jobsearch-agent` can reach `JobSearchRepository.list_by_user()`, which calls
`Scan`; the planned jobsearch policy grants Get/Put/Query/Delete but not Scan.
The method catches the resulting access error and returns an empty list.
Prefer a scoped tenant/user GSI and `Query`, not an unbounded table Scan grant.
This plan therefore does not demonstrate a valid list/readback path.

## IAM CHANGE PACKAGE — required target-side permissions

The current `ris-dev2-upgrade-execution` role trusts only
`ris-upgrade-b01-upgrade-deploy` and has only the backend-read/lock policy
`ris-dev2-upgrade-plan-backend`. It has no application-service mutation rights
and no state-object `s3:PutObject`; the successful Plan did not prove Apply
authorization. The caller-side SSM `GetParameter` and `sts:AssumeRole` are
already scoped to the one target parameter and target role.

An Apply-capable target policy, for owner review only, must be a separate
addition, not an Administrator or service-wide wildcard grant. Required
resource-operation families from this exact plan:

| Service | Required operation families | Resource boundary |
|---|---|---|
| S3 backend | `s3:PutObject` (state persistence); retain current state read and exact lock-table operations | Only `arn:aws:s3:::ris-dev2-tf-state-dev/env:/ris-dev2/dev/terraform.tfstate`; do not grant state delete |
| S3 application | Create bucket; read bucket/location/tag/config; put tagging, public-access, encryption, versioning, lifecycle, CORS and policy; put/get/list planned objects | Only the five exact `ris-dev2-dev-*` buckets and their object ARNs; cleanup/delete actions belong in a separate, later cleanup authorization |
| DynamoDB | Create/describe/tag tables; TTL describe/update; seed-item `PutItem` | Only the 19 exact `ris-dev2-dev-*` tables and the four catalog items |
| SQS | Create/describe/get/set attributes/tag queues | Only the five exact queue ARNs |
| Lambda | Create/describe/get functions; event-source mapping create/describe/update; add/get Lambda permissions; tag | Only the three planned function ARNs and one work-queue mapping |
| API Gateway v2 | `apigateway:GET`, `POST`, `PATCH` for API, authorizer, integration, route and stage creation/readback | `eu-central-1` API path `/apis` and descendants; no Cognito service actions |
| CloudWatch Logs/alarms/dashboard | Create/describe log groups, retention/tag; `PutMetricAlarm`/describe; `PutDashboard`/get | Exact four log-group names, seven `ris-dev2-*` alarm names and dashboard `ris-dev2-overview`; constrain any unavoidable list action |
| EventBridge | Put/describe rule, put/list targets | Exact two `ris-dev2-dev-health-*` rule ARNs |
| CloudFront | Create/get distribution and OAC, tagging | One distribution and OAC; create calls may require `Resource="*"` under AWS authorization semantics and need explicit owner acceptance |
| IAM workload identities | Create/get/update trust/tag four exact roles; put/get inline policies; create/get/attach one exact managed policy | Exact planned role/policy names only; no `iam:*` |
| `iam:PassRole` | Pass the Lambda execution roles only | Exact ARNs: `role/ris-dev2-dev-agent`, `role/ris-dev2-dev-health-publisher`, `role/ris-dev2-lambda-role`; condition `iam:PassedToService=lambda.amazonaws.com`. Do **not** pass `role/ris-dev2-dev-analysis` (no function uses it). |

For cleanup, do not include broad `Delete*` rights in the pre-test Apply policy.
Prepare a separately approved, resource-scoped cleanup policy/plan after a
successful test. The current target role remains unchanged. This table is an
action/resource derivation, not an executable policy and not authorization to
attach it.

### Candidate exact action inventory for policy authoring

This is the concrete action allowlist to use when authoring the owner-reviewed
target policy; it is deliberately not attached. Provider readbacks may require
the corresponding `Get`/`Describe` operation, but do not justify service-wide
wildcards.

| Target | Candidate actions |
|---|---|
| Terraform state object | `s3:PutObject` on the single state-object ARN above; no state delete |
| S3 app buckets/config | `s3:CreateBucket`, `s3:GetBucketLocation`, `s3:GetBucketTagging`, `s3:PutBucketTagging`, `s3:GetBucketPublicAccessBlock`, `s3:PutBucketPublicAccessBlock`, `s3:GetEncryptionConfiguration`, `s3:PutEncryptionConfiguration`, `s3:GetBucketVersioning`, `s3:PutBucketVersioning`, `s3:GetLifecycleConfiguration`, `s3:PutLifecycleConfiguration`, `s3:GetBucketCors`, `s3:PutBucketCors`, `s3:GetBucketPolicy`, `s3:PutBucketPolicy`, `s3:ListBucket`, `s3:GetObject`, `s3:PutObject` |
| DynamoDB | `dynamodb:CreateTable`, `dynamodb:DescribeTable`, `dynamodb:DescribeTimeToLive`, `dynamodb:UpdateTimeToLive`, `dynamodb:ListTagsOfResource`, `dynamodb:TagResource`, `dynamodb:UntagResource`, `dynamodb:PutItem` (only for four seed rows) |
| SQS | `sqs:CreateQueue`, `sqs:GetQueueAttributes`, `sqs:SetQueueAttributes`, `sqs:ListQueueTags`, `sqs:TagQueue`, `sqs:UntagQueue` |
| Lambda | `lambda:CreateFunction`, `lambda:GetFunction`, `lambda:GetFunctionConfiguration`, `lambda:CreateEventSourceMapping`, `lambda:GetEventSourceMapping`, `lambda:AddPermission`, `lambda:GetPolicy`, `lambda:ListTags`, `lambda:TagResource` |
| API Gateway v2 | `apigateway:GET`, `apigateway:POST`; add `apigateway:PATCH` only if a provider tag/update call requires it; constrain to the exact regional `/apis` resource path |
| CloudWatch | `logs:CreateLogGroup`, `logs:DescribeLogGroups`, `logs:PutRetentionPolicy`, `logs:ListTagsForResource`, `logs:TagResource`; `cloudwatch:PutMetricAlarm`, `cloudwatch:DescribeAlarms`, `cloudwatch:PutDashboard`, `cloudwatch:GetDashboard` |
| EventBridge | `events:PutRule`, `events:DescribeRule`, `events:PutTargets`, `events:ListTargetsByRule` |
| CloudFront | `cloudfront:CreateDistribution`, `cloudfront:GetDistribution`, `cloudfront:CreateOriginAccessControl`, `cloudfront:GetOriginAccessControl`, `cloudfront:TagResource`, `cloudfront:ListTagsForResource` |
| IAM | `iam:CreateRole`, `iam:GetRole`, `iam:TagRole`, `iam:PutRolePolicy`, `iam:GetRolePolicy`, `iam:CreatePolicy`, `iam:GetPolicy`, `iam:GetPolicyVersion`, `iam:AttachRolePolicy`, `iam:ListRolePolicies`, `iam:ListAttachedRolePolicies`, plus the separately scoped `iam:PassRole` above |

Use the exact named resources in the preceding table: five S3 buckets, 19
DynamoDB tables, five queues, three Lambda functions, four log groups, seven
alarms, two EventBridge rules, one API, one dashboard, one CloudFront
distribution/OAC, and the four workload-role/policy names. AWS actions whose
authorization model does not permit resource-level scoping must be isolated in
their own statement and constrained by supported region, request-tag, name,
and `iam:PassedToService` conditions. Do not silently substitute `Resource:"*"`
for the entire service policy. Cleanup-only `DeleteBucket`, `DeleteTable`,
`DeleteQueue`, `DeleteFunction`, `DeleteDistribution`, `DeleteRole`,
`DeleteRolePolicy`, `DetachRolePolicy`, and equivalent delete actions are not
in this Apply allowlist.

## COSTS — Frankfurt public on-demand estimate

Estimate date: 2026-12-13. Public AWS Price List values queried for EU
(Frankfurt): standard-resolution CloudWatch metric alarm `$0.10/alarm metric
month`, dashboard `$3.00/dashboard month`, EventBridge scheduled invocation
`$1.15/million` after its first 14 million free, S3 Tier-1 `$0.0054/1,000`
PUT/LIST and Tier-2 `$0.0043/10,000` GET. Lambda compute uses the Frankfurt
x86 rate `$0.0000166667/GB-second`; Lambda request rate assumed `$0.20/million`.
No free-tier benefit is assumed in the bounds below.

| Cost driver | Short 1-hour test | 30-day idle / scheduled month |
|---|---:|---:|
| Dashboard + 7 standard alarms | Up to `$3.70` conservatively reserving a full month charge; if hourly prorated, about `$0.0051` | `$3.70` |
| Health publisher schedule | 12 calls; at 128 MB and full 30-second timeout, `$0.00075` compute plus `$0.0000024` requests | 8,640 calls; full-timeout upper bound `$0.5400` compute plus `$0.00173` requests |
| EventBridge schedule | 12 calls: `$0.000014` absent free allowance | 8,640 calls: `$0.00994` absent free allowance; otherwise within 14M free calls |
| Publisher S3 requests | At most 12 list + 12 put + 36 get in the conservative 3-object/run model: `$0.00015` | At most 8,640 list + put and 25,920 get: `$0.10446` |
| **Modeled subtotal** | **About `$3.701`**, round budget reserve to **`$3.71`** | **About `$4.356`**, round to **`$4.37`** before log ingest/storage and test traffic |

Other resources have usage/storage rather than idle hourly capacity charges in
this configuration: 19 DynamoDB tables are `PAY_PER_REQUEST`; five SQS queues
are standard; API Gateway HTTP API, Lambda, S3 and CloudFront have no modeled
fixed compute/queue/bucket charge. Storage, requests, logs, DynamoDB writes,
API calls, and CloudFront delivery are variable and not included in the
subtotal. CloudFront is `PriceClass_All` and its behavior has TTL zero, so
public requests can add delivery/origin costs. The monthly estimate assumes
low synthetic traffic and cleanup after the bounded test; it is not a hard
ceiling if the endpoint receives outside traffic or the schedule is left
running. Current DEV2 application resources are absent, so current
DEV2-application spend is `$0`.

## Test-window and controlled-cleanup preparation

**Proposed window:** one hour, synthetic data only, only after defects are
remediated in a separately approved plan. The current plan is not ready to run.

1. Before opening traffic, confirm owner approval of the exact corrected plan,
   target mutation policy, CloudFront/OAC scope and test principal. Do not
   create/modify Cognito identities; use an already-authorized synthetic
   principal if the API test needs JWT auth.
2. Keep the public health URL undistributed; no ATS/production calls or real
   personal data. Record test start/end, request counts, CloudWatch alarm state,
   queue/DLQ counts and test-created table/object keys.
3. Stop test traffic at 60 minutes. The EventBridge publisher is scheduled
   every five minutes; cleanup must remove/disable it first so recurring
   invocations do not continue.
4. The five buckets have `force_destroy=false`; three are versioned. Before
   bucket deletion, inventory only these named DEV2 buckets and remove
   test-created objects, all versions and delete markers. Do not empty/delete
   state, lock, artifact, CloudTrail-archive or other shared buckets.
5. Drain/check only the five planned DEV2 queues; remove only synthetic test
   data. Preserve the pipeline saved-plan artifact and CodeBuild evidence.
6. Cleanup requires a new, separately reviewed exact destroy plan after test;
   preserve `ris-dev2-tf-state-dev`, `ris-dev2-tf-lock`, target SSM configuration,
   CodePipeline/provenance resources, external identity, and existing shared
   resources. Verify the resulting DEV2 state and named-resource inventory.
   No cleanup plan was generated in this task.

## Owner decision bundle

- Exact saved-plan hash:
  `4480007a4791e24abd51658204a95804256dc9bd22c29b01fd6062fddf26b0e3`
- Exact execution: `3fc3b712-e09a-4ad6-8b80-4e3c03b55607`
- IAM package: target backend role is currently read/lock-only; required
  application permission families and exact `iam:PassRole` role ARNs are in
  the preceding section. The 29 planned IAM entries include the blocking
  mismatches and dormant/broad grants listed above.
- Owner-review disposition: **do not approve this exact plan as-is**. The
  health-writer bucket/role/allowlist mismatch, dormant and broad IAM grants,
  and explicit CloudFront/OAC scope need disposition. Any Terraform source
  correction changes the plan identity and cannot be applied under this hash.
- No pipeline execution, new plan, Exact-Plan Approval, IAM mutation, DEV2
  application Apply, or cleanup occurred.
