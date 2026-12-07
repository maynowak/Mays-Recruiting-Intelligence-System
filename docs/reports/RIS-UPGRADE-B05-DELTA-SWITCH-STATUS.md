# O-RIS-UPGRADER-B05 — KISS maintenance-window status

**Status:** `BLOCKED — NOT READY FOR B06`  
**Base:** `ef85072` on `feature/ris-upgrader-old-f4-reuse`  
**Execution:** local code/tests only. No AWS reads or mutations, CodePipeline run,
partner config change, live switch, commit, or push.

## DID / DONE / NEXT

| Step | Result | Evidence / boundary |
|---|---|---|
| B05.1 retain delta planner | **DONE locally** | `scripts/upgrade/delta.py` compares verified archives, emits counts/hashes, and requires a hashed technical OLD drain-evidence artifact newer than the baseline and older than the final snapshot. |
| B05.2 OLD maintenance/drain | **PARTIAL** | `upgrade_maintenance_mode` rejects writes at RIS Lambda entrypoints; `upgrade_workers_paused` independently disables RIS worker/dispatch SQS mappings. `maintenance_evidence.py` checks function flags/age, mappings, SQS counts and active WorkItems. This does not fence separately owned Mays-Orders producers/workers or prove every possible external writer is stopped. |
| B05.3 final data reconciliation | **PARTIAL / NOT PIPELINED** | `scripts/upgrade/reconcile.py` plans and applies ledger-backed deletes plus staging upserts using restore adapters. No CodePipeline final-reconcile/apply action currently invokes it; target IAM, owner approval binding and all table/document key semantics have not been integration-validated. |
| B05.4 partner version switch | **PARTIAL / MANUAL ONLY** | `version-switch.json` can present exact OLD and verified V2 endpoints; partner operator must change existing `RIS_API_BASE_URL`. There is no partner-side acceptance evidence/verification stage in the current pipeline. |
| B05.5 V2 verification before write release | **BLOCKED** | No complete acceptance gate currently proves partner connectivity and reconciled V2 state before the separately controlled V2 write release. |
| B05.6 pre-release rollback | **PARTIAL / RUNBOOK ONLY** | Switch artifact records OLD/V2 values and a pre-release rollback boundary. There is no pipeline-controlled rollback/acceptance transition. After V2 writes, a separate reconciliation is required; no simple rollback is claimed. |
| B05.7 CodePipeline | **PARTIAL** | Optional `DeltaPlan → DeltaReview` stages validate evidence and emit the manual switch artifact. They do not execute final reconciliation, partner acceptance, write release, or rollback. |
| B05.8 commit/push | **NOT DONE** | Not safe to report B06 readiness or push an acceptance claim while B05.2–B05.7 remain incomplete. |

## Remaining acceptance blockers

1. Define the concrete owner-operated OLD coverage for separately owned producers/workers and verify that the evidence enumerates every writer/queue in scope.
2. Wire an approved final snapshot reconciliation action into CodePipeline, bind approval to exact archive/evidence/plan hashes, and validate target-role permissions and deletion ownership conditions.
3. Add manual partner-switch and partner-acceptance gates; require verifiable V2 connectivity and data checks before owner-run V2 write release.
4. Document and exercise pre-write-release rollback to OLD. Keep post-write rollback blocked absent a separate data reconciliation.
5. Re-run all focused tests, Terraform local validation/formatting, YAML parsing, bundle checks, and `git diff --check`; then commit/push only after these gates are supportable.

## Validation to date

- Synthetic delta, maintenance, restore, reconcile and pipeline-contract tests are under development; no final suite result is asserted here.
- Terraform checks passed before the latest Pipeline/evidence/reconciliation edits and must be rerun.
- No live AWS or partner operation has been performed.
