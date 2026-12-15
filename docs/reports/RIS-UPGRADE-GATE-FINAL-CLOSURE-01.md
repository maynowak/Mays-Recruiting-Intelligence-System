# RIS-UPGRADE-GATE-FINAL-CLOSURE-01

## Disposition

**UPGRADE CANDIDATE VERIFIED; READ-ONLY AWS PREFLIGHT COMPLETE; NEXT PLAN
REMAINS NOT AUTHORIZED.** The exact candidate passed the full isolated Ubuntu
gate. The approved read-only AWS checks below were performed on 2026-12-08.
No AWS mutation, Terraform plan/apply, CodePipeline execution, target install,
pin promotion, cleanup, or Main merge was performed.

The tested Mays-Orders candidate is exact commit
`6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`, registered only as
`upgrade_candidate_remediated_v5` with status
`QA_ONLY_DERIVED_FROM_452993A_NOT_PROMOTED`. The active integrated pin remains
`db4f9e79980443de1cd3d5b688a33c0cf0eb771f`; original candidate
`452993aed2f9a1ad313194182de6c79f501dd79c` is unchanged.

## Exact local evidence

- RIS QA workflow source: `integration/ris-upgrade-candidate-01` at tested SHA `82cfee9987293fe33aa596ddc31cae26f2b6d095`; report/evidence update is a subsequent documentation-only checkpoint.
- Mays source: exact pushed commit above; clean branch `feature/mo-upgrade-candidate-remediation-02`.
- Ubuntu GitHub Actions run: [48026582627](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/48026582627), job `147340664434`, conclusion **success**.
- Uploaded evidence artifact ID `16152356413`, SHA-256 `c5d143955e3c1546af2198ba32f981d895d0ba5a90d9db2270eda9bd1e3e25de`.
- Committed machine-readable evidence: `docs/reports/evidence/RIS-UPGRADE-LINUX-FINAL-ACCEPTANCE-01/` (`source-selection.json`, `runner.json`, `module-hashes.json`, `bundle-reproducibility.json`, `UPGRADE_GATE-results.json`).
- Ubuntu: Python `3.14.10`; Linux `7.0.0-1018-aws-x86_64`, glibc `2.43`; Terraform `1.17.0`, `linux_amd64`; zlib build/runtime `1.3.1`.
- Source-selection evidence binds RIS workflow SHA `82cfee9987293fe33aa596ddc31cae26f2b6d095` to Mays source SHA `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`; clean checkout verified.
- Fresh Ubuntu candidate module: 47 files; manifest SHA-256 `443ed5f5d6c3b2bdde03420e3487dd9bac90ceb23d30feaba71b57f5a841af99`; module tree SHA-256 `e349412c272c8250bc6780706cb0f3ae8bd39156f0f52eb57f36cff11615600a`; `lambda/dist/lambda.zip` SHA-256 `1df44a8d110e3b60604bdc55c9311a027d7a53f18177dac1b58810466bf3f656`.
- Independent Ubuntu RIS bundle builds matched: `terraform/lambda.zip` `5b47bf0a80e6e528461de47204f69175e5e9001110dc1d8241462dfa2ac9e208`; `terraform/analysis-lambda.zip` `464af292bb7e56038ad1faae2b626929b0d3eb29f5c8f6cf91631b0e9f818bc4`; `lambda/dist/orders-reader.zip` `3b11abfb8087bb7681a2bf667fc2f8b2dfa17a034516e69b6eea53608f2ff20a`.

| Gate group (Ubuntu run 48026582627) | Result |
|---|---:|
| RIS Native | 3410 passed, 0 failed, 134 skipped, 455 subtests passed |
| Mays Lambda | 577 passed, 0 failed |
| Mays Module Builder (Linux) | 152 passed, 0 failed |
| Mays Installer | 98 passed, 0 failed |
| Mays Seed Tools | 28 passed, 0 failed |
| Mays Cognito Backup | 2 passed, 0 failed |
| XRepo Contract | 133 passed, 0 failed, 4 subtests passed |
| XRepo E2E | 40 passed, 0 failed |
| RIS Builder Contract | 57 passed, 0 failed |
| Generated Module Artifact | 9 passed, 0 failed |

All 10 groups passed; candidate provenance is **VERIFIED**. Ubuntu-generated
module Terraform `fmt -check`, backend-disabled `init`, and `validate` passed.
The earlier Windows full gate remains separately recorded in the historical
local result; Linux acceptance is now evidenced by the run and committed files
above.

The earlier RIS Native failure was an unrelated probabilistic test asserting
that uniformly random secrets could not contain two-character fragments `u1`
or `t1`. In 1,000 samples these incidental fragments appeared 21 times. The
test now checks long opaque identifier sentinels instead; its security intent
is retained and the final full gate passes.

Linux complete Module Builder acceptance is **PASS (152/152)**, including
junction/symlink path protection, portable interpreter invocation, dynamic
temporary paths, and line-ending-independent artifact rebuilding. This is the
Ubuntu runner result, not a local Windows emulation.

## Local CodePipeline artifact chain and B03–B07 acceptance

Local-only checks completed:

- Existing CodePipeline/buildspec artifact-edge and B03–B07 contract plus
  acceptance/preflight/backup/delta/restore/reconcile/cleanup/release tests:
  **84 passed**.
- `terraform fmt -check -recursive upgrade/pipeline`: PASS.
- In `upgrade/pipeline`, `terraform init -backend=false -input=false
  -lockfile=readonly` and `terraform validate`: PASS.

These are source/configuration checks only. No AWS CodePipeline was started and
no Terraform plan/apply was run. The separately authorized read-only AWS
preflight findings are recorded below.

## DEV2 execution approval package — owner action required

This document prepares a specific approval review; it is **not** an approval or
authorization. Before any live DEV2 plan or execution, the approving resource
owner and operator must attach current, independently verified values/evidence
to the change record for every item below:

