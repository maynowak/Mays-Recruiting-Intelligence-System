# RIS-FINAL-APPLY-POLICY-IMPLEMENTATION-01

**Status: APPLY FAILED / NO RETRY AUTHORIZED / TEMPORARY POLICIES REMOVED**

Base commit: `305ee09e16ef92c27ab6f526a988a17ba612cb21`
Pipeline execution: `c1240ba8-4e5d-4a53-8af9-5d3f0412610d`
Plan SHA-256: `51050ad9d664b86358375a1ee7ab4771f6cf14492b8ce7437f90a14c2ce7f151`
Plan: 169 create / 0 update / 0 delete / 0 replace; state serial 88.
Target role: `arn:aws:iam::262370457690:role/ris-dev2-upgrade-execution`

The plan was read directly from the protected existing `terraform show -json`
output. Its 169 actions are all creates. The saved plan hash was rechecked and
the existing V1 pipeline remains `InProgress`; no pipeline approval, IAM
mutation, plan change, repackaging, or QA was performed.

## Policy bundle

The complete identity policy is split into four customer-managed policies
because one document would exceed IAM's 6,144-character managed-policy
limit. Each document is below that limit after whitespace is excluded.

| File | Policy name to install | Compact chars | SHA-256 |
|---|---|---:|---|
| `docs/reports/RIS-DEV2-APPLY-POLICY-01/data.json` | `ris-dev2-apply-plan-data` | 5,405 | `fa530b24c1caae7b9585231ab4004fc79143c446a99a1a9e0d8399c6920a0683` |
| `docs/reports/RIS-DEV2-APPLY-POLICY-01/observability.json` | `ris-dev2-apply-plan-observability` | 1,666 | `b5e942ad55e23fb69085e113c54300b512a285b35aa92289fa5263a591a37d16` |
| `docs/reports/RIS-DEV2-APPLY-POLICY-01/runtime.json` | `ris-dev2-apply-plan-runtime` | 2,337 | `1a956d45c70aa06ba6cf524aa002b5adaa90cab42711a5c6c791417a040dfe1f` |
| `docs/reports/RIS-DEV2-APPLY-POLICY-01/iam.json` | `ris-dev2-apply-plan-iam` | 1,767 | `194db4ceb080fcac024c7337e4885630a7cff9cef2c0bfd97e3cc238233dc6bc` |

The policy bundle is additive to the target role's existing backend-read/lock
policy. State `s3:PutObject` is limited to
`arn:aws:s3:::ris-dev2-tf-state-dev/env:/ris-dev2/dev/terraform.tfstate`;
there is no state delete permission. App S3 object access is only to the
planned `health.html` object. DynamoDB seed `PutItem` is limited to the four
planned catalog partition keys.

IAM grants are limited to the four workload roles, the one planned managed
policy and the planned inline policy operations. There is no permission to
change the target execution role, create policy versions, detach policies,
change trust policies, or administer IAM generally. `iam:PassRole` names only
the three Lambda roles actually used by planned functions and requires
`iam:PassedToService=lambda.amazonaws.com`; the analysis role is excluded.
CloudFront, Cognito, WAF, CloudTrail and KMS actions are absent.

## Static validation and simulation

- AWS IAM Access Analyzer `validate-policy` returned **zero findings** for
  all four documents. Results are retained as the `.validation.json` sidecars.
- The IAM Policy Simulator evaluated each policy statement's actions against
  its listed resource ARNs, supplying request context for the
  `iam:PassRole`, IAM policy attachment, DynamoDB leading-key, Lambda event
  source, and API Gateway request-tag conditions: **27 positive evaluations
  allowed** (32 individual action/resource evaluations, including the 5
  negative controls).
- Five negative controls were `implicitDeny`: state writes to another key,
  state deletion, `PassRole` of the analysis role, `PassRole` to EC2, and
  creation of an unplanned IAM role.
- Results are in `docs/reports/RIS-DEV2-APPLY-POLICY-01/simulation-results.json`.
- Simulation is not an authorization decision for the live role: it evaluates
  the supplied identity-policy statement(s), not the role's full effective
  permissions. It does not account for SCPs, permissions boundaries, session
  policies, resource policies, service-specific runtime checks, or all
  provider-side request context. Create operations were simulated against
  planned ARNs and representative condition values; the simulator cannot
  establish that every provider API call will succeed.

