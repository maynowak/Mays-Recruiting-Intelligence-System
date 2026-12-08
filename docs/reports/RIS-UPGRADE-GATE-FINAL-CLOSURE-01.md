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
The Terraform also creates a new CMK, conflicting with the existing
no-additional-CMK/no-new-paid-resource direction in the release matrix; owner
must resolve this before the deployment plan. Cost sources: [CodePipeline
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
references; approved resource/cost exception or source-level resolution for
the new CMK; resource-level plan boundary; cost inputs/run frequency; named
test window/operator and rollback; and cleanup owner/date. Then, and only after
a separate authorization for a Terraform plan, generate a saved plan and
present its SHA-256, full action summary, workspace/state lineage+serial,
account/region, source pins, reviewer and independent exact-digest approval.
Existing unresolved owner/legal gates—including Dec-6 deletion-event
disposition, legal basis, retention, third-party transfer, full erasure,
backup/PITR/restore reconciliation, source fence/drain, live-test window and
cleanup ownership—remain open. No plan, pipeline run, mutation, pin promotion,
destroy or Main merge was performed.
