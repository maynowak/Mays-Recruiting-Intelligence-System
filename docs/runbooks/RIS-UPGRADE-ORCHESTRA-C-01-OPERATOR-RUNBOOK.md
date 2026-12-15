# RIS Upgrade Orchestra C-01 — Operator Runbook

## Current handoff hold — DEV2 is not installed

At handoff baseline DSGVO `f2d4fa9` / Upgrade `65e16d0`, DEV2 state is empty
(lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial 88, zero resources).
`ris-dev-old` is a distinct populated source (lineage
`f8d2714f-ff09-433d-1f87-0074d2c735d4`, serial 12), not a renamed target.
The existing config selects `ris-dev-old` → `ris-dev2`. Do not invoke the
existing-installation path against empty DEV2 state, install a parallel DEV2,
restore/import state, or assume OLD has already migrated.

The upgrade candidate must retain the existing DSGVO runtime implementation at
`89dd45b` (included in DSGVO `f2d4fa9`) or prove exact source-equivalent
behavior: durable deletion-ledger resource-digest C1A/C1B wiring, fail-closed
pre-serving restore gate, consent state/history and purpose/version/hash/owner
binding, tombstone-before-restore filtering, and no withdrawn-consent/erasure
replay. Reuse existing B03–B07, installer, backup, restore and reconciliation
components and preserve their provenance-bound test/evidence artifacts. Do not
reimplement privacy features or add another ledger/installer.

Before a future target plan, require owner verification of account, region,
profile, workspace, backend bucket/key/lock table and current state
lineage/serial; protected-resource baseline; and exact external Cognito
pool/ARN/issuer/human-client/M2M-client references. Identity is preserve-only:
no user creation or Cognito mutation. All release-matrix Privacy/Legal,
transfer, retention, backup/PITR, deletion, candidate and source fence/drain
gates continue to apply. This handoff is not approval to plan, install, restore,
activate or clean up.

Separately, refer the mismatch between the Dec-5 report (destroy blocked/not
applied) and Dec-6 CloudTrail deletion events attributed to `devnemo` to the
approving operator/resource owner. Confirm the exact authorization, execution
and archive disposition in the existing change record; actor attribution is
not approval. Do not infer the resolution or rewrite historical evidence.

Temporary-environment record: last read-only check 2026-12-07; DEV2 runtime is
absent but its state/lock and tagged archive remain; OLD is populated with its
own backend/state, lock, active trail and runtime resources. Costs are not
allocated by project. No live-test window or cleanup owner/deadline is
established. Preserve resources; B07 remains separately approval-required and
default-disabled.

**Purpose:** controlled, owner-authorized execution of the existing B03–B07
pipeline after the release matrix is cleared. This document grants no access or
authorization. The current state is local-only; do not start a live execution
until the matrix's applicable blockers have evidence and approvals.

## Before starting

1. Name the change owner, OLD and V2 technical owners, partner operator,
   Privacy/Legal approver, rollback decision owner, execution window and
   incident contact. Record references in the change record.
2. Resolve and attach the exact-source Mays originals/module-build/XRepo
   candidate artifacts. Keep Mays-Orders in its isolated process/source
   boundary; do not combine it with RIS `PYTHONPATH`.
3. Verify source SHA, account IDs, regions, roles/trust, state bucket/key/lock
   table, workspace, state lineage/serial, backend configuration and protected
   resource inventory with the owners. Never infer these from this checkout.
4. Obtain owner-approved immutable backup/current snapshot and maintenance
   evidence hashes; verify restore scope, Identity references, deletions and
   transfer/retention decisions. Confirm no unresolved deletion or unknown
   writer/worker/queue/mapping.
5. Obtain Privacy/Legal clearance for the actual processing, retention,
   erasure, backup/PITR and third-party transfer scope. A local B06 test report
   is not this clearance.
6. Confirm `enable_backup_stage`, `enable_restore_stage`, `enable_delta_stage`
   and `enable_cleanup_stage` remain false until their separately approved
   phase. Do not edit the existing partner configuration through the Pipeline.

## Ordered execution and control points

