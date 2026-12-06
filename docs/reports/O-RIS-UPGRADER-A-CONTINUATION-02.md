# O-RIS-UPGRADER-A — CONTINUATION-02

**FINAL STATUS: PARTIAL / BLOCKED at A03.3; no A05 plan, GA1, Apply, smoke test, or fixtures.**  
**Task branch:** `feature/ris-upgrader-01`, base `9dca64ffee1238f1241dd44e9f9942a8ab9ad80c`  
**OLD source:** RIS `origin/main` HEAD `f4e08edabfca38f5c86a72647a18dd963555f1a4`  
**OLD Mays pin:** `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`  
**Target:** `ris-dev-old`, `eu-central-1`

## DID / DONE / NEXT

| Step | Status | Evidence |
|---|---|---|
| A03.1 — OLD worktree | PASS | Detached isolated worktree `C:\Users\DCI-Student\.ris-workdirs\ris-dev-old-src-f4e08eda` at exact `f4e08eda…`; Git confirmed that commit as `origin/main` HEAD when checked. The base/V2 task branch remains on `b6e309ec…`; the requested newer Main source is not substituted for the V2 base. |
| A03.2 — official Mays module build | PASS | `installer/build_mays_orders_module.py --project-name ris-dev-old --force`, then `--check`. Manifest source is exact Mays pin `db4f9e7…`; component name `ris-dev-old-mays-orders`; Builder reports patch-free contract, 23 outputs, IAM SQS gate, Terraform fmt/init/validate PASS. Mays Lambda ZIP SHA-256 `aa70eaaa1cb6e01b972dba05893573559e8aa0d945eb5691ce31e079e2521c89`. |
| A03.3 — isolated RIS project wiring/config | BLOCKED | No `ris-dev-old.json` was created: the pinned f4 source does not expose a safe complete configuration-only path for a fresh managed Mays result transport or test-only document CORS. Details below. |
| A03.4 — RIS Lambda packages | PASS | `python lambda/build_zip.py --bundle all`: agent ZIP `518c407af70fb833dd92e57a3ecb9cd91052e9ea915acf10240bcdb36ffceefa`; analysis ZIP `f037134bf742f5513c57ab2b620d2ce452eff769460bec0ca2c5148b999f45fb`; reader ZIP `bea4c3e59666bed8ad071ad4e405bcdfd57dafdac68096ce648667f0effb1b41`. |
| A04 — Terraform/local + read-only preflight | PARTIAL | Root `terraform fmt -check -recursive`, `terraform init -backend=false`, and `terraform validate` passed. Validate reports 27 provider deprecation warnings; no validation errors. Read-only AWS identity/inventory completed; no backend/state for `ris-dev-old` was selected or initialized. |
| A05 — remote Terraform plan | NOT RUN | No approved target backend/lock table, no test window/budget/owners, no complete A03.3 configuration, and the pinned installer guard refuses first managed Cognito creates for this project. No saved plan or plan hash. |
| GA1 / A06 / A07 / A08 / GA2 | NOT REACHED | No approval request, Apply, live smoke, identity creation, partner fixtures, or data writes. |

## A03.3 — concrete wiring blockers (focused excurse, one pass)

The official Builder exposes `results_queue_url`, `results_queue_arn`, and
`result_hmac_secret_arn` for the newly built managed Mays module. In RIS f4,
`terraform/main.tf` instead passes `var.order_result_queue_url`,
`var.order_result_queue_arn`, and `var.order_result_secret_arn` to the worker
and transport module; the root does not reference the corresponding
`module.mays_orders[0]` outputs. The secret ARN is created by the managed Mays
module and is not known before Apply. Reusing an ARN from another installation,
guessing one, or leaving result transport disconnected would not satisfy the
documented Order-result/HMAC contract. Historical result-transport reports
also distinguish the ARN reference from the out-of-band secret value; no secret
value was requested, read, or recorded here.

Separately, `terraform/modules/documents/variables.tf` defaults
`browser_allowed_origins` to `https://www.mays-job-matcher.app`, while RIS f4's
root `module "documents"` call exposes no corresponding root variable. The
project overlay allowlist also has no document-origin key. Therefore an
`ris-dev-old` overlay alone cannot restrict this bucket CORS setting to test
origins. No production origin was added to an OLD overlay because no overlay
was created.

These are source-specific installation/wiring gaps, not a request to revisit
the Mays integration design. No general installer repair, code edit, guard
change, guessed ARN, or report consolidation was made. As requested, broader
ARN/report consolidation is deferred to a later version/commit; this report
records only the exact findings that block this target.

## A04 — read-only identity, ownership, and cost

- Identity: AWS `default`, account `262370457690`, principal `devnemo`, region
  `eu-central-1`.
- The targeted read-only name inventory found no `ris-dev-old` Lambda,
  DynamoDB table, SQS queue, API Gateway, Cognito pool, IAM role, CloudWatch log
  group, secret, S3 bucket, or CloudFormation stack. This does not prove that
  all AWS namespaces are empty.
- Existing `ris-agent-dev-*` Lambdas/tables, shared data/documents/health/state
  buckets, the DEV2 state bucket and CloudTrail archive remain protected. No
  content was read. No `ris-dev-old` Terraform state or backend lock table was
  created.
- The generated module notes a historical account-specific boundary ARN in
  account `240571105849`; `aws iam list-policies --scope Local` found no matching
  policy in target account `262370457690`. The generated
  `lambda_execution_boundary` input defaults to empty; it was not set. This
  ARN portability note is deferred for broader report consolidation as
  requested.
- Cost Explorer's latest same-day query is estimated and account/service-level,
  not attributable to a future OLD environment. S3 and CloudTrail remain
  visible cost categories. No resources were created and no cleanup occurred.
- Test window/budget ceiling, named test owner, cleanup owner and cleanup
  deadline remain unprovided. No test-environment provisioning is authorized.

## Protection gates and result

RIS f4's existing `installer/ris.py` protects Cognito actions and has no
first-install exception for `ris-dev-old`. A dedicated managed test Cognito
pool would be rejected by that guard. The instruction explicitly forbids
guard-bypass, so no Terraform remote plan was run through another path to evade
it. The remote backend is also unselected: do not infer that the DEV2 state
bucket/lock table is approved for the new target.

The generated Builder changed only the tracked generated stub's project-name
default in the detached OLD worktree (`terraform/modules/mays_orders/variables.tf`);
the ignored module and bundles remain local build outputs. No such output or
code was copied to the V2 task branch. No changes were made to RIS-DEV,
production auth/domains/certificates, shared infrastructure, GitHub Actions,
or AWS CodePipeline.

## Evidence / next action

- Builder `--check` and generated contract: PASS; Mays source pin `db4f9e7…`.
- Focused module tests `tests/test_build_mays_orders_transport_outputs.py`
  and `tests/test_generated_module_artifact.py`: **13 passed / 9 skipped**.
- Root Terraform local fmt/init/validate: PASS (deprecation warnings noted).
- AWS inventory: read-only; target name absent in queried resource namespaces;
  protected shared resources remain.
- Next: obtain an approved test window, budget, test owner, cleanup owner and
  deadline; identify an approved isolated state backend; then get a separately
  reviewed, narrowly scoped solution for the documented Mays output/secret-ARN
  wiring, test-only document CORS, and initial Cognito guard. Do not generate a
  plan until those pass. If a reviewed plan is later produced, stop at GA1 for
  explicit approval bound to its exact hash. No Orchestra B until GA2 passes
  and continuation is explicitly authorized.
