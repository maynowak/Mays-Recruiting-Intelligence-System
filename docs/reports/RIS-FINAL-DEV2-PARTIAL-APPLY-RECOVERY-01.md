# RIS-FINAL-DEV2-PARTIAL-APPLY-RECOVERY-01

**Status: HISTORICAL PRE-APPLY RECOVERY RECORD — see the 2026-12-14 installation addendum below**

Base: `726dcf882d9f852807d2e0fa6d76347d99452d94`

Branch: `integration/ris-upgrade-candidate-01`

Target: account `262370457690`, region `eu-central-1`, workspace `ris-dev2`
State: `s3://ris-dev2-tf-state-dev/env:/ris-dev2/dev/terraform.tfstate`

## RECOVERY CLOSURE R01–R03 — FOUR BUCKETS VERIFIED / PLAN READY

Base commit: `c4ef0fec9e6cbd5e6015cda4ee6d73c8180cdfbd` on
`integration/ris-upgrade-candidate-01`. Identity reverified as account
`262370457690`, IAM user `devnemo`, region `eu-central-1`; workspace `ris-dev2`.
Before final planning, the exact S3 state object version was backed up:

- VersionId: `HqvnFLvdWXo7n0wec_REC1tKZ_TguYDA`
- lineage / serial: `a0bd361d-5cd1-a207-a8c0-e6888f0be082` / `130`
- resource blocks / instances: `63` / `45`; tainted instances: `0`
- SHA-256: `e68eff57a01f93e66be0564b83015ee79e2aa57c6c4d2843e36a57654d87d97d`
- local backup:
  `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-dev2-state-serial130-pre-plan.json`

### S3 verification and limited recovery

Each bucket's state address and ID match the DEV2 bucket name; all are in
`eu-central-1`. Each bucket owner canonical ID matches the Terraform backend
bucket's owner. Project/environment tags match the plan. All have all four
Public Access Block settings enabled, SSE-S3 (AES256), BucketOwnerEnforced
ownership, one owner-only ACL grant, no bucket policy, no Object Lock, no
replication, and no server-access logging.

| Bucket | Versioning | Lifecycle / CORS | Current objects / prior versions / delete markers | Disposition |
|---|---|---|---:|---|
| `ris-dev2-dev-data` | Enabled by this authorized recovery | No lifecycle rule | 0 / 0 / 0 | Bucket root verified and untainted |
| `ris-dev2-dev-documents` | Enabled by this authorized recovery | No lifecycle rule or current CORS configuration | 0 / 0 / 0 | Bucket root verified and untainted |
| `ris-dev2-dev-analysis-jobs` | Disabled; no versioning resource is configured | Expected one-day `expire-temporary-jobs` rule absent | 0 / 0 / 0 | Bucket root verified and untainted; plan proposes the missing rule |
| `ris-dev2-dev-health-public` | Disabled; no versioning resource is configured | No lifecycle rule; separate `health.html` object absent | 0 / 0 / 0 | Bucket root verified and untainted; plan proposes the object |

Versioning was enabled only on the empty data and documents buckets, per the
explicit owner authorization. No object or bucket was deleted. S3 Versioning
cannot be returned to the unversioned state (it can be suspended); after
versioning is enabled, each stored version is billed as a full object. There is
no version-expiration lifecycle on the data/documents buckets, so future
versions increase storage charges until separately managed. The jobs
one-day-expiration rule in the plan can expire future job objects; the bucket
was empty during inspection. These effects are disclosed for the separate
Apply approval. Server-access logging is currently disabled; no logging,
policy, encryption, or public-access settings were changed.

Ten planned S3 singleton configuration resources were already present live and
matched the desired values: four Public Access Blocks, four SSE-S3
configurations, and the data/documents versioning configurations. To preserve
the live settings and avoid re-creating these as Terraform “creates,” each was
imported individually to its exact Terraform address. Import made no S3 API
configuration changes. The state advanced from serial 120 to 130 with ten
additional instances. Import refresh also recorded current provider readback
for the four bucket roots, 19 DynamoDB TTL/PITR fields, and two
`aws_caller_identity` data sources. Those data sources changed from the prior
pipeline assumed-role session to the currently verified `devnemo` IAM user;
their account IDs remained `262370457690`, and the configuration uses only the
account ID. The final plan's 24 resource-drift observations comprise four
bucket roots, 19 tables, and one alarm; all are readback differences with no
planned update. All four bucket roots were individually untainted after
readback.

