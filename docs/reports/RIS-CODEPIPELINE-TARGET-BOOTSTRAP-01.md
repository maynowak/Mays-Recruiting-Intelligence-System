# RIS-CODEPIPELINE-TARGET-BOOTSTRAP-01

**Base:** `26200d6c2c96ca6a623d1015f9b4ff2bb4831d6b`
**Status:** CONFIGURATION READY FOR OWNER REVIEW — STOP BEFORE TERRAFORM PLAN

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

## RIS-CODEPIPELINE-INFRASTRUCTURE-PLAN-02 — G01/G02 execution record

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

Therefore there is still no plan, hash, resource/IAM review, or plan-based cost
estimate. Do not reuse the contaminated process environment or shared
`TF_DATA_DIR`. Before G02 can resume, isolate Terraform with the approved
default workspace and a dedicated data directory, establish that this does not
overwrite another session's Terraform metadata, and initialize/reconfigure only
the existing approved backend without migration. Then re-verify the effective
backend key before planning. No apply or pipeline execution was performed.
