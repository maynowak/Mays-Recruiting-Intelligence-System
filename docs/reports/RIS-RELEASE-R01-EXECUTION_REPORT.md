# RIS-RELEASE-R01 — Local execution report

**Status:** Approval materials prepared; owner decision pending. No approval,
merge, or release.

## Scope and provenance

- Repository: RIS, PR #25, branch
  `integration/ris-dsgvo-main-consolidation-01`.
- Source/tested code head: `2f5a695a9796dc35b33054c577e56dde1c9b214a`.
- Main: `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9`.
- Scope: local preparation only for the DSGVO release; integrated provider
  `db4f9e7` remains unchanged. No provider promotion, AWS operation, merge, or
  release.

## WG-A — LOW/WARNING owner packet

- Exact run: `50063119328`, candidate
  `caf7d6c6d0318ae3d2ec812607ed67664c35f4b7`.
- The packet contains exactly **690 unique IDs**: **676 LOW + 14 WARNING**.
  The two HIGH findings are excluded.
- Canonical SHA-256:  
  `0d1e8d32cfd241d506e14d3d4049f1fa3e56288491e7f3640f1f712422eba19c`
  over lexicographically sorted IDs, UTF-8, LF-delimited, final LF included.
- Per-finding run, prior-run, and baseline evidence is in
  `docs/security/RIS-PR25-OWNER-APPROVAL-50063119328.json`; review form is in
  the adjacent Markdown packet.
- All 690 remain **OPEN**. No proposed classification was supported by an
  exact approved-baseline record for these IDs. Owner and approval fields are
  null/pending. The existing approved 2,120-ID hash
  `86add4f04a47b5d5d769fdcbb40513b77ef925a278c689835a173516f1e02ad4` applies
  only to its distinct historical set and does not approve this batch.
- Validation recomputed exact membership against current run findings and
  verified count, uniqueness, sorting, severity totals, and the final-LF hash.
  No baseline or policy changes.

## WG-B — AWS-0135

- Both findings remain **OPEN**:
  `937ac5a0b65fdabe31f2-1` (queue, `main.tf:130`) and
  `937ac5a0b65fdabe31f2-2` (DLQ, `main.tf:144`).
- Terraform's managed-SSE path sets `sqs_managed_sse_enabled = true`; the
  fallback uses `kms_master_key_id = "alias/aws/sqs"`. The scanner identifies
  missing **customer-managed-key control**, not absence of encryption at rest.
- Existing triage says no blanket CMK mandate is inferred and no Terraform
  change is approved. A proposed owner-decision template requests the applicable
  policy clause and delegated decision-maker, queue-by-queue ownership/use and
  payload classification, deployed-configuration evidence, and separate
  encryption-acceptability versus risk-acceptance decisions.
- No CMK implementation, AWS query/mutation, or risk acceptance was performed.

## WG-C — separate CodeQL check

- The CodeQL scanner workflow job and analysis step are **PASS**; the separate
  GitHub PR check named `CodeQL` is **FAIL**.
- Exact check run `154340242346` on head
  `2f5a695a9796dc35b33054c577e56dde1c9b214a` reports “147 new alerts including
  12 high severity security vulnerabilities” (12 high, 2 medium, 7 warnings,
  126 notes). Available annotations include workflow cache-poisoning alerts.
- The check failure is therefore **alert-based**, not a scanner-job execution
  failure. Full alert-set attribution and which alerts are newly introduced by
  this PR remain unproven; matching analysis/upload logs and SARIF are still
  needed to account for the full check result.

## Acceptance and release impact

- Independent review of the final R01 packet was accepted by
  `opencode-go/claude-haiku-5-5`, session
  `ses_d7b54a2b2ffeUUXFpKI9WV5M4W`. The reviewer verified the exact 690-ID
  set/hash, OPEN/unapproved dispositions, AWS-0135 decision boundary, CodeQL
  uncertainty, and report/register/index/audit consistency. The reviewer did
  not rerun tests, CI, or AWS operations.
