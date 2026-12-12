# RIS-DEV2 Target Setup — Change Package for Approval

**Status:** PREPARED FOR APPROVAL — no AWS changes made

**Scope:** account `262370457690`, region `eu-central-1`, workspace `ris-dev2`

**Read-only checks:** 2026-12-12

## DID — LIVE IDENTITY REFERENCES

Read-only Cognito listing found these pools in the target account/region:

| Pool | Owner tags/name | Live status | Decision |
|---|---|---|---|
| `eu-central-1_VPpZNBApa` | `ris-dev-old-dev-users`, Project `ris-dev-old` | Exists; domain `ris-dev-old-dev` ACTIVE | **Best-fit candidate**, but owner must approve reuse across installations |
| `eu-central-1_39shWcyWa` | `ris-dev-old-mays-orders-users` | Exists | Not the RIS human/M2M pair in the config contract |
| `eu-central-1_zgJ4lWjhL` | `ris-agent-dev-users` | Exists; separate Project `ris-agent` | Separate installation; not selected |
| `eu-central-1_OYN9QiHc5` | Old `ris-dev2` tag record | `DescribeUserPool` returns not found | Not usable |

For the best-fit candidate, the actual live references are:

- Account: `262370457690`
- Pool ARN: `arn:aws:cognito-idp:eu-central-1:262370457690:userpool/eu-central-1_VPpZNBApa`
- Issuer: `https://cognito-idp.eu-central-1.amazonaws.com/eu-central-1_VPpZNBApa`
- Human client: `3fgggt52dtiutdh77j3qcr5g6t`
  (`ris-dev-old-dev-client`, password/refresh-token auth)
- M2M client: `264974bgssvn6vk07bn9h50mga`
  (`ris-dev-old-dev-m2m-client`, client-credentials flow, scope
  `ris-api/m2m:execute`)

The pool and both clients were described successfully. Client secrets and users
were not read. No Cognito resource was changed. This is a **verified live tuple**,
not approval to share the source installation's identity with DEV2. The old
`ris-dev2` pool tag does not identify a live pool.

## PROPOSED TARGET CONFIGURATION

The existing pipeline/runtime contract can be populated with these exact values
after approval:

| IaC input / runtime value | Proposed value |
|---|---|
| `enable_runtime_target_access` | `true` (only after the whole package is approved) |
| `target_account_id` / `RIS_EXPECTED_ACCOUNT` | `262370457690` |
| `state_bucket` / `RIS_BACKEND_BUCKET` | `ris-dev2-tf-state-dev` |
| `state_region` / `RIS_BACKEND_REGION` | `eu-central-1` |
| `state_lock_table` / `RIS_BACKEND_LOCK_TABLE` | `ris-dev2-tf-lock` |
| `state_key` / `RIS_BACKEND_KEY` | `dev/terraform.tfstate` |
| Effective workspace object | `env:/ris-dev2/dev/terraform.tfstate` |
| `target_execution_role_arn` | `arn:aws:iam::262370457690:role/ris-dev2-upgrade-execution` (new role; proposed name) |
| `target_config_parameter_name` | `/ris-upgrade-b01/targets/ris-dev2` (new SSM `String`; proposed name) |
| `target_config_parameter_type` | `String` |
| `target_config_kms_key_arn` | empty; unused for `String` |
| Root `enable_cloudtrail` | `false` for this DEV2 test |
| Root `orders_lifecycle` | `disabled` (separate Mays-Orders system stays outside scope) |
| Root `enable_agent_transport` / `enable_analysis_runtime` | `false` |
| Restore / Delta / Cleanup | `false` |

The state bucket has versioning enabled and AES256 encryption. The existing lock
table is ACTIVE and PAY_PER_REQUEST. The proposed SSM parameter does not exist.
All target inputs are identifiers, flags and approval references, not secrets;
SSM `String` is sufficient. No KMS key, CMK, key policy, or `kms:Decrypt`
permission is required or proposed.

SSM value schema:

```json
{
  "project_name": "ris-dev2",
  "environment": "dev",
  "aws_region": "eu-central-1",
  "identity_mode": "external",
  "external_cognito_user_pool_id": "eu-central-1_VPpZNBApa",
  "external_cognito_account_id": "262370457690",
  "external_cognito_user_pool_arn": "arn:aws:cognito-idp:eu-central-1:262370457690:userpool/eu-central-1_VPpZNBApa",
  "external_cognito_issuer": "https://cognito-idp.eu-central-1.amazonaws.com/eu-central-1_VPpZNBApa",
  "external_cognito_human_client_id": "3fgggt52dtiutdh77j3qcr5g6t",
  "external_cognito_m2m_client_id": "264974bgssvn6vk07bn9h50mga",
  "owner_verified_identity_reference": true,
  "identity_reference_approval_id": "RIS-DEV2-IDENTITY-REFERENCE-01",
  "backend_reference_approval_id": "RIS-PIPELINE-END-TO-END-ACCEPTANCE-01/DEV2-RESUME",
  "empty_state_installation_approval_id": "RIS-PIPELINE-END-TO-END-ACCEPTANCE-01/DEV2-RESUME",
  "enable_cloudtrail": false,
  "orders_lifecycle": "disabled",
  "enable_agent_transport": false,
  "enable_analysis_runtime": false,
  "manage_cognito": false,
  "create_users": false
}
```

