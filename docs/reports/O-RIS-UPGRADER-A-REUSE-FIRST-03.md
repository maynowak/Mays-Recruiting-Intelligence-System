# O-RIS-UPGRADER-A — REUSE-FIRST-03

**Status: E01–E05 PASS; E06 NOT READY FOR PLAN. No remote Terraform plan, Apply, smoke test, or test data.**  
**Task branch:** `feature/ris-upgrader-01`, V2/security baseline retained  
**OLD source:** `f4e08edabfca38f5c86a72647a18dd963555f1a4`  
**Mays pin:** `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`  
**Reuse patch:** `feature/ris-upgrader-old-f4-reuse` @ `9cbaeb9650f5552e449966500e9ccad04fa5c79c`

## E01–E02 — find and compatibility

- **Result transport:** `7888634aa0d167c8db3be00bed5cbc1ed4056349` is an ancestor
  of OLD `f4e08eda`. Its implementation and tests are recorded in
  `5eafc88` / `docs/reports/RIS-ATS-RESULT-TRANSPORT-GATE-01.md`. That report
  documents the plan-known enable flag, module output references, worker
  environment, least-privilege SQS/Secrets Manager policies, and fail-closed
  behavior. Later commits evolved the wiring; OLD f4 currently had static
  `order_result_*` variables, so those historical lines could not simply be
  cherry-picked unchanged.
- **Mays contract:** exact db4 pin is patch-free and natively exports
  `results_queue_url`, `results_queue_arn`, and `result_hmac_secret_arn`.
  Official Builder `--check` confirms the expected 23-output contract. The
  historical Builder injection is deliberately not reused: it would duplicate
  upstream db4 outputs.
- **Cognito/CORS:** `4c48f4c96866a4bc3c3f3a4006685cdadb0eb91a` is on the
  current task branch, not in f4. Its initial-create exception and documents
  CORS isolation were explicitly `ris-dev2`-scoped; neither is safe to copy
  verbatim to OLD. The patch adapts the same checks narrowly to the exact OLD
  workspace and adds an OLD-only CORS input.

## E03–E04 — targeted reuse patch

Pushed to the separate source branch `feature/ris-upgrader-old-f4-reuse` at
`9cbaeb9`; it is based on f4 and does not alter or rebase the V2 task branch.

- Managed result queue URL/ARN and HMAC-secret ARN are read from generated Mays
  module outputs. A separate default-off `orders_agent_result_enabled` flag
  controls the Mays transport and its producer role grant; the worker's three
  existing IAM policy addresses use the plan-known flag rather than apply-time
  ARN values. Static external queue inputs remain supported. Secret value is
  neither configured nor read.
- OLD documents CORS uses a dedicated test-origin variable, default `[]`;
  validation rejects wildcard, path-bearing, and production Mays origins.
  No test origin was configured.
- Installer Cognito exception applies only to `ris-dev-old/dev`, the exact RIS
  or embedded Orders Cognito module addresses, and `create` actions. It is
  granted to the apply guard only after the selected `ris-dev-old` workspace
  state-list succeeds empty and every non-no-op plan action is a create.
  Other project names, workspaces, addresses, updates, replacements, deletes,
  unreadable/nonempty states, and mixed-action plans remain blocked.
- No generated Mays file, production identity/domain/CORS setting, AWS resource,
  installer-wide policy, or Main branch was changed. Broader ARN/report
  consolidation remains deferred.

## E05 — validation

- Focused suites (`test_ris_plan_guard.py`,
  `test_old_managed_orders_result_wiring.py`,
  `test_build_mays_orders_transport_outputs.py`,
  `test_generated_module_artifact.py`): **25 passed, 9 skipped**.
- Terraform recursive format check: PASS. Root backend-free validate: PASS,
  with 27 existing provider deprecation warnings.
- Official Mays Builder `--check`: PASS, exact db4 pin and 23-output contract.
- `git diff --check`: PASS.

## E06 — installation gate remains closed

No OLD backend/state key/lock table has been approved or selected. The test
window and cost ceiling, named operator, cleanup owner, and cleanup deadline
remain unspecified. The patch intentionally leaves result transport off by
default and documents CORS origins as empty. A05 is therefore not ready: do not
initialize an AWS backend or produce a plan until an isolated backend and those
operational controls are supplied and the final OLD overlay is reviewed. If a
plan is later generated, stop at GA1 for approval bound to the exact plan hash.
No Apply, live identity, smoke call, fixture, cleanup, Orchestra B, or pipeline
deployment occurred.
