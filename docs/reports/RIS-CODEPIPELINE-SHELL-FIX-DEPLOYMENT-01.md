# RIS-CODEPIPELINE-SHELL-FIX-DEPLOYMENT-01

**Date:** 2026-12-09
**Branch/base before operational changes:** `integration/ris-upgrade-candidate-01` / `b5879c5446a75fa2d0049ddc9f53cc811e2950b8`
**AWS context:** profile `default`, `devnemo`, account `262370457690`, region `eu-central-1`
**Scope:** one versioned source upload and one Terraform change plan only.

## G01 — package verification and versioned upload

Before upload, verified the repository was clean at the requested base and the
AWS caller/account matched. Rechecked the package ZIP SHA-256, ZIP CRC, embedded
manifest, sidecar, both embedded bundle digests and Git bundle HEADs. Package
source commit is `06e58d8da4dc54883f5698ee39c7221e3f089f40`; runtime Mays pin is
`db4f9e79980443de1cd3d5b688a33c0cf0eb771f` (bundle SHA-256
`1a2b39b6bd9650a133dc14e4eb1a939d9307b0a0ee8d1eaaa8f1bf788bf2d7c3`); QA
candidate pin remains `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4` (bundle
SHA-256 `31eba536a42b62634ca944b4e79e86d20bb824905fbd12d2cba4766ce2b2a5cd`),
not promoted.

Verified the existing source bucket had versioning enabled and the former
latest version was `v0smgrpeYd8N58CxOZgTZfzRm4z.IYcM`. Issued exactly one
`PutObject` to the same bucket/key with SSE-S3 and SHA-256 checksum; no retry.
The new version was read back by its exact VersionId and independently hashed.

| Item | Verified value |
|---|---|
| Bucket / key | `s3://ris-upgrade-b01-source-262370457690-eu-central-1/pipeline-source/ris-upgrade-source.zip` |
| New VersionId | `s7mDUbZGyL_QX_3bPdtcs2nj2BdlaCUe` |
| Previous VersionId retained | `v0smgrpeYd8N58CxOZgTZfzRm4z.IYcM` |
| Versioning / current versions | Enabled; 2 versions, no delete markers; new version is latest |
| Bytes / SSE | 59,804,221 / `AES256` |
| ZIP SHA-256 (local and exact-version read-back) | `6979048f88eb27c765f49f3c5b4f4195a4b6fd883c17bbe8a0f43313748a67ea` |
| S3 ChecksumSHA256 | `aXkEj4jrJ8dl9J88W09BlaS2/Yg8F7vooPQzE3SKZ+o=` |
| Sidecar manifest SHA-256 | `71cc0a40ba21bbfcee35394148b0c02010d75d5c2619534bae006bdaa8e607b6` |
| Upload/read-back record SHA-256 | `5deba7bb44239f31c10f01f80809ff8940331fa8126d5da8df5f62db796aa205` |

Local files remain in `C:\Users\DCI-Student\AppData\Local\Temp\opencode\`:
`ris-codepipeline-buildspec-shell-fix-01.zip`, its original `.manifest.json`,
the `.zip.upload-manifest.json` read-back record, and
`ris-codepipeline-buildspec-shell-fix-01-readback.zip`.

## G02 — existing backend Terraform plan

Created a local, untracked variable file from the last reviewed pipeline
variables, changing only `approved_source_commit`,
`approved_source_version_id`, and `source_artifact_sha256` to the verified
package values above. Confirmed `enable_runtime_target_access=false` and all
optional Backup/Restore/Delta/Cleanup stage flags remain `false`; bucket/key,
pipeline name, and remaining input values are unchanged.

Used the already initialized isolated `TF_DATA_DIR` at
`C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-codepipeline-infra-03-tfdata`.
Its cached backend metadata matched S3 bucket
`ris-upgrade-b01-tfstate-262370457690-eu-central-1`, key
`pipeline/terraform.tfstate`, region `eu-central-1`, native S3 lockfile enabled.
Cleared inherited Terraform/workspace variables in the Terraform child process,
set only `TF_WORKSPACE=default`, and verified `terraform workspace show`.
Read-only state pull confirmed lineage
`0393159f-3998-0906-6757-dbbde4549931`, serial `1`; the lock object was absent
after planning. Terraform version was `1.17.0`.

The first PowerShell-wrapped plan invocation terminated in the shell wrapper
with an empty log and produced no plan file. It was not an automatic retry. A
single explicit subprocess plan invocation then completed successfully using
the same backend/workspace and variables. No Apply was run.

Saved plan:
`C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-codepipeline-shell-fix-01.tfplan`

**SHA-256:** `49292e966a24481a3e03fbb71632b1cba595abf88702d5acaa4e5889b291fb84`
(64 lowercase hexadecimal characters). Plan JSON and log are alongside it in
the same local Temp directory; none are committed.

### Plan review / safety result

Terraform reports **0 to add, 8 to change, 0 to destroy**. The saved plan JSON
was checked against an explicit allowlist. All eight actions are in-place
updates to these already-managed resources:

1. `aws_codebuild_project.preflight`
2. `aws_codebuild_project.upgrade["candidate"]`
3. `aws_codebuild_project.upgrade["build"]`
4. `aws_codebuild_project.upgrade["validate"]`
5. `aws_codebuild_project.upgrade["plan"]`
6. `aws_codebuild_project.upgrade["apply"]`
7. `aws_codebuild_project.upgrade["verify"]`
8. `aws_codepipeline.upgrade`

All seven planned existing CodeBuild projects resolve to `env.shell: bash` and
the exact approved source commit, VersionId, and archive SHA-256. All six
runtime-sensitive projects retain runtime target access `false`. The pipeline
update changes only the existing `ExecutionAuthorization` CustomData source
commit string; stage list is unchanged. Planned CodePipeline type remains V1
and execution mode remains `SUPERSEDED`. No IAM resource/policy change,
creation, replacement, deletion, optional stage enablement, source polling
change, runtime activation, target resource, or Apply is in the plan.

**Apply remains unauthorized.** The saved plan and its hash are presented for
separate exact-plan Apply approval. Any changed configuration/state or a
regenerated plan would require fresh review and a new hash.

## Tests and completion boundary

- Package ZIP CRC, local and S3 exact-VersionId read-back SHA-256, manifest,
  source commit, both Mays bundle hashes/heads, and prior-version retention:
  **PASS**.
- Terraform backend/workspace/state lineage, plan JSON allowlist, all planned
  CodeBuild shell/source/runtime settings, V1 stage preservation and no-IAM/no
  create/delete checks: **PASS**.
- No Terraform Apply, CodePipeline execution/retry, later gate approval,
  runtime target activation, or main merge occurred.

Report and audit log are the only repository changes for this deployment task.
