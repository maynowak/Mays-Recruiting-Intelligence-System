# RIS-CODEPIPELINE-BUILDSPEC-SHELL-FIX-01

**Base requested:** `22305ef9c91e7d87e01595e099fc615cdb616b89`
**Branch:** `integration/ris-upgrade-candidate-01`
**Mode:** local fix/verify/continue; no AWS mutation, upload, Terraform apply,
pipeline execution, or retry.

The status and “not yet uploaded” statements below describe the G02 preparation
checkpoint. The separately authorized upload and Terraform plan were completed
later and are documented in
`docs/reports/RIS-CODEPIPELINE-SHELL-FIX-DEPLOYMENT-01.md`.

## G01 — Bash compatibility

Inspected all 19 `upgrade/pipeline/buildspec*.yml` files. Every file uses
`set -euo pipefail`; `buildspec-plan.yml` and `buildspec-cleanup-plan.yml` also
use Bash-only `mapfile`/process substitution. Added the documented CodeBuild
buildspec declaration `env.shell: bash` to all 19 files, preserving strict mode,
commands, fail-closed checks, and artifact definitions. AWS CodeBuild
buildspec-reference documents `env.shell` and the Linux `bash` shell tag.

Added `tests/test_upgrade_buildspec_shell.py`, which asserts there are exactly
19 buildspecs, selects Bash in each, and runs every phase command through
`bash -n`. Its functional Preflight test runs the actual buildspec command under
Bash, with a local-only mock `aws` executable for versioning and exact-version
download; real source-provenance and offline preflight scripts run and produce
a `handoff.json` with source hash/provenance. A negative case asserts AWS
command failure propagates and no handoff is emitted.

## G02 — corrected RIS checkpoint artifact

Reused `scripts/upgrade/package_pipeline_source.py`. Its runtime and candidate
Mays bundles were taken from the previously verified source package and checked
out only in a local temporary directory. Both checkouts were clean and at the
existing pipeline pins; neither pin was changed or promoted.

| Provenance item | Value |
|---|---|
| RIS source commit inside package | `06e58d8da4dc54883f5698ee39c7221e3f089f40` |
| Runtime Mays-Orders commit | `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` |
| Runtime Mays bundle SHA-256 | `1a2b39b6bd9650a133dc14e4eb1a939d9307b0a0ee8d1eaaa8f1bf788bf2d7c3` |
| Candidate Mays-Orders commit (QA-only) | `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4` |
| Candidate Mays bundle SHA-256 | `31eba536a42b62634ca944b4e79e86d20bb824905fbd12d2cba4766ce2b2a5cd` |
| Package SHA-256 | `6979048f88eb27c765f49f3c5b4f4195a4b6fd883c17bbe8a0f43313748a67ea` |
| Sidecar manifest SHA-256 | `71cc0a40ba21bbfcee35394148b0c02010d75d5c2619534bae006bdaa8e607b6` |
| Package size | 59,804,221 bytes |
| Package location (local only) | `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-codepipeline-buildspec-shell-fix-01.zip` |
| Sidecar | Same path plus `.manifest.json` |

`zipfile.testzip()` passed; manifest package digest and both embedded bundle
digests matched; `git bundle list-heads` confirmed both pinned commits. Packaging
was run twice from the same clean RIS/Mays commits and produced identical ZIP
SHA-256. The actual packaged Preflight buildspec command was also run locally
from extracted package files under Bash with mocked AWS calls; it verified
source provenance and generated a passing handoff. No S3 upload occurred. The
sidecar correctly retains `OWNER_RECORDS_AFTER_VERSIONED_UPLOAD`; there is no
new S3 VersionId yet.

## Prepared verification inputs and Terraform impact

After a separately approved upload to the existing versioned source bucket/key,
record the returned exact VersionId and use the following values in the
operator-owned pipeline Terraform variable file:

```hcl
approved_source_commit     = "06e58d8da4dc54883f5698ee39c7221e3f089f40"
approved_source_version_id = "<EXACT_VERSION_ID_FROM_APPROVED_UPLOAD>"
source_artifact_sha256     = "6979048f88eb27c765f49f3c5b4f4195a4b6fd883c17bbe8a0f43313748a67ea"
```

The VersionId is deliberately unresolved; do not reuse the previous source
version. These inputs are required by `upgrade/pipeline/variables.tf`; `main.tf`
passes them to the Preflight and upgrade CodeBuild projects and includes the
approved commit in the manual authorization CustomData. No `.tfvars` file is
tracked in this repository.

Terraform impact from source review: the existing `aws_codebuild_project`
resources set `source.buildspec = file(...)`, so applying this change would
update the buildspec configuration of existing enabled CodeBuild projects
(including Preflight), not create a replacement pipeline or new infrastructure.
Updating the approved commit also changes the existing CodePipeline manual
authorization CustomData. The source bucket/key, artifact bucket, pipeline
stages, and the `PollForSourceChanges = false` behavior are unchanged. Merely
uploading a new S3 object version does not sync the changed project buildspec or
the new provenance environment values. A separately authorized Terraform
configuration update/apply is therefore required before a future execution can
use this correction. No Terraform init/plan/apply was run; exact runtime
resource actions remain uncomputed pending the approved variables and a
separately authorized plan review.

The previous execution `6deae2b8-8948-4359-b7b8-cace42b24384` remains failed at
Preflight. It was not retried. No Plan guard result is claimed. No AWS
mutation, S3 upload, pipeline execution, Terraform Apply, target activation,
further gate approval, or main merge was performed.

## Tests

```text
python -m pytest tests/test_upgrade_buildspec_shell.py tests/test_upgrade_pipeline_contract.py tests/test_upgrade_pipeline_provenance.py -q
16 passed
```

Local package verification: archive integrity, Mays commit/bundle hashes,
reproducible package digest, 19 embedded Bash declarations, and executable
Preflight artifact creation all passed. AWS interactions were mocked/local.
