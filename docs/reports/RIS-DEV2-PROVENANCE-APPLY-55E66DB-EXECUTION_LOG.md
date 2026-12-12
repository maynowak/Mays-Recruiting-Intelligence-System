# RIS-DEV2-PROVENANCE-APPLY-55E66DB — Execution Log

## Checkpoint 1 — G01 complete; G02 running

- **Current status:** G01 COMPLETE; G02 IN PROGRESS at CandidateEvidence.
- **Audit date/time:** 2026-12-12, 21:34 CET onward.
- **Git branch and HEAD:** `integration/ris-upgrade-candidate-01`,
  `d863fd1ac848d427fa4e8c0fef2871b82d3122c2`. Requested base `b05b554`;
  compared execution-relevant source paths against that base and found no
  Terraform/pipeline/runtime changes (documentation-only commit after base).
- **Audit scope:** One explicitly approved Apply of the immutable saved
  provenance plan, followed by one approved V1 execution, initial exact-source
  Authorization approval, and pipeline execution through a valid DEV2 Plan.
  Stop before Exact-Plan Approval and DEV2 application Apply.
- **Completed audit sections:** G01 prechecks, Apply, and live provenance;
  G02 exact source/active-run prechecks, one V1 start, initial authorization,
  Source and Preflight.

### Actual findings

- AWS caller verified as `arn:aws:iam::262370457690:user/devnemo`,
  account `262370457690`, region `eu-central-1`.
- The initially inherited process setting `TF_WORKSPACE=ris-dev2` selected an
  unrelated workspace during a read-only check. No Apply occurred during that
  check. With `TF_WORKSPACE=default`, the live backend matched the approved
  state lineage `0393159f-3998-0906-6757-dbbde4549931` and serial `11`.
- Saved plan:
  `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-codepipeline-provenance-55e66db.tfplan`;
  SHA-256
  `7d6a9166ba48eababf138617ee34d83a856be34be04accfab68c6fb37bec84fe`.
  Terraform 1.17.0 showed 0 create / 8 in-place update / 0 delete / 0 replace.
- Applied that saved plan exactly once. Terraform reported 0 added, 8 changed,
  0 destroyed. Live state remains lineage
  `0393159f-3998-0906-6757-dbbde4549931`, serial advanced to `12`.
- Read-only live inspection of all seven CodeBuild projects confirmed:
  source commit `55e66db9e59b51fd05331b76a71fce1bff935f99`, source S3 VersionId
  `x33pBNrgDNQu0vPR_nVRrv2F68IKRjVM`, source SHA-256
  `e41835ac91d1a9fa9377e47dfe81d3cb9382b427903150e8ba5c8a73bf41fad2`,
  runtime Mays pin `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`, and unpromoted
  candidate pin `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`.
  Existing CodePipeline remains V1 (pipeline version 9), with the exact-plan
  Approval still separate.
- Before start, read-only checks confirmed no active execution and that the
  approved source version was the latest version of the configured S3 object.
  Started exactly one V1 execution without a source-revision override:
  `3fc3b712-e09a-4ad6-8b80-4e3c03b55607`. Its Source action resolved to the
  approved VersionId. The initial `ExecutionAuthorization` was approved once
  at 2026-12-12 21:33:09.238 CET. Preflight build
  `ris-upgrade-b01-preflight:9cf6c311-806d-4379-b37e-7cdf2d8db319` succeeded.
  Candidate build `ris-upgrade-b01-candidate:251c4bb2-6445-4248-a5d2-e9ee68d9cc0f`
  is running; no Candidate result is claimed yet.
- No Exact-Plan Approval, DEV2 application Apply, second execution, source
  upload, pin promotion, or new KMS/CMK/CloudTrail/WAF/IAM/Cognito change has
  occurred.

### Evidence / file references

- `docs/AI_AUDITLOG.md` — approved upload/plan receipt, historical fixes, and
  prior failed execution diagnosis.
- `docs/reports/RIS-CODEPIPELINE-HISTORY-RECONCILIATION-01.md` — reconciled
  history and frozen decisions.
- AWS read-only results: STS identity, pipeline state/versions, seven CodeBuild
  project environment variables, S3 object versions, active execution list,
  pipeline state lineage/serial, and build/action statuses.
- Candidate CodeBuild log group:
  `/aws/codebuild/ris-upgrade-b01-candidate`, stream
  `251c4bb2-6445-4248-a5d2-e9ee68d9cc0f`.

- **Classification:** YELLOW — G01 passed; G02 is still running; no application
  plan has yet been reviewed.
- **Terraform checks executed and results:** saved-plan `terraform show -json`
  matched exact scope; backend `terraform state pull` verified the approved
  lineage/serial before Apply and serial 12 after. Apply succeeded once,
  0/8/0/0. No new plan was created.
- **Git status at checkpoint:** clean before this execution-log update.
- **Files changed:** this execution log and `docs/AI_AUDITLOG.md`.
- **Explicit no-change confirmation:** no product, DEV2 application
  configuration, identity, security service, pin, or source object was changed
  by this checkpoint beyond the expressly approved pipeline provenance Apply.
- **Costs:** actual billing is not yet available/queried (UNKNOWN). The Terraform
  plan added no resources; incremental persistent infrastructure cost from its
  8 in-place updates is estimated at $0. CodeBuild and storage/log costs remain
  pending final durations and are not represented as actual charges. Existing
  audit entries use estimates, not settled billing.
- **Open questions:** CandidateEvidence/build stages and the DEV2 plan have not
  completed.
- **Risks:** A later gate may fail. The authorized execution is singular; do not
  start another execution or retry a terminal stage without new approval.
- **Recommended next actions:** Continue monitoring this same execution; obtain
  complete logs on any failure; if successful, inspect the saved plan and stop
  at its Exact-Plan Approval.
- **Current resume point:** execution
  `3fc3b712-e09a-4ad6-8b80-4e3c03b55607`, CandidateEvidence in progress.
