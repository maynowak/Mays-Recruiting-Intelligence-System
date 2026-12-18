# RIS-MO-DSGVO-ADOPTION-09A — candidate adoption verification

**Priority:** P0  
**Status:** BLOCKED — candidate identity and generated artifact verified; the
existing full Unified `UPGRADE_GATE` has non-PASS groups. Adoption is not
accepted.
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
2. **Candidate build:** Existing Builder candidate mode generated the
   `orders-service` module in an isolated RIS worktree. Manifest source is
   `ae24b696da17cff0d0896577c9f1857853bcec8b`; generated Lambda ZIP SHA-256 is
   `f478d046cfadc11b98512f718e04662fd5a6f86f96c5d0d31e2df2b68a6f1906`.
   Terraform `fmt`, backend-free `init`, and `validate` passed. The generated
   artifact contract tests pass **9/9** against this manifest/ZIP. The existing
   RIS artifact assertion was adjusted to derive the ZIP module set from the
   generated manifest and accept Terraform's normalized spacing; no testsuite
   or provider functionality was added.
3. **Unified candidate gate:** Current evidence is preserved at
   [`RIS-MO-DSGVO-ADOPTION-09A-UPGRADE-7941833.json`](RIS-MO-DSGVO-ADOPTION-09A-UPGRADE-7941833.json).
   Candidate provenance is `VERIFIED`. Results: Mays Lambda **587 PASS**;
   Mays Module Builder **54 PASS / 33 FAIL / 47 ERROR**; installer **80 PASS /
   1 SKIP** (runner status `BLOCKED`); seed tools **28 PASS**; Cognito backup
   **2 PASS**; XRepo contract **134 PASS + 4 subtests PASS**; XRepo E2E **39
   PASS**; RIS Builder contract **60 PASS**; generated artifact **9 PASS**.
   RIS Native runner status is `BLOCKED`; its output reports **3,281 PASS, 64
   FAIL, 143 SKIP, and 455 passing subtests**. Unified aggregate status is
   **BLOCKED**. No failure is waived or represented as candidate acceptance.

## Pending

- Disposition/fix the existing Builder and RIS-Native failures in their owning
  contracts before requesting a fresh upgrade gate; classify platform limits
  separately from functional failures.
- Do not accept adoption until a fresh candidate-bound Unified gate is
  non-BLOCKED and every required group has an approved disposition.
- The DSGVO master now records this blocked checkpoint. Historical evidence is
  not substituted for the current candidate-bound JSON report.

## Remediation checkpoint — 2026-11-30

RIS-owned invocation/evidence corrections are committed; focused affected
groups pass (80 passed, 1 scope skip). The existing `MAYS_MODULE` recheck
verifies exact candidate provenance; Mays Lambda (587), seed tools (28), and
Cognito backup (2) pass. Builder remains FAIL (Unified: 68 passed, 19 failed,
47 errors); installer remains BLOCKED (80 passed, required Terraform validation
skipped after guarded backend-free init failed). See
[`RIS-MO-DSGVO-ADOPTION-09A-REMEDIATION-01.md`](RIS-MO-DSGVO-ADOPTION-09A-REMEDIATION-01.md)
for root-cause classification and seven Mays-owned change requests. The full
`UPGRADE_GATE` has **not** been rerun. The original 9/9 generated Orders-module
artifact evidence remains preserved and is not overall acceptance.

No provider implementation or test suite has been added. No active pin change,
ledger activation, AWS mutation, deployment, or main merge has occurred.