### Effective transport configuration

The owner-provisioned parameter `/ris-upgrade-b01/targets/ris-dev2`, version
`2`, is `String` (SHA-256
`d9e982a69657d3f648bf4c3d34b5938a994981cfa244a750cd4a3e53486cb651`). Its
effective values are `orders_lifecycle=disabled`,
`enable_agent_transport=false`, and no `orders_agent_result_enabled` key.
Terraform's default for the omitted result flag is `false`; the generated
runtime-preflight variables retained those values. This matches the explicit
runtime-preflight restrictions. The committed installer overlay has fallback
values `orders_lifecycle=managed` and `enable_agent_transport=true`; this
specific installer call passed the SSM values as explicit variables, which
override overlay defaults. The exact plan contains no CloudFront, OAC,
Cognito, agent-transport, or Mays-Orders resources. The shared-infrastructure
guard passed without being bypassed or changed. The overlay mismatch remains
documented; no architecture/configuration decision was changed in this
recovery.

### Final saved plan and inventory reconciliation

The final plan was produced by the existing installer against the backed-up
serial-130 state and passed its shared-infrastructure guard:

- local saved plan:
  `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-dev2-r03-final-recovery-imported.tfplan`
- SHA-256:
  `7df51095da6c9034049eb278a035266d046d1bfce4efcc0008b8c77221840f26`
- size: `145,633` bytes
- shape: **127 creates / 0 updates / 0 deletes / 0 replacements**
- 24 state-vs-live refresh observations: 4 bucket roots, 19 DynamoDB tables,
  and 1 DLQ alarm. Each was checked against live state and desired settings;
  they require no planned update.

The prior 137 planned creates were reconciled one by one against read-only live
service inventories. Ten were the already-existing S3 singleton settings
listed above and are now in state. The remaining 127 were absent, with no
unknown checks or name/ID collisions:

| Resource scope | Creates |
|---|---:|
| API Gateway (API, authorizers, integration, routes, stage) | 76 |
| Lambda functions, permissions, event-source mapping | 7 |
| IAM roles, policies, attachments | 18 |
| S3 bucket/configuration/object resources | 7 |
| DynamoDB agent-catalog seed items (key reads found no existing items) | 4 |
| EventBridge rules and targets | 4 |
| CloudWatch log groups | 4 |
| CloudWatch alarms and dashboard | 7 |
| **Total** | **127** |

The health-state bucket, API, Lambda functions, log groups, alarm/dashboard
names, IAM additions, event rules, and seed items were checked for existing
live collisions; none were found. Existing managed tables, queues, buckets,
roles, and alarm are preserved. No planned resource action targets protected
CloudFront/OAC, Cognito, agent transport, or Mays-Orders resources.

The plan is ready for **separate exact-plan Apply approval only**; it has not
been applied. No CodePipeline execution, QA, repackaging, architecture change,
permission expansion, resource deletion, or object deletion occurred. Before
any Apply, review the 127 creates and the disclosed one-day lifecycle effect,
then verify the state serial and plan SHA again. A new plan would require a new
review and approval.

## 2026-12-14 — Approved local installation and acceptance checkpoint

Approval `RIS-DEV2-FINAL-LOCAL-INSTALLATION-01` authorized exactly the saved
plan above. The existing installer applied it once with its safety and shared
infrastructure guards enabled. Terraform returned exit 0. No retry, pipeline
execution, repackaging, or unrelated infrastructure change occurred.

- Exact plan SHA-256:
  `7df51095da6c9034049eb278a035266d046d1bfce4efcc0008b8c77221840f26`
- Applied shape: 127 creates / 0 updates / 0 deletes / 0 replacements.
- Backend state: lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial 133,
  166 resource blocks / 172 instances, zero tainted.
- All 127 planned create addresses are present in state. Post-apply state
  backup VersionId `nRjgpk2mev6W4RPzOuJsWSQUT1MUnUjW`; local backup SHA-256
  `c1980ae2b756d596be56495f98de49bf40874756d4a40240fc241c4b944493f3`.

