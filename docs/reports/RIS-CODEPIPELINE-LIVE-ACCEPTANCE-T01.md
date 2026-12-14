# RIS-CODEPIPELINE-LIVE-ACCEPTANCE-T01

**Checkpoint:** PRE-EXECUTION / IAM APPROVAL REQUIRED  
**Branch / base:** `integration/ris-upgrade-candidate-01` /
`1f831ca9f558348d092ec666ea6f9dae3515effc`  
**AWS caller:** account `262370457690`, IAM user `devnemo`, `eu-central-1`  
**Target:** workspace `ris-dev2`  
**No new execution, IAM mutation, source upload, Terraform plan/apply, or
resource mutation was performed for this checkpoint.**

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
- No execution is active. The latest execution,
  `13fa0c1a-4504-456d-af68-222a8f37fbf2`, is terminal `Failed` at Plan; its
  one-time initial authorization is consumed. It cannot be resumed or retried.

## Latest failure and live state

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
The target role trusts the pipeline deploy role and currently has only the
backend/lock inline policy `ris-dev2-upgrade-plan-backend`; it has no attached
managed policies. No `ris-dev2-apply-plan-*` temporary policies remain.
Pipeline deploy role permissions are scoped to pipeline artifacts/logs, exact
SSM read, and `sts:AssumeRole`; they do not supply target Terraform-provider
permissions.

## IAM review and requested approval

The existing proposed read/refresh policy in
`docs/reports/RIS-DEV2-APPLY-POLICY-01/recovery-refresh-read.json` was reused;
it was not rewritten or installed. SHA-256:
`4d768684778b21eb8bb0183f12a10e1e208de3d05e65f6e4d7f3b3bed7f84121`.
It grants only read/refresh actions on exact DEV2 resources, including the
current denied table/role/queue reads and prior documented S3 bucket-policy,
role-attachment, DynamoDB backup-description, and CloudWatch alarm-tag reads.
IAM Access Analyzer `validate-policy` returned no findings. IAM custom-policy
simulation was attempted but the CLI rejected the whole policy input for
exceeding its 2,000-character input limit; no simulation PASS is claimed.

**Approval requested before the single new T01 execution:** authorize installing
this exact read-only policy as a separate managed policy attached only to
`arn:aws:iam::262370457690:role/ris-dev2-upgrade-execution`. No policy mutation
has occurred. This read policy alone does not authorize or enable Apply.

The prior four-policy Apply bundle was for a different plan (169 creates at
state serial 88), is stale, and was removed after its Apply failed. Do not
reattach it. The fresh plan must be generated and validated first; then prepare
and review a new plan-specific Apply/readback/Verify permission bundle, including
the prior known 403s (`s3:GetBucketPolicy` on `ris-dev2-dev-data` and
`iam:ListAttachedRolePolicies` on `ris-dev2-dev-analysis`). Exact-plan approval
must remain blocked until that permission set is approved and verified. No
Apply is authorized by this T01 checkpoint.

## Execution boundary

The owner has authorized one controlled new execution through the exact-plan
review gate, up to USD 5, with no extra billing. The existing failed execution
does not consume this new authorization, but it is terminal. Do not start the
one new execution until the exact refresh-policy approval above is received and
installed/read back; otherwise the known Plan refresh 403 would recur and waste
the execution budget. After a successful Plan, stop at the manual exact-plan
Approval, report the exact plan hash, state serial, lineage, account, workspace
and action shape, and present the separate Apply/Verify permission bundle for
approval. Never approve/apply a stale or different plan.

## Status

| Stage | Current evidence |
|---|---|
| Source | Existing pinned Linux artifact verified |
| ExecutionAuthorization | Prior execution passed; consumed |
| Preflight | Prior execution passed |
| CandidateEvidence | Prior execution passed |
| BuildPackage | Prior execution passed |
| Validate | Prior execution passed |
| Plan | **Failed** — target-role refresh permissions missing |
| Exact-Plan Approval | Not reached; no valid plan/hash |
| Apply | Not run |
| Verify | Not run |

`PIPELINE STAGES / FAILED / FIXED / APPROVAL READY`: **not ready for a new
execution yet**. Local code was not changed; the documented permission proposal
needs owner approval before the single authorized new run.
