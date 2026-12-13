# RIS-DEV2-RUNTIME-IAM-REMEDIATION-01

**Base:** `82bdcb0`  
**Branch:** `integration/ris-upgrade-candidate-01`  
**Mode:** local source correction and verification only  
**Architecture:** frozen; no AWS calls, pipeline execution, new saved plan,
approval, IAM mutation, or apply  
**Status:** functional fixes and local acceptance tests pass. Active admin
Scan and tenant-wide document grants have a bounded controlled-DEV2-test
disposition only; this is not production approval. The prior Exact-Plan is
superseded and must not be approved or applied.

## FIXED

- Health writer now requires `HEALTH_BUCKET`, receives the managed private
  health-state bucket from Terraform, and uses the existing stable Lambda role
  address (no role replacement). Its
  S3 write grant is limited to
  `components/cloudwatch_alarm/*`; log writes are limited to its managed log
  group. No test-bucket fallback remains.
- Publisher accepts the writer's existing `cloudwatch_alarm` component type.
  Its S3 reads are limited to `components/`, its bucket listing is prefix
  constrained, and its log grant is limited to its own log group. Listing now
  paginates and fails on malformed truncated responses.
- JobSearch list uses `Query` on existing `gsi-user`, with tenant and optional
  status filters, client-side ownership checks, and pagination. No Scan grant
  was added. Query/parse errors propagate instead of returning an empty
  successful result.
- Removed the unused generic data-bucket S3 policy and unrelated DynamoDB
  grants from the stable writer role. Removed grants for deletion-ledger,
  erasure-operation/phase, upload-ledger and upload-cutover features whose
  execution flags remain explicitly false. Existing document, consent,
  privacy-receipt and partner-profile permissions/contracts remain.
- Agent, writer and publisher runtime log policies no longer grant
  `CreateLogGroup` or account/region-wide log access. Terraform-managed groups
  remain the log-group creation boundary.
- The existing `ris-dev2-lambda-role` role and inline-policy addresses are
  preserved; only that writer policy's grants change. No role replacement or
  new IAM role is introduced.
- CloudFront/OAC, API/auth, SSM `String`, SSE-S3 and SSE-SQS configuration are
  unchanged. No KMS key/CMK, CloudTrail, WAF, or other infrastructure was
  introduced. The existing role name/address is preserved; only its inline
  policy changes. No new IAM role or role replacement is introduced.

Dormant GDPR/erasure grants are not silently restored if a feature is enabled:
any future enablement must include a separately reviewed, feature-specific
permission change. Existing active document and privacy contracts were not
removed.

## TESTS

- Focused runtime / privacy / Terraform-wiring pytest set: **180 passed,
  1 skipped, 86 subtests passed**.
- Terraform mocked plans (`terraform test` in `terraform/modules/health_plane`
  and `terraform/modules/iam`): **1 passed each**. They check bucket/env/role,
  writer S3/log scope, publisher allowlist, and existing-role identity stability.
- Root local `terraform init -backend=false` and `terraform validate`: **pass**.
  Validate reports existing AWS provider deprecation warnings for DynamoDB
  `hash_key`/`range_key`; no validation errors.
- `terraform fmt -check -recursive`: **pass**.
- Writer→publisher integration test and paginated tenant/status JobSearch
  query tests are included in the pytest result.

No AWS-backed plan was run. The mock plan validates the Health Plane contract;
it is not a replacement for the future exact saved plan.

### Remaining IAM dispositions (not silently accepted)

- Active offer/credential administration still has table `Scan` call paths
  (`DynamoDBOfferStore.list_offers`, credential management idempotency/list
  helpers) and the entitlements idempotency lookup still scans. Their grants
  remain resource-scoped to exact tables but are not least-privilege row
  scopes. Removing them without replacing those active behaviors would break
  existing admin APIs; this correction did not add new indexes or change those
  contracts.
- Document access remains scoped to the existing `tenant/*` key contract;
  IAM itself does not isolate a single tenant. Application ownership checks
  and existing DSGVO erasure paths remain in force.
- Before a corrected exact plan is approved, owners must either explicitly
  accept those active-scope residuals or authorize source changes to replace
  the access patterns. Do not mask them with broader grants.

## IAM — TARGET APPLY POLICY PREPARATION

No target policy was attached or changed. Use the existing exact-plan action
inventory in `RIS-DEV2-EXACT-PLAN-ACCEPTANCE-01.md` as the base resource/action
matrix, then reconcile it against a newly generated and independently reviewed
plan. The source change changes plan identity; the old saved plan is invalid
for approval.

Candidate policy deltas for owner-authoring:

