# RIS-FINAL-LINUX-PROVENANCE-APPLY-01

**Status:** Apply withheld pending correction of approved resource scope.
**Approved plan SHA-256:**
`ba2099a1d927ae6f84a06f7fb9a4f81793bf123ea947ca9ab653a9fb9530d816`

## Pre-apply verification

- Caller identity: account `262370457690`,
  `arn:aws:iam::262370457690:user/devnemo`.
- Terraform workspace: `default`.
- Remote state object: `s3://ris-upgrade-b01-tfstate-262370457690-eu-central-1/pipeline/terraform.tfstate`,
  VersionId `TKQ927zefqcJf4p5EXn8wWxeEMtUna8F`.
- State lineage `0393159f-3998-0906-6757-dbbde4549931`, serial `13`,
  Terraform `1.17.0`.
- Saved plan exists, 67,051 bytes, SHA-256 exactly matches the approved hash.
- Plan summary: `0 to add, 8 to change, 0 to destroy`; no replacements.
- S3 source VersionId and source SHA correspond to the approved values in the
  saved plan. The existing DEV2 SSM parameter is version 2 and remains
  unchanged by the plan.

## Scope discrepancy — STOP

AWS currently lists these seven CodeBuild projects:

1. `ris-upgrade-b01-preflight`
2. `ris-upgrade-b01-candidate`
3. `ris-upgrade-b01-build`
4. `ris-upgrade-b01-validate`
5. `ris-upgrade-b01-plan`
6. `ris-upgrade-b01-apply`
7. `ris-upgrade-b01-verify`

The saved plan updates those seven CodeBuild projects' source provenance
environment pins and updates the existing `ris-upgrade-b01` CodePipeline's
ExecutionAuthorization source-commit text. Thus the plan contains **eight
in-place resource updates total**, not the approved scope of eight CodeBuild
projects plus the pipeline / nine in-place updates.

The current V1 pipeline was also inspected read-only. Its previous execution
`3e30edfa-daf2-4570-9f9a-1112c24849f7` is failed at CandidateEvidence; no new
execution was started.

Because the explicit Apply request specified nine in-place updates and eight
CodeBuild projects, while the exact plan and live AWS inventory establish
eight total updates and seven CodeBuild projects, no Apply was run. No
pipeline execution or approval action was performed. No AWS resources were
mutated during this request.

## Required next authorization

Confirm whether to apply this exact saved plan with its actual scope:
**7 CodeBuild project updates plus 1 CodePipeline update (8 total), 0 create,
0 delete, 0 replace**, retaining the exact plan hash above. After corrected
authorization, verify Apply and live provenance before starting the separately
authorized one-time V1 execution.