Read-only live verification found the HTTP API and `$default` auto-deploy
stage, 25 routes, three key Lambdas Active with successful updates, 19 DEV2
DynamoDB tables ACTIVE, and the work-queue SQS event-source mapping Enabled.
The work queue has a configured DLQ redrive policy (maxReceiveCount 3); both
queues reported zero visible/in-flight messages. The four planned catalog seed
items are present; three are ACTIVE and `ats-agent` is INACTIVE. Lambda log
groups have 14-day retention and zero stored bytes at inspection.

The API's `GET /health` route is JWT-authorized. A request without a token
returned 401, confirming the auth boundary, not application-level health.
No valid synthetic JWT/credentials or authorized synthetic owner/profile
context was available. No identity, credential, entitlement, or test data was
created, and no protected route or queue message was invoked. Analysis runtime
is disabled. Thus functional authenticated API/health, Lambda invocation,
SQS processing, and end-to-end DynamoDB behavior remain **NOT VERIFIED**;
Phase 05 cannot be closed as `DEV2 FUNCTIONAL` on current evidence.

The one-day analysis-jobs expiration rule was accepted only for the intended
temporary synthetic test-data bucket; that bucket was empty at pre-Apply
inspection. Data/documents versioning remains Enabled. Resources are now
running and may incur AWS charges; no billing estimate was obtained in this
installation check.

For the DEV2 overlay, corrected `orders_lifecycle` and
`enable_agent_transport` fallbacks to `disabled` / `false`, consistent with
SSM target version 2. This source-only correction does not change deployed
infrastructure and was not applied separately. Phase 6 preparation remains
blocked by the existing synthetic-canary prerequisites in
`RIS-DEV2-DEPLOYMENT-BASELINE-19F7.md` and the unavailable identity approval;
no canary or phase transition was initiated.

## RECOVERY R02 ADDENDUM — PARTIAL TAINT RECOVERY / PLAN BLOCKED

On 2026-12-14 the working tree was confirmed clean at
`d8ee1aa09d1a0df13059f9adfd0adf9f0968687d` on
`integration/ris-upgrade-candidate-01`. The `default` profile resolved to
account `262370457690`, user `devnemo`, region `eu-central-1`. The exact
pre-change S3 state version was backed up locally:

- VersionId: `8hQEACeu9dc4IyQsgL1Fq2H9qPRkurFB`
- lineage / serial: `a0bd361d-5cd1-a207-a8c0-e6888f0be082` / `93`
- SHA-256: `2cfb01a1d3ed4529e9a91032d6c92ade432ddb6243610c2eeaf98fd65c271cf7`
- local file: `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-dev2-state-serial93-8hQEACeu9dc4IyQsgL1Fq2H9qPRkurFB.json`

Read-only verification was performed in three groups. All 19 tainted
DynamoDB table instances matched live name/account/region, ACTIVE status,
billing mode, key schema, attributes, GSIs, tags, TTL, PITR, default or enabled
at-rest encryption, and deletion protection. Three IAM roles matched identity,
trust policy, path/session settings, boundary and tags, with no attached
managed policies; the DLQ metric alarm matched its configured metric,
dimensions, threshold, behavior and tags. Those 23 instances were individually
untainted. Terraform emitted a deprecated backend `dynamodb_table` warning
during each state edit; no lock was bypassed.

The four tainted S3 bucket instances were not untainted. Their readback was not
sufficient to establish full conformance; specifically, the data and documents
buckets have versioning `Disabled` while configuration expects `Enabled`.
No bucket settings were changed.

Post-edit state verification found the same lineage, 40 resource blocks and 35
instances at serial `116`, with four tainted S3 buckets remaining. Comparison
against the serial-93 backup found only the intended status changes on the 23
verified instances. The local pulled-state backup is
`C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-dev2-state-serial116-post-untaint.json`
(SHA-256 `a33916c0de95bc1240ee1b0a5f627b84791e1efbc1860f9f428414a42dff4776`).

