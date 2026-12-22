# MI-03B2 local verification record

## Result

Mandatory provenance validation is wired into the production reporter's
`write_report` completeness and gate path. A separately supplied expected
context is compared with the checked-out repository/HEAD, runtime scanner job
results, provenance sidecar, producer identity, scanner/tool declarations, and
SHA-256 of each report file. Archive identity is not treated as report-file
digest. Missing, duplicate, unsafe, ambiguous, stale, or mismatched evidence
blocks completeness and gate PASS.

Synthetic contexts are labeled `synthetic_test`, cannot be passed through the
production CLI, and are explicitly marked unauthenticated. The validator does
not claim that a caller-provided expected context is itself authenticated.
Trusted hosted producer context acquisition, run/job identity materialization,
and integration remain B4 work. The workflow and gate remain operationally
inactive.

## Tests

* P01–P18 in `tests/test_mi03b2_provenance_binding.py`: **18 passed**.
* Reporter regressions plus B1/R03 characterization: **61 passed, 3
  deselected**. Deselected historical tests are not counted as passes:
  `checked_in_owner_batch_approval_matches_exact_baseline_set`,
  `separate_612_approval_hash_mismatch_blocks_gate`, and
  `separate_612_incomplete_baseline_evidence_blocks_gate`.
* Adding the two Git-mode audit regressions: **63 passed, 3 deselected** total.
* Governance validators: `scripts/validate_audit_reports.py` PASS and
  `scripts/validate_release.py` PASS. Their regression suites:
  `tests/test_audit_report_validator.py` plus
  `tests/test_release_validator.py`: **5 passed**.
* Git-mode audit: `tests/test_git_mode_audit.py`: **2 passed**.
* Historical B2 Evidence Closure remains the recorded **100/100** against
  exact Main blobs/digests; the R04 historical report records its 339-path
  provenance result. This was historical closure evidence, not recomputed
  against the new B2 working tree.
* Independent implementation review: **CONDITIONAL PASS**; no concrete local
  blocker. Condition is that hosted-use claims and operational activation
  remain gated on B4 supplying and verifying trusted producer context.
* B1/R03 behavior remains covered, including the clean Gitleaks no-SARIF
  exception for its explicit producer-bound no-report record and blocking
  malformed evidence.
* No scanners or hosted workflows were run.

## Integration checkpoint (read-only status)

At final acceptance, `origin/main` remained exactly
`d2f22244f3d0deb07fc194aa40d7396ee36ae774`. PR #25 remained OPEN at
`ca77948c0dfc39cd596aa06f929575fa5cf2f088` and was not changed. Its current
GitHub base/head metadata reports `CONFLICTING` / `DIRTY`; its existing hosted
Security CI includes Gitleaks, consolidated evidence, baseline-gate, and
CodeQL check failures. These are historical PR #25 hosted results and are not
local B2 results; they were not altered or represented as B2 acceptance.

The local candidate is not a release. Exact-head CI for a B2 pull request is
pending publication; no Security workflow was manually activated.

## Boundaries and residuals

CodeQL SARIF and `CODEQL_RESULT` are checked against the same CodeQL producer
identity and run context. No separate GitHub CodeQL check producer/API or
permissions contract is asserted; that residual is handed to MI-03G.

B4 must provide and verify trusted hosted producer context before this
synthetic contract can support any hosted-use claim. This record is local
verification only, not Security CI activation, baseline/disposition approval,
or release evidence.