- No source/runtime code was changed. Existing focused regression tests were
  rerun: `tests/test_security_qa_report.py` and
  `tests/test_analysis_canary_matrix.py` — **38 passed, 11 skipped**. All skips
  require parser CLI/node prerequisites. JSON parsing and `git diff --check`
  passed. The referenced `scripts/validate_audit_reports.py` does not exist in
  this checkout; no such validator result is claimed.
- Security run remains FAIL. The 690 LOW/WARNING findings await owner review;
  the two AWS-0135 HIGHs remain OPEN; the separate CodeQL check remains
  unclassified.
- PR #25 remains OPEN/DRAFT. No owner approval was requested or recorded in
  this execution, no commit/push occurred, and no merge or release is
  authorized by this report. Stop before owner approval.
- Temporary AWS status, resources/costs, live-test window, cleanup owner and
  deadline remain **UNKNOWN / NOT CHECKED**.

## R01 findings disposition execution — 2026-12-17

This addendum supersedes the earlier statements above that no findings had a
supported proposal and that no source changes were made. It records local
evidence preparation and corrections only; it does not grant owner approval or
close scanner findings.

### WG-A — B101 test assertions

- Reviewed exactly the 615 Bandit B101 IDs from the existing 690-ID packet:
  [machine-readable evidence](../security/proposals/RIS-PR25-B101-EXPECTED-TEST-BEHAVIOR-50063119328.json).
- **612** IDs have the reported-line assertion inside a pytest test function
  under `tests/`, with test-context evidence and no production security or
  authorization `assert` gate established by the scoped AST scan. They are
  proposed as `EXPECTED_TEST_BEHAVIOR`, not approved.
- Proposed subset hash (sorted IDs, UTF-8, LF-terminated):
  `662b49e61845b6e75cd69b8d24f7d9eee1315a20dc8a3c8f51cf86b2a0bc8102`.
- **3** helper-function IDs lack direct enclosing pytest test evidence and
  remain OPEN. The full 615-ID evidence inventory hash remains
  `7bd2dbf4879e3292dd8e4479d1adc955c96e06fc0592754a0a12c433a5a9f556`.

### WG-B — subprocess findings

- Reviewed exactly **61** IDs (12 B404, 26 B603, 23 B607) across callsites,
  argv/shell use, executable resolution, PATH, and input trust boundaries.
  Details are in
  [the per-ID proposal](../security/proposals/WG-B-BANDIT-SUBPROCESS-50063119328.json).
- No safe source correction or supported classification was established;
  **all 61 remain OPEN**. Focused existing tests: **74 passed** in two runs.

### WG-C — CodeQL quality findings and separate check

- Made narrow local source/test-quality corrections for the **14 exact
  CodeQL IDs**. The per-ID changes and test evidence are in
  [the correction record](../security/proposals/RIS-PR25-CODEQL-QUALITY-CORRECTIONS-50063119328.json).
- Findings remain `CORRECTED_PENDING_RESCAN`; none is marked RESOLVED without
  a fresh exact-head scan. Focused local results: **61 passed, 2 skipped**
  (the two skips are credential-gated cases in
  `tests/test_lambda_packaging.py`; no `mayaws` credentials were configured),
  then **93 passed**. No AWS call was made.
- Exact GitHub check run `154340242346`, head
  `2f5a695a9796dc35b33054c577e56dde1c9b214a`, failed with “147 new alerts
  including 12 high severity security vulnerabilities.” Its summary lists 12
  high, 2 medium, 7 warnings, and 126 notes; annotations include workflow
  cache-poisoning findings. The failure is alert-based, not evidence of scanner
  job execution failure. The complete alert set and branch-alert contribution
  are not attributable solely to the 14 scoped quality findings.

### Preserved controls and release status

- The historical approved 2,120-ID baseline approval and hash remain unchanged;
  the 690-ID packet remains a separate, unapproved inventory.
- Both AWS-0135 HIGHs remain OPEN. No suppression, rebaseline, automatic risk
  acceptance, AWS operation, merge, or release occurred.
- Focused test results are local regression evidence, not CI or release
  acceptance. Source fixes remain local and require scanner follow-up.