A fresh local installer plan was generated after these edits. The installer
rejected it at its shared-infrastructure gate because
`enable_agent_transport`, `orders_lifecycle`, and
`orders_agent_result_enabled` are not set to their managed values. The saved
diagnostic plan is not for Apply:

- SHA-256: `0cedf0d61575265b4781fad065944dd156e4abda8ca8dd39b74acbef2b42ab9c`
- shape: 137 creates / 0 updates / 0 deletes / 4 replacements
- all four replacements are the remaining tainted S3 buckets
- installer exit: 1 (shared-infrastructure guard)

No guard was bypassed. The plan fails the required zero-delete/zero-replacement
condition and is not submitted for Apply approval. Resolving the four S3
verification failures and the managed-flag mismatch requires separate
investigation/authorization. No Apply, pipeline execution, permission
expansion, resource deletion, repackaging, or QA occurred.

## STATE — serial 93

## RECOVERY EXECUTION 13fa0c1a — PLAN FAILED, NO APPROVAL ARTIFACT

The one authorized execution `13fa0c1a-4504-456d-af68-222a8f37fbf2` used the
verified existing source VersionId
`i.jFmnNVR1ZEDGS5E95hNQ7gh1LMRztW` (package SHA-256
`92c3ab3912a9acf3a146d0df5c0e1352cd97d6ab3b1d77ee88ef80fdbcea5102`). Source,
initial authorization, Preflight, CandidateEvidence, BuildPackage, and Validate
succeeded. Plan Build
`ris-upgrade-b01-plan:f7cb99e1-98fa-40dd-a150-83c01c7c68bc` failed during
provider refresh; CodePipeline execution status is `Failed`. No fresh saved
plan, manifest, plan hash, or Exact-Plan-Approval token was produced. The
manual plan approval was not approved and Apply was not run.

The failed plan log confirms missing identity-based read permissions:

| Action | Exact observed scope |
|---|---|
| `iam:GetRole` | `ris-dev2-dev-analysis`, `ris-dev2-lambda-role`, `ris-dev2-dev-agent` |
| `dynamodb:DescribeTable` | DEV2 tables, including `work-items`, `agent-state`, `user-profile`, `agent-catalog`, `entitlements`, and other DEV2 tables |
| `sqs:GetQueueAttributes` | `ris-dev2-dev-dlq` |

These are separate from the prior apply-log read failures below. A proposed
resource-scoped refresh-read document is at
`docs/reports/RIS-DEV2-APPLY-POLICY-01/recovery-refresh-read.json`; it is not an
Apply policy and is not installed. The temporary preliminary refresh policy
was removed after the failed execution; readback confirms only the pre-existing
`ris-dev2-upgrade-plan-backend` inline policy remains. No further pipeline
execution is authorized in this task, so the final four-part Apply policy
bundle cannot be based on a fresh plan and is not approval-ready.

The proposed read-only document has 5 statements covering 7 actions, only on
enumerated existing DEV2 resources. IAM Access Analyzer returned no findings.
IAM custom-policy simulation passed 7 positive checks and 3 out-of-scope
implicit-deny checks. Its byte-derived SHA-256 is
`4d768684778b21eb8bb0183f12a10e1e208de3d05e65f6e4d7f3b3bed7f84121`
(3,108 bytes). This is evidence for the proposed refresh-read document only;
it is not authorization to install it or application Apply grants.

## DIRECT LOCAL INSTALLER PLAN — BLOCKED ON TAINTED STATE

The `default` profile resolves to account `262370457690`, region
`eu-central-1`, identity `arn:aws:iam::262370457690:user/devnemo`; installer
preflight passed, the existing S3 state object and ACTIVE lock table were
readable, and no active Terraform lock or pipeline execution was found. This
IAM user already has the AWS-managed `AdministratorAccess` policy attached.
No permissions were expanded. The profile was used only for the requested
plan; its broad privilege is not a least-privilege deployment profile.

