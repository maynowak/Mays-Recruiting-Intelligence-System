# RIS-MO-DSGVO-ADOPTION-09A — candidate adoption verification

**Priority:** P0  
**Status:** IN PROGRESS — exact candidate version registered; artifact build and
candidate Unified gates pending.  
**RIS branch:** `feature/ris-mo-dsgvo-integration-05`  
**Candidate:** `mo-ris-dsgvo-integration-05` / `0.1.0-alpha.1`  
**Exact source:** `ae24b696da17cff0d0896577c9f1857853bcec8b` on
`feature/mo-dsgvo-integration-05-candidate`. This source contains code baseline
`dc4d4a3` plus documentation-only commits.  
**Active integrated pin:** `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`
(unchanged).

## Scope and controls

Consolidate/version the already implemented candidate ledger and anonymization
extensions for candidate-only integration verification. No provider code,
tests, or new routes are in scope. Preserve the existing RC4 transport and
RIS/Mays compatibility contracts. Do not activate the ledger, change the
integrated pin, perform AWS operations, deploy, merge to main, or address
conditional 09B subject linkage.

## Completed checkpoints

1. **Version identity:** `installer/mays-orders-test-versions.json` now maps
   `upgrade_candidate` to the exact clean candidate HEAD and the provider's
   declared candidate ID/version. `integrated` and the runtime builder pin
   remain `db4f9e7`.

## Pending

- Build candidate module using the existing RIS builder's explicit
  `--candidate-source` / `--candidate-id` mode into an isolated worktree.
- Confirm generated manifest source SHA and Lambda artifact hash match.
- Run existing Unified `UPGRADE_GATE` and focused existing profiles against
  the exact candidate source and generated artifact; record every PASS,
  BLOCKED, or FAIL without suppressing known failures.
- Update the DSGVO master, reconcile historical/current test evidence, and
  complete commit/push checkpoints.

No provider implementation or test suite has been added. No active pin change,
ledger activation, AWS mutation, deployment, or main merge has occurred.