The identity tuple and approval ID are now owner-dispositioned. Publish only as
SSM `String` after the IAM/parameter change approval. Use synthetic application
test records only; do not create or alter Cognito users or clients.

## TERRAFORM-MANAGED TARGET IAM / SSM DELTA

1. Terraform manages target role
   `arn:aws:iam::262370457690:role/ris-dev2-upgrade-execution`, trusting only
   the existing CodeBuild service role
   `arn:aws:iam::262370457690:role/ris-upgrade-b01-upgrade-deploy`.
   Plan, Apply and Verify currently share that service role.
2. Its exact backend policy scope is:
   - for the **Plan-only bootstrap**, S3 `GetObject`/`GetObjectVersion` on
     `arn:aws:s3:::ris-dev2-tf-state-dev/env:/ris-dev2/dev/terraform.tfstate`;
   - S3 `ListBucket` (prefix restricted to that state key),
     `GetBucketLocation`, `GetBucketVersioning` on
     `arn:aws:s3:::ris-dev2-tf-state-dev`;
   - DynamoDB `DescribeTable`, `GetItem`, `PutItem`, `DeleteItem` on
     `arn:aws:dynamodb:eu-central-1:262370457690:table/ris-dev2-tf-lock`.
   This initial role policy can lock/read the approved backend but cannot write
   Terraform state or mutate application resources.
3. The existing pipeline Terraform manages caller-side additions, scoped to
   the exact SSM parameter and created target-role ARN: `ssm:GetParameter` and
   `sts:AssumeRole`. `kms:Decrypt` is absent because the parameter is `String`.
4. **Do not attach AdministratorAccess or guessed service wildcards.** First
   run only the saved Plan with the backend-only target policy. The resource
   mutation policy and S3 `PutObject` state permission must be generated from
   that exact plan, scoped by supported resource ARN/tag conditions, and
   separately approved with the exact-plan gate before Apply.

The shared CodeBuild service role means any CodeBuild project using that role
could call `AssumeRole` if it receives the target-role ARN. Existing optional
stages remain disabled; the target policy is resource-specific. No new
CodeBuild role architecture is proposed.

### Plan-only target role policy (exact backend scope)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:GetObjectVersion"],
      "Resource": "arn:aws:s3:::ris-dev2-tf-state-dev/env:/ris-dev2/dev/terraform.tfstate"
    },
    {
      "Effect": "Allow",
      "Action": ["s3:ListBucket"],
      "Resource": "arn:aws:s3:::ris-dev2-tf-state-dev",
      "Condition": {"StringLike": {"s3:prefix": ["env:/ris-dev2/dev/terraform.tfstate"]}}
    },
    {
      "Effect": "Allow",
      "Action": ["s3:GetBucketLocation", "s3:GetBucketVersioning"],
      "Resource": "arn:aws:s3:::ris-dev2-tf-state-dev"
    },
    {
      "Effect": "Allow",
      "Action": ["dynamodb:DescribeTable", "dynamodb:GetItem", "dynamodb:PutItem", "dynamodb:DeleteItem"],
      "Resource": "arn:aws:dynamodb:eu-central-1:262370457690:table/ris-dev2-tf-lock"
    }
  ]
}
```

Trust principal is exactly
`arn:aws:iam::262370457690:role/ris-upgrade-b01-upgrade-deploy`, with
`sts:AssumeRole`. Caller-side actions are only `ssm:GetParameter` on
`arn:aws:ssm:eu-central-1:262370457690:parameter/ris-upgrade-b01/targets/ris-dev2`
and `sts:AssumeRole` on
`arn:aws:iam::262370457690:role/ris-dev2-upgrade-execution`. No KMS action.

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"AWS": "arn:aws:iam::262370457690:role/ris-upgrade-b01-upgrade-deploy"},
    "Action": "sts:AssumeRole"
  }]
}
```

The root Terraform has no AWS resource data sources other than caller identity
and region (plus local IAM policy-document data). This Plan-only role cannot
write target state or mutate application resources. The resource mutation policy
and S3 `PutObject` permission are deferred until the actual Plan exists.

## CONFLICT / REQUIRED CODE-SCOPE APPROVALS