The local source code matched approved RIS commit
`daf2a4b24ff81792753c0923d8e2863506585a76`. The plan used the existing DEV2
target configuration and the exact preserved analysis/Orders-reader ZIPs
listed in `terraform/artifacts/ris-dev2-artifact-preservation.json`; no source
artifact was repackaged. The installer produced a saved local plan, then its
shared-infrastructure guard refused it. Plan SHA-256:
`9649f4679eae1d3497c7f76c406c8b5c9700bd45d55016ac45596c544f058971`
(142,685 bytes). Shape: 137 creates / 0 updates / 0 deletes / 27 replacements.
Every replacement has `action_reason=replace_because_tainted`; affected
resources include the DEV2 data/documents/health buckets, 19 DynamoDB tables,
DEV2 IAM roles, analysis-jobs bucket, and DLQ alarm. Terraform state readback
shows 27 tainted and 8 ready instances; the affected live resources are present
in the existing DEV2 inventory. The plan therefore violates the no-delete/
no-replacement and preserve-existing-resource requirements and is **not**
presented for Apply approval. No Apply, state repair/untaint, import, or other
state mutation was performed. The state object VersionId remains
`8hQEACeu9dc4IyQsgL1Fq2H9qPRkurFB`, serial 93.

The execution cannot safely continue without explicit authorization for a
state-recovery method that resolves the tainted instances without deleting or
recreating live resources, and for reconciling the large create set. IAM
pipeline permissions were not consolidated: no successful installation
occurred from which to record the actual provider operations.