Follow the Pipeline stages and inspect the named artifacts for that exact run;
do not skip ahead or substitute artifacts from a different execution.

1. **Preflight → CandidateEvidence → BuildPackage → Validate.** Verify pinned
   source and candidate provenance, generated artifacts, hashes and isolated
   test evidence.
2. **Plan → Approval → Apply → Verify.** Review exact plan SHA, state lineage /
   serial, account/workspace and change shape. Approve only that execution and
   saved plan. Verify install handoff and unchanged protected/external Identity.
3. **RestorePreflight → RestoreApproval → RestoreIdentity** (only when enabled
   and approved). Review exact archive/scope and restore plan. Keep writes
   paused; validate identity and deletion/restore reconciliation.
4. **DeltaPlan → DeltaReview → FinalReconcilePlan → FinalReconcileApproval →
   FinalReconcile.** Confirm complete OLD and Mays-Orders fence/drain evidence,
   final snapshot hashes and zero unresolved deletion conflicts. Approve only
   the exact reconcile plan. Failure leaves the run stopped; no switch occurs.
5. **PartnerSwitch.** The partner operator manually changes the existing
   `RIS_API_BASE_URL` to the exact reviewed V2 URL. Record the change reference;
   do not mutate a partner repository or config automatically.
6. **PartnerAcceptanceCheck → PartnerAcceptanceApproval.** Require fresh V2
   health/runtime evidence, unchanged external Identity, correct reconciliation
   receipt, required candidate and B06 groups, and read-back integrity. Review
   privacy scope and legal approvals separately from test results.
7. **V2WriteReleasePlan → V2WriteReleaseApproval → V2WriteRelease.** Review the
   narrow exact saved plan and current state. The conditional durable WorkItems
   write-release marker is written **before** Terraform apply. Its creation is
   the conservative irreversible boundary. If marker creation may have
   succeeded, or apply/runtime verification fails afterwards, STOP and invoke
   incident/data-reconciliation procedures. A simple OLD URL switch-back is
   prohibited after this boundary.
8. **Optional B07 only in a separately authorized later change.** Close the
   rollback window explicitly, review exact KEEP/REMOVE evidence and privacy /
   backup disposition, then approve the exact OLD destroy plan. Cleanup remains
   default-disabled and is not part of this acceptance runbook execution.

## STOP, retry and resume rules

- **STOP immediately** for missing/stale/contradictory evidence; failed or
  BLOCKED candidate/B06 group; unexpected plan action; account, region, backend,
  workspace, lineage or serial mismatch; protected/shared resource change;
  Identity mutation; unresolved deletion; nonzero/unverified queue/work; failed
  health/read-back; privacy/transfer uncertainty; changed plan/config/hash; or
  any failed stage. Do not approve through a STOP.
- Preserve pipeline/build IDs and read-only artifacts/log references. Do not
  edit, overwrite, or reuse a reviewed artifact. Notify owners and record the
  STOP reason and whether a write-release marker could exist.
- Resume is **not** “continue with whatever artifacts remain.” Start a new
  execution only after the owner revalidates the immutable inputs, source,
  runtime inventory/evidence freshness, backend/state identity and exact plan.
  Any changed source/config/evidence/state/plan requires regeneration and fresh
  approval. Use the existing CodePipeline failed-stage retry only when the
  operator confirms it preserves the exact approved execution inputs and no
  mutation may have occurred; otherwise restart from preflight.
- Before marker creation only: if V2 remains fenced and evidence proves no
  release marker exists, an authorized partner operator may manually restore
  the exact OLD endpoint. Run the existing `partner_acceptance.py --mode
  rollback-old` verifier with the approved receipt, fresh runtime evidence and
  operator confirmation. This does not roll back data or deletion/consent state.
- At/after marker creation: no simple OLD rollback. Stop writes as incident
  response permits, preserve evidence and perform separately approved data
  reconciliation. Do not delete the marker or infer safety from a failed apply.

## Closeout

Record exact source/execution IDs, approvals, artifact SHA-256 values, state
lineage/serial, manual partner change reference, verification results, any
STOP/retry, marker state and remaining risks. Update the release matrix from
owner evidence; do not change a blocked status based on local tests alone.