The source change prepared in this branch extends `runtime_preflight.py` to
validate and strip the empty-state metadata, then allow an empty inventory
**only** when lineage is `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial is `88`,
and the owner disposition is present in runtime evidence. Non-empty-state checks
remain strict for every other case. Plan policy is create-only: updates,
deletes, replacements, Cognito, CloudTrail, WAF, KMS key and Mays-Orders
resources fail closed. Runtime input also requires CloudTrail off, Orders
disabled, and optional agent/analysis modules off. The plan must still be saved,
hashed, reviewed, and separately approved before Apply.

The original root configuration unconditionally created a **multi-region,
account-wide CloudTrail**. This branch adds `enable_cloudtrail` (default `true`
for other installs) and requires `false` for the DEV2 runtime config. No new
CloudTrail or bucket is in scope. Existing `ris-dev-old-trail`, `ris-agent-trail`,
the archive bucket, and all Cognito pools remain untouched. `orders_lifecycle`
is disabled so Terraform cannot manage Mays-Orders; agent transport and analysis
runtime remain off. The Terraform source contains no WAF or KMS-key resources,
and the plan guard blocks their future addition.

## TERRAFORM PLAN SCOPE — CONFIGURATION-BASED, NOT YET LIVE

With `identity_mode=external`, `orders_lifecycle=disabled`, optional agent and
analysis features off, and `enable_cloudtrail=false`, the plan must not manage
Cognito, Mays-Orders, CloudTrail, WAF or KMS keys. Expected DEV2-only creation
scope is the RIS stack's project-named API/Lambda, SQS/DynamoDB, IAM, logs and
alarms, private documents, and enabled health resources. The plan guard permits
only creates (plus data-source reads), no updates/deletes/replacements. Exact
resource addresses and counts are not available until the approved Plan-only
role, SSM `String`, and pipeline inputs exist and the live plan runs.

## LIVE PLAN BLOCKER / PIPELINE INPUT DELTA

Read-only AWS verification before this implementation confirmed the existing
Plan/Apply/Verify CodeBuild projects had Runtime Target Access `false`, empty
target/backend variables, and the shared service role. The target role and SSM
parameter were absent. This branch now declares the target IAM role/policy and
SSM `String` in Terraform and connects their ARNs/names to existing CodeBuild
configuration. They remain unapplied; the live target plan cannot run until the
separate exact-plan review and authorized infrastructure Apply. No caller-role
bypass was used.

The V1 pipeline source is S3-pinned to the previous artifact
`QhwPJWkwVuItqJLln6wiABDuF3TbrRVG`; that archive predates these guard/config
changes. A new archive for the approved source commit must be uploaded to the
same source bucket/key and its generated VersionId/SHA pinned in the existing
pipeline IaC. This is an S3 object/pipeline configuration change and is included
in the approval boundary; Pipeline V1 and CodeBuild compute types stay unchanged.
Those new artifact values cannot be stated until the approved source archive is
built/uploaded.

## OWNER APPROVAL CHECKLIST — SINGLE BUNDLE

- [x] Approve the live `ris-dev-old-dev-users` pool/client tuple above for
  **reference-only** use by DEV2; no pool/client/user changes. Identity approval
  ID: `RIS-DEV2-IDENTITY-REFERENCE-01`.
- [x] Existing backend reuse and serial-88 empty-state starting point are
  owner-dispositioned in the current DEV2 RESUME instruction; preserve the
  existing backend and do not restore/import state.
- [x] Use the owner instruction reference
  `RIS-PIPELINE-END-TO-END-ACCEPTANCE-01/DEV2-RESUME` for the backend and
  empty-state disposition evidence.
- [x] Approve local Terraform implementation of the target role/backend-only
  policy, caller SSM/AssumeRole permissions, and SSM `String`. The generated
  infrastructure plan still requires exact-plan approval before Apply.
- [ ] Approve the new source archive version at the existing S3 bucket/key and
  updating only the existing CodeBuild source-pin/runtime variables; retain
  CodePipeline V1 and current CodeBuild sizes.
- [ ] Approve the target-service permission policy only after the resource
  action list has been generated from the exact Terraform plan; no wildcard
  administrator policy. This is bundled with, but remains separate from,
  approval of the saved plan itself.
- [x] Apply the narrow empty-state guard/runtime-preflight change described
  above; it enforces the owner-approved lineage/serial and does not permit
  arbitrary empty states.
- [x] No new CloudTrail/WAF/KMS key; CloudTrail is explicitly disabled for this
  DEV2 test, without changing the existing RIS-DEV-OLD or RIS-Agent trails.
- [x] Synthetic application data only; no production/RIS-DEV changes, per the
  current DEV2 RESUME instruction.

Local fail-closed code/config support is prepared in this branch. No role, SSM
parameter, pipeline setting, Terraform state, or application resource was
changed. No live plan, Apply, or pipeline execution was run.
