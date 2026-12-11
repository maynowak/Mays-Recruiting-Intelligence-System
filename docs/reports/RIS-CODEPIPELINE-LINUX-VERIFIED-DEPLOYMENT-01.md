# RIS CodePipeline Linux Verified Deployment Checkpoint

**Status:** G01 COMPLETE; G02 PLAN REVIEWED — saved plan only, no apply authorized
**Recorded:** 2026-12-11
**QA run:** [48533096989](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/48533096989)

## DID

- Bound the successful Linux/Python 3.12.16 evidence to RIS source commit
  `5d8928fabd6e79459a94c59622b532cd187e0f44`.
- Confirmed runtime Mays-Orders pin remains
  `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`; QA candidate remains
  `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`. No promotion.
- Inspected the existing reproducible source ZIP, candidate lock evidence,
  local buildspec acceptance result, build handoff, and deployment/validated
  package artifacts. No Linux tests were rerun.
- Completed the explicitly approved one-time S3 source upload and exact-version
  read-back; recorded the immutable receipt in the audit log.
- Generated and reviewed the saved Terraform plan against the approved resource
  and guardrail allowlist. No apply or pipeline execution occurred.

## DONE

- GitHub Actions run `48533096989` succeeded against the exact RIS commit above.
- Local-only buildspec simulation reported Preflight, CandidateEvidence,
  BuildPackage, and Validate as PASS; disabled Plan-Guard returned its
  expected fail-closed exit 2. This is simulation, not live S3 evidence.
- Candidate artifact lock matched: 47 files;
  manifest SHA-256 `88874bcc0068623a7d53015c6b65de595490faa7a0d0299a161da1383290fe04`;
  module tree SHA-256
  `1703871686fc028a9fb463c249e6ae15a9ab813fec81a404e743c1e4b81f4e0f`;
  Lambda ZIP SHA-256
  `1df44a8d110e3b60604bdc55c9311a027d7a53f18177dac1b58810466bf3f656`.
- UPGRADE_GATE passed. RIS native: 3,434 passed, 0 failed, 134 skipped;
  skipped credential/environment-dependent tests remain skips. Remaining
  groups also passed: Mays Lambda 577, module builder 152, installer 98,
  seed tools 28, Cognito backup 2, XRepo Contract 133 (+4 subtests),
  XRepo E2E 40, RIS Builder Contract 58, generated artifact 9.
- No Linux QA was rerun. G01 was the only AWS mutation: one versioned source
  object upload. No CodePipeline execution, Terraform apply, or pin change
  occurred.

## ARTIFACTS

Evidence is retained in the downloaded GitHub Actions artifact for run
`48533096989` (artifact name
`ris-mays-compatibility-qa-5d8928fabd6e79459a94c59622b532cd187e0f44`). Local
download root:
`%LOCALAPPDATA%\Temp\opencode\ris-codepipeline-depfix-01-fixture\qa-48533096989\ris-mays-compatibility-qa-5d8928fabd6e79459a94c59622b532cd187e0f44\`.

| Artifact | SHA-256 | Evidence path (under run artifact) |
|---|---|---|
| Reproducible source ZIP, 67,309,752 bytes | `82facc007419546869c4c818bc2a7e4bc71d8920c5b8ff41a9cbd38fedc7b6b8` | `release-source/release/ris-upgrade-source.zip` |
| Source ZIP sidecar manifest | `231417458d5d23b3abff9e1b5253e6fdb909d2bf2a5f95aa1ec843bcd9ac3934` | `release-source/release/ris-upgrade-source.zip.manifest.json` |
| Build deployment package, 59,777,706 bytes | `218b2e13b3622960d5e98eacdb75c828b84ed871e8e1ac364204683d35d3abf2` | `local-buildspec-acceptance-48533096989-1/build-artifacts/deployment-package.zip` |
| Validate package, 59,777,706 bytes | `218b2e13b3622960d5e98eacdb75c828b84ed871e8e1ac364204683d35d3abf2` | `local-buildspec-acceptance-48533096989-1/validate-artifacts/validated-package.zip` |

The downloaded deployment package and validated package have identical SHA-256.
The source ZIP manifest binds the ZIP to the RIS source SHA and both Mays pins.
The exact uploaded object version was read back from S3 and independently
hashed; its actual version ID and checksum are recorded below and in the audit.

## G01 — versioned source upload

- Caller: profile `default`, IAM user `devnemo`, account `262370457690`, region
  `eu-central-1`.
- Destination: `s3://ris-upgrade-b01-source-262370457690-eu-central-1/pipeline-source/ris-upgrade-source.zip`.
- Uploaded once using the existing Linux-verified ZIP; no rebuild.
- S3 VersionId: `QhwPJWkwVuItqJLln6wiABDuF3TbrRVG`; size: 67,309,752 bytes;
  SSE-S3 AES256; S3 full-object checksum (base64):
  `gvrMAHQZVGhpxMgYvCp+S8cdiSDFuP9BqcvTj+3Htrg=`.
- Read-back SHA-256:
  `82facc007419546869c4c818bc2a7e4bc71d8920c5b8ff41a9cbd38fedc7b6b8`;
  ZIP CRC passed and embedded RIS/runtime/candidate pins matched the approved
  values. Runtime remains `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`;
  candidate remains `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`, not promoted.
- Versioning is enabled; all three object versions remain, with no delete
  markers. Bucket public-access block and TLS-only policy were verified.
  CodePipeline source polling remains `false`; bucket notifications are empty
  and no pipeline execution was started by this upload.

## PLAN

- Saved plan: `%LOCALAPPDATA%\Temp\opencode\ris-upgrade-linux-verified-deployment-01.tfplan`
  (58,734 bytes), SHA-256
  `729b6accb86f760c744a4f8638c972d0279851a21af60f93a7df65e7d8f47065`.
- Terraform v1.17.0; isolated `TF_DATA_DIR`, workspace `default`, backend
  `ris-upgrade-b01-tfstate-262370457690-eu-central-1` / key
  `pipeline/terraform.tfstate`; state lineage
  `0393159f-3998-0906-6757-dbbde4549931`, serial 2. No lock was present before
  planning.
- Plan summary: **0 add, 8 in-place change, 0 destroy, 0 replace**. Changes are
  exactly seven existing CodeBuild projects (`preflight`, `apply`, `build`,
  `candidate`, `plan`, `validate`, `verify`) and existing CodePipeline V1
  `ris-upgrade-b01`. Source commit, S3 VersionId and ZIP SHA are updated; the
  corresponding source/buildspec and exact-source authorization text changes
  are in scope. No IAM resource changes or IAM policy expansion are present.
- `PollForSourceChanges=false`; the `ExecutionAuthorization` and exact saved-plan
  `Approval` gates remain. Runtime target access and optional Backup, Restore,
  Delta and Cleanup flags are false; no optional stages appear in the pipeline.
- Plan is reviewed and applyable but **not approved for apply**. Stop before
  apply, pipeline execution, pin promotion, or main merge. A separate exact-plan
  apply approval would be required.

## COMMITS

- Verified Linux evidence source commit: `5d8928fabd6e79459a94c59622b532cd187e0f44`.
- This checkpoint/report commit is documentation-only; it does not change the
  tested source archive or its bound SHA.
- No Mays pin change, main merge, or runtime promotion. Report and audit updates
  are documentation-only.

## NEXT

1. Retain the report, audit and exact saved-plan SHA as the review record.
2. Stop here pending a separate explicit authorization of this exact plan for
   apply; do not execute the pipeline as part of this task.
