# RIS-CODEPIPELINE-SHELL-FIX-APPLY-01

**Date:** 2026-12-09
**Approved base:** `da4f8cbe595de74f85de2d223b968118829c7730`
**AWS:** `default` / `devnemo` / `262370457690` / `eu-central-1`

## DID / DONE

Applied exactly once the owner-approved saved plan:

- File: `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-codepipeline-shell-fix-01.tfplan`
- SHA-256: `49292e966a24481a3e03fbb71632b1cba595abf88702d5acaa4e5889b291fb84`
- Result: **0 added, 8 changed, 0 destroyed**
- Apply log: `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-codepipeline-shell-fix-01-apply.log`

No new plan, retry, pipeline start, approval, runtime activation, pin promotion,
or main merge was performed.

## RESOURCES — read-only acceptance

Terraform used the existing isolated data directory and `default` workspace.
State lineage remained `0393159f-3998-0906-6757-dbbde4549931`; serial advanced
from 1 to 2. AWS read-back confirmed all seven CodeBuild projects now use
`env.shell: bash` and carry source commit
`06e58d8da4dc54883f5698ee39c7221e3f089f40`, S3 VersionId
`s7mDUbZGyL_QX_3bPdtcs2nj2BdlaCUe`, and archive SHA-256
`6979048f88eb27c765f49f3c5b4f4195a4b6fd883c17bbe8a0f43313748a67ea`:

1. `ris-upgrade-b01-preflight`
2. `ris-upgrade-b01-candidate`
3. `ris-upgrade-b01-build`
4. `ris-upgrade-b01-validate`
5. `ris-upgrade-b01-plan`
6. `ris-upgrade-b01-apply`
7. `ris-upgrade-b01-verify`

Runtime target access is `false` on all six upgrade projects. The existing
`ris-upgrade-b01` CodePipeline has the updated source-commit text in
`ExecutionAuthorization` CustomData. The action remains a manual Approval, the
pipeline remains V1 / `SUPERSEDED`, and the ten-stage sequence is unchanged.

## SECURITY / EXECUTION BOUNDARY

Read-only snapshots of trust policies, inline role policies, and attached policy
identities for the four existing pipeline/build/deploy roles matched exactly
before and after Apply. No IAM resource was in the applied plan. No active
pipeline executions were present after Apply; the latest remains the known
failed execution `6deae2b8-8948-4359-b7b8-cace42b24384`.

**Historical execution caveat:** read-only action history confirms that this
pre-existing execution had already passed its manual `ExecutionAuthorization`
action and entered `Preflight`, where `ValidatePinnedSource` failed. It did not
run subsequent stages. It remained failed before this Apply; no new execution,
manual approval, or gate action was performed as part of this task. This is not
a post-Apply execution, but it means the historical execution did progress past
Authorization to Preflight.

## TESTS

- Exact saved-plan hash and successful one-time Apply: **PASS**.
- Seven CodeBuild shell/provenance values and six runtime-disabled flags:
  **PASS**.
- Authorization CustomData, manual action, V1 type, unchanged stage sequence:
  **PASS**.
- No active execution; historical execution remains failed at Preflight:
  **PASS with caveat above**.
- Four IAM role trust/inline/attached policy snapshots unchanged: **PASS**.
- No pipeline execution/retry, manual gate action, target activation, source-pin
  promotion, or main merge: **PASS**.

## COMMITS / NEXT

This report and `docs/AI_AUDITLOG.md` record the applied result. The exact
Terraform plan remains outside the repository. No further operational action
is authorized by this report.
