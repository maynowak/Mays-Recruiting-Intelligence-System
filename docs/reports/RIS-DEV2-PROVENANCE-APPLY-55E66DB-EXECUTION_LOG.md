# RIS-DEV2-PROVENANCE-APPLY-55E66DB — Execution Log

## Checkpoint 2 — G01 complete; G02 stopped at Exact-Plan Approval

- **Current status:** G01 COMPLETE; G02 PLAN SUCCEEDED; STOPPED at the
  separate Exact-Plan Approval. Approval was not granted; DEV2 Apply has not
  started.
- **Audit date/time:** 2026-12-12, 21:34 CET onward.
- **Git branch and HEAD:** `integration/ris-upgrade-candidate-01`,
  `b14ea65` (documentation-only audit update to follow). Requested base `b05b554`;
  compared execution-relevant source paths against that base and found no
  Terraform/pipeline/runtime changes (documentation-only commit after base).
- **Audit scope:** One explicitly approved Apply of the immutable saved
  provenance plan, followed by one approved V1 execution, initial exact-source
  Authorization approval, and pipeline execution through a valid DEV2 Plan.
  Stop before Exact-Plan Approval and DEV2 application Apply.
- **Completed audit sections:** G01 prechecks, Apply, and live provenance;
  G02 exact source/active-run prechecks, one V1 start, initial authorization,
  Source, Preflight, CandidateEvidence, BuildPackage, Validate, Plan, and
  exact-plan inspection.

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
  at 2026-12-12 21:33:09.238 CET. Preflight, CandidateEvidence, BuildPackage,
  Validate, and Plan all succeeded. CandidateEvidence reported zero failed
  groups. Plan build
  `ris-upgrade-b01-plan:f8857f3d-9184-4305-a4c3-93f9adc810b0` succeeded.
- The Approval stage is pending for this execution only; no approval response
  was submitted. The exact saved-plan artifact is in the existing pipeline
  artifact bucket, key `ris-upgrade-b01/saved_plan/oVP9By7`, VersionId
  `cHWos5gFKPRLmz8bQST3q3avnNDbhk9m`. Outer ZIP is 49,840,566 bytes. Its
  saved Terraform plan SHA-256 is
  `4480007a4791e24abd51658204a95804256dc9bd22c29b01fd6062fddf26b0e3`;
  manifest SHA-256 is
  `2bf63ddeaa0516001517e49e2e9900d7d2b97734f1a4ef660c03756b5dc514b3`.
  Manifest states account `262370457690`, region `eu-central-1`, workspace
  `ris-dev2`, lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial `88`,
  source revision `55e66db9e59b51fd05331b76a71fce1bff935f99`, and plan shape
  `178/0/0/0`. Terraform 1.17.0 JSON inspection independently confirmed 178
  creates, 0 updates/deletes/replacements, and 2 data reads.
- The plan's five S3 server-side-encryption configurations specify AES256
  (SSE-S3). All five planned SQS queues specify SQS-managed encryption with
  `kms_master_key_id=null` (SSE-SQS). No SSM parameter or KMS key resource is
  in the plan. No active DEV2 SSE-KMS configuration is indicated by the
  inspected plan values. Do not infer this validates all application
  permissions: the plan introduces numerous IAM roles/policies whose exact
  effective permissions still require an approval-grade review before any
  approval.
- Separate artifact-store observation: the saved-plan ZIP object is encrypted
  with AWS-managed S3 KMS key
  `arn:aws:kms:eu-central-1:262370457690:key/43f8f2c4-fe81-4d23-bf96-bd9604367694`
  (`KeyManager=AWS`), not a newly created customer-managed key. This is the
  existing CodePipeline artifact-store default; record as a review item against
  the frozen SSE-S3/SSE-SQS boundary, not as evidence of a new CMK. The artifact
  bucket also has versioning enabled.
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
- Plan CodeBuild log group:
  `/aws/codebuild/ris-upgrade-b01-plan`, stream
  `f8857f3d-9184-4305-a4c3-93f9adc810b0`.

- **Classification:** YELLOW — G01 passed; one V1 execution and plan completed;
  execution is intentionally held at Exact-Plan Approval. No approval or
  application Apply.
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
- **Open questions:** Approval-grade IAM policy scope review; resolve whether
  the pre-existing CodePipeline artifact-store SSE-KMS default is compatible
  with the frozen encryption boundary; obtain actual billing (not queried).
- **Risks:** A later gate may fail. The authorized execution is singular; do not
  start another execution or retry a terminal stage without new approval.
- **Recommended next actions:** Do not approve the pending action and do not
  start another execution. Keep this execution at Exact-Plan Approval until
  required review/authorization is explicitly supplied. No Apply is authorized
  by this checkpoint.
- **Current resume point:** execution
  `3fc3b712-e09a-4ad6-8b80-4e3c03b55607`, Approval action
  `e84b557a-2990-470a-b510-323f0e246d37` InProgress; Apply stage not started.

## Follow-up — 2026-12-13

- Read-only confirmation: branch remains `integration/ris-upgrade-candidate-01`;
  current head before this documentation update was `db703429f80f2da13ce8d43229ca489482d9beb7`.
  The single pipeline execution remains `InProgress` at its Exact-Plan
  Approval action; the Apply stage has no execution. No new run or approval
  was issued.
- SSM target-config check: the existing Plan CodeBuild project expects
  parameter type `String`; a read-only `ssm:GetParameter` metadata query
  returned live type `String` (match). The Plan buildspec reads this existing
  parameter before runtime preflight and plan creation. It is externally
  managed, so no `aws_ssm_parameter` resource is expected in the saved plan.
- Plan inventory recap: 178 creates, 0 updates/deletes/replacements. Major
  groups include 71 API Gateway routes, 19 DynamoDB tables plus 4 table items,
  5 S3 buckets, 5 SQS queues, 3 Lambda functions, and supporting CloudWatch,
  EventBridge, CloudFront, and IAM resources. IAM entries comprise 4 roles,
  21 inline policies, 1 managed policy, 1 attachment, and 2 policy-document
  data reads. Deployment therefore requires Terraform permissions for the
  planned service resources and IAM role/policy creation and `iam:PassRole`;
  exact effective application-policy permissions remain unreviewed. This is
  not approval to apply.
- Cost Explorer read (account-wide, unblended, 2026-12-01 through
  2026-12-12; end date 2026-12-13, so billing may be incomplete) returned
  $1.8839963339 total including tax and Cost Explorer charges. The observed
  CodeBuild, CloudWatch, S3, SQS, DynamoDB, and Lambda service lines sum to
  $0.8314828557. These are account-wide service totals, not attributable
  exclusively to this execution. G01 added no resources; the 178-resource
  DEV2 plan has not been applied, so it has incurred no DEV2 application
  resource charges. Treat $0.83 as a conservative observed-service reference,
  not a pipeline-only actual or a future monthly forecast. Actual incremental
  costs for this run cannot be isolated from this Cost Explorer result.
- Cost decision: observed account spend is below the $5 task ceiling, but the
  future DEV2 monthly run-rate is not established by this billing query and
  remains subject to usage, storage, and monitoring charges. Do not apply
  DEV2 resources on this evidence alone.
