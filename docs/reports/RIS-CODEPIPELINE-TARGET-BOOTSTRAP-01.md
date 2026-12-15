# RIS-CODEPIPELINE-TARGET-BOOTSTRAP-01

**Base:** `26200d6c2c96ca6a623d1015f9b4ff2bb4831d6b`
**Status:** BOOTSTRAP PLAN SAVED FOR APPLY REVIEW — NO APPLY AUTHORIZED

## DID / DONE

- Confirmed the repository is at the requested base and source release remains
  unchanged: bucket `ris-upgrade-b01-source-262370457690-eu-central-1`, key
  `pipeline-source/ris-upgrade-source.zip`, VersionId
  `v0smgrpeYd8N58CxOZgTZfzRm4z.IYcM`, SHA-256
  `5b0404af33acb1281efa3ea4195d6c35f5fc733b75d600a81f70ae426be7b9c0`.
  No new package or upload was made.
- Reviewed the current pipeline role wiring, runtime preflight schema, prior
  sanitized AWS evidence, and current read-only DEV2 role/SSM/KMS/Cognito
  metadata. No secret parameter value or Cognito users were read.
- Prepared a target-role trust policy that avoids depending on the future
  CodeBuild role's principal ID. It is conditional on the owner confirming the
  pipeline account/role identifiers below; it was not installed:
- Added `enable_runtime_target_access` (default `false`) to the pipeline Terraform
  configuration. In bootstrap mode target role/account/backend/SSM/KMS inputs
  are optional and target SSM/KMS/AssumeRole statements are omitted from the
  deploy role. Target-sensitive Buildspecs stop before SSM or STS calls. Optional
  Restore/B05/B07 stages cannot be enabled unless runtime access is explicitly
  enabled. The existing `ExecutionAuthorization` stage is unchanged.
