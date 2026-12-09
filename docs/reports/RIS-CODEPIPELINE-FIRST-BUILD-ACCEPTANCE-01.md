# RIS-CODEPIPELINE-FIRST-BUILD-ACCEPTANCE-01 — Pre-authorization review

**Date:** 2026-12-09
**Base:** `eb6de89c0ca96370b3a0ea896cc8a1a319953414`
**Pipeline execution:** `6deae2b8-8948-4359-b7b8-cace42b24384`

## Current state and source provenance

Reverified the existing execution is `InProgress` at the manual
`ExecutionAuthorization` action. `RISSource` is `Succeeded`; CodePipeline's
actual artifact revision is `v0smgrpeYd8N58CxOZgTZfzRm4z.IYcM`, matching the
approved S3 object VersionId. The source key currently has exactly one version,
no delete marker; the sole version is latest. A fresh exact-version download
(59,728,760 bytes) SHA-256-matched
`5b0404af33acb1281efa3ea4195d6c35f5fc733b75d600a81f70ae426be7b9c0`.

No Authorization approval has been issued. No build stage has started, so
build results, build artifacts, artifact hashes and post-build provenance
evidence do not yet exist.

## Proposed authorized scope and controls

Before approval, the live stage order and first four CodeBuild project
configurations were reviewed:

| Stage | Project / compute | Timeout | Intended work |
|---|---|---:|---|
| Preflight | `ris-upgrade-b01-preflight`, Linux `BUILD_GENERAL1_SMALL` | 15 min | Verify S3 bucket versioning; download the approved VersionId; validate resolved source revision, exact artifact SHA/manifest and source commit; run offline preflight; emit handoff. |
| CandidateEvidence | `ris-upgrade-b01-candidate`, Linux `BUILD_GENERAL1_MEDIUM` | 90 min | Recheck source/config/pin provenance; verify pinned Mays candidate bundle; build candidate module; run `UPGRADE_GATE`; emit candidate evidence, module hashes and test report. |
| BuildPackage | `ris-upgrade-b01-build`, Linux `BUILD_GENERAL1_MEDIUM` | 60 min | Verify preflight/candidate evidence and lock; build from pinned runtime bundle; package source; emit package and build-handoff hashes. |
| Validate | `ris-upgrade-b01-validate`, Linux `BUILD_GENERAL1_MEDIUM` | 60 min | Unpack package, run offline preflight, `terraform init -backend=false`, validate/format-check root and generated module; emit validated package. |

The four associated CodeBuild roles were inspected: they grant artifact/source
S3 and scoped CloudWatch Logs access, with no `ssm:GetParameter`, `kms:Decrypt`,
or `sts:AssumeRole`. The live `Plan` and `Apply` projects both set
`RIS_RUNTIME_TARGET_ACCESS_ENABLED=false`; their target SSM parameter, target
role, expected target account and runtime backend values are empty. Their
buildspecs test the false runtime flag before SSM/STS/Terraform commands. The
later `Approval` stage is manual and precedes `Apply`.

**Stage-graph caveat:** the existing order is Source → ExecutionAuthorization
→ Preflight → CandidateEvidence → BuildPackage → Validate → Plan → Approval →
Apply → Verify. `Plan` has no manual gate between Validate and itself. If
Authorization is approved, the Plan CodeBuild action will automatically be
started after Validate; its first build command exits because
`RIS_RUNTIME_TARGET_ACCESS_ENABLED=false`, before Terraform installation,
SSM, role assumption or runtime planning. The pipeline therefore cannot
complete at Validate as configured; the expected Plan action is a fail-closed
build attempt. No runtime plan or Apply can execute under the verified current
settings. If the owner requires the Plan action not to be invoked at all, this
execution cannot provide that boundary without a separately approved pipeline
change. No such change was made.

## Cost estimate before Owner approval

AWS Price List API (`CodeBuild`, Linux On-Demand EC2, EU/Frankfurt; effective
2026-12-01) returns $0.005 per build-minute for `general1.small` and $0.01 for
`general1.medium`. AWS rounds EC2 build duration up to a minute. Based on the
configured project timeouts, the gross CodeBuild compute ceiling for the four
requested stages is:

| Stage | Timeout ceiling |
|---|---:|
| Preflight | $0.075 |
| CandidateEvidence | $0.90 |
| BuildPackage | $0.60 |
| Validate | $0.60 |
| **Total (four requested stages)** | **$2.175 (about $2.18)** |

No historical duration exists for these projects, so a defensible expected
runtime/cost cannot be calculated before they run; actual compute is billed
from rounded-up duration. Estimate excludes account discounts/free-tier use,
CloudWatch Logs, S3 artifact/request/storage, and transfer charges. The
automatic fail-closed Plan-stage build attempt is outside the four-stage total;
its medium compute rate is $0.01/minute and 60-minute timeout ceiling is
$0.60, though the guard should terminate before target operations. Pricing
source: [AWS CodeBuild pricing](https://aws.amazon.com/codebuild/pricing/)
and the AWS Price List API.

## Status

Still stopped at `ExecutionAuthorization`; no gate approval, build, Terraform,
retry, target activation or additional pipeline execution. Awaiting explicit
Owner decision after this scope/cost review. No build artifacts or artifact
hashes are claimed.

Console: https://eu-central-1.console.aws.amazon.com/codesuite/codepipeline/pipelines/ris-upgrade-b01/view?region=eu-central-1
