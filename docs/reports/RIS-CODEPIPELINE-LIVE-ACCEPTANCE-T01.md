# RIS-CODEPIPELINE-LIVE-ACCEPTANCE-T01

**Checkpoint:** SINGLE EXECUTION TERMINAL / PLAN FAILED / NO VALID PLAN
**Branch / base:** `integration/ris-upgrade-candidate-01` /
`5631ec807dc7487ab5bafaeab7b7c342a121f186`
**AWS caller:** account `262370457690`, IAM user `devnemo`, `eu-central-1`  
**Target:** workspace `ris-dev2`  
**One owner-authorized execution was run through Plan. No Exact-Plan Approval,
Apply, source upload, or infrastructure mutation occurred.**

## Live pipeline and source

- Existing pipeline `ris-upgrade-b01`: V1, version 11, `SUPERSEDED`;
  source polling disabled.
- Stage order is Source → ExecutionAuthorization → Preflight →
  CandidateEvidence → BuildPackage → Validate → Plan → manual Approval →
  Apply → Verify. All seven existing CodeBuild projects are present.
- Runtime target access is `true` in the deployed Plan/Apply/Verify projects;
  optional Restore/Delta/Cleanup remain disabled.
- Deployed source is pinned to RIS commit
  `daf2a4b24ff81792753c0923d8e2863506585a76`, S3 VersionId
  `i.jFmnNVR1ZEDGS5E95hNQ7gh1LMRztW`, and ZIP SHA-256
  `92c3ab3912a9acf3a146d0df5c0e1352cd97d6ab3b1d77ee88ef80fdbcea5102`.
  The exact-version download was hashed and its embedded manifest matched
  those pins. The pinned source commit is an ancestor of this checkpoint's
  branch HEAD. Its only non-documentation difference from HEAD is the
  project-config fallback for `orders_lifecycle` and `enable_agent_transport`;
  the live target SSM configuration explicitly supplies `disabled` and `false`,
  respectively, so the existing artifact remains suitable for this target
  execution. The target config is SSM `String` version 2, `identity_mode`
  `external`, and contains the existing identity/backend approval references.
- The one newly authorized execution
  `818047ba-53df-49f3-90fb-463f2a5b7934` is terminal `Failed` at Plan.
  Source, ExecutionAuthorization, Preflight, CandidateEvidence, BuildPackage,
  and Validate succeeded. Plan CodeBuild
  `ris-upgrade-b01-plan:e42beeaa-462d-4b21-8a3e-6bf842a982ab` failed; the
  execution cannot be resumed or retried. No additional execution is authorized
  by this checkpoint.

## Prior Plan failure and pre-install live state

The latest Plan CodeBuild was
`ris-upgrade-b01-plan:f7cb99e1-98fa-40dd-a150-83c01c7c68bc`. Source,
Preflight, CandidateEvidence, BuildPackage, and Validate passed. Plan refresh
then logged denied provider reads:

- `dynamodb:DescribeTable` on existing DEV2 tables;
- `iam:GetRole` on existing DEV2 workload roles; and
- `sqs:GetQueueAttributes` on `ris-dev2-dev-dlq`.

The Terraform output displayed `26 to add, 0 to change, 0 to destroy`, but
refresh had 403s and no valid plan manifest/hash or approval artifact was
produced. Treat that preview as **invalid for approval**; it is not evidence of
a no-op or a safe 26-create plan.

The live backend object was read directly (no Terraform backend operation):
lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial `133`, 166 resource
blocks / 172 instances / zero tainted instances. The lock table is ACTIVE.
Before the approved refresh-policy installation, the target role trusted the
pipeline deploy role and had only the backend/lock inline policy
`ris-dev2-upgrade-plan-backend`; it had no attached managed policies. No
`ris-dev2-apply-plan-*` temporary policies remained.
Pipeline deploy role permissions are scoped to pipeline artifacts/logs, exact
SSM read, and `sts:AssumeRole`; they do not supply target Terraform-provider
permissions.

## Refresh policy installation and Plan result

The owner-approved read/refresh policy in
`docs/reports/RIS-DEV2-APPLY-POLICY-01/recovery-refresh-read.json` was installed
as managed policy `arn:aws:iam::262370457690:policy/ris-dev2-plan-refresh-read`,
attached only to `arn:aws:iam::262370457690:role/ris-dev2-upgrade-execution`.
SHA-256:
`4d768684778b21eb8bb0183f12a10e1e208de3d05e65f6e4d7f3b3bed7f84121`.
AWS readback confirmed version `v1`, one attachment, and semantic match to the
approved local document. IAM simulation allowed all seven approved refresh
actions and returned `implicitDeny` for representative write probes
(`iam:PutRolePolicy`, `s3:PutObject`, `sqs:SendMessage`).

Despite those grants, the Plan refresh failed with additional provider read
denials not covered by the approved policy. Logged examples include
`s3:GetBucketVersioning`, `s3:GetEncryptionConfiguration`,
`s3:GetPublicAccessBlock` / `s3:GetBucketPublicAccessBlock`,
`s3:GetBucketCors`, `s3:HeadObject`, `iam:ListRolePolicies`,
`dynamodb:DescribeTimeToLive`, `sqs:ListQueueTags`, CloudWatch Logs
`DescribeLogGroups`, and API Gateway `GetApi` (`apigateway:GET`). Terraform
exited 1; no valid saved-plan manifest, hash, or approval artifact was produced.
The run therefore did **not** reach Exact-Plan Approval. The plan is invalid
for review and the preview is not approvable.

Do not broaden or modify the refresh policy without separate approval. Any
proposed additions must be reviewed for exact actions and resource scope first.

The prior four-policy Apply bundle was for a different plan (169 creates at
state serial 88), is stale, and was removed after its Apply failed. Do not
reattach it. The fresh plan must be generated and validated first; then prepare
and review a new plan-specific Apply/readback/Verify permission bundle, including
the prior known 403s (`s3:GetBucketPolicy` on `ris-dev2-dev-data` and
`iam:ListAttachedRolePolicies` on `ris-dev2-dev-analysis`). Exact-plan approval
must remain blocked until that permission set is approved and verified. No
Apply is authorized by this T01 checkpoint.

## Execution boundary

The single owner-authorized execution through Plan has been consumed. Do not
start another execution or install further IAM permissions without separate
authorization. Direct S3 state read after the failed run still shows lineage
`a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial `133`, and the same object
VersionId `nRjgpk2mev6W4RPzOuJsWSQUT1MUnUjW`; no state change is evidenced.
Apply, product acceptance, health changes, Cognito user creation, and exact-plan
approval remain unauthorized.

## Status

| Stage | Current evidence |
|---|---|
| Source | **Succeeded** — pinned S3 VersionId `i.jFmnNVR1ZEDGS5E95hNQ7gh1LMRztW` |
| ExecutionAuthorization | **Succeeded** — exact execution authorized |
| Preflight | **Succeeded** |
| CandidateEvidence | **Succeeded** |
| BuildPackage | **Succeeded** |
| Validate | **Succeeded** |
| Plan | **Failed** — additional read permissions denied; no valid saved plan |
| Exact-Plan Approval | Not reached; no valid plan/hash; stop gate remains closed |
| Apply | Not run |
| Verify | Not run |

`PIPELINE STAGES / FAILED / FIXED / APPROVAL READY`: **failed; no valid plan and
not approval ready**. The one authorized run is terminal. No further run or IAM
expansion is authorized here.