1. **Target identity:** explicit AWS account ID, region, named profile/role,
   target name and intended operation. Confirm DEV2 is the target and that OLD
   is not being relabeled or reused.
2. **State/backend:** exact workspace, backend bucket, state key, lock table,
   current state lineage/serial and a fresh protected-resource/state baseline.
   Historical values are not current authorization evidence.
3. **Source/artifacts:** approved RIS commit, Mays commit
   `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`, generated manifest and ZIP digest
   above, reviewed saved-plan digest, and independent plan approval. A new plan
   must be generated and reviewed in the verified target context.
4. **Identity boundary:** independently verified external Cognito pool ARN,
   issuer, human client and M2M client references; confirm no user creation,
   pool/client/domain replacement, or identity re-pointing is included.
5. **Operational/legal evidence:** owner disposition of the historical
   Dec-6 DEV2 delete events; legal/privacy basis, retention and transfer
   decisions; backup/PITR/restore evidence; deletion/erasure and consent gates;
   source fence/drain; rollback window, live test window, responsible operator,
   and separate cleanup approval/evidence.
6. **Pipeline operation:** explicit authorization for the exact B03–B07 stages
   and execution mode, with stage-specific approvals retained. B05 write
   release and B07 cleanup remain independently gated; local PASS does not
   enable them.

The existing reconciliation report records DEV2 as historically uninstalled
(lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial 88, zero resources) and
`ris-dev-old` as a separate populated installation (lineage
`f8d2714f-ff09-433d-1f87-0074d2c735d4`, serial 12, 261 managed instances), based
on a read-only inventory dated 2026-12-07. It also records unresolved owner
disposition for historical delete events and no live-test window. These are
historical facts to reverify, not values to feed to a live command. The source
report is `docs/reports/RIS-UPGRADE-ORCHESTRA-C-01-RELEASE-MATRIX.md`.

**Live boundary:** the approved read-only identity/state/resource checks are
complete. Stop before Terraform plan, `start-pipeline`, role assumption for a
plan, restore, activation, B05 write release, or B07 cleanup. These require the
remaining owner/operator inputs and separate operation-specific approval; no
such approval is inferred here.

## CodePipeline Terraform deployment preflight (local only)

The reviewed configuration is `upgrade/pipeline/` (pipeline name default
`ris-upgrade-b01`, region default `eu-central-1`). It defines a CodePipeline,
CodeBuild projects/build roles, CloudWatch log groups, an artifact S3 bucket,
an optional backup S3 bucket, and a KMS key. Both buckets are versioned and
public-access-blocked; artifact and backup transport policies deny insecure
HTTP. CodeBuild uses Linux `aws/codebuild/standard:7.0`, medium compute for
the upgrade routines and small compute for preflight/backup. Log retention is
14 days for preflight/backup and 30 days for upgrade projects. Conditional
resources/stages include backup (off by default), restore (off), B05 delta and
V2 write release (off), and B07 OLD cleanup (off). The Terraform-created
artifact/backup buckets and KMS key are persistent billable resources; no
monthly estimate is supportable until account/region, run frequency and data
retention/volume are owner-specified. Owner must attach a pricing estimate for
S3 storage/requests, KMS requests/key, CodePipeline executions, CodeBuild
minutes by compute type, and CloudWatch ingestion/storage before deployment.

Source/provider review: the source action uses an existing CodeConnections
ARN and `CodeStarSourceConnection`, configured repository and branch, with
`DetectChanges=false`; it does not pin the action to a commit itself. The
default branch is `integration/ris-upgrade-candidate-01`, so the plan package
must prove the resolved source is exactly RIS
`82cfee9987293fe33aa596ddc31cae26f2b6d095`, and the candidate build must
independently enforce Mays
`6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4` from the checked-in config/pin.
No pin was changed. Do not start an execution from a moving branch until the
owner approves the exact source revision and the run's source-resolution
evidence. The code defines manual approvals at saved plan, restore, delta,
final reconciliation, partner switch/acceptance, V2 write release and OLD
cleanup boundaries; these do not substitute for external owner/legal gates.

Exact next-plan approval package: before a deployment Terraform plan, attach
the approving owner/operator and change ID; verified deployment account and
region/profile; repository/connection ARN and connection status; approved
source revision; all non-secret Terraform input values and enabled-stage
booleans; deployment state backend/workspace and protected-resource baseline;
Terraform version/provider lock selections; and the planned resource/change
summary. Require a saved plan plus SHA-256, plan JSON/resource actions, state
lineage/serial, independent reviewer and explicit approval for that exact
digest. Include the cost estimate above, a bounded test window with start/end
and named operator, rollback/stop criteria, and named cleanup owner with
retention/deletion dates for pipeline, buckets, KMS key and logs. Until these
inputs and approvals are recorded, deployment resources, costs, test window
and cleanup date remain **TBD by owner**; AWS read-only discovery is complete,
but no Terraform plan or deployment operation is authorized.

## Approved AWS read-only preflight — 2026-12-08

The operator approved AWS read-only preflight against the existing context.
All AWS calls used CLI profile `default` in `eu-central-1`; `aws configure
list-profiles` returned only `default`. STS resolved to account
`262370457690`, ARN `arn:aws:iam::262370457690:user/devnemo`; `aws configure
list` reports credentials from the shared credentials file and this session
did not assume a role. AWS CLI is `2.38.5`. This is the verified live context,
not an authorization to use another account/profile or to provision resources.

### Backend and state observations

