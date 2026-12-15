# RIS CodePipeline IAM Approval Bundle 02

Date: 2026-12-15  
Pipeline: `ris-upgrade-b01`  
Target execution role: `arn:aws:iam::262370457690:role/ris-dev2-upgrade-execution`  
Execution: `bf5913e5-a31b-46ab-80a9-10ce2b613815`  
Source: commit `59e851efe18a361fa56e6ebb0865d708d38e9f9a`, S3 VersionId
`7ZXInacXBoni1bt0WEJgCbMlBSyUUZN0`

## Approval state

This bundle contains an installable *candidate* read-only refresh policy for
owner review; it is not approved and has not been installed or attached.
Autopilot is not a prerequisite. The target-resource permissions were derived
from the pinned AWS provider source and AWS Service Authorization Reference,
not inferred from the unrelated pipeline Terraform plan.

The execution remains `InProgress` at its mandatory `ExecutionAuthorization`
manual action. The prior Plan/Apply values returned by `get-pipeline-state`
are from older executions and do not describe this execution. Do not approve
the manual action or advance it until the permission review and exact-source
execution authorization are complete.

## Verified cleanup

The active policy
`arn:aws:iam::262370457690:policy/ris-dev2-plan-refresh-read` is at default
version `v2`, attached once. Its resources do not include
`arn:aws:s3:::ris-dev2-dev-data`. No grant for that retired bucket is proposed
below. The older `recovery-refresh-read.json` is historical proposal evidence;
it still contains the retired bucket ARN and must not be reattached or treated
as the current policy.

## Previously observed Plan refresh denials

The CloudWatch Plan logs include these provider reads. This is a known-denial
set, not proof of completeness for the cleaned source/resource inventory:

| IAM action | Observed DEV2 resources |
|---|---|
| `iam:GetRole` | `ris-dev2-dev-analysis`, `ris-dev2-dev-agent`, `ris-dev2-lambda-role` |
| `iam:ListRolePolicies` | `ris-dev2-dev-analysis`, `ris-dev2-dev-agent`, `ris-dev2-lambda-role` |
| `dynamodb:DescribeTable` | Existing `ris-dev2-dev-*` tables, including `work-items`, `agent-state`, `user-profile`, `agent-catalog`, `entitlements`, and the other tables listed in the historical Plan log |
| `dynamodb:DescribeTimeToLive` | Existing tables named in the Plan log |
| `sqs:GetQueueAttributes`, `sqs:ListQueueTags` | `ris-dev2-dev-dlq` |
| `s3:GetBucketVersioning`, `s3:GetEncryptionConfiguration`, `s3:GetBucketPublicAccessBlock`, `s3:GetBucketCORS` | `ris-dev2-dev-documents`, `ris-dev2-dev-analysis-jobs`, `ris-dev2-dev-health-public`; historical logs also name `ris-dev2-dev-data`, which is deliberately excluded from this candidate |
| `logs:DescribeLogGroups` | `/aws/lambda/ris-dev2-dev-analysis`, `/aws/lambda/ris-dev2-dev-agent` |
| `apigateway:GET` | API `5lpgmsx8u4` (`arn:aws:apigateway:eu-central-1::/apis/5lpgmsx8u4`) |

`iam:ListAttachedRolePolicies` and
`dynamodb:DescribeContinuousBackups` are present in active policy v2 already.
An earlier Apply/Verify review identified `s3:GetBucketPolicy` on
`ris-dev2-dev-data`; that resource is excluded and that old Apply bundle is
not to be restored.

## Required approval sequence

1. Owner reviews a complete read-only refresh policy against the cleaned DEV2
   inventory and current source. Scope it only to
   `ris-dev2-upgrade-execution`; include no retired Data bucket and no write
   actions. The table above alone is insufficient to assert completeness.
2. Owner approves that exact policy document/hash. Install only after that
   approval, then read back the default version and single intended attachment
   and simulate representative write denials.
3. Separately authorize the pending `ExecutionAuthorization` action for the
   exact source/execution above. Do not start another execution.
4. Resume the same execution through Plan only after steps 1–3. If Plan
   succeeds, derive a fresh Apply/Verify bundle from that exact valid saved
   plan and its manifests. Obtain separate owner approval before any
   plan-specific write grants or Exact-Plan Approval.
5. Apply only the exact approved plan once; run Verify and record evidence.

No Apply/Verify permission bundle can yet be finalized: there is no valid
saved plan for this execution. No new execution, product change, architecture
change, redundant QA, Apply, or Verify is authorized by this report.

## Provider-derived refresh policy candidate

