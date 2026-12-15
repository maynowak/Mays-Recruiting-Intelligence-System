# RIS-DEV2 Runtime Target Access — Owner Approval Package

**Status:** BLOCKED — owner disposition required before target role/configuration
can be safely prepared or enabled

**Scope:** `ris-dev2`, account `262370457690`, region `eu-central-1`

**Observed:** 2026-12-12, read-only

## DID / DONE

- Confirmed caller `arn:aws:iam::262370457690:user/devnemo` and the existing
  canonical backend contract:
  - bucket `ris-dev2-tf-state-dev`;
  - region `eu-central-1`;
  - key `env:/ris-dev2/dev/terraform.tfstate` (workspace `ris-dev2`, backend
    key suffix `dev/terraform.tfstate`);
  - lock table `ris-dev2-tf-lock`, `ACTIVE`, `PAY_PER_REQUEST`.
- Read exact current state object version
  `l7a1251EZR2l6HZks6bJvH9lKQo5vONT`: serial 88, lineage
  `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, **0 managed resources**, 0 outputs.
  This is the current state evidence; earlier serial/resource counts in older
  reports are historical and do not supersede it.
- Read-only resource discovery found DEV2-tagged CloudTrail archive bucket
  `arn:aws:s3:::ris-dev2-cloudtrail-archive-262370457690`, tagged Cognito pool
  `arn:aws:cognito-idp:eu-central-1:262370457690:userpool/eu-central-1_OYN9QiHc5`,
  and the lock table. No matching CloudTrail trail exists. Cognito
  `DescribeUserPool` and `ListUserPoolClients` return `ResourceNotFoundException`;
  the tagged pool record is not proof of a live pool or ownership. The archive
  bucket is AES256 encrypted with all public-access blocks enabled. No bucket,
  pool, trail, or state mutation was made.
- Confirmed Plan/Apply/Verify CodeBuild projects still have Runtime Target
  Access `false`; target role, expected account, target-config parameter and
  backend variables are blank. No matching target SSM parameter or target role
  was found. Restore/Delta/Cleanup remain disabled. The exact-plan approval gate
  is unchanged.

## FAILED / BLOCKER

The functional plan must fail closed until the following conflicting or absent
authority inputs are resolved. Do not restore an older state version, import
resources, infer ownership from tags/history, or create replacement resources
to make the pipeline pass.

1. **Empty authoritative state vs surviving tagged resources.** The state has no
   inventory, but a CloudTrail archive bucket and stale Cognito tag record
   remain. The Cognito ID is not live. An accountable owner must state whether
   the empty state is intentional, identify the authoritative inventory/owner
   for each surviving resource, and approve a specific state recovery or
   ownership disposition. No recovery method is preselected here.
2. **External identity is unverified.** `upgrade/config.json` requires reuse of
   an owner-verified external identity. The tagged Cognito pool cannot satisfy
   that contract. Supply the live pool ID/ARN, owning account, issuer, human and
   M2M client IDs, plus the identity-reference approval ID; confirm explicitly
   that Cognito/users are reference-only and must not be managed or changed.
3. **Runtime references are absent.** The target role ARN, absolute SSM
   SecureString parameter name, approved KMS key ARN, and backend/target
   approval reference IDs are not configured. The backend bucket/key/table
   above are observed existing values, but their use by this upgrade still
   needs an owner-approved backend reference and a resolution of the empty
   state conflict.
4. **No safe target IAM policy can yet be finalized.** The pipeline-side
   contract is already narrowly expressible: Plan/Apply/Verify CodeBuild role
   reads only the named SSM parameter, decrypts only with the named KMS key
   under that parameter's encryption context, and assumes only the named target
  role. Plan, Apply, and Verify currently share the existing service role
  `arn:aws:iam::262370457690:role/ris-upgrade-b01-upgrade-deploy`; target-role
  trust must name that principal and constrain `aws:SourceAccount` plus
  `aws:SourceArn` to only the exact Plan/Apply/Verify CodeBuild project ARNs.
  Target permissions must be derived from the owner-approved state inventory
  and reviewed plan; ARNs and resource actions cannot be safely invented while
  the inventory is empty/ambiguous.

## MINIMAL PACKAGE TO PREPARE AFTER OWNER DISPOSITION

No AWS changes are included or authorized by this document. Once the owner has
resolved the blockers above, the single approval package should contain:

- signed ownership/state disposition naming the authoritative state source and
  approved recovery method (if any), plus an inventoried protected-resource
  baseline;
- owner-verified external Cognito tuple and identity approval reference;
- explicit confirmation of the existing backend tuple and backend approval
  reference;
- exact target role ARN and trust limited to the existing
  `ris-upgrade-b01-upgrade-deploy` service role, constrained to exact Plan,
  Apply, and Verify project ARNs; least-privilege target permissions scoped to
  the verified Terraform inventory and state/lock resources;
- exact SSM parameter name, non-secret schema approval, and KMS key ARN/key
  policy; no credentials or secret values in Git;
- exact pipeline IaC variable changes to populate those references and enable
  Runtime Target Access only for Plan/Apply/Verify, with optional stages still
  off;
- a fresh fail-closed Plan, protected-resource/change review, and separate
  approval of that exact saved plan before any Apply.

Required target SecureString fields are enforced by
`scripts/upgrade/runtime_preflight.py`: `external_cognito_user_pool_id`,
`external_cognito_account_id`, `external_cognito_user_pool_arn`,
`external_cognito_issuer`, `external_cognito_human_client_id`,
`external_cognito_m2m_client_id`, `identity_reference_approval_id`,
`backend_reference_approval_id`, `identity_mode: external`, and
`owner_verified_identity_reference: true`. It forbids Cognito management and
user creation. Do not populate these with the stale tagged pool values.

## DEV2 COST — SEPARATE, PROVISIONAL

Using the observed pipeline's configured CodeBuild timeout/compute rates from
the prior accepted run (Preflight 15 min at $0.005/min; CandidateEvidence 90 min
and BuildPackage, Validate, Plan, Apply, Verify 60 min each at $0.01/min):

| Scope | Timeout-bound CodeBuild | With 50% reserve + $0.25 logs/artifacts |
|---|---:|---:|
| Full pipeline through Plan | $2.775 | $4.4125 |
| Full pipeline through Verify (if exact-plan approval is later granted) | $3.975 | $6.2125 |

These are **pipeline execution estimates, not total DEV2 deployment costs**.
They exclude AWS resource-hours/API/service charges from any approved Apply,
which cannot be estimated until the authoritative inventory and exact plan are
known. No DEV2 plan/apply has run. The later functional run requires its own
cost review and approval; the $5 cap from the prior build-acceptance task does
not authorize or bound a deployment.

## FIXED / NEXT

- Fixed nothing in AWS; all access flags and approval gates remain unchanged.
- **Next:** obtain the owner decisions and references listed under FAILED.
  Then produce the scoped IAM/SSM/KMS/backend change set and DEV2 estimate for
  owner review. Stop before any AWS apply or enabling Runtime Target Access.
- No pipeline execution, Terraform plan/apply, resource import/restore, IAM
  change, Cognito change, or shared-resource change was performed for this
  checkpoint.