| Installation/state copy | Bucket / region / object key | Current state metadata | Lock table |
|---|---|---|---|
| RIS-DEV-OLD canonical | `ris-dev-old-tf-state-dev` / `eu-central-1` / `env:/ris-dev-old/dev/terraform.tfstate` | lineage `f8d2714f-ff09-433d-1f87-0074d2c735d4`, serial 12, Terraform 1.17.0, 883,910 bytes, modified 2026-12-07 07:37:36Z | `ris-dev-old-tf-lock`, ACTIVE, PAY_PER_REQUEST, `LockID` HASH key |
| RIS-DEV2 current target | `ris-dev2-tf-state-dev` / `eu-central-1` / `env:/ris-dev2/dev/terraform.tfstate` | lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial 88, Terraform 1.17.0, zero resources, 8,708 bytes, modified 2026-12-06 08:00:51Z | `ris-dev2-tf-lock`, ACTIVE, PAY_PER_REQUEST, `LockID` HASH key |
| RIS-DEV2 legacy copy in target bucket | `ris-dev2-tf-state-dev` / `eu-central-1` / `env/ris-dev2/dev/terraform.tfstate` | lineage `ac0c40a7-c138-7c4f-da56-81814fafea89`, serial 13, zero resources, 3,088 bytes, modified 2026-10-30 16:39:32Z | Table scan contains its `-md5` digest entry |
| RIS-DEV2 empty copy in OLD bucket | `ris-dev-old-tf-state-dev` / `eu-central-1` / `env:/ris-dev2/dev/terraform.tfstate` | lineage `7a59e178-e81d-142d-c7ee-2a938ed8926f`, serial 1, zero resources, 181 bytes | OLD lock table contains its `-md5` digest entry |

Both canonical state buckets report versioning enabled, SSE-S3 (`AES256`), and
all four S3 Block Public Access controls enabled. The two lock-table scans
returned only `-md5` checksum rows, no active Terraform lock row. The three
distinct empty DEV2 state copies have different lineages/serials. The current
target copy is the `env:/...` object in `ris-dev2-tf-state-dev` per the latest
reconciliation, but the duplicate copies remain a state-ownership/recovery
gate: do not initialize, migrate, recover, or plan against any copy until the
owner confirms the canonical state and its protection policy. The legacy
`mays-ris-tf-state-dev` bucket returned S3 403 and `mays-ris-tf-lock` is absent
in the verified account; neither is an eligible substitute.

### Roles, pipeline prerequisites and source pins

- The active CLI principal is the IAM user above, not an assumed deployment
  role. The existing `ris-dev-old-dev-agent` role is Lambda-trusted runtime
  identity, not a deployment role. No `ris-dev2`, `ris-upgrade`, pipeline, or
  deploy role was returned by the scoped IAM role listing; no owner-provided
  target execution-role ARN was present in local inputs.
- `eu-central-1` has no CodeConnections connections, no CodePipeline pipelines,
  and no CodeBuild project with the `ris-upgrade-b01` prefix. SSM parameter
  metadata search for RIS/upgrade names returned no target config parameter.
  Thus connection status/ARN, repository owner/name, target SecureString/KMS
  reference and target role/trust are **not provisioned or verified**.
- The pipeline Terraform requires a pre-existing CodeConnections ARN and
  explicit target role/account/backend inputs. No `backend.tf` is present in
  `upgrade/pipeline`; the directory also has no local state file. The
  deployment-plan backend/workspace is therefore unspecified and must be
  owner-approved separately from DEV2's application state.
- The local source action tracks a branch (default
  `integration/ris-upgrade-candidate-01`) with change detection disabled; it
  does not itself pin RIS to `82cfee9…`. CodeBuild records the resolved source
  revision in artifacts/manifests, but the reviewed buildspecs contain no
  comparison that fails the build when that value differs from the approved
  RIS SHA. More importantly,
  `upgrade/config.json` and `buildspec-candidate.yml` still validate the
  integrated Mays pin `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` and identify
  `452993a…` as an older blocked optional candidate. They do not execute the
  Ubuntu-approved Mays candidate `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`.
  No pin was changed. The current pipeline candidate job is not an exact-candidate
  acceptance path for this approval record; resolve through a separately
  authorized source/config change before proposing deployment or execution.

### Protected resources and Cognito identity

The live OLD state has the recorded lineage/serial above and contains the
protected Cognito addresses; live read-only Cognito discovery found:

| Pool | User-pool ID | Client references | Read-only observations |
|---|---|---|---|
| `ris-dev-old-dev-users` (OLD managed pool) | `eu-central-1_VPpZNBApa` | Human `3fgggt52dtiutdh77j3qcr5g6t`; M2M `264974bgssvn6vk07bn9h50mga` | Prefix domain `ris-dev-old-dev` is ACTIVE; deletion protection INACTIVE; human flow reports password/refresh; M2M flow is `client_credentials`, scope `ris-api/m2m:execute` |
| `ris-dev-old-mays-orders-users` (separate Orders boundary) | `eu-central-1_39shWcyWa` | `vaub1554miasd9drmt6qped3r` | Separate pool; deletion protection INACTIVE |
| `ris-agent-dev-users` (separate existing pool) | `eu-central-1_zgJ4lWjhL` | Human `44cbpj9srurke2gh5gajutdhg4`; M2M `4jmgkmf8cqre7fv1ta8o5unv77` | Separate pool; deletion protection INACTIVE |

No `ris-dev2` pool appeared in the region. The live pools are observations, not
proof of which one the owner intends as DEV2's external Identity reference; the
owner-configured DEV2 pool ARN/issuer/human/M2M client IDs and approval evidence
remain absent. No users were enumerated. Existing OLD/Orders/agent Identity,
domains and clients are protected: no plan may create, update, replace, repoint
or delete them under this preflight authorization. Deletion protection being
INACTIVE is not permission to change or delete a pool.