| Scope | Candidate boundary |
|---|---|
| `iam:PassRole` | Only `role/ris-dev2-dev-agent`, `role/ris-dev2-lambda-role`, and `role/ris-dev2-dev-health-publisher`; condition `iam:PassedToService=lambda.amazonaws.com`. The existing stable `ris-dev2-lambda-role` is the writer execution role. Do not pass the dormant analysis role. |
| Writer role/policy | Preserve exact existing `ris-dev2-lambda-role` identity/address and update its inline policy only; S3 only on `arn:aws:s3:::ris-dev2-dev-health-state/components/cloudwatch_alarm/*`; logs only on `/aws/lambda/ris-dev2-dev-health-writer:log-stream:*`. |
| Publisher | Exact managed publisher policy and role attachment; S3 source only on the health bucket's `components/*`, list only with prefix `components/`, public write only to the existing public-status object, and logs only on its own log-stream ARN. |
| Agent logs | `CreateLogStream`/`PutLogEvents` only for the existing agent log group streams; no runtime `CreateLogGroup`, `Resource:"*"`, or cross-group access. |
| JobSearch | `PutItem`/`GetItem`/`DeleteItem` only on the jobsearch table; `Query` only on its `gsi-user` index. No `Scan`. |
| Dormant capabilities | No deletion-ledger, erasure, upload-ledger, cutover, analysis, or unused data-bucket grants while their runtime flags/consumers remain disabled/absent. Preserve active DSGVO/document permissions. |
| Residual active Scan / documents | Controlled DEV2 synthetic-test disposition only, with application tenant/user checks for documents; see separate security backlog. Not approved for production. |

This is a constrained authoring checklist, not executable authorization. Apply
policy statements still require owner review against the corrected exact plan,
including any provider-required readbacks and create/delete behavior. No
service-wide `Resource:"*"` substitution is authorized. The only PassRole set
above is the candidate set for the planned Lambda consumers.

## ZIP / SHA-256

Built locally with `python lambda/build_zip.py --bundle all`. Full SHA-256:

| Artifact | SHA-256 |
|---|---|
| `terraform/lambda.zip` | `b6776fa20bcf035be5a4a764f939d09edf5de0c1360130411e4ea381c028952a` |
| `lambda/dist/health-writer.zip` | `0436845f2745a4778882718402d443c262a87ea753518e00ac0fd0a7cbdd9820` |
| `lambda/dist/health-publisher.zip` | `60c5f7a6f4486fa47fd68aca9c600701f8ad8a4becdc8362374c23423b5f7e59` |

These hashes identify local bundles only. They are not upload authorization.

## NEXT

Commit/push this source and audit update. Before any new plan can be approval-
ready, resolve the residual IAM dispositions above. Then, in a separately
authorized task, create a new exact plan from this source, review its full
SHA-256 and resource actions, reconcile the target Apply policy, and obtain
owner approval.
Do not approve or apply execution
`3fc3b712-e09a-4ad6-8b80-4e3c03b55607`.

## Controlled test scope, provenance, and target boundary

Existing table-scoped administrative Scan permissions are retained only for
evidenced active DEV2 test functions. Existing `tenant/*` document access is
retained only with effective application-side tenant/user separation. Both
are limited to synthetic test data and authorized test principals; neither is
production-approved. Existing authorization, security, and privacy/DSGVO test
evidence remains the basis. No new research or grants were introduced. The
separate risk disposition is
`docs/security/RIS-DEV2-IAM-TEST-SCOPE-BACKLOG.md`.

The package workflow requires clean exact Mays-Orders checkouts at runtime pin
`db4f9e79980443de1cd3d5b688a33c0cf0eb771f` and QA-candidate pin
`6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`; neither is promoted or changed.
The pinned Mays-JobSearch reference also remains unchanged. The source ZIP is
built from committed RIS source and these pinned bundles, with provenance
manifest and ZIP SHA-256; it is not upload authorization.

The candidate target-policy basis is the existing exact action/resource
inventory in `RIS-DEV2-EXACT-PLAN-ACCEPTANCE-01.md`, limited to corrected
source and a newly reviewed exact plan. It remains unattached. CloudFront/OAC
create actions are excluded: the protected-infrastructure contract marks
CloudFront/OAC immutable absent separately approved scope, while the
superseded 178-create plan contains a new distribution and OAC. That old plan
is therefore not eligible for approval/apply; no CloudFront/OAC mutation is
authorized here.

## One-time source upload (2026-12-13)

The explicitly approved ZIP was uploaded once to
`s3://ris-upgrade-b01-source-262370457690-eu-central-1/pipeline-source/ris-upgrade-source.zip`
using SSE-S3. Versioning was enabled. New VersionId:
`PLAMNxyqIsA7i9Atox7ti_wqdrgVJSwR`; exact-version read-back SHA-256 matched
`d58aa007be99d692bb33f2334dec9a23d4d9ec90def53c76cd07e3da01028a40`.
Earlier versions were retained.

**Plan gate remains HOLD:** this uploaded source defaults
`health_public_cdn_enabled` to `true`, and the DEV2 target config does not
override it. Therefore a plan from this artifact would not exclude
CloudFront/OAC. Existing CodeBuild provenance bindings also still reference
the prior source commit, VersionId, and SHA-256. No Terraform plan, pipeline
execution, or approval was initiated. A corrected artifact/binding and new
review are required before continuing; no old plan may be applied.
