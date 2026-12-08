# RIS-CODEPIPELINE-SOURCE-PACKAGE-01

## DID / DONE

- Built the full S3 source ZIP from the exact clean RIS commit
  `50cd88e292a5fbe5644f9abe4aed80b5db609347` and the exact Mays runtime and QA
  commits requested. The Mays commits were retrieved into isolated temporary
  checkouts; no existing Mays checkout was changed.
- ZIP: `%TEMP%\opencode\ris-upgrade-source-50cd88e.zip` (59,728,760 bytes).
- ZIP SHA-256: `5b0404af33acb1281efa3ea4195d6c35f5fc733b75d600a81f70ae426be7b9c0`.
- Sidecar: `%TEMP%\opencode\ris-upgrade-source-50cd88e.zip.manifest.json`.
- RIS SHA: `50cd88e292a5fbe5644f9abe4aed80b5db609347`.
- Mays runtime SHA / bundle SHA-256:
  `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` /
  `7ae4123bd1957a3706ae7fe4e4265f5c7d1473df4cc5068ac7ef67beeff110d1`.
- Mays QA SHA / bundle SHA-256:
  `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4` /
  `8fa2af27dcf900adb7bfc78a7484fb173097c758608c0e529ea3ab0fbed9887d`.
- The manifest keeps runtime promotion false and the candidate QA-only. The
  `s3_version_id` marker remains `OWNER_RECORDS_AFTER_VERSIONED_UPLOAD` because
  no upload was made.
- Python ZIP extraction and the fail-closed source verifier passed using
  `LOCAL-NOT-UPLOADED` strictly as a local test VersionId placeholder. ZIP
  integrity, required entries, whole-ZIP SHA and both Mays bundle hashes
  passed.
- The existing Module Builder built the integrated runtime module from the
  runtime checkout. Contract checks, Terraform `fmt`, `init -backend=false`,
  and `validate` passed. The QA commit was separately built with its
  `module_builder` and passed Terraform formatting, backend-free init and
  validation. Both builds were isolated under `C:\tmp` and are not release
  authorization.

## Source bucket / upload

Read-only inventory under AWS account `262370457690`, region `eu-central-1`,
found no suitable existing source/artifact bucket or CodePipeline. The proposed
separate source bucket
`ris-upgrade-b01-source-262370457690-eu-central-1` returned 404 to `head-bucket`.
It has not been created. The existing Terraform state bucket
`ris-upgrade-b01-tfstate-262370457690-eu-central-1` is **not** release storage.

The requested pinned commit's `source_bucket` Terraform default still names
that state bucket. A local, uncommitted follow-up changes the default to the
separate proposed source bucket. Any plan must explicitly set
`source_bucket=ris-upgrade-b01-source-262370457690-eu-central-1` and review that
the source and state buckets differ; do not rely on the old pinned default.
This keeps the artifact at the exact requested RIS SHA rather than silently
repackaging a different tree.

After the separate bucket is provisioned with private access, versioning,
SSE-S3, Block Public Access and TLS-only access policy under a separate AWS
authorization, the prepared PowerShell upload is:

```powershell
$zip = Join-Path $env:TEMP 'opencode\ris-upgrade-source-50cd88e.zip'
$bucket = 'ris-upgrade-b01-source-262370457690-eu-central-1'
$key = 'pipeline-source/ris-upgrade-source.zip'
$sha256 = '5b0404af33acb1281efa3ea4195d6c35f5fc733b75d600a81f70ae426be7b9c0'
if ((Get-FileHash -Algorithm SHA256 $zip).Hash.ToLowerInvariant() -ne $sha256) { throw 'ZIP SHA-256 mismatch; refusing upload' }
$versioning = aws s3api get-bucket-versioning --bucket $bucket --profile default --region eu-central-1 | ConvertFrom-Json
if ($versioning.Status -ne 'Enabled') { throw 'Source bucket versioning is not Enabled; refusing upload' }
$put = aws s3api put-object --bucket $bucket --key $key --body $zip --server-side-encryption AES256 --checksum-algorithm SHA256 --metadata "sha256=$sha256,ris-commit=50cd88e292a5fbe5644f9abe4aed80b5db609347" --profile default --region eu-central-1 | ConvertFrom-Json
if (-not $put.VersionId) { throw 'S3 returned no VersionId; stop and investigate' }
$put | ConvertTo-Json -Depth 5
```

This command is a prepared example only and was **not run**. Record its
VersionId, then retrieve that exact version and compare the bytes to the ZIP
SHA-256 before supplying `approved_source_version_id` and
`source_artifact_sha256`. `PollForSourceChanges=false`; neither upload nor Git
push automatically starts the pipeline.

## Infrastructure plan inputs / command

Proposed pipeline backend (distinct from release storage): bucket
`ris-upgrade-b01-tfstate-262370457690-eu-central-1`, region `eu-central-1`,
key `pipeline/terraform.tfstate`, S3 native lockfile. Proposed source key is
`pipeline-source/ris-upgrade-source.zip` in the separate source bucket.

Required reviewed Terraform values include:

- `approved_source_commit=50cd88e292a5fbe5644f9abe4aed80b5db609347`
- `approved_source_version_id=<exact returned S3 VersionId>`
- `source_artifact_sha256=5b0404af33acb1281efa3ea4195d6c35f5fc733b75d600a81f70ae426be7b9c0`
- `source_bucket=ris-upgrade-b01-source-262370457690-eu-central-1`
- `source_object_key=pipeline-source/ris-upgrade-source.zip`
- Target role name proposal: `ris-dev2-upgrade-execution`; target account and
  complete role ARN require owner confirmation.
- Proposed target state inputs: bucket `ris-dev2-tf-state-dev`, lock table
  `ris-dev2-tf-lock`, region/owner confirmation required, key
  `dev/terraform.tfstate`.
- Proposed target SSM name:
  `/ris/dev2/upgrade/pipeline/target-config` as `SecureString`; parameter
  existence/value and KMS key ARN require owner verification. No additional CMK
  is proposed.

These are not all confirmed, so do not substitute guesses. Keep the values in
an owner-reviewed, uncommitted `pipeline.auto.tfvars` (or an explicitly named
protected var file), not in source control. Once a separate plan authorization
and all inputs exist, the prepared commands are:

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

Neither command was run. Backend initialization and remote planning are held
for separate authorization; a remote plan may acquire/write a state lock.
Review the full plan and IAM/resource diff before a separately approved apply.

## TESTS / COMMITS / BLOCKERS / NEXT

- ZIP/hash/required-entry checks: PASS; 2,204 ZIP entries.
- Source verifier: PASS with local-only VersionId placeholder.
- Runtime Module Builder + Terraform checks: PASS.
- QA candidate Module Builder + Terraform checks: PASS.
- Previously completed: 16 focused pipeline tests, 19 buildspec YAML parses,
  Terraform backend-free pipeline validation/format check, Python compilation
  and `git diff --check`: PASS. Re-run after report/default update before
  committing.
- Existing source correction commit: `50cd88e` (`Use pinned S3 source for
  upgrade pipeline`). Current follow-up report/audit/default correction is
  uncommitted and must not be confused with the pinned ZIP's content.
- Blockers: source bucket is absent; no S3 VersionId; target account/role ARN,
  state region and SSM/KMS values need owner confirmation; no live plan is
  authorized.
- No AWS mutation, source upload, CodeConnection authorization/deletion,
  Terraform backend initialization/plan/apply or pipeline execution occurred.
