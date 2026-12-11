# RIS CodePipeline Linux Verified Deployment Checkpoint

**Status:** PREPARED — upload and Terraform plan blocked pending separate owner approvals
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
- Recorded the release blockers and immutable QA evidence in the audit log.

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
- No AWS API was called for this checkpoint; no AWS mutation, upload,
  CodePipeline execution, Terraform plan/apply, or pin change occurred.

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
The source ZIP sidecar binds the ZIP to the RIS source SHA and both Mays pins.
Its `s3_version_id` is `OWNER_RECORDS_AFTER_VERSIONED_UPLOAD`, a placeholder,
not an S3 VersionId. The simulated handoff likewise states
`LOCAL_FIXTURE_VERSION_ID_NOT_S3_EVIDENCE`.

## PLAN

- **Not generated.** Terraform planning is gated on separate explicit plan
  approval. No plan hash exists and none is implied by the local fail-closed
  Plan-Guard test.
- The configured existing source destination is bucket
  `ris-upgrade-b01-source-262370457690-eu-central-1`, key
  `pipeline-source/ris-upgrade-source.zip`. No bucket status, account, or
  version was queried; do not treat these configured values as live-verified.
- Runtime target access defaults to `false`; optional Backup, Restore, Delta,
  and Cleanup stages default to disabled. Keep them disabled.
- Once separately authorized, planning must target the existing CodePipeline
  V1 and CodeBuild projects only. Reject any plan with IAM expansion, resource
  creation/replacement/deletion, or other out-of-scope change. Review the exact
  saved-plan SHA-256 before any separate Apply approval. No Apply is authorized
  here.

## COMMITS

- Verified Linux evidence source commit: `5d8928fabd6e79459a94c59622b532cd187e0f44`.
- This checkpoint/report commit is documentation-only; it does not change the
  tested source archive or its bound SHA.
- No Mays pin change, main merge, or runtime promotion.

## NEXT

1. Owner explicitly approves one upload of the exact source ZIP to the
   configured versioned S3 bucket/key.
2. Record returned S3 VersionId; perform object-version read-back and verify
   SHA-256 equals
   `82facc007419546869c4c818bc2a7e4bc71d8920c5b8ff41a9cbd38fedc7b6b8`;
   update the source manifest/handoff with actual S3 evidence.
3. Obtain separate Terraform plan approval, verify AWS account/region and
   existing state context, then create and review the plan with access/stages
   disabled. Present its exact plan hash for Apply authorization.
4. No Apply, pipeline execution, pin promotion, or main merge without separate
   approval.
