# O-RIS-UPGRADER-B03 — Completion Record

**Status: `READY FOR B04 — RESTORE & IDENTITY` (pipeline/specification ready; live execution gated)**  
**Scope:** `ris-dev-old` → `ris-dev2`. No AWS operations/mutations, CodePipeline execution, Apply, or Main merge.

## DID / DONE / NEXT

| Step | Result | Evidence / boundary |
|---|---|---|
| B03-E1 — Orchestrator failures | **DONE** | Reproduced all 3 failures. The tests falsely asserted an installer existed without creating its entrypoint, so execution correctly returned before the mocked subprocess. Tests now use a temporary hermetic installer stub. All 3 pass. |
| B03-E2 — `db4f9e7` contract | **DONE, bounded** | Existing evidence shows security/transport/owner/HMAC/idempotency and synthetic XRepo compatibility. The pin is suitable for the first synthetic integration test only, not for real PII or production privacy activation. |
| B03-E3 — first test pin | **DONE** | `upgrade/config.json` target and first-test pin now select full SHA `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`. Newer `452993aed2f9a1ad313194182de6c79f501dd79c` remains a separate blocked, unauthorized upgrade option. No builder/runtime pin was promoted. |
| B03-E4 — runtime references | **DONE** | Plan CodeBuild validates owner-verified external Cognito references and approval IDs, external-only/no-user-creation mode, explicit backend references, assumed target account, exact workspace state object, active lock table, then state lineage/serial. Missing live inputs block runtime Plan, not local validation. |
| B03-E5 — local verification | **DONE** | Focused tests, Terraform validate/fmt, YAML parsing, offline preflight, and artifact-chain checks pass; details below. No AWS CodePipeline execution was performed. |
| B03-E6 — checkpoint | **NEXT** | Review final diff/secret scan, commit, and push only to the existing feature branch. No Main merge. |

## E2 — Contract decision and reused evidence

Reused the existing exact-pin evidence; no full DSGVO/Security reassessment was performed:

- `docs/reports/RIS-MO-WORKITEM-SECURITY-TEST-GATE-01.md`: Mays Lambda 240 PASS; selected Mays security files 101 PASS; RIS cross-repository tests 60 PASS and extended auth/order tests 160 PASS. HMAC fail-closed, owner/tenant binding, duplicate/replay rejection, and read-only bounded IAM are documented.
- `docs/reports/RIS-MAYS-ORDERS-CONTRACT-EVIDENCE-19F2.md`: integrated `db4f9e7` XRepo Contract 133 PASS + 4 subtests; synthetic E2E 39 PASS in the recorded run; generated module contract 9 PASS.
- `docs/reports/RIS-DEV2-PRIVACY-RELEASE-GATE-02.md`: DSAR subject-index linkage is absent on the documented RIS-DEV2 Orders rows; anonymization leaves the internal `agentOrder` copy; production privacy-secret management is open. The evidence explicitly limits acceptance to synthetic data.

Fresh read-only local reruns during this task against the clean `db4f9e7` checkout: Mays Lambda **240 PASS**, XRepo Contract **133 PASS + 4 subtests**, XRepo E2E **40 PASS**. Decision: use `db4f9e7` only for the first synthetic upgrade/integration test. Do not process real personal data or claim production DSGVO/privacy readiness. The newer `452993a…` candidate remains blocked because its exact-source RIS contract/module integration evidence is incomplete.

## Pipeline and runtime gates

`upgrade/pipeline/main.tf` defines per-routine CodeBuild projects, stages, roles, encrypted/versioned artifact handoffs, and a CodePipeline Manual Approval immediately before saved-plan Apply. Apply uses the exact approved plan, has `auto_retry_limit = 0`, and takes configurable Terraform parallelism. Terraform lockfiles are preserved in isolated installer workdirs.

The Plan stage reads target inputs only at runtime from the explicitly configured owner-provisioned SSM SecureString. `scripts/upgrade/runtime_preflight.py` validates the target account/backend references and external Cognito pool ID/account/ARN/issuer/client IDs plus owner approval IDs; metadata is excluded from Terraform variables. The CodeBuild runtime then assumes the explicit target role, checks the expected account, existing workspace state object and ACTIVE lock table, and the installer verifies state lineage/serial. The validation itself is offline; absent live references do not prevent Terraform/local tests. The saved plan manifest carries preflight evidence for the Manual Approval and Apply checks.

## B03-E5 — validation evidence

- Focused combined tests (`composite_lifecycle`, runtime preflight, pipeline artifact contract, backend state, unified provenance): **101 passed**.
- Fresh db4f9e7: Mays Lambda **240 passed**; XRepo Contract **133 passed + 4 subtests**; XRepo E2E **40 passed**.
- `terraform -chdir=upgrade/pipeline init -backend=false -input=false`: **PASS**, provider lock reused.
- `terraform -chdir=upgrade/pipeline validate`: **PASS**; recursive `fmt -check`: **PASS**.
- All `buildspec-*.yml` files parse; shell syntax for pinned Terraform installer: **PASS**.
- Offline `scripts/upgrade/preflight.py`, Python compile checks, artifact stage/project/buildspec contract tests, and `git diff --check`: **PASS**.
- Not run by design: AWS CodePipeline/CodeBuild execution, AWS-backed Terraform plan/apply, live Identity lookup, deployment, or mutation.

## NEXT — live gates for the pipeline execution

1. Owner supplies/approves the SSM SecureString contents and approval evidence IDs; owner verifies the external Cognito references.
2. Owner supplies the target execution role, expected account, state bucket/region/key/lock table, and target-config KMS references. Runtime preflight must pass.
3. Run B03 CodePipeline and review the exact saved-plan manifest; Apply still requires its Manual Approval and separate deployment authorization.
4. Keep the 452993a candidate blocked until its own exact-source original tests, generated-module contract, and RIS XRepo gates pass.
5. Continue to B04 Restore & Identity; no identity export/recreation or OLD/RIS-DEV changes are part of this checkpoint.
