# RIS-CODEPIPELINE-SOURCE-UPLOAD-01

## DID / DONE

- Confirmed `aws sts get-caller-identity --profile default` as
  `arn:aws:iam::262370457690:user/devnemo`, account `262370457690`, region
  `eu-central-1`.
- Created only the authorized source bucket
  `ris-upgrade-b01-source-262370457690-eu-central-1`, with
  `BucketOwnerEnforced` ownership controls. No CMK was created.
- Verified the effective bucket controls: versioning `Enabled`, SSE-S3
  `AES256`, all four Public Access Block flags `true`, and bucket policy denies
  all S3 actions over insecure transport. The HTTPS policy was read back and
  matched. The CLI reported an error during the encryption call; subsequent
  read-only verification showed the required AES256 encryption configuration,
  so that operation was not repeated. Public Access Block was then explicitly
  configured and read back.
- Before upload, rechecked ZIP size, SHA-256, CRC, embedded/sidecar provenance,
  runtime/candidate bundle hashes, pins and QA-only/non-promotion statuses.
- Uploaded the exact ZIP once to
  `s3://ris-upgrade-b01-source-262370457690-eu-central-1/pipeline-source/ris-upgrade-source.zip`.
- S3 VersionId: `v0smgrpeYd8N58CxOZgTZfzRm4z.IYcM`.
- Read back that exact version; size `59,728,760`, SSE-S3 `AES256`, SHA-256
  `5b0404af33acb1281efa3ea4195d6c35f5fc733b75d600a81f70ae426be7b9c0`.
  `list-object-versions` confirms exactly one version at the key. No retry or
  delete was performed.
- Updated the local package sidecar with bucket, key, VersionId and read-back
  verification. This did not change the ZIP bytes.

## Package provenance

- RIS source: `50cd88e292a5fbe5644f9abe4aed80b5db609347`.
- ZIP: `%TEMP%\opencode\ris-upgrade-source-50cd88e.zip` — 59,728,760 bytes.
- ZIP SHA-256: `5b0404af33acb1281efa3ea4195d6c35f5fc733b75d600a81f70ae426be7b9c0`.
- Mays runtime: `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`; bundle SHA-256
  `7ae4123bd1957a3706ae7fe4e4265f5c7d1473df4cc5068ac7ef67beeff110d1`.
- Mays QA: `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`; bundle SHA-256
  `8fa2af27dcf900adb7bfc78a7484fb173097c758608c0e529ea3ab0fbed9887d`.
- Runtime remains unpromoted; candidate remains QA-only. The ZIP itself is
  unchanged by upload and contains no S3 VersionId; the external sidecar and
  pipeline Terraform inputs record the actual VersionId.

## G03 — Prepared infrastructure plan and remaining inputs

Source inputs now have reviewed values:

```text
source_bucket                 = ris-upgrade-b01-source-262370457690-eu-central-1
source_object_key             = pipeline-source/ris-upgrade-source.zip
approved_source_version_id    = v0smgrpeYd8N58CxOZgTZfzRm4z.IYcM
source_artifact_sha256        = 5b0404af33acb1281efa3ea4195d6c35f5fc733b75d600a81f70ae426be7b9c0
approved_source_commit        = 50cd88e292a5fbe5644f9abe4aed80b5db609347
```

Keep the pipeline Terraform backend separate from release storage:
`ris-upgrade-b01-tfstate-262370457690-eu-central-1`, region `eu-central-1`, key
`pipeline/terraform.tfstate`, native S3 lockfile. No backend initialization was
run. CodePipeline remains V1, S3 polling remains disabled, and the existing
`ExecutionAuthorization` and B03–B07 gates are unchanged.

Target/backend facts from scoped read-only checks:

- Candidate target state bucket `ris-dev2-tf-state-dev` is present in
  `eu-central-1`, versioning enabled; lock table `ris-dev2-tf-lock` is ACTIVE,
  PAY_PER_REQUEST, with `LockID` hash key. Both resources resolve to account
  `262370457690`. This is evidence for the proposed target account, not owner
  approval to set `target_account_id`; keep that approval outstanding.
- Proposed target state variables: bucket `ris-dev2-tf-state-dev`, region
  `eu-central-1`, table `ris-dev2-tf-lock`, key `dev/terraform.tfstate`.
- `ris-dev2-upgrade-execution` was not found. If the owner confirms the target
  is account `262370457690`, the proposed ARN is
  `arn:aws:iam::262370457690:role/ris-dev2-upgrade-execution`; owner must create
  and approve it with trust scoped to the pipeline's CodeBuild deploy role
  `arn:aws:iam::262370457690:role/ris-upgrade-b01-upgrade-deploy`. Neither role
  nor trust was created or changed.
- `/ris/dev2/upgrade/pipeline/target-config` was not found. The owner must
  provision and populate it as SecureString; no parameter value was read or
  created.
- Existing `alias/aws/ssm` resolves to enabled AWS-managed key
  `arn:aws:kms:eu-central-1:262370457690:key/cd475924-f361-4413-b9b2-9350bc134597`.
  This is a candidate for `target_config_kms_key_arn` only if the owner approves
  AWS-managed SSM encryption for the target parameter. No CMK or KMS resource
  was created or changed.
- Required owner decisions still include target-account approval, execution
  role creation/trust, SecureString values, KMS selection, and plan
  operator/reviewer authorization. Do not infer the target account solely from
  the caller identity or existing state resources.

After those inputs are owner-approved in a protected, uncommitted
`pipeline.auto.tfvars`, the plan command is prepared as:

```powershell
terraform -chdir=upgrade/pipeline init -reconfigure -input=false `
  -backend-config='bucket=ris-upgrade-b01-tfstate-262370457690-eu-central-1' `
  -backend-config='key=pipeline/terraform.tfstate' `
  -backend-config='region=eu-central-1' `
  -backend-config='encrypt=true' `
  -backend-config='use_lockfile=true'
terraform -chdir=upgrade/pipeline plan -input=false -out=ris-upgrade-b01.tfplan `
  -var-file=pipeline.auto.tfvars
```

The commands were **not run**. Backend initialization and Terraform plan/apply,
pipeline execution, Pin promotion and runtime changes remain outside the
authorization. Review the entire infrastructure/IAM diff before any separate
apply approval.

## TESTS / COMMITS / BLOCKERS / NEXT

- Pre-upload package, manifest and pin recheck: PASS.
- S3 exact-version read-back, byte size, checksum, metadata and sole-version
  check: PASS.
- Bucket ownership, versioning, encryption, PAB and HTTPS policy read-back:
  PASS.
- Earlier local checks: 16 focused pipeline tests passed; 19 buildspec YAML
  files parsed; runtime and QA module builds and backend-free Terraform
  validations passed.
- Source code commits: `50cd88e` and follow-up `925b740`. This operational
  report/audit update remains to be committed and pushed.
- Blockers: owner approval/provisioning for target account/role/trust, SSM
  parameter contents, and KMS choice; plan authorization remains absent.
- No backend initialization, Terraform plan/apply, CodePipeline execution,
  pin promotion, or runtime change occurred.