Unavoidable broad/resource-unknown entries are isolated: `logs:DescribeLogGroups`
is a list operation with no resource-level authorization; Lambda event-source
mapping creation has `Resource:"*"` but is conditioned on the exact planned
function ARN. Event-source mapping read is limited to the target account,
region, and mapping ARN pattern. API Gateway child-creation paths use a
server-generated API ID; only POSTs to authorizer/integration/route/stage
collections are allowed, and creation of the API itself requires the planned
`Project=ris-dev2` request tag. API Gateway GET is read-only. No API Gateway
PATCH or DELETE permission is included.

**IAM deployment limitation:** IAM cannot constrain the JSON body accepted by
`iam:PutRolePolicy` or `iam:CreatePolicy` to the exact Terraform plan. The
permissions are resource/name-scoped and do not reach the pipeline execution
role, but a compromised holder of the target role credentials could alter
policies on those workload roles or create the one named planned managed
policy with different contents. Applying this frozen plan requires those
operations. This residual risk is explicit for owner acceptance; the policy
must be used only by the guarded pipeline execution for this saved plan.

## Owner-approved installation commands

**Do not run before owner approval.** Run from the repository root with an
authorized IAM administrator/deployment owner identity, not from the waiting
pipeline. Verify the four local file hashes above first.

```powershell
$role = "arn:aws:iam::262370457690:role/ris-dev2-upgrade-execution"
$dir = "docs/reports/RIS-DEV2-APPLY-POLICY-01"
$policies = @(
  @{ Name = "ris-dev2-apply-plan-data"; File = "$dir/data.json" },
  @{ Name = "ris-dev2-apply-plan-observability"; File = "$dir/observability.json" },
  @{ Name = "ris-dev2-apply-plan-runtime"; File = "$dir/runtime.json" },
  @{ Name = "ris-dev2-apply-plan-iam"; File = "$dir/iam.json" }
)
foreach ($p in $policies) {
  aws iam create-policy --policy-name $p.Name --policy-document "file://$($p.File)" --description "Owner-approved exact RIS DEV2 saved-plan apply policy"
  if ($LASTEXITCODE -ne 0) { throw "CreatePolicy failed for $($p.Name); stop and inspect before continuing." }
  $arn = "arn:aws:iam::262370457690:policy/$($p.Name)"
  aws iam attach-role-policy --role-name ris-dev2-upgrade-execution --policy-arn $arn
  if ($LASTEXITCODE -ne 0) { throw "AttachRolePolicy failed for $($p.Name); stop and inspect before continuing." }
}
```

After installation, independently read back all four policy documents and
attachments, compare their policy hashes to this packet, re-run the positive
and negative simulations, and verify the target role has no additional
unreviewed policies. Only then may the owner separately authorize the pending
`ApproveExactSavedPlan` action for the exact execution and plan SHA above.
Do not approve or apply as part of this policy installation.

## Generator outcome

Autopilot 0.4.0 was available. After checking its supported invocation flags,
it was run against the exact protected plan JSON with
`--disable-cache --resource-cutoff 100 --full-output` (no upload option). It
still failed language detection and produced no policy. No further generator
attempt is required; the bundle above was derived from the existing reviewed
action/resource matrix and checked against the AWS Service Authorization
Reference and IAM simulator.

## Installation hash recheck

The later installation authorization repeated a 62-character value for
`data.json`; a SHA-256 digest must be 64 hexadecimal characters. Directly
hashing the exact file bytes yields
`fa530b24c1caae7b9585231ab4004fc79143c446a99a1a9e0d8399c6920a0683`.
The other three file hashes match their approved values. Because the supplied
`data.json` value does not equal the direct file-byte digest, the four-policy
installation was not started. No IAM policy or attachment was created.

The subsequent explicit correction authorized the 64-character digest above.
All four hashes were then recomputed over raw file bytes and matched this
report before installation.

## Installation and pre-apply live verification

On 2026-12-13, the four approved documents were created as managed policy v1
and attached only to
`arn:aws:iam::262370457690:role/ris-dev2-upgrade-execution`. IAM readback
confirmed each stored policy document semantically matches its local JSON,
each is attached once, and the role has exactly these four new attachments.
Its only inline policy remains `ris-dev2-upgrade-plan-backend`. No other
managed policy is attached. The verified policy IDs are:

| Policy | IAM PolicyId |
|---|---|
| `ris-dev2-apply-plan-data` | `ANPAT2FT7PBNIIPS6KIYF` |
| `ris-dev2-apply-plan-observability` | `ANPAT2FT7PBNMSRXWV22W` |
| `ris-dev2-apply-plan-runtime` | `ANPAT2FT7PBNJYCAR7EIV` |
| `ris-dev2-apply-plan-iam` | `ANPAT2FT7PBNAXXHWISDK` |

`post-install-verification.json` records the policy/file hashes, role
attachments, and live `simulate-principal-policy` results. All 19 checks
passed: planned state write and named resource operations are allowed, while
other state keys, state deletion, analysis/non-Lambda `PassRole`, unplanned
seed keys/resources, administrator-policy attachment, policy versioning and
mutation of the pipeline execution role are implicitly denied.

The target role has no permissions boundary. Reading the account's SCPs was
denied (`Organizations:ListPoliciesForTarget`), and IAM simulation returned no
Organizations decision. SCP effects therefore could not be independently
verified; SCPs can still restrict these grants. This limitation is not
silently treated as an allow. Trust remains limited to the pipeline deploy
role.

At pre-apply verification time, the existing saved plan had SHA-256
`51050ad9d664b86358375a1ee7ab4771f6cf14492b8ce7437f90a14c2ce7f151`,
shape `169/0/0/0`, state lineage
`a0bd361d-5cd1-a207-a8c0-e6888f0be082`, and live state serial `88`. At that
time the execution was
`Approval/ApproveExactSavedPlan`. No approval was submitted and no
application Apply occurred.

## Apply outcome and read-only reconciliation

The approved execution `c1240ba8-4e5d-4a53-8af9-5d3f0412610d` was approved
once and ran the existing saved plan once. CodeBuild
`ris-upgrade-b01-apply:6598acec-23cf-4486-9e24-174cd26ceaa3` failed in BUILD
at `2026-12-14T09:49:32+01:00`; the pipeline execution is `Failed` and Verify
did not run. The build log reports provider read errors (HTTP 403):
`s3:GetBucketPolicy` for `ris-dev2-dev-data` and
`iam:ListAttachedRolePolicies` for `ris-dev2-dev-analysis`. No retry or new
execution was started.

The live state retains lineage
`a0bd361d-5cd1-a207-a8c0-e6888f0be082`, but serial advanced from 88 to 93.
It contains 40 resource blocks, of which 35 have instances. Thirty-two
instances match addresses in the saved plan; the other three are data sources.
Eight zero-instance resource blocks are absent from the plan (four parser
Lambda/role/log resources, health-public CloudFront OAC, two SQS KMS queues,
and the Orders dispatch role policy).
This is partial state, not evidence that the planned 169 creates completed.
Read-only service inventory found no DEV2 Lambda or API; several DEV2
DynamoDB tables, S3 buckets and SQS queues exist. No functional smoke tests
were run and no successful verification is claimed. The approved plan is no
longer applicable to the changed state. Any recovery requires new owner
direction and a separately reviewed authorization.

### Temporary policy removal — completed after failed Apply

Following the failed execution, the exact four expected managed-policy
attachments and each policy's single attachment/default version were checked.
All four temporary policies were detached and deleted. IAM readback confirmed
no managed policies remain attached to the execution role, none of the four
policy names remain, and the existing `ris-dev2-upgrade-plan-backend` inline
policy remains. This removal does not authorize another Apply.

Historical cleanup commands used:

```powershell
$role = "ris-dev2-upgrade-execution"
$names = @(
  "ris-dev2-apply-plan-data",
  "ris-dev2-apply-plan-observability",
  "ris-dev2-apply-plan-runtime",
  "ris-dev2-apply-plan-iam"
)
foreach ($name in $names) {
  $arn = "arn:aws:iam::262370457690:policy/$name"
  aws iam detach-role-policy --role-name $role --policy-arn $arn
  if ($LASTEXITCODE -ne 0) { throw "Detach failed for $name; stop." }
  aws iam delete-policy --policy-arn $arn
  if ($LASTEXITCODE -ne 0) { throw "Delete failed for $name; stop." }
}
```

Verify afterward that the target role has no `ris-dev2-apply-plan-*`
attachments and the four managed policy ARNs no longer exist. Preserve the
backend inline policy.
