# RIS-DEV2 Target Setup — Saved Terraform Plan

**Status:** this exact plan was applied once under the owner's separate
approval. G01 verification passed. No DEV2 application resources were installed.

## Provenance and state

- Plan file: `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-dev2-target-setup-a55ef19-final.tfplan`
- Plan SHA-256: `770220187da484b110a1599143154194bee01ac47f135c2fafc376e6078742f3`
- Plan size: 64,098 bytes; Terraform 1.17.0; workspace `default`
- Pipeline backend: `ris-upgrade-b01-tfstate-262370457690-eu-central-1`,
  `pipeline/terraform.tfstate`, `eu-central-1`, native S3 lockfile
- State lineage `0393159f-3998-0906-6757-dbbde4549931`, serial `5` before Apply;
  serial `6` after Apply
- Source commit pinned in the plan: `a55ef19552825ff2bdc9e7b80e21e9dfc5c58590`
- Pipeline Terraform implementation used to generate the final plan:
  `7e124aa` (`fix: make DEV2 caller policy plan deterministic`)
- Source S3 VersionId: `mWEsuMw.5LLS2seogagGC7vhmSi6J3wD`
- Source ZIP SHA-256:
  `66d0dd9e49df037f2a57882bb57c6b7aa25a8124f246e07d631b67beca8d4477`
- S3 bucket versioning was enabled. One SSE-S3 PutObject was made with retries
  disabled. Exact-version read-back: 59,870,269 bytes and the same SHA-256.
  Previous versions `QhwPJWkwVuItqJLln6wiABDuF3TbrRVG`,
  `s7mDUbZGyL_QX_3bPdtcs2nj2BdlaCUe`, and
  `v0smgrpeYd8N58CxOZgTZfzRm4z.IYcM` remain present.
- RIS source commit in the archive: `a55ef19552825ff2bdc9e7b80e21e9dfc5c58590`.
  Mays runtime pin `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` and QA-only
  candidate pin `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4` are unchanged.

## Applied resource actions

| Action | Address | Purpose |
|---|---|---|
| Create | `aws_iam_role.dev2_target_execution[0]` | DEV2 plan role; trusts only the existing `ris-upgrade-b01-upgrade-deploy` CodeBuild role |
| Create | `aws_iam_role_policy.dev2_target_plan[0]` | Exact DEV2 state read/list and lock-table permissions below |
| Create | `aws_ssm_parameter.dev2_target_configuration[0]` | `/ris-upgrade-b01/targets/ris-dev2`, Standard `String`, non-secret approved configuration |
| Update | `aws_iam_role_policy.upgrade_deploy` | Add only `ssm:GetParameter` on the exact parameter and `sts:AssumeRole` on the exact target role |
| Update | `aws_codebuild_project.preflight` | Pin approved source commit/version/hash |
| Update | `aws_codebuild_project.upgrade["candidate"]` | Pin source; inject runtime configuration |
| Update | `aws_codebuild_project.upgrade["build"]` | Pin source; inject runtime configuration |
| Update | `aws_codebuild_project.upgrade["validate"]` | Pin source; inject runtime configuration |
| Update | `aws_codebuild_project.upgrade["plan"]` | Pin source; inject runtime configuration and guarded Plan buildspec |
| Update | `aws_codebuild_project.upgrade["apply"]` | Pin source; inject runtime configuration |
| Update | `aws_codebuild_project.upgrade["verify"]` | Pin source; inject runtime configuration |
| Update | `aws_codepipeline.upgrade` | Update source authorization CustomData to the exact approved commit |

**Totals:** 3 creates, 9 in-place updates, 0 deletes, 0 replacements. CodePipeline
V1, existing CodeBuild compute settings, and manual exact-plan approval stage are
retained. Plan scope is pipeline/target access setup only; it is not the DEV2
application-resource plan.

## Target-role policy in this plan

Trust principal: `arn:aws:iam::262370457690:role/ris-upgrade-b01-upgrade-deploy`.

- `s3:GetObject`, `s3:GetObjectVersion` on
  `arn:aws:s3:::ris-dev2-tf-state-dev/env:/ris-dev2/dev/terraform.tfstate`
- `s3:ListBucket` on `arn:aws:s3:::ris-dev2-tf-state-dev`, prefix restricted to
  `env:/ris-dev2/dev/terraform.tfstate`
- `s3:GetBucketLocation`, `s3:GetBucketVersioning` on that bucket
- `dynamodb:DescribeTable`, `GetItem`, `PutItem`, `DeleteItem` on
  `arn:aws:dynamodb:eu-central-1:262370457690:table/ris-dev2-tf-lock`

No target-state `s3:PutObject` and no application-service mutation permission is
granted. DynamoDB writes/deletes are limited to Terraform lock management.
Caller-side additions are only `ssm:GetParameter` on
`arn:aws:ssm:eu-central-1:262370457690:parameter/ris-upgrade-b01/targets/ris-dev2`
and `sts:AssumeRole` on
`arn:aws:iam::262370457690:role/ris-dev2-upgrade-execution`.

## Guardrails and cost notes

- SSM is `String`; no `kms:Decrypt`, new KMS key, or KMS policy is planned.
- No Cognito, CloudTrail, WAF, or Mays-Orders resource action appears in the plan.
- The plan had no destroy/replace action. Runtime target access remains enabled
  in the approved Plan/Apply/Verify CodeBuild settings. Exact-plan approval is
  still mandatory for the later DEV2 application-resource plan.
- No new compute or execution is created by this plan. IAM and Standard SSM
  parameter have no hourly compute charge; the versioned source ZIP adds
  approximately 59.9 MB of retained S3 object storage.

## Review artifacts

- Saved plan: the path above; exact full SHA-256 recorded above.
- Terraform JSON rendering:
  `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-dev2-target-setup-a55ef19-final.plan.json`
- Source ZIP:
  `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-dev2-source-a55ef19.zip`
- G01 Apply: successful once; 3 added, 9 changed, 0 destroyed. Role trust,
  backend-only policy, SSM `String`, caller policy, and CodeBuild settings were
  verified live. Pipeline execution ID for G02:
  `30cc2365-ad49-4cf2-a298-20519b51a26b`.
- G02 stopped at CandidateEvidence. CodeBuild reported
  `/upgrade/pipeline/install-terraform.sh: line 2: set: pipefail\r: invalid option
  name`; Validate and Plan were not reached. No DEV2 application mutation or
  Apply occurred. Exact logs and failure evidence are in `docs/AI_AUDITLOG.md`.
  Fix commit `5840433` pins this script to LF via `.gitattributes`; the new local
  ZIP was verified to contain 19 LF and 0 CRLF line endings for that script.
  New source upload and another Pipeline V1 execution require separate approval.
- This saved plan is already applied and must never be applied again. Future
  changes require a new plan and approval.
