# O-RIS-UPGRADER-B04 — Restore & Identity

**Status:** `READY FOR B05 — DELTA & SWITCH` (local implementation and synthetic validation complete; runtime stage remains disabled until owner inputs are approved).
**Base:** `c8fdf95` on `feature/ris-upgrader-old-f4-reuse`.
**Scope:** `ris-dev-old` → `ris-dev2`; no AWS calls, mutations, pipeline execution, production switch, or Cognito changes.

## DID / DONE / NEXT

| Step | Result | Evidence / boundary |
|---|---|---|
| B04.1 reuse restore routines | **DONE** | Reuses `scripts/upgrade/backup.py` verification/unpack, R08 `privacy_deletion_ledger.resource_digest`, and existing `RecoveryPlanV1` contract. No parallel recovery-state framework was added. |
| B04.2 manifest/integrity | **DONE** | Checks approved archive SHA, sidecar and embedded manifest, pinned source identity, schema, exact privacy scope, dataset/document counts, and per-file hashes. |
| B04.3 imports | **DONE, synthetic/local** | Conditional create-or-identical no-op for partner applications, API profiles, partner profiles, applications, consent, completed work results, deletion ledger, and mapped documents. Conflicts fail closed; no overwrite. |
| B04.4 erasure and mapping | **DONE** | Replays ledger tombstones as a restore filter before writes; imports deletion evidence; retains tenant/owner fields and requires explicit source/target document keys and tenant/owner metadata. |
| B04.5 external Identity | **DONE, runtime-gated** | Uses only owner-verified external pool/client references and read-only Cognito `Describe` checks. No user/pool/client/domain/certificate creation or mutation. |
| B04.6 CodePipeline | **DONE, disabled by default** | Optional `RestorePreflight → RestoreApproval → RestoreIdentity` stages. Approval follows a no-write plan; apply recomputes and compares the approved archive/data/state plan before conditional imports. |
| B04.7 regression/commit/push | **NEXT** | Finish final review, commit, and push only to the feature branch. |

## Safety and execution gates

`enable_restore_stage` defaults to `false`. To enable the stage, the owner must provide the exact B02 archive bucket/key/SHA, external Identity references and approval IDs, restore-table mapping, existing documents bucket, a still-valid approved OLD operating-window reference, and the explicit target role/backend. CodeBuild verifies target account, backend state object/ACTIVE lock table/state lineage+serial, target tables, document bucket, and Cognito pool/client references at runtime. The target role must be explicitly restricted to required reads and conditional writes on the listed `ris-dev2-dev-*` tables and tenant-scoped documents.

Restore is staging-only: it does not switch traffic or modify Identity. CodeBuild retry is disabled; if a job is rerun, identical existing records become no-ops while different records stop with a conflict. The approved target plan includes archive SHA, counts, deletion skips, approval references, and Terraform state lineage/serial; no row values or document contents are emitted to logs or artifacts.

## Validation

- B04/backup/runtime/pipeline/R08 focused suite: **36 passed** (after final run).
- Terraform pipeline `fmt -check` and `validate`: **PASS**.
- All CodeBuild buildspec YAML files parse; Python compile and `restore.py --help`: **PASS**.
- `git diff --check`: **PASS**.
- No AWS credentials/reads, CodePipeline execution, DynamoDB/S3 writes, Cognito calls, or Apply were performed locally.

## NEXT — B05

Proceed with Delta & Switch design/implementation only after this branch checkpoint. Keep the productive switch separate and blocked pending its own approved delta, privacy/security, backend/Identity, OLD-window, and manual-approval gates.