Additional protected-infrastructure inventory (read-only): CloudFront returned
one enabled distribution `EVCWG1XM0O797` (`d1da5zu4o157e6.cloudfront.net`, no
aliases); Route 53 returned zero hosted zones; ACM returned zero certificates
in `eu-central-1` and `us-east-1`. The OLD state has no CloudFront, Route 53 or
ACM resource address. Treat the live distribution as shared/protected and
require a plan proving no action against it; the empty DNS/certificate listings
do not establish ownership or rule out resources in other accounts/regions.

### Resources, cost and next-plan gate

The Terraform source defines one CodePipeline, 17 always-declared routine
CodeBuild projects plus preflight (18 total), and an optional backup CodeBuild
project; two S3 buckets (artifact and backup) are declared, versioned and
public-access-blocked; one customer-managed KMS key; and CloudWatch log groups
with 14-day preflight/backup and 30-day routine retention. Optional backup,
restore, B05 delta/write-release and B07 cleanup flags default off, but the
base pipeline still has a manual saved-plan approval followed by Apply. No such
resources exist live under this prefix in the verified region.

Cost Explorer for the completed month 2026-11 (account-wide, not project-tagged)
returned AWS KMS `$0.00` and AmazonCloudWatch `$3.7225926104`; it returned no
CodeBuild/CodePipeline/S3 rows in the selected result set. This is not a
resource allocation or pipeline forecast. For a future deployment the known
fixed list-price components are one KMS key at `$1/month` and, because
`aws_codepipeline` omits `pipeline_type` (default V1), up to `$1/month` for an
active pipeline after its first 30 days (one active V1 pipeline per account is
covered by AWS Free Tier). CodeBuild projects have no idle compute charge;
builds charge per rounded-up on-demand minute, with 1 small preflight and 6
medium routine builds in the default B03 execution. Actual build durations,
S3 object/storage/request volume, KMS request volume and CloudWatch log volume
are unknown, so a defensible total/month or per-run total cannot be stated yet.
At this preflight baseline the Terraform created a new CMK, conflicting with
the no-additional-CMK direction. The G01 local unexecuted changes below remove
that key and use SSE-S3/service-managed artifact encryption. Cost sources: [CodePipeline
pricing](https://aws.amazon.com/codepipeline/pricing/), [CodeBuild
pricing](https://aws.amazon.com/codebuild/pricing/), [KMS
pricing](https://aws.amazon.com/kms/pricing/), [S3
pricing](https://aws.amazon.com/s3/pricing/), [CloudWatch
pricing](https://aws.amazon.com/cloudwatch/pricing/).

The exact next-plan approval remains **NOT READY FOR EXECUTION** until the
owner supplies: pipeline deployment account/role and explicit deployment
backend/workspace; accepted canonical DEV2 state copy and duplicate-copy
disposition; source/repository/connection and exact candidate-build resolution;
target execution role and SSM/KMS references; verified external Identity
references; owner confirmation of the no-CMK encryption behavior; resource-level plan boundary; cost inputs/run frequency; named
test window/operator and rollback; and cleanup owner/date. Then, and only after
a separate authorization for a Terraform plan, generate a saved plan and
present its SHA-256, full action summary, workspace/state lineage+serial,
account/region, source pins, reviewer and independent exact-digest approval.
Existing unresolved owner/legal gates—including Dec-6 deletion-event
disposition, legal basis, retention, third-party transfer, full erasure,
backup/PITR/restore reconciliation, source fence/drain, live-test window and
cleanup ownership—remain open. No plan, pipeline run, mutation, pin promotion,
destroy or Main merge was performed.

## RIS-AWS-CODEPIPELINE-DEPLOYMENT-READINESS-03 — local implementation

Baseline `bb0f2ecb9603dea763a8fcb634703c6c133d972e`; local code changes are
prepared without AWS access. The pipeline provenance contract now pins the
approved RIS source SHA `82cfee9987293fe33aa596ddc31cae26f2b6d095`, runs the
existing `UPGRADE_GATE` against QA-only Mays key
`upgrade_candidate_remediated_v5` / SHA
`6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`, and verifies the generated module
against all 47 file hashes plus aggregate ZIP/manifest/tree hashes in the
existing Ubuntu evidence lock. Candidate evidence is marked QA-only and
explicitly `runtime_pin_promoted: false`; the deployment package separately
checks and continues to build from integrated runtime pin
`db4f9e79980443de1cd3d5b688a33c0cf0eb771f`. A missing/short/mismatched source
SHA, config handoff, candidate report, version key or any artifact hash fails
closed before packaging. The RIS source guard is deliberately the previously
approved `82cfee9…`; the resulting new local source commit will not itself equal
that SHA, so the owner must explicitly approve the exact deployment source
revision before any future pipeline source run. Do not weaken the guard to the
moving branch head without that approval.

The pipeline/backup buckets use S3 SSE-S3 (`AES256`), public-access blocks,
versioning and TLS-only bucket policy. The pipeline artifact-store-specific KMS
key, all grants to it, and backup SSE-KMS upload directives are removed. The
CodePipeline artifact-store encryption key is omitted so CodePipeline uses its
service-managed default encryption; S3 SSE-S3 is retained for bucket default
and backup objects. Existing owner-provided KMS references remain only for
reading encrypted input snapshots and the SSM SecureString target config; no
key is created. The B03–B07 stage guards/order and default-off optional stages
are unchanged.

### G02: minimal deployment inventory and proposed isolated backend

Required for the currently configured B03 workflow: one existing, authorized
GitHub CodeConnections connection; one CodePipeline (V1, default because
`pipeline_type` is omitted); artifact S3 bucket; pipeline service role; one
preflight CodeBuild project/role; 17 named routine CodeBuild projects using
shared build/deploy roles; associated CloudWatch log groups; and owner-supplied
target role/config parameters only when Plan/deployment stages are enabled.
The current Terraform also declares a backup bucket/role/log group and
cleanup/backup projects even when their stages are disabled (the optional
backup CodeBuild project itself is count-gated). These are existing
configuration—not new architecture—and should be reviewed as overprovisioned
for a candidate-only run before a deployment plan. CodeConnections, target
execution role, target SSM SecureString/KMS key and an independent pipeline
Terraform state backend do not exist in verified live inventory; Terraform
provisioning is not authorized by this task.

Backend proposal (owner approval required): a dedicated pipeline-state bucket
in the pipeline deployment account/region, never either DEV2 bucket and never
the populated OLD state bucket; bucket name convention
`ris-upgrade-b01-tfstate-<12-digit-account>-<region>` after checking global
uniqueness; key `pipeline/terraform.tfstate`; default workspace only; region
equal to the pipeline region; versioning, SSE-S3, Block Public Access, TLS-only
policy; S3 native lockfile enabled (`use_lockfile = true`, supported by the
repository's Terraform 1.17.0); no DEV2 lock table. `upgrade/pipeline/backend.tf`
declares only `backend "s3" {}` to require operator-supplied backend config;
before `terraform init`, the owner must provide the exact bucket/account,
region and key through a protected local backend config. This is separate from
application target state and makes no live-state choice or copy.

### DEV2 state-copy recommendation (no state operations)

The three DEV2 copies are: target bucket key `env:/ris-dev2/dev/terraform.tfstate`
(lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial 88, 8,708 bytes);
legacy key in that same bucket `env/ris-dev2/dev/terraform.tfstate` (lineage
`ac0c40a7-c138-7c4f-da56-81814fafea89`, serial 13, 3,088 bytes); and the OLD
bucket key `env:/ris-dev2/dev/terraform.tfstate` (lineage
`7a59e178-e81d-142d-c7ee-2a938ed8926f`, serial 1, 181 bytes). All three have
zero resources. Recommend the `a0bd…` target-bucket `env:/` state as the
provisional canonical DEV2 copy because it is the current workspace-scoped key
in the dedicated target bucket and matches the latest handoff; reject the
other two as noncanonical historical/stray copies, not as candidates for
recovery. This is a reasoned recommendation, **not an authoritative owner
decision**. Before any plan, owner must confirm it against state lineage/serial
history and explicitly classify the other object versions/copies for retention
or quarantine. No state was changed, copied, locked, initialized, migrated or
deleted.

### One-run and sparse-operation cost model

Planning estimate only; region `eu-central-1`, USD, Linux on-demand CodeBuild
EC2, round-up to the next build minute; CodeBuild rate assumptions use AWS's
published example rates `$0.005/build.general1.small-minute` and
`$0.01/build.general1.medium-minute`. One controlled base run (candidate QA,
build, validate, plan, reviewed apply, verify; not an authorization to execute)
assumes preflight 3 min small, candidate 45 min medium, build 8, validate 5,
plan 10, apply 8, verify 5 medium: 3×$0.005 + 81×$0.01 = **$0.825 CodeBuild**.
Four similarly sparse runs/month: **$3.30 CodeBuild**. CodePipeline is V1;
AWS prices one active pipeline at `$1/month` after its first 30 days and offers
one free active V1 pipeline/account/month. Therefore this model adds `$0` if
the account's free active pipeline allowance is unused, otherwise `$1`;
four runs estimated `$3.30–$4.30/month` before artifacts/logs. CodeBuild's 100
monthly small-build-minute free tier may reduce only the three-minute small
preflight; no medium-minute waiver is assumed. The estimate excludes S3 object
storage/requests, CloudWatch ingestion/storage, data transfer, taxes, optional
backup jobs and existing snapshot/SSM KMS request costs. At these example
volumes, S3/CloudWatch totals need actual artifact/log sizes; these are not in
evidence. Candidate/build durations are assumptions, not measured durations;
replace them with owner-approved run frequency and observed timings before
budget approval. No additional CMK monthly charge is included.

Pricing references: [CodeBuild](https://aws.amazon.com/codebuild/pricing/)
(per-minute, rounded-up; 100 small minutes/month free);
[CodePipeline](https://aws.amazon.com/codepipeline/pricing/)
(V1 `$1` active/month after 30 days; one active V1 free);
[S3](https://aws.amazon.com/s3/pricing/) (usage-based storage/requests);
[CloudWatch](https://aws.amazon.com/cloudwatch/pricing/) (usage-based logs).

### Local validation and final stop

Focused provenance/pipeline-contract/preflight tests: **14 passed**. Pipeline
Terraform `fmt -check`, `init -backend=false` and `validate`: **PASS**. The four
active buildspec YAML documents and upgrade config JSON parse successfully;
`git diff --check`: **PASS**. No AWS operation, Terraform plan/apply, pipeline
execution, Mays candidate end-to-end build in CodeBuild, test pin promotion,
state manipulation, Cognito change, Destroy or Main merge was performed. The
next permitted step is an owner decision package only; this commit does not
grant deployment authorization.

## RIS-CODEPIPELINE-FINALIZATION-01 — continuation status

On requested base `e8595c063040116e592b7aee7274ee2eaa281091`, local changes now
make the CodePipeline resource explicitly `V1`, disable source push detection,
and set `SUPERSEDED` execution semantics. Per-project CodeBuild concurrency is
1. `approved_source_commit` is a required full SHA Terraform input; no SHA is
hard-coded in the three source-guard buildspecs. The operator must supply the
same exact `RISSource` revision override (`sourceRevisions`) when starting a
run; every preflight/candidate/build guard compares CodeBuild's resolved SHA
against the external input and fails closed. This is not an automatic pinning
mechanism: without the external run override, the build guard prevents progress
but does not guarantee that the approved commit was fetched. Provider-action,
repository and branch conditions now scope CodeConnections access; the
service-role trust documents are account/resource-conditioned. Optional backup
resources and cleanup/restore/B05 CodeBuild projects are count-gated. Buildspec
files are embedded from Terraform module files rather than looked up as paths
inside an artifact.

The B04 `restore_result` is consumed and validated by B05 Delta and Reconcile,
copied through Reconcile output, and verified by Acceptance without exceeding
the V1 five-input-artifact action limit. It is intentionally not an input to
RestorePreflight, which runs before RestoreIdentity produces it. No execution
assumes a successful restore unless the exact output artifact says
`RESTORE_STAGING_IMPORT_COMPLETE`, `STAGING_ONLY_NO_SWITCH`, and
`identity_mutation=NONE`.

Owner-facing infrastructure proposal remains: existing authorized GitHub
connection scoped to the named repository/branch; one V1 pipeline; one private,
versioned SSE-S3 artifact bucket (TLS-only and public access blocked); minimal
service roles; required CodeBuild projects only for enabled stages; isolated
pipeline backend `pipeline/terraform.tfstate`; existing owner-approved target
execution role and SSM parameter/KMS key. No CMK is created. The provisional
DEV2 state is still the target-bucket `env:/` copy lineage
`a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial 88; owner confirmation and
classification/protection of the other copies remain required. Cognito remains
external and unchanged. Pipeline infrastructure approval and any later data
migration approval are separate. Privacy/legal decisions remain open.

The earlier pricing model is corrected as follows: CodeBuild Free Tier includes
100 monthly `general1.small` minutes, not merely a reduction of the three-minute
preflight estimate. A base run uses 3 small minutes and 81 medium minutes and
costs `$0.825` at the cited example rates before Free Tier; if the allowance is
available, up to 3 small minutes are waived. One V1 pipeline/account/month is
free; otherwise `$1/month` after the initial 30-day period. Four sparse base
runs estimate `$3.30/month` before artifacts/logs, or `$4.30` with a paid active
pipeline, less applicable remaining small-minute allowance. These remain
assumption-based estimates; durations, Free Tier remaining balance, artifacts,
and logs require owner inputs.

Local verification on the uncommitted changes: full Python suite **3,403
passed, 145 skipped, 455 subtests passed**; focused pipeline/provenance/preflight
suite **14 passed**; Terraform `fmt`, `init -backend=false`, and `validate`
passed; `git diff --check` passed. No AWS operation, Terraform plan/apply,
pipeline run, pin promotion, state change, Destroy or Main merge was performed.
Independent review found and prompted correction of restore-artifact ordering
and the V1 action input limit. Remaining gating issue: the exact post-commit
source SHA cannot be stated until the changes are committed, and the owner must
provide the matching `approved_source_commit` value and ensure the exact source
revision override is used. This working tree has not yet been committed or
pushed; infrastructure-plan approval package is not yet a final approval.

## RIS-CODEPIPELINE-INFRASTRUCTURE-PLAN-READINESS-02

AWS execution-mode documentation confirms `SUPERSEDED` is valid for V1 (V2 is
required for QUEUED/PARALLEL); retain explicit `pipeline_type = "V1"` and
`execution_mode = "SUPERSEDED"`.
Reference: <https://docs.aws.amazon.com/codepipeline/latest/userguide/execution-modes.html>.
`DetectChanges=false` prevents automatic source push detection, and CodeBuild
projects have `concurrent_build_limit=1`; SUPERSEDED prevents old and new
pipeline executions from independently proceeding.

**Creation-run guard:** CodePipeline may start an execution when first created.
An `ExecutionAuthorization` manual approval is inserted immediately after
Source, before Preflight or any build/plan/deployment stage. Its prompt requires
checking the execution's resolved RISSource commit against the externally
approved SHA and rejects unexpected create-time runs. This authorizes only the
read-only/plan workflow; exact saved-plan approval still gates Apply. Source
mismatch also fails closed in CodeBuild. No assumption that creation never
launches an execution is needed.

### Owner decision sheet — exact outstanding values

Suggested defaults from prior evidence: pipeline region `eu-central-1`, name
`ris-upgrade-b01`, source branch `integration/ris-upgrade-candidate-01`, V1 /
SUPERSEDED, source push detection off, CodeBuild concurrency 1, no new CMK, and
SSE-S3 artifact bucket. These are proposals, not inferred account settings.
The source revision to approve externally is
`3199accc99d97c73e94b94d6bee1db57c8774003`; pass it as
`approved_source_commit` in protected tfvars and as the exact `RISSource`
revision override on any run. Do not edit the source to embed its own SHA.

Owner must supply/approve:

* AWS account/profile authorized for pipeline infrastructure; confirm region;
  GitHub owner/repository; existing CodeConnections ARN and provider
  authorization. New connections may require Console OAuth completion.
* Pipeline state bucket exact name/account/region; proposal
  `ris-upgrade-b01-tfstate-<account-id>-eu-central-1`; key
  `pipeline/terraform.tfstate`; S3 lockfile enabled; versioning, SSE-S3, Block
  Public Access and TLS-only policy. This is separate from target DEV2 state.
* Existing target account ID, target CodeBuild assume-role ARN with trust
  scoped to pipeline CodeBuild roles, target SSM SecureString parameter name,
  and existing KMS key ARN. Target backend bucket/region/DynamoDB lock-table/key
  values remain distinct from the pipeline backend. Target-state choice remains
  owner confirmation: provisionally retain only canonical target-bucket key
  `env:/ris-dev2/dev/terraform.tfstate`, lineage
  `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial 88; classify/protect the other
  two recorded copies without changing them.
* Confirm Identity remains `external`, `manage_cognito` and `create_users`
  remain false, and supply owner-approved target-config values for
  `external_cognito_user_pool_id`, `external_cognito_account_id`,
  `external_cognito_user_pool_arn`, `external_cognito_issuer`,
  `external_cognito_human_client_id`, `external_cognito_m2m_client_id`,
  `identity_reference_approval_id`, and `backend_reference_approval_id`.
  Actual current values were not rediscovered and must be confirmed by their
  owner. No Cognito resource is created, modified, detached, or repointed.
* Named plan operator/reviewer, authorized infrastructure-only plan window,
  exact artifact/log retention approval, and separate future migration
  approval. Open privacy/legal decisions remain unchanged and block future data
  migration.

Prepared plan command (not run; requires separate explicit plan authorization):

```powershell
terraform -chdir=upgrade/pipeline plan -input=false `
  -var-file="owner-approved.auto.tfvars" `
  -out="pipeline-infrastructure.tfplan"
```

First initialize only the separately approved pipeline backend using confirmed
values, e.g. `terraform -chdir=upgrade/pipeline init -input=false
-backend-config="bucket=<OWNER_PIPELINE_STATE_BUCKET>"
-backend-config="key=pipeline/terraform.tfstate"
-backend-config="region=eu-central-1" -backend-config="use_lockfile=true"`.
The protected tfvars must provide every required active input in
`upgrade/pipeline/variables.tf`; snapshot/restore/delta-only fields are optional
when their stages default off and must be complete when enabled. Do not invent
values or enable those stages to satisfy validation. Expected scope is pipeline
bucket/security settings, service roles/policies/log groups, preflight and
default-enabled routine CodeBuild projects, CodePipeline V1, and its initial
manual gate; optional backup/restore/B05/B07 resources remain absent by
default. Pipeline infrastructure deployment requires its own separate approval
and does not authorize later data migration.

## RIS-CODEPIPELINE-BOOTSTRAP-READY-01 — final local fix

At source checkpoint `3199accc99d97c73e94b94d6bee1db57c8774003`, backup,
restore and delta inputs default to empty only while their stages are disabled;
enabling a stage requires validated bucket/key/hash/KMS/API/evidence values.
Deploy-role S3 read grants for those snapshot objects are conditional on the
corresponding stage, so disabled inputs create no placeholder data permissions.
`state_key` is constrained to exactly `dev/terraform.tfstate`; fixed project
`ris-dev2` plus installer workspace prefix `env:` resolves only to
`env:/ris-dev2/dev/terraform.tfstate`.

SSM remains an owner-provided SecureString parameter and an existing owner-key
ARN. The role gets `kms:Decrypt` only on that supplied ARN; pipeline artifact
storage uses SSE-S3. No KMS key resource or additional CMK is declared.
`ExecutionAuthorization` remains immediately after Source, before all runtime
actions; the existing plan approval remains before Apply.

Focused contract/provenance tests: **15 passed**. Pipeline Terraform initialized
with `-backend=false` and validated successfully; no backend configuration,
AWS request, plan, apply or pipeline execution was performed. Exact source
checkpoint, commands and linked historical UPGRADE_GATE candidate evidence are
recorded in
`docs/reports/evidence/RIS-CODEPIPELINE-BOOTSTRAP-READY-01/source-checkpoint.json`.
The linked UPGRADE_GATE evidence remains historical (RIS `82cfee9…`, Mays
candidate `6a52bb3…`) and is not represented as a new candidate run at this
pipeline source SHA. The Mays candidate remains QA-only; active runtime pin
remains `db4f9e7…`.

## RIS-CODEPIPELINE-OWNER-CONFIGURATION-01 — evidence-derived proposals

This addendum reuses only `RIS-AWS-CODEPIPELINE-PREFLIGHT-02` (read-only,
observed 2026-12-08) and committed local QA evidence. No AWS discovery or
credential check was repeated. Current repository checkpoint remains
`07ff35604bc7309ea1fd9ad63855dff79fbc3acb` on
`integration/ris-upgrade-candidate-01`.

### Known values and source checkpoint

| Setting | Evidence-derived proposal | Status |
|---|---|---|
| AWS account for pipeline provisioning | `262370457690` | Read-only preflight caller account; owner confirms authorized account/profile before any operation |
| Region/profile | `eu-central-1` / `default` | Read-only preflight caller context; profile is IAM user `devnemo`, not assumed role; owner confirms it is still the authorized context |
| Git remote/repository | `maynowak/Mays-Recruiting-Intelligence-System` | Local `origin` URL |
| RIS source branch | `integration/ris-upgrade-candidate-01` | Existing configured branch |
| Pipeline name | `ris-upgrade-b01` | Existing Terraform default |
| Pipeline semantics | V1, `SUPERSEDED`; push detection off; CodeBuild concurrency 1 | Committed configuration and AWS V1 documentation |
| Pipeline-state key/lock | `pipeline/terraform.tfstate`; S3 native lockfile | Isolated backend proposal; no DynamoDB table |
| DEV2 target backend | bucket `ris-dev2-tf-state-dev`, region `eu-central-1`, lock table `ris-dev2-tf-lock`, `state_key=dev/terraform.tfstate` | Read-only evidence; resolves workspace key `env:/ris-dev2/dev/terraform.tfstate` |
| Provisional canonical DEV2 copy | lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial `88` | Owner must affirm; do not modify either duplicate copy |

**Executable source checkpoint for CodePipeline:**
`3199accc99d97c73e94b94d6bee1db57c8774003`. It contains the final optional
input/IAM contract atop the initial-execution manual gate. The focused pipeline
contract/provenance tests report `15 passed`, and the pipeline Terraform passed
`init -backend=false` and `validate`. Supply this full SHA externally as
`approved_source_commit`, and use the exact same SHA for `RISSource` revision
override. Do not edit the repository to embed that source SHA.

The associated QA evidence `docs/reports/evidence/RIS-UPGRADE-LINUX-FINAL-ACCEPTANCE-01/`
is a different but linked layer: `UPGRADE_GATE-results.json` records RIS
workflow commit `82cfee9987293fe33aa596ddc31cae26f2b6d095`, QA-only Mays
candidate `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`, and verified provenance;
`runner.json` says the Mays checkout was clean. RIS native reported PASS (3,410
passed, 134 skipped, 455 subtests); Mays Lambda reported PASS (577 passed);
the remaining profile groups and their statuses are recorded in that JSON.
`module-hashes.json` locks 47 generated-module files and aggregate artifact
hashes; `bundle-reproducibility.json` records reproducible bundles. Candidate
remains QA-only; active integrated Mays pin remains
`db4f9e79980443de1cd3d5b688a33c0cf0eb771f`. This evidence does not authorize
pin promotion or a pipeline execution.

### Only unresolved owner values

* **Pipeline backend bucket:** propose
  `ris-upgrade-b01-tfstate-262370457690-eu-central-1` in `eu-central-1`, key
  `pipeline/terraform.tfstate`, S3 lockfile, versioning, SSE-S3, Block Public
  Access and TLS-only policy. Global bucket-name availability was not checked;
  owner must confirm name availability and account ownership. The bucket is
  not one of the DEV2/OLD state buckets.
* **CodeConnection:** read-only evidence found none in `eu-central-1`. Proposal:
  create GitHub connection `ris-upgrade-b01-github` for exactly
  `maynowak/Mays-Recruiting-Intelligence-System`, then complete the required
  GitHub OAuth/installation in AWS Console. ARN/UUID is generated by AWS and
  cannot be proposed as a literal beforehand; owner supplies the returned ARN.
* **Target deployment role:** no matching role was returned. Proposal role name
  `ris-dev2-upgrade-execution`, ARN
  `arn:aws:iam::<OWNER_CONFIRMED_TARGET_ACCOUNT>:role/ris-dev2-upgrade-execution`.
  Owner confirms target account (do not assume it equals the observed caller
  account), creates least-privilege permissions for the approved DEV2 Terraform
  scope, and trusts only pipeline role
  `arn:aws:iam::262370457690:role/ris-upgrade-b01-upgrade-deploy`. Pipeline,
  preflight/build/deploy roles themselves are created by the reviewed
  Terraform infrastructure plan.
* **SSM target configuration:** no matching parameter metadata was found.
  Proposed name `/ris/dev2/upgrade/pipeline/target-config`, type SecureString,
  encrypted with the already-existing owner-designated key (no new CMK). The
  actual KMS key ARN and secret Terraform/config values must come from the
  target owner; do not put secret contents in CLI history or this report.
* **Identity:** read-only evidence lists `ris-agent-dev-users` pool
  `eu-central-1_zgJ4lWjhL`, human client
  `44cbpj9srurke2gh5gajutdhg4`, and M2M client
  `4jmgkmf8cqre7fv1ta8o5unv77`; evidence explicitly marks its target reference
  unconfirmed. Proposal is to use these as the existing external DEV2 Identity
  reference only if its owner confirms. If same account `262370457690` is
  confirmed, derived ARN/issuer would be
  `arn:aws:cognito-idp:eu-central-1:262370457690:userpool/eu-central-1_zgJ4lWjhL`
  and `https://cognito-idp.eu-central-1.amazonaws.com/eu-central-1_zgJ4lWjhL`.
  Owner must confirm account, pool ownership, external mode, references and
  provide non-invented `identity_reference_approval_id` and
  `backend_reference_approval_id`. Keep `manage_cognito=false` and
  `create_users=false`. The other listed pools (`ris-dev-old-dev-users` and
  `ris-dev-old-mays-orders-users`) are not proposed as the DEV2 target.
* **Plan authorization:** owner names plan operator/reviewer and approves the
  infrastructure-only plan window. Data migration, writes, pin promotion,
  cleanup and legal/privacy gates remain separate and unapproved.

Snapshot/restore/delta inputs are now empty-defaulted only while their stage is
disabled; complete values and validation are required when enabled. No dummy
ARNs, hashes, buckets or snapshots are used.

### Bootstrap commands prepared, not executed

All commands below are templates for an owner-approved bootstrap window only.
They were not run. They create only the isolated pipeline backend bucket and
the GitHub connection; Terraform's later reviewed plan creates the artifact
bucket, pipeline, build projects and pipeline-owned IAM roles. The target role
and target SSM parameter are separate owner bootstrap items described above.

```powershell
$Profile = 'default'
$Region = 'eu-central-1'
$Account = '262370457690' # from read-only preflight; owner must confirm
$BackendBucket = "ris-upgrade-b01-tfstate-$Account-eu-central-1"

# Only after owner confirms account, global name availability, and backend-bucket creation:
aws s3api create-bucket --profile $Profile --region $Region --bucket $BackendBucket --create-bucket-configuration LocationConstraint=$Region
aws s3api put-public-access-block --profile $Profile --region $Region --bucket $BackendBucket --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
aws s3api put-bucket-versioning --profile $Profile --region $Region --bucket $BackendBucket --versioning-configuration Status=Enabled
aws s3api put-bucket-encryption --profile $Profile --region $Region --bucket $BackendBucket --server-side-encryption-configuration '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'

# After separately approved connection creation; owner must complete GitHub authorization in Console:
aws codeconnections create-connection --profile $Profile --region $Region --connection-name ris-upgrade-b01-github --provider-type GitHub
```

Before backend bucket use, owner must also attach a TLS-only bucket policy and
confirm the Terraform caller can access this exact bucket. No connection ARN,
target-role policy, target config contents, Identity approval IDs, or globally
unique bucket name can be known from the existing evidence; those are the only
remaining concrete owner decisions. After they are resolved, separately
authorized backend initialization would use the bucket above, key
`pipeline/terraform.tfstate`, region `eu-central-1`, and `use_lockfile=true`;
the already-prepared infrastructure plan command remains the one in the
preceding readiness section. Neither initialization nor plan is authorized by
this package.
