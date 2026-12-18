# AGENTS.md — Mays Recruiting Intelligence System

Use executable configuration and scripts over prose when they disagree. Do not
assume an AWS account, profile, workspace, backend, or resource ID: verify the
installation context before any AWS-backed Terraform command.

## Sources of truth

- `README.md`: supported installer workflow and current project status.
- `docs/architecture/RIS-MAYS-ORDERS-MODULES.md`: binding Mays-Orders /
  RIS ownership and module register (Correction-14; diagrams under
  `docs/architecture/diagrams/`).
- `docs/architecture/AGENT-DEVELOPMENT-RULES.md`: binding rules for agent work
  and coding agents.
- `docs/architecture/SYSTEM-ARCHITECTURE.md` and `RUNTIME-PATH.md`: runtime wiring.
- `docs/api/API-STANDARD.md`: routes, authentication, and error contract.
- `terraform/`, `installer/`, `lambda/`, and tests are authoritative for behavior.
- `docs/reports/` contains historical evidence; it does not override code/config.
- Every RIS task must set `AUDIT_REQUIRED=true`, `REPORT_REQUIRED=true`,
  `REPORT_DIRECTORY=docs/reports/`,
  `REPORT_TEMPLATE=docs/templates/EXECUTION_REPORT_TEMPLATE.md`, and
  `AUDIT_TEMPLATE=docs/templates/AI_AUDITLOG_TEMPLATE.md`. This applies to
  `READ_ONLY`, `FAILED`, `BLOCKED`, `PARTIAL`, and `CANCELLED` work. Before
  completion, create the actual report and append an audit entry referencing it.
  Record only verified facts and checks actually run. Mark unavailable
  historical evidence `LEGACY_MISSING_EVIDENCE`; never infer evidence.

## Repository boundaries

- `terraform/`: root infrastructure and modules for API Gateway, Lambda,
  DynamoDB, SQS, IAM, monitoring, documents, health, and Orders wiring.
- `lambda/`: runtime handlers and deterministic deployment bundles.
- `agents/`: registry/discovery/eligibility/selection, runtime body, and domain
  agents; `dummy-a`/`dummy-b` are development-only.
- `installer/`: CLI, backend/workspace isolation, project overlays, and the
  Mays-Orders module builder.
- `tests/`: Python tests; `installer/projects/` is an ignored external clone area.

Mays-Orders is a separate system boundary. RIS integrates through `OrdersPort`
and generated Terraform outputs; do not inspect or mutate the external stack
as if it were RIS infrastructure.

## Required workflow

- Python runtime and Lambda Terraform defaults are Python `3.14`.
- Build bundles before planning: `python lambda/build_zip.py --bundle all`.
  The agent bundle is `terraform/lambda.zip`; the reader bundle is
  `lambda/dist/orders-reader.zip`. Bundles are deterministic and exclude
  caches, bytecode, tests, and repository metadata.
- Preferred installer commands are:
  `python -m installer.ris --project-name <p> --environment dev --profile <profile> preflight|validate|package|plan|apply|install|state`.
- The safe lifecycle is `package -> plan -> apply`; `install` orchestrates
  phases. Installer dry-run is the default; mutating operations require
  `--yes`, and live AWS deploy additionally requires the explicit AWS-operation
  gate used by the installer.
- `project_name` is the Terraform workspace identity verbatim; it is never
  replaced by `environment`. Backend bucket, region, key, and lock table must
  be supplied explicitly—never invent defaults for a live run.
- For local Terraform checks use:
  `terraform init -backend=false`, `terraform validate`, and
  `terraform fmt -check -recursive`. Do not run backend migration or state
  operations merely to validate configuration.

## Mays-Orders generated module

- The preferred integration path is the builder, not unfinished
  `installer.ris install --through` orchestration:
  `python -m installer.build_mays_orders_module --project-name <p> --force`.
- Use `--check` for a non-build verification and `--clean` only when the
  generated module should be removed and rebuilt.
- `terraform/modules/mays_orders/` is generated and ignored. Never hand-edit
  it; rebuild it from the pinned upstream source.
- The builder enforces component naming `<project>-mays-orders`, patches the
  plan-known SQS IAM gate, and runs Terraform formatting/validation. For legacy
  MO pins it injects the RIS-owned result-transport outputs
  (`results_queue_url`, `results_queue_arn`, `result_hmac_secret_arn`)
  additively and fails closed if the upstream module starts exporting one of
  them itself. From MO `db4f9e7` on, the generated module is detected as a
  patch-free contract (upstream exports the three outputs and accepts
  `additional_environment`), so no generated file is post-processed; RIS passes
  `ORDER_DISPATCH_QUEUE_URL` through `additional_environment`.
- External clone pins are recorded in
  `installer/mays-orders-clone.pinned.json` and
  `installer/mays-jobsearch-clone.pinned.json`; update pins only deliberately
  and re-run validation/plan comparison.

## Terraform/provider safety

- The active root provider contract is declared in `terraform/main.tf` and
  recorded in `terraform/.terraform.lock.hcl`. Use regular `terraform init` to
  reconcile the lockfile; do not add an unused provider or use `init -upgrade`
  just to make an old saved plan load.
- A saved plan is tied to its exact configuration, dependency selections,
  workspace, and state. Verify its SHA-256 and all guards before applying; a
  new plan always needs a new review/approval.
- Never use `-target`, `-replace`, `-destroy`, `-refresh=false`, or `-lock=false`
  to bypass an unexpected plan. Treat deletes, replacements, protected-resource
  actions, and unexplained drift as stop conditions.
