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
| `target_config_parameter_name` | `/ris-upgrade-b01/targets/ris-dev2` (new SecureString; proposed name) |
| `target_config_kms_key_arn` | `arn:aws:kms:eu-central-1:262370457690:key/cd475924-f361-4413-b9b2-9350bc134597` (`alias/aws/ssm`, enabled AWS-managed key) |
| Restore / Delta / Cleanup | `false` |

The state bucket has versioning enabled and AES256 encryption. The existing lock
table is ACTIVE and PAY_PER_REQUEST. The proposed SSM parameter does not exist.
The proposed KMS key is existing; no key creation or policy edit is proposed.

SSM value schema (approval IDs are intentionally not invented):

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
  "identity_reference_approval_id": "<owner-provided-id>",
  "backend_reference_approval_id": "RIS-PIPELINE-END-TO-END-ACCEPTANCE-01/DEV2-RESUME",
  "empty_state_installation_approval_id": "RIS-PIPELINE-END-TO-END-ACCEPTANCE-01/DEV2-RESUME",
  "expected_empty_state_lineage": "a0bd361d-5cd1-a207-a8c0-e6888f0be082",
  "expected_empty_state_serial": 88,
  "manage_cognito": false,
  "create_users": false
}
```

Do not publish this value to SSM until the identity owner approves the tuple and
provides its approval ID. The backend/empty-state reference is the owner
instruction cited below. Use synthetic application test records only; do not
create or alter Cognito users or clients.

## PROPOSED IAM DELTA

1. Create target role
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
3. Use the existing pipeline Terraform implementation for the caller-side
   additions, scoped to the exact proposed parameter, key and target role:
   `ssm:GetParameter`, `kms:Decrypt` with the exact SSM
   `PARAMETER_ARN` encryption-context condition, and `sts:AssumeRole` on only
   the proposed target-role ARN.
4. **Do not attach AdministratorAccess or guessed service wildcards.** First
   run only the saved Plan with the backend-only target policy. The resource
   mutation policy and S3 `PutObject` state permission must be generated from
   that exact plan, scoped by supported resource ARN/tag conditions, and
   separately approved with the exact-plan gate before Apply.

The shared CodeBuild service role means any CodeBuild project using that role
could call `AssumeRole` if it receives the target-role ARN. Existing optional
stages remain disabled; the target policy is resource-specific. No new
CodeBuild role architecture is proposed.

## CONFLICT / REQUIRED CODE-SCOPE APPROVALS

The owner has approved the empty serial-88 State as a test-install starting
point, but the currently deployed Plan buildspec still rejects every empty
Terraform inventory at `upgrade/pipeline/buildspec-plan.yml:68`. The source
change in the approved package must extend `runtime_preflight.py` to validate
and strip the empty-state metadata above, then allow an empty inventory **only**
when lineage is `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial is `88`, and the
owner disposition is present in runtime evidence. Non-empty-state checks remain
strict for every other case. The plan must still be saved, hashed, reviewed, and
separately approved before Apply.

There is a second account-scope item: `terraform/main.tf` unconditionally creates
a CloudTrail module. That module creates a **multi-region account-wide trail**
for all management events and a new bucket named
`ris-dev2-cloudtrail-262370457690`. Live inspection found existing multi-region
trails `ris-dev-old-trail` and `ris-agent-trail`; the retained bucket
`ris-dev2-cloudtrail-archive-262370457690` is a different name. The proposed new
bucket was not found (S3 `HeadBucket` returned 404). Owner must choose one:

- explicitly approve this additional account-wide DEV2 trail and its logging
  scope; or
- approve excluding CloudTrail from this test installation via a narrowly scoped
  code/config gate.

Neither choice is assumed. The other existing Cognito pools, trails and archive
bucket remain untouched. Plan must have no delete/replace or unexpected action
against any protected resource.

## OWNER APPROVAL CHECKLIST — SINGLE BUNDLE

- [ ] Approve the live `ris-dev-old-dev-users` pool/client tuple above for
  **reference-only** use by DEV2; no pool/client/user changes. Otherwise provide
  a different live owner-verified tuple and approval ID.
- [x] Existing backend reuse and serial-88 empty-state starting point are
  owner-dispositioned in the current DEV2 RESUME instruction; preserve the
  existing backend and do not restore/import state.
- [x] Use the owner instruction reference
  `RIS-PIPELINE-END-TO-END-ACCEPTANCE-01/DEV2-RESUME` for the backend and
  empty-state disposition evidence.
- [ ] Approve creation of the proposed target IAM role and exact backend policy;
  approve the caller-side SSM/KMS/AssumeRole policy additions and proposed SSM
  name/key.
- [ ] Approve the target-service permission policy only after the resource
  action list has been generated from the exact Terraform plan; no wildcard
  administrator policy. This is bundled with, but remains separate from,
  approval of the saved plan itself.
- [ ] Approve the narrow empty-state guard/runtime-preflight change described
  above; it enforces the owner-approved lineage/serial and does not permit
  arbitrary empty states.
- [ ] At exact-plan review, approve or reject creation of the additional
  multi-region account-wide CloudTrail trail; no trail is enabled before that
  review.
- [x] Synthetic application data only; no production/RIS-DEV changes, per the
  current DEV2 RESUME instruction.

No role, SSM parameter, pipeline variable, trust/policy, Terraform state, or
application resource was changed in preparing this package. No plan, Apply, or
pipeline execution was run.
