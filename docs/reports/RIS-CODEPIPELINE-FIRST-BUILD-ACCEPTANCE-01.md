# RIS-CODEPIPELINE-FIRST-BUILD-ACCEPTANCE-01 — Controlled first-build record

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

## Execution outcome — RIS-CODEPIPELINE-FIRST-BUILD-ACCEPTANCE-02

Owner explicitly approved only the `ExecutionAuthorization` manual action for
the existing execution, with the four verification/build stages and the
automatic fail-closed Plan-stage attempt within a $5 ceiling. Immediately before
approval, repository base `774bfd3c1c8f66a7315772306bcf34dce35bfad8`, clean
worktree, caller/account, exact execution and sole active execution were
reverified. Source VersionId/hash/manifest pins matched. Runtime access was
false; target inputs were empty; the Plan buildspec's runtime guard preceded
Terraform installation, SSM and STS; build roles lacked target SSM/KMS/assume
role permissions. The configured compute timeout ceiling including Plan was
$2.775. Only this gate was approved at `2026-12-09T14:17:46.400+01:00`.

Execution `6deae2b8-8948-4359-b7b8-cace42b24384` then failed in Preflight. Its
CodeBuild ID is
`ris-upgrade-b01-preflight:81ee144e-450e-4971-89fb-ac88b8071397`; status
`FAILED`, compute `BUILD_GENERAL1_SMALL`, timestamps
`2026-12-09T14:17:47.787+01:00` through `14:17:56.363+01:00` (8.576 seconds
elapsed). CodeBuild's `buildDurationInSeconds` field was null. The log shows the
build command ran under `/bin/sh` and stopped immediately at
`set -euo pipefail` with `/codebuild/output/tmp/script.sh: 4: set: Illegal
option -o pipefail` (exit 2). Artifact upload then failed with `no matching
artifact paths found` because `handoff.json` was never produced. This is the
root-cause stop; no repair or retry was made.

### Results, artifacts and safety boundary

- `Source` and `ExecutionAuthorization` succeeded; source remained VersionId
  `v0smgrpeYd8N58CxOZgTZfzRm4z.IYcM`, SHA-256
  `5b0404af33acb1281efa3ea4195d6c35f5fc733b75d600a81f70ae426be7b9c0`.
- `Preflight` failed; `CandidateEvidence`, `BuildPackage`, `Validate`, `Plan`,
  `Approval`, `Apply` and `Verify` did not run. Thus the expected Plan-guard
  failure was **not reached or demonstrated**.
- Preflight produced no `handoff.json`; CodePipeline reports no output artifacts
  for its failed action. There are no candidate/module/package/validated
  artifacts, manifests, artifact hashes, or post-build provenance to verify.
  The source artifact was the only pipeline input; it is not a build output.
- No Terraform command, SSM/STS target call, runtime plan, subsequent approval,
  Apply, target activation, retry or new execution occurred. Runtime gates and
  target protections remain unchanged. The pipeline is terminal `Failed`.

### Compute cost evidence

The AWS Price List API rate for Linux `BUILD_GENERAL1_SMALL` in Frankfurt is
$0.005 per build-minute (effective 2026-12-01). The measured CodeBuild
start-to-end interval was 8.576 seconds, which falls in one billable minute
under minute-rounded on-demand compute billing: **$0.005 gross compute** for
this one Preflight build (before any account-level credits/free tier). The
CodeBuild API returned null for `buildDurationInSeconds`, so the billed duration
field itself is unavailable. Cost Explorer for 2026-12-09 currently reports
zero and `Estimated: true` for CodeBuild, indicating the day's billing data is
not yet final/available; it does not corroborate a settled charge yet. Therefore
$0.005 is the tariff-derived metered compute amount, not a finalized billing
ledger observation. Logs, S3, and request/transfer charges are not included.

**Acceptance disposition:** this run does not satisfy the acceptance condition
that previous stages pass and Plan's guard abort be demonstrated. Treat the
preflight failure as a stop, not as the expected successful Plan security test.
No retry, repair, further gate approval, runtime plan, Terraform Apply, target
activation or main merge was authorized or performed.

Console: https://eu-central-1.console.aws.amazon.com/codesuite/codepipeline/pipelines/ris-upgrade-b01/view?region=eu-central-1

Console: https://eu-central-1.console.aws.amazon.com/codesuite/codepipeline/pipelines/ris-upgrade-b01/view?region=eu-central-1