- Keep `orders_lifecycle=disabled` unless explicitly authorized. Do not enable
  privacy, erasure, freeze, upload-cutover, or other global execution flags as
  a side effect of an unrelated change.

## Testing and packaging

- Focused Python test: `python -m pytest tests/<test_file>.py -q` or a node such
  as `python -m pytest tests/test_p20_api_contract_consistency.py -q`.
- Full Python suite: `python -m pytest tests/ -q`; it requires dependencies from
  `requirements.txt`, including `moto` for AWS mocks.
- Unified local RIS/Mays-Orders QA: `python scripts/unified_tests.py <PROFILE>`;
  profiles are `RIS_NATIVE`, `MAYS_MODULE`, `XREPO_CONTRACT`, `XREPO_E2E`,
  `MODULE_BUILD`, `UPGRADE_GATE`, `FULL`, and locked `LIVE`. The exact source
  SHAs are recorded in `installer/mays-orders-test-versions.json`; the runner
  verifies the clean Mays checkout against the active builder pin and generated
  module manifest before reporting module tests as provenance-valid. Its JSON
  report defaults to `docs/reports/RIS-MAYS-ORDERS-UNIFIED-TESTSUITE-19F2.results.json`.
- Mays-Orders upgrades require the exact candidate checkout, candidate original
  tests, generated-module artifact/contract checks, and RIS XRepo contract/E2E
  profiles together. Run `UPGRADE_GATE --mays-version upgrade_candidate
  --mays-source <clean-exact-checkout>` only after the candidate source is
  available; a current integrated-version PASS is not an upgrade-candidate PASS.
  `LIVE` never runs from this orchestrator; live tests require a separate task.
- **Process isolation is mandatory:** do not combine the general Temp root with
  `MO_ORDERS_SRC` in a full RIS `PYTHONPATH`. RIS, Mays-Orders, and XRepo jobs
  run in separate child processes with job-scoped environments. RIS native
  jobs have no `MO_ORDERS_SRC`; only XRepo jobs receive the explicit Mays
  `lambda/src`; Mays jobs use only their own source path. Never export a global
  `MO_ORDERS_SRC` or merge the two source trees into one `PYTHONPATH`. Child
  processes also receive empty AWS config/credential files, with ambient AWS
  credential/profile variables removed, so local tests cannot discover host
  credentials or silently invoke live AWS APIs.
- `./scripts/parallel_tests.sh static` runs the repository regression checks;
  `./scripts/parallel_tests.sh ris-dev` runs the live installation verifier.
  These scripts default to `AWS_PROFILE=mayaws` and `/tmp/tfS3`; override them
  deliberately for another installation and inspect the target before running.
- API/auth changes must update the handler, `docs/api/API-STANDARD.md`, and
  the corresponding contract tests. Cognito JWT authentication and the
  `custom:tenant_id` tenant boundary must not be bypassed.

## AWS and runtime guardrails

## Ephemeral environment lifecycle (binding)

- Lifecycle classification is authoritative: `RIS-DEV=KEEP`, `RIS-DEV2=EPHEMERAL`,
  `RIS-Agent=separate lifecycle`, `Shared Infrastructure=PROTECTED`; the
  CloudTrail archive follows its existing approved retention. Do not create a
  parallel lifecycle policy or infer ownership from resource names alone.
- At the start of each development task, check and record the status of
  temporary AWS test environments. Prefer local development and CI; provision
  AWS test environments only for a named, approved live-test window with a
  documented purpose, test owner, and cleanup owner/deadline.
- After a live acceptance window—whether it passes or fails—prioritize the
  controlled cleanup workflow. No automatic deletion: generate/review a fresh
  scoped plan and obtain explicit approval for that exact mutation before
  applying it. Never convert `EPHEMERAL` classification into blanket deletion
  authority.
- Perform a daily read-only review of remaining temporary resources and cost
  drivers; do not create paid AWS monitoring infrastructure for this routine.
- Every task handoff must state temporary-environment status, outstanding
  resources/cost drivers, live-test window, cleanup owner/deadline, last
  read-only check, and any blocked cleanup decision. Do not continue operating
  an ephemeral environment without a recorded purpose, scheduled test window,
  and cleanup responsibility.

- Before live operations verify STS account, region, profile, workspace,
  backend state key, state lineage/serial, and the protected-resource baseline.
- Do not mutate Cognito, CloudFront/OAC, Route53/DNS, ACM, JWT/OAuth
  configuration, or foreign/shared resources without an explicit scope that
  names those changes. Never destroy resources merely because they are absent
  from a local checkout.
- Runtime flow is API Gateway/Cognito JWT → Lambda → WorkItem/SQS/DLQ →
  ecosystem selection → domain agent → DynamoDB. Work items use conditional
  idempotent writes; preserve tenant/user ownership checks and do not add new
  `UserProfile` fields without updating the contract.
- Documents use presigned URLs and tenant/user-scoped keys; do not put PII in
  object keys or commit secrets/config credentials.
- Production auth is isolated per site: `mays-job-matcher.app` uses its
  dedicated Jobsearch pool `eu-central-1_ZURSMpD2O` (client
  `5hb3f6dj5ialg77jf4blur9g6g`, custom domain `auth.mays-job-matcher.app`), not
  the RIS kernel pool. Never migrate, replace, detach, or re-point a production
  site's pool, client, or domain as a side effect of an upgrade; that requires
  an explicit scope naming the site and the target pool.