- An independent read-only follow-up review accepted the narrow evidence
  claims and local test results, while explicitly not accepting full alert
  attribution, any finding disposition, security PASS, or owner approval.
  PR #25 remains OPEN/DRAFT and release is blocked.

## Final blocker closure — local-only execution

### A — 612 B101 owner request

- The concrete request is in
  [the B101 decision packet](../security/proposals/RIS-PR25-B101-EXPECTED-TEST-BEHAVIOR-50063119328.md).
  Its machine-readable `owner_approval_request.finding_ids` contains exactly
  612 IDs for `EXPECTED_TEST_BEHAVIOR`, hash
  `662b49e61845b6e75cd69b8d24f7d9eee1315a20dc8a3c8f51cf86b2a0bc8102`.
- Owner, role, decision, date, approval reference, and signature remain empty.
  The classification has **not** been applied to the register or baseline.
  Explicit approval must match this exact hash and count.
- The three excluded IDs
  `c880469ea25fd0b1ccd2-1`, `e759763a2f3f493e65ac-1`, and
  `ed76f81519dfcb82cac3-1` had helper assertions changed to explicit
  `AssertionError` checks. They remain open pending exact-head rescan.

### B — exact 12 CodeQL HIGH alerts

- The non-expired `security-codeql` artifact from run `50063119328` was
  extracted and matched against GitHub Code Scanning alert instances for the
  exact PR ref. All **12** alerts map to existing baseline finding IDs:
  seven `actions/cache-poisoning/poisonable-step` workflow findings
  (baseline OPEN) and five `py/overly-permissive-file` test findings (baseline
  `EXPECTED_TEST_BEHAVIOR`). Four of those five also overlap existing Bandit
  B103 test findings. **Zero** overlap with the separate 690-ID
  baseline-new LOW/WARNING packet.
- Exact GitHub alert numbers, SARIF fingerprints, overlap IDs, and evidence
  hashes are in
  [the 12-HIGH extraction](../security/proposals/RIS-PR25-CODEQL-12-HIGH-OVERLAP-154340242346.json)
  and its [readable summary](../security/proposals/RIS-PR25-CODEQL-12-HIGH-OVERLAP-154340242346.md).
- The seven workflow alerts trace to an arbitrary `ris_source_sha` being
  executed from a `workflow_dispatch` run on `main`. The two workflows contain
  no explicit `actions/cache` step or cache configuration. Added job-level
  guards in the two affected jobs: non-default branches retain exact-source
  QA; on `main`, the requested source must equal the workflow commit
  (`github.sha`). Existing permissions and pipeline steps are unchanged.
  These seven findings remain open pending an exact-head rescan.
- The five high-severity Python alerts are deliberate negative permission
  tests. Their existing baseline dispositions are preserved; their source was
  not weakened or rewritten.

### C — remaining findings and preserved work

- The three B101 helper findings above are corrected locally, pending rescan.
- The prior completed 61-ID subprocess review remains controlling: no safe
  correction was justified; all **61 remain OPEN**. No broad repeat review or
  suppression was performed.
- The prior **14 CodeQL quality corrections** are retained unchanged and remain
  `CORRECTED_PENDING_RESCAN`.
- Both SQS findings `937ac5a0b65fdabe31f2-1` and
  `937ac5a0b65fdabe31f2-2` remain separately OPEN for owner/security decision.

### Verification and release impact

- Targeted local tests after these edits: **38 passed** across provider-matrix,
  workflow-contract, buildspec, and subprocess-related tests; both changed
  workflow YAML files parse. `actionlint` is unavailable, so no actionlint
  result is claimed.
- Existing focused subprocess regression selections were also rerun: **74
  passed**. No hosted CI or CodeQL rescan was triggered.
- The historical approved 2,120-ID hash remains unchanged. No AWS operation,
  suppression, rebaseline, automatic risk acceptance, commit, push, merge, or
  release occurred.
- **Release remains blocked** pending the explicit owner decision for the
  612-ID request, exact-head scanner confirmation for local corrections, open
  subprocess findings, and the two AWS-0135 HIGH decisions. The original owner
  packet remains pending and unapproved.