Read-only identity check returned `arn:aws:iam::262370457690:user/devnemo`.
The explicit AWS CLI profile `MAYS-OPENCODE-GO` is not configured in this
environment; the default credentials resolve to the expected account. Current
state lineage is `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial `93`. The
state has 40 resource blocks and 35 instances. Reconciliation against the
existing serial-88 plan JSON found 32 resource instances at plan addresses;
the remaining three instances are data sources. The serial-88 plan is stale
and MUST NOT be applied or reused.

Eight state resource blocks have zero instances and are absent from that old
plan:

| State address | Live read-only inventory |
|---|---|
| `aws_iam_role_policy.orders_agent_dispatch` | Targets the external Mays-Orders handler role; not inspected across the system boundary |
| `module.analysis_runtime.aws_cloudwatch_log_group.parser` | No `/aws/lambda/ris-dev2*` log groups |
| `module.analysis_runtime.aws_iam_role.parser` | No parser role among DEV2 roles |
| `module.analysis_runtime.aws_iam_role_policy.parser_logs` | No parser role/policy found |
| `module.analysis_runtime.aws_lambda_function.parser` | No DEV2 Lambda functions |
| `module.health_public.aws_cloudfront_origin_access_control.health_public` | No DEV2-named OAC; do not associate unrelated OACs with this state address |
| `module.sqs.aws_sqs_queue.sse_kms` | No corresponding KMS queue in DEV2 queue inventory |
| `module.sqs.aws_sqs_queue.sse_kms_dlq` | No corresponding KMS DLQ in DEV2 queue inventory |

The read-only service inventory found all 19 DEV2 DynamoDB tables, all four
DEV2 buckets (`analysis-jobs`, `data`, `documents`, `health-public`), all five
DEV2 queues, the three in-scope IAM roles (`dev-analysis`, `lambda-role`,
`dev-agent`), and the `ris-dev2-dlq-messages` alarm. The additional
`ris-dev2-upgrade-execution` role is the pipeline execution role, not an
application resource. No DEV2 Lambda, API Gateway API, EventBridge rule,
CloudWatch log group, or DEV2-named OAC was found. The account does have an
OAC named `ris-agent-dev-health-oac` (`E2YNY9TUH3PWJ8`) and CloudFront
distribution `EVCWG1XM0O797` with origin ID `S3-health-public`; neither is
represented by the DEV2 state or identified as DEV2-owned. Treat them as
protected, potentially shared/foreign resources and keep them out of any
recovery mutation. This reconciles the resource families enumerated
read-only; it is not an assertion that every AWS service in the account was
globally inventoried.

No resource was deleted, imported, or changed in Terraform state. Do not
automatically remove any of the eight zero-instance blocks or any live
resource. The next fresh plan must be reviewed address-by-address against this
inventory; unexplained drift, delete, or replacement is a stop condition.

## POLICY FIX — failures evidenced; final bundle still pending

The failed Build `ris-upgrade-b01-apply:6598acec-23cf-4486-9e24-174cd26ceaa3`
log contains these provider/API permission failures:

| Missing/failed operation | Observed scope |
|---|---|
| `s3:GetBucketPolicy` | `ris-dev2-dev-data`, `ris-dev2-dev-analysis-jobs`, `ris-dev2-dev-documents`, `ris-dev2-dev-health-public` |
| `iam:ListAttachedRolePolicies` | `ris-dev2-dev-analysis`, `ris-dev2-lambda-role`, `ris-dev2-dev-agent` |
| `dynamodb:DescribeContinuousBackups` | the 19 DEV2 tables |
| `apigateway:POST` | API Gateway `/tags/` path for the planned DEV2 API create request |
| `cloudwatch:ListTagsForResource` | `ris-dev2-dlq-messages` alarm |
| `logs:CreateLogGroup` | analysis and agent log-group creates were denied although the old policy contains this action; the resource/effective-authorization mismatch remains unresolved |

The last row must not be “fixed” by broadening permissions without determining
the exact denied resource ARN and validating the effective decision. The old
policy JSONs and their byte hashes below are the *previous* approval artifacts,
not corrected hashes:

| File | Current SHA-256 |
|---|---|
| `data.json` | `fa530b24c1caae7b9585231ab4004fc79143c446a99a1a9e0d8399c6920a0683` |
| `observability.json` | `b5e942ad55e23fb69085e113c54300b512a285b35aa92289fa5263a591a37d16` |
| `runtime.json` | `1a956d45c70aa06ba6cf524aa002b5adaa90cab42711a5c6c791417a040dfe1f` |
| `iam.json` | `194db4ceb080fcac024c7337e4885630a7cff9cef2c0bfd97e3cc238233dc6bc` |

Do not install these old files or restore their deleted IAM attachments.
Generate and review the complete corrected four-part package against the
fresh plan JSON, not the serial-88 plan. Use IAM Policy Autopilot on that new
plan JSON where supported, then incorporate only the evidenced failed
operations, run Access Analyzer validation and principal simulations, and
compute each approval SHA-256 directly from final file bytes. The new bundle
and its hashes require owner approval before any IAM mutation.

## RECOVERY PLAN — reuse source; fresh plan and separate approval

The Linux-built, previously QA-verified source remains the immutable source
candidate: RIS revision
`daf2a4b24ff81792753c0923d8e2863506585a76`, package SHA-256
`92c3ab3912a9acf3a146d0df5c0e1352cd97d6ab3b1d77ee88ef80fdbcea5102`, S3
VersionId `i.jFmnNVR1ZEDGS5E95hNQ7gh1LMRztW`. Existing Linux QA evidence is
`docs/reports/RIS-DEV2-CANDIDATE-LINUX-QA-AND-SOURCE-ZIP-RECONCILIATION-01.md`.
Do not repackage or alter the source artifact.

The previous pipeline execution `c1240ba8-4e5d-4a53-8af9-5d3f0412610d` is
`Failed`; do not resume it. A new existing-pipeline execution must create a
fresh runtime plan from serial 93, using the same immutable source artifact.
`ALLOW_EXTRA_BILLING=false` is in force, so no CodeBuild/CodePipeline run was
started. Starting the plan build requires explicit confirmation that its
incremental build cost is permitted. No new runtime plan, corrected policy
bundle, or final approval package exists yet.

After that non-mutating plan succeeds:

1. Reconcile all planned addresses against the serial-93 state and live
   inventory above. Require no unexplained delete/replacement and preserve
   every pre-existing resource.
2. Produce and validate the corrected four-policy package; generate hashes
   programmatically from final bytes and present exact policy contents/hashes
   for approval.
3. Obtain separate owner approval for the exact policy package, installation,
   fresh plan hash/manifest, and one-time existing-pipeline execution.
4. Only after approval, install/read back the policies and run the approved
   exact plan once. Then run Verify and the already-approved synthetic DEV2
   smoke checks. Any failure is a stop; do not retry or edit state.
5. After successful Verify/smoke checks, detach/delete only the temporary
   approved policies, confirm their absence, then continue G03–G04 under the
   applicable existing gates.

No AWS mutation, new plan build, Apply, Verify, smoke test, state repair,
repackage, or new QA was performed during this recovery preparation.
