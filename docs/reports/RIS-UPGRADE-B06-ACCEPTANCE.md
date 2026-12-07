# O-RIS-UPGRADER-B06 — Acceptance

**Local implementation:** `PASS — READY FOR B07 CLEANUP`
**Base:** `9b2b49f`
**Live acceptance:** `BLOCKED / NOT RUN` — no AWS reads/mutations, CodePipeline
execution, target data inspection, or partner change was performed.

## DID / DONE / NEXT

| Step | Result | Evidence |
|---|---|---|
| B06.1 classify four prior failures | **DONE** | (1) Worker/analysis bundle review digests were stale after B05’s runtime fence; updated to deterministic locally rebuilt bundle hashes. (2) Preserved RIS-DEV2 reader archive remains immutable at its recorded SHA; the contract now checks unchanged members and asserts the B05 maintenance fence is additive in source rather than requiring the old deployed artifact to equal new source. (3) Terraform test expected an obsolete direct variable pass-through; corrected it to assert the current conditional local/fallback wiring. (4) Upgrade preflight test expected an obsolete candidate label; aligned it with the current pinned first-test-candidate status. All four targeted tests pass. |
| B06.2 RIS/Mays-Orders integration | **DONE / PASS locally** | Existing Mays originals, module-build, XRepo contract and XRepo E2E profiles must be PASS in the same CodePipeline `CandidateTests` artifact. Added complementary RIS Orders/reader/transport integration group: **207 passed, 12 subtests passed**. |
| B06.3 DSGVO acceptance | **DONE / PASS locally** | Reused consent, receipt, erasure, deletion, S3/document-erasure and CV-consent suites: **179 passed**. |
| B06.4 Security acceptance | **DONE / PASS locally** | Reused Identity, partner boundary, cursor, API security, tenant resolution, subject fence and document access suites: **131 passed, 1 skipped, 6 subtests passed**. |
| B06.5 data integrity | **DONE locally** | Reconciliation now performs consistent DynamoDB row read-back, S3 document content SHA-256 read-back, and tombstone deletion absence checks. Compact evidence binds counts and hashes for partner profiles/CVs, documents and completed results to the sealed final snapshot. Local integrity group: **78 passed**. |
| B06.6 CodePipeline gates | **DONE locally** | Existing PartnerAcceptanceCheck now consumes CandidateTests evidence and runs the isolated B06 groups plus data-integrity validation. It emits PASS/FAIL/BLOCKED evidence. Partner acceptance incorporates its digest; both exact release-plan preparation and apply reject missing/non-PASS B06 groups. |
| B06.7 compact result | **DONE locally** | `scripts/upgrade/acceptance_suite.py` writes `local-acceptance.json` with overall status, group results, provenance, read-back hashes/counts, and evidence digest; no row values/PII are included. Partner/V2 runtime acceptance remains a separate live gate. |
| B06.8 local suite, commit, push | **DONE** | Full suite: **3370 passed, 145 skipped, 455 subtests passed** (one pre-existing timestamp deprecation warning). Root and Pipeline Terraform local validation/formatting passed; Pipeline YAML, shell, inline Python syntax, and `git diff --check` passed. Commit/push recorded in branch history; no Main merge. |

## Live gates remain closed

`local-acceptance.json` is local/test-and-artifact evidence, not live acceptance. A normal V2 write release still requires current owner-provided runtime inventories/evidence, successful target-side consistent read-back under the supplied target role, V2 health, manual partner binding acceptance, and the separate release approval. A failed or blocked gate stops the pipeline. No OLD deletion or write release occurred.