## Owner decision update — 2026-12-17

- The owner explicitly approved **only** the exact 612-ID B101 subset as
  `EXPECTED_TEST_BEHAVIOR`, hash
  `662b49e61845b6e75cd69b8d24f7d9eee1315a20dc8a3c8f51cf86b2a0bc8102`.
  Approval reference: `RIS-PR25-B101-612-APPROVAL-2026-12-17`. The exact IDs,
  per-finding decisions, scope exclusions, and source-message evidence are
  recorded in the machine-readable B101 proposal and 690-ID packet.
- The approval is not a blanket B101 exception. The 3 excluded B101 findings
  and every other finding outside those exact 612 IDs remain unapproved/open.
  The overall 690-ID packet remains pending for its other 78 findings.
- The owner message specified the role as RIS owner but did not provide a
  natural-person name or cryptographic signature; this limitation is recorded,
  not inferred or fabricated.
- The historical 2,120-ID approval remains unchanged. The baseline remains
  `PROPOSED_BASELINE_NOT_ACTIVE`; this scoped approval is recorded in the
  existing packet/register process and does not activate or rewrite that
  baseline. No HIGH/CRITICAL risk acceptance, suppression, rebaseline, or
  release authorization was given.
- Release remains blocked on exact-head rescans and all other outstanding
  security/release conditions.

## R02 — approval processed; checkpoint blocked before push

- Processed the approval under the existing `SEPARATE_DECISION` gate contract.
  Added exactly the 612 approved B101 IDs to
  `RIS-SECURITY-FINDINGS-BASELINE-V1.json` with `EXPECTED_TEST_BEHAVIOR`,
  per-ID test evidence, approval reference, and separate-decision scope. The
  original `reviewer_approval` record remains exactly 2,120 IDs with hash
  `86add4f04a47b5d5d769fdcbb40513b77ef925a278c689835a173516f1e02ad4`.
- Recomputed the approved subset hash and validated all 612 IDs against the
  evidence packet and retained run `50063119328` summary. Local gate contract
  regression: **33 passed**. On a synthetic scan of those exact 612 IDs the
  gate returns PASS; the three excluded B101 IDs remain open/new. Re-evaluating
  the retained older candidate summary (candidate
  `caf7d6c6d0318ae3d2ec812607ed67664c35f4b7`, not current local source) now
  recognizes all 612 as expected behavior and leaves the gate FAIL on 80 other
  new findings and 2 unresolved HIGH/CRITICAL findings. This is not a new scan
  or current-head gate result.
- Preserved the two R01 workflow guards and all earlier local corrections.
  No new pipeline architecture or discovery was undertaken.
- **Checkpoint/push blocker:** no usable signing credential for the authorized
  GitHub signer is present. GPG is unavailable; the configured Git author has
  no signing key; the only local SSH key fingerprint is
  `SHA256:IKfr0+8UbpmtOPc7H6DSQzuLwWBfl46jjgPafLFC0s0`, while the repository
  record identifies the registered signing key as
  `SHA256:Hu2gnLzluIvhwGuHD9toeQQDFmLq4voRaJu8jSQ4jRs` and states its private
  key is unavailable. GitHub API access also lacks the signing-key
  administration scope. No unsigned checkpoint was created and no push was
  attempted. The worktree remains detached at
  `2f5a695a9796dc35b33054c577e56dde1c9b214a`.
- Consequently no exact-HEAD CI, security rescan, or separate CodeQL check was
  run. Latest remote PR head remains
  `2f5a695a9796dc35b33054c577e56dde1c9b214a`; retained candidate/check-run
  results do not verify these local edits.
- `git diff --check` passes. No AWS operation occurred; temporary AWS
  environment/resources/costs and cleanup ownership remain UNKNOWN / NOT
  CHECKED. `ALLOW_EXTRA_BILLING=false` was respected.
- **Release impact:** BLOCKED on obtaining the authorized signing credential
  (or an owner-approved signed checkpoint path) before a checkpoint/push.
  After authorized push, exact-head CI and security/CodeQL results are still
  required. No merge or release authorization.
