# RIS CodePipeline Linux Verified Deployment Checkpoint

**Status:** LIVE BUILD ACCEPTANCE PASSED TO EXPECTED TARGET-ACCESS GUARD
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
  and guardrail allowlist before apply.
- Applied exactly the explicitly approved saved plan once, then performed only
  read-only AWS verification. No pipeline execution or build was started.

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
  object upload. G02 applied the reviewed pipeline configuration. No
  CodePipeline execution or pin change occurred.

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
- The saved plan was applied once under the separate exact-plan approval
  recorded below. No further apply is authorized by this record.

## G02/G03 — approved apply and read-only acceptance (2026-12-11)

- Pre-apply checks matched the approval: branch HEAD `6e34915bfb726351c9c655344bfcd8bba5506cd6`,
  profile `default` caller `devnemo` / account `262370457690`, region
  `eu-central-1`, workspace `default`, state lineage
  `0393159f-3998-0906-6757-dbbde4549931`, serial 2, no active lock, and exact
  plan SHA-256
  `729b6accb86f760c744a4f8638c972d0279851a21af60f93a7df65e7d8f47065`.
- Terraform applied that saved plan exactly once: **0 added, 8 changed,
  0 destroyed**. The state advanced to serial 3 with the same lineage.
- Read-only CodeBuild comparison matched all seven live project configurations
  to the reviewed plan. Each project carries source commit
  `5d8928fabd6e79459a94c59622b532cd187e0f44`, S3 VersionId
  `QhwPJWkwVuItqJLln6wiABDuF3TbrRVG`, source SHA-256
  `82facc007419546869c4c818bc2a7e4bc71d8920c5b8ff41a9cbd38fedc7b6b8`,
  runtime Mays pin `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`, and candidate
  pin `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`.
- The applied Bash buildspecs use `env.shell: bash`. The candidate buildspec
  installs from the corrected `requirements-pipeline.txt` operational
  dependency profile. This is configuration verification only; no build was
  run.
- Live checks matched all four existing inline IAM policies to the pre-apply
  state and found no attached-policy changes. Runtime target access and optional
  Restore/Delta/Cleanup flags remain `false`; pipeline is V1, source polling is
  `false`, and both `ExecutionAuthorization` and `ApproveExactSavedPlan` gates
  remain.
- CodePipeline still reports only the three prior, completed Failed execution
  IDs; no new execution was started by apply. Source object version and
  read-back SHA remain as recorded above. Runtime/candidate pins were not
  promoted or changed.
- **Acceptance boundary:** configuration deployment is verified and ready for
  a separately authorized live build acceptance. This task did not trigger the
  pipeline, approve a gate, or run a build.

## COMMITS

- Verified Linux evidence source commit: `5d8928fabd6e79459a94c59622b532cd187e0f44`.
- This checkpoint/report commit is documentation-only; it does not change the
  tested source archive or its bound SHA.
- No Mays pin change, main merge, or runtime promotion. Report and audit updates
  are documentation-only.

## LIVE ACCEPTANCE — 2026-12-11

### DID

- Confirmed no active execution before starting exactly one authorized live
  acceptance execution, `ec49e6be-df77-482b-8517-c3877e5eaa09`, against the
  exact S3 source VersionId above. The V1 pipeline rejected the V2-only source
  revision parameter before execution creation; the subsequent start used the
  V1-compatible call and the resulting execution resolved to the expected
  VersionId.
- Approved only that execution's `ExecutionAuthorization` gate, whose scope
  was technical preflight/build/plan acceptance. The exact-plan approval gate
  was not approved.
- Source and Preflight passed. CandidateEvidence failed in CodeBuild
  `ris-upgrade-b01-candidate:5e0fdac3-3579-4368-80fa-c2a81a1eb49a`; its
  CloudWatch log and uploaded failure artifact were inspected.
- Diagnosed Terraform formatting drift: the generated module's only differing
  locked files were `main.tf` and `variables.tf`. Candidate Builder invokes
  `terraform fmt` when available. Terraform 1.17.0 locally reproduced both
  approved LF-normalized hashes; the build image's ambient formatter had
  rewritten them. No retry was run.
- Updated `upgrade/pipeline/buildspec-candidate.yml` to install the existing
  checksum-verified Terraform 1.17.0 before module builds and added ordering /
  version regression assertions in
  `tests/test_upgrade_pipeline_dependency_profile.py`.
- Focused test: `7 passed`. Created and inspected a saved Terraform plan; its
  SHA-256 is
  `522b0a5c6a9b797270db0c5218a179f1ff3a0baf222b2e742a0175d68df9529e`.

### DONE / FAILED / FIXED

- **Initial attempt FAILED:** live CandidateEvidence; see the failure evidence
  above. Its retry SUCCEEDED after the formatter fix was applied.