- The target-access KMS statement, when explicitly enabled later, is limited to
  `kms:Decrypt` on the supplied key and exact SSM `PARAMETER_ARN` encryption
  context; no KMS `DescribeKey`, wildcard, or broad target-write permission is
  added.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "TrustOnlyRISUpgradeDeployRole",
      "Effect": "Allow",
      "Principal": {
        "AWS": "arn:aws:iam::262370457690:root"
      },
      "Action": "sts:AssumeRole",
      "Condition": {
        "ArnEquals": {
          "aws:PrincipalArn": "arn:aws:iam::262370457690:role/ris-upgrade-b01-upgrade-deploy"
        }
      }
    }
  ]
}
```

The role ARN comes from `upgrade/pipeline/main.tf`: the existing CodeBuild
deploy role is `${pipeline_name}-upgrade-deploy`, with default pipeline name
`ris-upgrade-b01`. The `aws:PrincipalArn` condition matches the IAM role ARN
used by its assumed session. It avoids putting a not-yet-created role ARN in
`Principal`, which AWS converts to a principal ID. The trust policy must be
installed in the **owner-confirmed target account** on role
`ris-dev2-upgrade-execution`. The principal is the source pipeline account;
the target account is not inferred from that value.

## Target values and unresolved identity

Read-only checks confirmed:

| Input | Observed value | Status |
|---|---|---|
| Candidate DEV2 state bucket | `ris-dev2-tf-state-dev`, `eu-central-1`, versioning enabled | Existing; owner/canonical-state confirmation still required |
| Candidate lock table | `ris-dev2-tf-lock`, ACTIVE, PAY_PER_REQUEST, hash key `LockID` | Existing in account `262370457690` |
| State key suffix | `dev/terraform.tfstate` | Pipeline's accepted value; full workspace key is `env:/ris-dev2/dev/terraform.tfstate` |
| Proposed target role | `ris-dev2-upgrade-execution` | Not found; owner decision proposal only; ARN cannot be finalized until confirmed |
| Proposed SSM parameter | `/ris/dev2/upgrade/pipeline/target-config` | Not found |
| Proposed target account/region | `262370457690` / `eu-central-1` | Owner decision proposal; confirmation required before runtime enablement |
| Existing `alias/aws/ssm` | `arn:aws:kms:eu-central-1:262370457690:key/cd475924-f361-4413-b9b2-9350bc134597`, enabled, symmetric, AWS-managed | Owner decision proposal; compatible candidate for same-account SecureString; no new CMK |
| Existing Cognito candidate | pool `eu-central-1_zgJ4lWjhL`, human client `44cbpj9srurke2gh5gajutdhg4`, M2M client `4jmgkmf8cqre7fv1ta8o5unv77` | **Concrete owner confirmation required** that this is DEV2's external Identity; not accepted as confirmed |

`runtime_preflight.py` requires, at minimum, owner-confirmed
`external_cognito_user_pool_id`, `external_cognito_account_id`, pool ARN, issuer,
human and M2M client IDs, `identity_reference_approval_id`, and
`backend_reference_approval_id`; it also requires `identity_mode=external` and
`owner_verified_identity_reference=true`, with Cognito management/user creation
disabled. The identity evidence currently says
`target_reference_confirmed=false`; the required approval IDs are absent. No
SSM JSON was generated because that would require invented or unconfirmed
values. Backend evidence has multiple historical DEV2 state copies, so the
canonical state and its owner approval must also be explicitly confirmed.

## AWS-managed SSM key access path

The pipeline deploy CodeBuild role fetches the SecureString in the pipeline
account before assuming the target role (`buildspec-plan.yml`). Terraform
constructs the SSM parameter ARN in the pipeline account. Therefore the
AWS-managed `alias/aws/ssm` key is compatible **if** the parameter is a standard
SecureString in that same account and region. AWS documents that Parameter
Store uses `aws/ssm` by default, calls KMS Decrypt for `GetParameter` with
decryption, and supplies encryption context `PARAMETER_ARN`.

When runtime access is explicitly enabled, the deploy-role policy scopes
`ssm:GetParameter` to the exact parameter and grants only `kms:Decrypt` on the
selected key with a `StringEquals` encryption-context condition:

```text
kms:EncryptionContext:PARAMETER_ARN = arn:aws:ssm:eu-central-1:262370457690:parameter/ris/dev2/upgrade/pipeline/target-config
```

The checked-in configuration applies this condition. In bootstrap mode these
three target-access permissions are absent. If the SSM parameter is to live in a different account,
the AWS-managed key is not a cross-account substitute; stop and get a supported
owner-selected access path rather than creating a CMK here.

AWS references:

- [Parameter Store SecureString and KMS](https://docs.aws.amazon.com/systems-manager/latest/userguide/secure-string-parameter-kms-encryption.html)
- [IAM Principal element and role-principal behavior](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html)
- [Global condition keys: `aws:PrincipalArn`](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html#condition-keys-principalarn)

## Least-privilege policy and bootstrap dependency

`ris-dev2-upgrade-execution` is intended to be assumed by the existing
`ris-upgrade-b01-upgrade-deploy` CodeBuild role. The pipeline role's checked-in
inline policy already scopes `sts:AssumeRole` to the supplied
`target_execution_role_arn`; it does not create that target role. The target
role must cover the exact DEV2 backend access (state object and lock table) plus
the AWS actions needed by the Terraform changes. An exact write policy cannot
be derived from the repository's native `.tf` files alone: no approved target
Terraform plan JSON exists, and the task forbids Terraform execution. A broad
`*`/Administrator policy is not proposed.

After a target plan is separately authorized and safely rendered to a
protected, uncommitted plan JSON, derive and review the identity policy from
that plan with IAM Policy Autopilot. `uvx` is not installed in this environment;
tool installation/policy generation was not attempted. The future policy must
be reviewed for exact target resource ARNs and should keep backend access
separate from provider write permissions. The target role must not receive
SSM/KMS permissions merely because the deploy role reads the config; those
calls occur before `AssumeRole`.

### Resources in the existing pipeline Terraform plan

The current `upgrade/pipeline` stack can manage its CodePipeline V1 resource,
CodeBuild projects, pipeline/CodeBuild roles and policies, log groups, and its
own pipeline artifact bucket. It references (does not own) the source bucket
and versioned release object, the separate pipeline Terraform backend, target
state bucket/lock table, target execution role, and SSM parameter. The target
role and SecureString are not resources in the current stack.

Recommended no-cycle order: owner-provision the target role in its confirmed
account using the account-principal plus exact `aws:PrincipalArn` condition
above; then the pipeline Terraform plan can create the CodeBuild deploy role
and its scoped `sts:AssumeRole` permission. A pipeline execution remains
impossible until both sides exist and are approved. The pipeline infrastructure
can be planned in bootstrap mode without any target runtime role, state, SSM, or
KMS value and without target runtime permissions. This does not make the Plan
CodeBuild action operational: it intentionally exits until runtime access is
owner-approved and enabled.

### Plan inputs prepared (not executed)

The exact source pins remain the uploaded artifact's reviewed provenance:

```hcl
approved_source_commit      = "50cd88e292a5fbe5644f9abe4aed80b5db609347"
source_bucket               = "ris-upgrade-b01-source-262370457690-eu-central-1"
source_object_key           = "pipeline-source/ris-upgrade-source.zip"
approved_source_version_id  = "v0smgrpeYd8N58CxOZgTZfzRm4z.IYcM"
source_artifact_sha256      = "5b0404af33acb1281efa3ea4195d6c35f5fc733b75d600a81f70ae426be7b9c0"
aws_region                  = "eu-central-1" # owner proposal
enable_runtime_target_access = false
enable_backup_stage          = false
enable_restore_stage         = false
enable_delta_stage           = false
enable_cleanup_stage         = false
```

After the owner confirms the pipeline account/profile and approves the
pipeline-backend initialization/plan, the local-only sequence is `terraform
-chdir=upgrade/pipeline init -backend=false` for validation or, for the actual
infrastructure plan, initialize the already-confirmed separate pipeline S3
backend (`ris-upgrade-b01-tfstate-262370457690-eu-central-1`, region
`eu-central-1`, key `pipeline/terraform.tfstate`, native S3 lockfile), then run
`terraform -chdir=upgrade/pipeline plan -input=false -var-file=<owner-reviewed-bootstrap.tfvars> -out=<protected-plan-file>`.
This was the prepared sequence at the time of the bootstrap review. The later
authorized execution and its STOP condition are recorded below.

## STOP / next approval boundary

No AWS resource mutation, target-role/SSM change, Terraform apply, pipeline
run, source re-upload, or pin promotion was performed. Pipeline
Terraform/buildspec/tests were changed locally. At this earlier review point,
stop pending owner-provided:

1. target account and canonical DEV2 state/Identity references;
2. identity and backend approval IDs required by runtime preflight;
3. target-role ownership and policy input derived from an authorized target
   plan; and
4. future explicit approval and confirmed values before changing
   `enable_runtime_target_access` to true.

## RIS-CODEPIPELINE-INFRASTRUCTURE-PLAN-01 — execution record (2026-12-09)

**Result: BLOCKED — no Terraform plan artifact exists.** The approved
preconditions were verified before running Terraform:

- Git branch/HEAD: `integration/ris-upgrade-candidate-01` /
  `780b7e2fec38f09d90cbe3b62f5f1c85185b1278`; working tree was clean.
- STS caller under profile `default`: account `262370457690`, IAM user
  `devnemo`; region `eu-central-1`.
- Pipeline backend bucket `ris-upgrade-b01-tfstate-262370457690-eu-central-1`:
  region `eu-central-1`, versioning enabled, SSE-S3 AES256, all four public
  access block settings enabled. The exact prefix
  `pipeline/terraform.tfstate` had no existing object version; the local
  `terraform.tfstate.d/ris-dev2` directory was empty.
- Exact source version `v0smgrpeYd8N58CxOZgTZfzRm4z.IYcM` was read and its
  computed SHA-256 matched
  `5b0404af33acb1281efa3ea4195d6c35f5fc733b75d600a81f70ae426be7b9c0`.
  Length was 59,728,760 bytes and SSE-S3 AES256.

The S3 backend was initialized with `-reconfigure`, bucket/key/region above,
and `use_lockfile=true`; no `-migrate-state` was used and no prior state existed
at the target key. The subsequent approved bootstrap `terraform plan` did not
produce a plan file. Terraform stopped during configuration evaluation with
`Inconsistent conditional result types` at `upgrade/pipeline/main.tf:303`:
the `enable_runtime_target_access` true branch contains three differently
shaped IAM statement objects, while the false branch is an empty tuple. The
Terraform diagnostic states the true tuple has length 3 and false tuple length
0. No correction was made because the instruction requires STOP on deviations.

Consequently there is no plan hash, resource action summary, or reliable
plan-based cost estimate to present. Resource/IAM/cost review and confirmation
of `ExecutionAuthorization` and disabled target access against the generated
plan are **not complete**. There is no plan artifact to approve or apply. No
Terraform apply, CodePipeline execution, runtime change, source-pin promotion,
or main merge occurred. Do not retry Terraform or modify the IAM expression
until a follow-up is authorized.

## RIS-CODEPIPELINE-INFRASTRUCTURE-PLAN-03 — isolated plan result

**Plan status:** APPLY BLOCKED — supplied approval hash does not match the saved plan.
**Configuration commit:** `897a53b25f9585b952a8c894bfd5fc9d347d6e86`
**Repository base for this request:** `c2c9dfac09f50d746845c150b2b138baa461a0e1`

### Isolation and verification

- The prior foreign `TF_DATA_DIR` was inspected read-only. Its backend metadata
  identified S3 bucket `ris-upgrade-b01-tfstate-262370457690-eu-central-1`, key
  `pipeline/terraform.tfstate`, region `eu-central-1`, and S3 lockfile enabled;
  it had no state lineage/serial. It was not changed or reused.
- The retry used a new data directory outside the repository:
  `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-codepipeline-infra-03-tfdata`.
  Only the Terraform child process had `TF_WORKSPACE=default`; other inherited
  `TF_*` / `TERRAFORM*` variables were absent. `AWS_PROFILE=default` and region
  `eu-central-1` were set in that process only.
- S3 backend was initialized with `-reconfigure`, no `-migrate-state`, and
  `use_lockfile=true`. `terraform workspace show` returned `default`; parsed
  backend metadata matched bucket/key/region/lockfile, and effective key was
  exactly `pipeline/terraform.tfstate`.
- After planning, read-only checks showed the state object and `.tflock` object
  absent; the plan did not write state and the lock was released.
- STS caller was `arn:aws:iam::262370457690:user/devnemo`. The exact source
  VersionId `v0smgrpeYd8N58CxOZgTZfzRm4z.IYcM` was downloaded again; computed
  SHA-256 `5b0404af33acb1281efa3ea4195d6c35f5fc733b75d600a81f70ae426be7b9c0`
  matched. No upload or source-pin change occurred.

### Saved plan and actions

```text
Plan file: C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-codepipeline-infra-03-bootstrap.tfplan
SHA-256:   b4ed1291e91e9b9cbf2e7c4e936be01ea0189095c3ccddbb0381c0e572e1e718
Actions:   28 to add, 0 to change, 0 to destroy
```

The saved plan is outside the repository and is not committed. Read-only checks
found the planned artifact bucket, seven CodeBuild projects, CodePipeline,
four IAM roles, and seven CloudWatch log groups absent in the account/region;
no duplicate-name conflict was observed. Resource types/actions:

| Resource type | Count | Planned action |
|---|---:|---|
| `aws_codepipeline` | 1 | Create |
| `aws_codebuild_project` | 7 | Create |
| `aws_iam_role` / `aws_iam_role_policy` | 4 / 4 | Create |
| `aws_s3_bucket` and TLS/PAB/SSE-S3/versioning controls | 1 + 4 | Create |
| `aws_cloudwatch_log_group` | 7 | Create |

No target execution role, SSM parameter, KMS key, backup bucket, restore,
delta, or cleanup-stage resource is in this plan. No GitHub CodeConnection is
present. The pipeline is CodePipeline V1 / `SUPERSEDED`; its source is the
existing pinned S3 bucket/key with `PollForSourceChanges=false`. Stage order is
Source → `ExecutionAuthorization` → Preflight → CandidateEvidence → BuildPackage
→ Validate → Plan → manual exact-plan Approval → Apply → Verify.

### IAM and security review

The plan input records `enable_runtime_target_access=false`, and backup,
restore, delta, and cleanup are also false. The upgrade deploy policy's SSM
`GetParameter`, KMS `Decrypt`, and target `sts:AssumeRole` statements each sit
behind separate false-gated conditionals; the contract tests verify all three
gates. Its bootstrap grants are limited to CodeBuild log streams and the
pipeline artifact bucket. No target write permission, wildcard IAM policy,
CMK, or runtime role is planned. The KMS statement remains limited to
`kms:Decrypt` and exact SSM `PARAMETER_ARN` context if runtime access is enabled
later.

The saved-plan JSON marks the four inline policy strings `known after apply`,
because policy resources interpolate ARNs of resources also being created.
Therefore the full final JSON policy strings cannot be extracted from this
plan alone; action/resource scoping was cross-checked against the checked-in
HCL and contract tests. Trust policies are scoped with `aws:SourceAccount` and
service `aws:SourceArn` conditions. The artifact bucket plan enables versioning,
SSE-S3 (`AES256`), all four Public Access Block settings, and a deny for
insecure transport; `force_destroy=false`. Log-group retention is 14 days for
preflight and 30 days for upgrade projects. No extra KMS key or CodeStar
connection is present.

### Costs and retention

The infrastructure plan itself ran no CodeBuild project and created no AWS
resources. The V1 pipeline has no charge for a month with no code changes run;
AWS lists $1 per active V1 pipeline/month after the first 30 days, with one
active V1 pipeline/month free. CodeBuild is usage/duration billed; there is no
compute charge while projects are idle. The new S3 bucket is empty at plan time;
S3 storage and requests are usage billed. CloudWatch Logs ingestion/storage is
usage billed; no logs are ingested by this plan, and configured retention
limits future log storage. IAM resources have no separate hourly charge.

Cost caveat: artifact-bucket versioning is enabled but no lifecycle expiration
is configured, so retained artifact objects/noncurrent versions can grow and
incur S3 storage charges after pipeline activity. No monthly usage estimate is
claimed without execution volume, artifact volume/retention, or account-level
free-tier usage.

Pricing references (consulted 2026-12-09):

- [CodePipeline pricing](https://aws.amazon.com/codepipeline/pricing/)
- [CodeBuild pricing](https://aws.amazon.com/codebuild/pricing/)
- [S3 pricing](https://aws.amazon.com/s3/pricing/)
- [CloudWatch pricing](https://aws.amazon.com/cloudwatch/pricing/)

No Apply, CodePipeline execution, runtime change, source-pin promotion, or main
merge occurred. **Stop here for owner review of this exact plan and hash.**

## RIS-CODEPIPELINE-INFRASTRUCTURE-APPLY-01 — preflight STOP (2026-12-09)

**Result: BLOCKED BEFORE APPLY.** Preflight reconfirmed base commit
`6afc3a0d1c5fea84b6570a42526a99a7e90af42e`, clean working tree, STS identity
`devnemo` in account `262370457690`, region `eu-central-1`, isolated
`TF_DATA_DIR`, workspace `default`, and the exact backend config/key. The state
object was absent; for the versioned `.tflock` key, a historical lock version
was covered by the latest delete marker and `head-object` confirmed no current
lock. The approved S3 Source VersionId and downloaded SHA-256 matched.

The requested approval hash in RIS-CODEPIPELINE-INFRASTRUCTURE-APPLY-01 is
`b4ed1291e91e9b9cbf2e7c4e936be01ea0189095c3ccdbb0381c0e572e1e718` (63 hex
characters). The saved plan's computed SHA-256 is
`b4ed1291e91e9b9cbf2e7c4e936be01ea0189095c3ccddbb0381c0e572e1e718` (64 hex
characters). They differ. The local preflight guard stopped before invoking
`terraform apply`; no Apply, resource creation, automatic retry, or cleanup
occurred. A first wrapper invocation also stopped in its local Git-status guard
before Terraform because an empty PowerShell status was null; the corrected
guard then detected the hash mismatch and also stopped before Apply.

No post-Apply resources, IAM policies, State, or pipeline execution can be
reported because G02 did not execute. Do not silently substitute the saved
plan's hash or regenerate a plan. Owner must provide a valid, exact 64-character
approval hash for this existing plan (or explicitly authorize a different
plan). No Apply is authorized by the mismatching value.

## RIS-CODEPIPELINE-INFRASTRUCTURE-PLAN-02 — G01/G02 execution record

**Historical checkpoint:** the G02 STOP below was superseded after the isolation
issue was resolved in the later PLAN-03 execution record above.

### G01 — targeted fix completed

Commit `897a53b25f9585b952a8c894bfd5fc9d347d6e86` split the SSM read, KMS
decrypt, and target AssumeRole IAM statements into three separately typed
conditional lists, all gated by `enable_runtime_target_access`. The KMS
statement remains constrained to the exact SSM `PARAMETER_ARN`; no target
write permission or wildcard was added. Contract tests assert all three are
individually gated. `terraform fmt -check -recursive upgrade/pipeline`,
`terraform -chdir=upgrade/pipeline validate`, and the two focused pytest files
passed (13 tests). `ExecutionAuthorization` was not changed.

### G02 — STOP before plan retry

The requested STS and source checks were repeated at `897a53b`; caller remained
`devnemo` / `262370457690`, and the downloaded exact source VersionId again
matched the approved SHA-256. Before retrying the plan, environment inspection
found inherited Terraform variables:

```text
TF_WORKSPACE=ris-dev2
TF_DATA_DIR=C:\Users\DCI-Student\AppData\Local\Temp\opencode\mo-ris-dev2-s04-2026-10-25\tfdata-s07
```

This violates the required backend/workspace isolation. With the S3 backend's
default workspace key prefix `env:`, workspace `ris-dev2` selects
`env:/ris-dev2/pipeline/terraform.tfstate`, not the authorized
`pipeline/terraform.tfstate`. Also, the prior `terraform init` was directed by
`TF_DATA_DIR` into the unrelated named RIS/MO Terraform data directory. That
directory was not inspected or modified further. The first G02 plan attempt
had already stopped on the then-present HCL type error; it created no plan
artifact. No retry was run after discovering the workspace/data-dir mismatch.

At that checkpoint there was no plan, hash, resource/IAM review, or plan-based
cost estimate. The isolation issue was subsequently resolved as recorded in
PLAN-03 above: the shared directory remained untouched, a dedicated data
directory was used, and the effective default-workspace backend key was
verified. No Apply or pipeline execution was performed.

## RIS-CODEPIPELINE-INFRASTRUCTURE-APPLY-02 — Apply and read-only acceptance (2026-12-09)

**Result: APPLY SUCCEEDED.** The owner replaced the malformed hash with the
exact 64-character SHA-256
`b4ed1291e91e9b9cbf2e7c4e936be01ea0189095c3ccddbb0381c0e572e1e718` for the
existing saved plan. G01 was repeated at base `6b9fe93c02cc8b6c099944fccfa0ca34e461f12c`:
clean worktree; STS `devnemo` / account `262370457690`; `eu-central-1`;
isolated `TF_DATA_DIR`; workspace `default`; backend bucket/key/region and
lockfile configuration matched; state key was absent and no current lock
object existed; exact source VersionId `v0smgrpeYd8N58CxOZgTZfzRm4z.IYcM`
downloaded as 59,728,760 bytes and matched SHA-256
`5b0404af33acb1281efa3ea4195d6c35f5fc733b75d600a81f70ae426be7b9c0`; the
saved plan still contained exactly 28 creates, no changes/deletes, runtime and
optional stages disabled, V1/SUPERSEDED, source polling disabled, and
ExecutionAuthorization before Preflight. All checked destination resources
were absent. The exact plan was applied once; Terraform reported **28 added,
0 changed, 0 destroyed**. The plan hash remained unchanged. No retry or cleanup
was performed.

### Read-only acceptance

- Terraform workspace `default`; state lineage
  `0393159f-3998-0906-6757-dbbde4549931`, serial `1`; 28 managed instances
  across 28 managed resource addresses plus one data-source address.
- CodePipeline `ris-upgrade-b01` is V1 / SUPERSEDED, version 1. S3 Source
  polling is false. All seven expected CodeBuild projects exist, with runtime
  target access false on target-sensitive projects. Log groups have 14-day
  preflight or 30-day other retention. Artifact bucket versioning is enabled,
  default encryption is AES256 (SSE-C blocked), all four public-access-block
  controls are true, and the bucket policy denies insecure transport.
- Inspected all four rendered inline IAM policies. Pipeline role has source
  object read/version and bucket version/location permissions, artifact access,
  and scoped CodeBuild start/read permissions. The `ris-upgrade-b01-upgrade-deploy`
  role has artifact S3 and its six CodeBuild log groups only. It has no target
  SSM read, target KMS decrypt, target-role AssumeRole, or target write access;
  policy simulation returned implicit deny for those target-sensitive actions.
  Runtime target access remains disabled.
- Pipeline creation automatically produced execution
  `db800f57-c350-4780-8724-47bb53122d13` (`CreatePipeline`). It failed at Source;
  `ExecutionAuthorization` and Preflight have no execution status. No approval
  or manual execution was issued. Thus the intended gate is present and remains
  unapproved, but this execution was **not blocked at that gate**: it never
  reached it. There is no verification that a running execution pauses there.
- Targeted read-only CloudTrail evidence resolved the Source failure. At
  `2026-12-09T11:48:09Z`, the CodePipeline role's `GetBucketVersioning` call on
  the configured source bucket was denied with `AccessDenied`: no identity-based
  policy allowed the action. The apply log shows the pipeline policy and
  CodePipeline being created concurrently; `aws_codepipeline.upgrade` references
  the role but has no dependency on `aws_iam_role_policy.pipeline`. The inline
  policy was created during the same apply, after pipeline creation began.
  This is consistent with the initial execution racing ahead of the role-policy
  creation/availability. Current read-only IAM simulation allows the bucket
  `GetBucketVersioning`/`GetBucketLocation` and exact source object
  `GetObjectVersion` permissions; the source object uses SSE-S3, not SSE-KMS.
  No pipeline retry was made. Fixing Terraform ordering and validating a future
  execution requires a separately authorized change; neither was performed.

Console: https://eu-central-1.console.aws.amazon.com/codesuite/codepipeline/pipelines/ris-upgrade-b01/view?region=eu-central-1

No runtime target access change, approval, manual pipeline execution, pin
promotion, destroy, or main merge occurred. The automatic CreatePipeline
execution is the sole execution observed; it failed at Source as described.

## RIS-CODEPIPELINE-FIRST-EXECUTION-01 — STOP before service request (2026-12-09)

At base `84ed6790ffa3057fc930ac33f91973714702e48c`, the pre-start checks
confirmed the requested AWS identity, no active pipeline execution, the
expected V1/SUPERSEDED S3-source pipeline and stage ordering, runtime target
access false, optional stages absent, and the exact source VersionId
`v0smgrpeYd8N58CxOZgTZfzRm4z.IYcM` with SHA-256
`5b0404af33acb1281efa3ea4195d6c35f5fc733b75d600a81f70ae426be7b9c0`.

One `aws codepipeline start-pipeline-execution` command was attempted with the
CLI option `--pipeline-name`. Local AWS CLI parameter validation rejected it
before an API request, reporting that `--name` is required. No execution ID
was returned and no new execution was created. Per the explicit no-retry
condition, no corrected command was issued. A subsequent read-only check shows
the sole execution remains `db800f57-c350-4780-8724-47bb53122d13`, failed at
Source; `ExecutionAuthorization` remains unreached. No gate approval, Apply,
target activation, or AWS resource mutation occurred. The requested outcome
`SOURCE PASS — EXECUTION AUTHORIZATION WAITING` was not achieved. A fresh
explicit authorization is required before another start invocation.

## RIS-CODEPIPELINE-FIRST-EXECUTION-02 — V1 source override rejected (2026-12-09)

At base `66ae60ef5c5c5102b9c4b6f335dd20d7ce848300`, pre-start checks again
passed: clean tree; STS `default` / `devnemo` / account `262370457690` /
`eu-central-1`; actual source action `RISSource`; no active execution; optional
stages absent; runtime target access false; exact S3 VersionId
`v0smgrpeYd8N58CxOZgTZfzRm4z.IYcM` downloaded at 59,728,760 bytes and
SHA-256-matched `5b0404af33acb1281efa3ea4195d6c35f5fc733b75d600a81f70ae426be7b9c0`.
The exact CLI arguments passed local AWS CLI skeleton validation.

The one explicitly authorized start request used the supplied
`S3_OBJECT_VERSION_ID` source override. AWS rejected it with
`ValidationException: Source revisions can only be used with V2 pipelines.`
The existing pipeline is V1. No execution ID was returned, no new execution
was created, and no retry or alternate start was attempted. Read-only follow-up
confirms the only execution remains
`db800f57-c350-4780-8724-47bb53122d13`, failed at Source; the
`ExecutionAuthorization` gate remains unreached. No Terraform, gate approval,
target activation, or AWS resource mutation occurred. The requested outcome
`SOURCE PASS — EXECUTION AUTHORIZATION WAITING` was not achieved. Stop until a
V1-compatible exact-source strategy or pipeline-type change is separately
authorized.

## RIS-CODEPIPELINE-FIRST-EXECUTION-03 — Source pass, authorization waiting (2026-12-09)

Owner authorized one manual start of the existing V1 pipeline without a source
revision override. At base `e5aabeab589ecdf0f3a90cbae13dd46d5b7ee1c1`,
preflight reconfirmed clean worktree, STS `default` / `devnemo` / account
`262370457690` / `eu-central-1`, no active execution, actual source action
`RISSource`, expected stage order (`ExecutionAuthorization` before `Preflight`),
no optional stages, and target access false. The source object had exactly one
version, no delete marker, and the sole version was current:
`v0smgrpeYd8N58CxOZgTZfzRm4z.IYcM`. The exact version was downloaded
(59,728,760 bytes) and SHA-256 verified as
`5b0404af33acb1281efa3ea4195d6c35f5fc733b75d600a81f70ae426be7b9c0`.

AWS CLI local skeleton validation passed. Started once using the owner-approved
command; no retries. Execution ID:
`6deae2b8-8948-4359-b7b8-cace42b24384`. Read-only verification confirms overall
status `InProgress`, `RISSource` status `Succeeded`, and the actual source
artifact revision ID and external execution ID both equal the approved S3
VersionId. `ExecutionAuthorization` stage/action status is `InProgress`,
awaiting manual approval; Preflight has not started. No approval was issued.
Stopped at the authorization gate. Runtime target access remains disabled; no
optional stages, Terraform, retry, or main merge.

Console: https://eu-central-1.console.aws.amazon.com/codesuite/codepipeline/pipelines/ris-upgrade-b01/view?region=eu-central-1