The candidate is
`docs/reports/RIS-CODEPIPELINE-IAM-APPROVAL-BUNDLE-02/refresh-read-candidate.json`.
It was derived against the exact DEV2 state snapshot (lineage
`a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial `134`, SHA-256
`e2b7751a6ec4df5f9ef68ee5308593d8f23cb437a3b3a538591196f128f9d61b`) and
the current source artifact (commit `59e851efe18a361fa56e6ebb0865d708d38e9f9a`,
S3 VersionId `7ZXInacXBoni1bt0WEJgCbMlBSyUUZN0`, SHA-256
`2b2d5a99eb083eeceb2e6493dc1fbdde1962ed076f48b31ca8afbd7b50206860`).

Provider source used: HashiCorp AWS provider `v6.67.0`, commit
`e449e05eb24b58213c3c4b2bd07d22b0ca9be443`, matching the Terraform lockfile.
The review followed the Read/find paths for all resource/data-source types in
the serial-134 state. AWS action/resource support was checked against the
AWS Service Authorization Reference JSON documents for API Gateway,
CloudWatch, DynamoDB, EC2, EventBridge, IAM, Lambda, CloudWatch Logs, S3, SQS,
and STS downloaded on 2026-12-15. IAM Access Analyzer `validate-policy`
returned no findings for the policy document.

The document contains only provider refresh/read actions. Resource ARNs are
derived from the state inventory; the only unavoidable `Resource: "*"`
permissions are the provider's `logs:DescribeLogGroups`, `ec2:DescribeRegions`,
and `sts:GetCallerIdentity` reads. `apigateway:GET` is constrained to the
current API and its child paths. The S3 bucket and object permissions cover
only the four current state buckets and the one managed object. The retired
`ris-dev2-dev-data` bucket is absent. No create/update/delete, IAM mutation,
state-write, or Apply permission is included.

Candidate policy SHA-256 (exact pretty-printed file bytes):
`0ffd593cd9f3190b3e5ea30e172787780c623dc93a7cc7d3543fe04cb2d827de`.
IAM's whitespace-excluded policy size is 5,993 characters, below the 6,144
character managed-policy limit. This exact hash and the execution/source pins
above are submitted for owner approval; do not install or authorize the
pipeline until approval is recorded.

## Installation and initial authorization evidence

The owner approved the exact current candidate SHA-256
`0ffd593cd9f3190b3e5ea30e172787780c623dc93a7cc7d3543fe04cb2d827de` and
separately approved the initial `ExecutionAuthorization` for the pinned
execution/source. Caller identity was `arn:aws:iam::262370457690:user/devnemo`;
the target role ARN and account matched the approval bundle.

Installed the candidate as default version `v3` of the existing managed policy
`arn:aws:iam::262370457690:policy/ris-dev2-plan-refresh-read`. No attachment
change was needed: readback confirms it remains attached exactly once, only to
`ris-dev2-upgrade-execution`. The returned v3 document is semantically
identical to the approved candidate; its file hash remains
`0ffd593cd9f3190b3e5ea30e172787780c623dc93a7cc7d3543fe04cb2d827de`.
Principal-policy simulation allows representative reads
(`dynamodb:DescribeTable` on the DEV2 work-items table and `s3:GetObject` on
the exact managed health object), and returns implicit deny for representative
application writes (`iam:PutRolePolicy`, `lambda:UpdateFunctionCode`,
`s3:PutObject` on the application object, and `dynamodb:PutItem` on the
work-items table). Read of `s3://ris-dev2-dev-data/forbidden` is also denied.

The owner-approved CodePipeline manual action
`ExecutionAuthorization/AuthorizeThisExactSourceExecution` was approved for
execution `bf5913e5-a31b-46ab-80a9-10ce2b613815` using its action token after
confirming its current source revision remained the approved S3 VersionId.
Execution passed Preflight but failed at CandidateEvidence before Plan.
This approval authorizes technical progression through Plan only. No
Exact-Plan Approval, Apply permission bundle, Apply, or Verify is authorized.

## CandidateEvidence failure diagnosis — execution stopped before Plan

The existing execution `bf5913e5-a31b-46ab-80a9-10ce2b613815` is terminal
`Failed`; no valid Terraform target plan was created. Candidate CodeBuild
`ris-upgrade-b01-candidate:9fe48806-cb2f-435b-83d2-e99cef38f042` completed
the mandatory `UPGRADE_GATE`, which reported 3,469 passed and 3 failed
RIS-native tests (other groups passed). Retrieved CodeBuild artifact
`ris-upgrade-b01/candidate_/dZaUtSN` and its `upgrade-gate.json`; no Plan,
Apply, or Verify artifact exists for this execution.

The failures are source/test-contract mismatches, not provider refresh
denials:

* `test_ris_dev2_identity_config.py::test_ris_dev2_identity_overlay_is_managed_and_non_secret`
  and `::test_installer_loads_only_the_dedicated_ris_dev2_overlay` expect
  `orders_lifecycle=managed`, while the exact pinned source overlay contains
  `orders_lifecycle=disabled`. Preserve `disabled`; changing it would violate
  the frozen DEV2 configuration and is outside this IAM/pipeline task.
* `test_preserved_ris_dev2_artifacts.py::test_19g2_override_paths_are_terraform_inputs_and_match_preserved_hashes`
  expects seven spaces in the `analysis_zip_path` assignment, while the
  pinned `terraform/main.tf` has a differently aligned but semantically
  equivalent assignment. The preserved artifact files and hashes are present
  in the source ZIP; the failure is the brittle text-spacing assertion.

No test was rerun, no source/pipeline configuration was changed, and no new
execution or stage retry was started. Retrying CandidateEvidence would repeat
the failed UPGRADE_GATE and is excluded by the no-redundant-QA constraint.
Because this V1 execution is terminal, it cannot advance to Plan as-is. Any
remediation requiring source changes and a new execution needs explicit
owner direction; a retry would require an explicit exception to the frozen
QA constraint. There is no plan-specific Apply/Verify approval package to
prepare. The installed read-only policy remains v3; no DEV2 application
mutation occurred.