- **FIXED and deployed:** candidate formatter is pinned to checksum-verified
  Terraform 1.17.0. The exact approved plan changed only
  `aws_codebuild_project.upgrade["candidate"]`; apply completed once with
  0 add / 1 change / 0 destroy, advancing the same state lineage to serial 4.
  Read-only live inspection confirmed the 1.17.0 install/version check precedes
  both module builds.
- Retried `CandidateEvidence` once on the same execution (no duplicate). The
  Candidate CodeBuild retry succeeded for the same S3 source VersionId.
- The following `BuildPackage` stage then FAILED: its buildspec reads
  `$CODEBUILD_SRC_DIR_preflight/handoff.json`, but the pipeline did not declare
  `preflight` as an input artifact. CodeBuild reported `CODEBUILD_SRC_DIR_preflight:
  unbound variable`. Logs were inspected immediately.
- **FIXED locally:** `BuildPackage` now declares the existing `preflight`
  artifact as an input; the pipeline contract test covers this dependency.
  Focused pipeline tests: **16 passed**.
- Saved and inspected a separate Terraform plan for this wiring fix. It changes
  only `aws_codepipeline.upgrade` in place to add the existing `preflight`
  artifact to `BuildPackage`; plan shape is 0 add / 1 change / 0 destroy /
  0 replace. Plan path:
  `%LOCALAPPDATA%/Temp/opencode/ris-codepipeline-buildpackage-preflight-input-01.tfplan`;
  SHA-256 `9274bcf4edbf4a7fb0dd6ca35ceed3fd0ad076322c8ba1461da64a1846d88e8f`.
- Applied this second approved plan exactly once: 0 add / 1 change / 0 destroy;
  state serial advanced to 5. Live pipeline version 4 now declares all three
  expected BuildPackage inputs (`source`, `candidate_evidence`, `preflight`),
  and Preflight outputs the `preflight` artifact.
- The failed BuildPackage action belongs to execution pipeline version 3.
  The one requested retry was rejected with `StageNotRetryableException`
  because the pipeline definition changed after the action failed. No retry
  action ran, and no new pipeline execution was started. Resuming this exact
  execution is technically blocked; a new execution would conflict with the
  no-duplicate instruction and requires separate explicit authorization.
- DEV2 target access, exact-plan pipeline gate, optional stages, and candidate
  pin promotion remain untouched.

### STATUS AT THAT CHECKPOINT

- The failed v3 execution could not be retried after the pipeline update. The
  owner subsequently authorized one new v4 execution; its outcome is recorded
  in the following section.

## FINAL V4 ACCEPTANCE RUN — 2026-12-12

### DID / DONE

- Confirmed no active execution, source object VersionId, and exact-version
  read-back SHA-256 before the single v4 start. Source remained
  `QhwPJWkwVuItqJLln6wiABDuF3TbrRVG`, SHA-256
  `82facc007419546869c4c818bc2a7e4bc71d8920c5b8ff41a9cbd38fedc7b6b8`.
- Checked all 15 artifact producer/consumer edges across Source, Preflight,
  CandidateEvidence, BuildPackage, Validate, Plan, Approval, Apply and Verify.
  The ExecutionAuthorization and exact-plan Approval gates remain present.
- Started exactly one pipeline v4 execution:
  `00c3cc8b-3b49-4d49-99ec-5377c41ba111`. After Source succeeded with the exact
  approved version, approved only this execution's initial authorization for
  technical preflight/build/plan.
- Preflight, CandidateEvidence, BuildPackage and Validate all succeeded.
  CandidateEvidence succeeded with the pinned formatter; BuildPackage
  succeeded with the declared `preflight` input; Validate succeeded.
- Plan stopped as expected, exit code 2, with
  `TARGET ACCESS STOP: runtime target access is disabled`. CodeBuild logs
  confirm the guard exits before Terraform initialization, parameter access,
  role assumption, or target-state access.
- No Approval, Apply or Verify action ran. Runtime target access remains
  `false`; Restore/Delta/Cleanup remain `false`; no IAM or target changes.

### COST / FAILED / NEXT

- Before starting, the timeout-bound CodeBuild estimate was $2.775
  (Preflight 15 min at $0.005/min; CandidateEvidence 90 min, BuildPackage,
  Validate and Plan 60 min each at $0.01/min). With a 50% reserve and $0.25
  allowance for logs/artifacts, estimated maximum was **$4.4125**, within the
  authorized $5 cap. This excludes no pipeline-triggered infrastructure
  mutations; the Plan guard prevented target calls.
- **FAILED intentionally at Plan:** this is the configured fail-closed boundary,
  not an unexplained build failure. The pipeline execution is terminal Failed
  at Plan, as expected while DEV2 target access is disabled.
- No further apply, approval, retry or new execution is authorized by this
  checkpoint. Further DEV2 end-to-end execution requires separate explicit
  authorization to change/enable target access and approve the exact plan.
