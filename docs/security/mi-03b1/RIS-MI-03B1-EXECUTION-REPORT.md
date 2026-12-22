# RIS-MI-03B1 — Scanner inventory and contract tests

**Current integration status:** `B1 LIMITED RECOVERY SCOPE — OWNER ACCEPTED`;
the local reporter correction and bounded test matrix are verified. B1 original
aggregate remains incomplete. R01/R02/R03 review history is retained. Current
checkpoint/PR/hosted-CI status is recorded in the R04 integration addendum.

## Scope and preflight

* Base Main: `df7f50dc7ca0eddb0817b7f659297ed23c3541f3`.
* Main-CI: `50804500462`, completed PASS/PASS on that exact SHA.
* PR #25: OPEN, unchanged source head
  `ca77948c0dfc39cd596aa06f929575fa5cf2f088`.
* Target branch: `feature/ris-mi-03-b1-scanner-contracts`.
* Isolated Workspace Manager worktree:
  `C:\Users\DCI-Student\.local\share\opencode\worktree\1ce6b8\ris-mi-03-b1-scanner-contracts`.
* The three local MI-03A post-Main audit/register/index deltas were copied into
  this worktree before B1 work. The merged MI-03A report, scanner matrix,
  dependency graph and provenance files remain available from Main.
* No signing configuration was changed or rediscovered.

## DID

* Confirmed Main and PR #25 exact revisions and the existing Main-CI result.
* Confirmed these source-bound paths are present on PR #25 head but absent on
  Main: `.github/workflows/security.yml`,
  `scripts/security_qa_report.py`, `scripts/git_mode_audit.py`,
  `tests/test_security_qa_report.py`, and `tests/test_git_mode_audit.py`.
* Assigned disjoint workgroup ownership and reconciled:
  * Workgroup A: `SCANNER-CONTRACT-MATRIX.csv`, source-bound producer/exit/
    artifact/tool-pin review.
  * Workgroup B: `CONTRACT-TEST-MATRIX.csv`, exact T01–T15 case mapping, and
    byte-for-byte transfer of the independent Git-mode audit plus its tests.
  * Workgroup C: `COMPLETENESS-DX-REVIEW.md`, fail-closed/redaction review, and
    bounded B2/B3 handover observations.
* No scanner, AWS or Terraform command was run.
* R01 dependency resolution inspected the exact PR #25 reporter, associated
  source tests, and workflow using function/call-path analysis (not a new
  path inventory). Selected source tests were executed in an isolated
  temporary directory, not copied into the worktree or represented as Main
  target results. A small temporary source probe also confirmed the missing
  `NOT_APPLICABLE` rationale requirement is not enforced by the source.

## DONE

* Added B1 scanner and evidence producer contract inventory, exact source
  coverage, function dependency matrix, dependency/residual register, and
  B2/B3 handover.
* Reused the smallest independent implementation unit:
  `scripts/git_mode_audit.py` and `tests/test_git_mode_audit.py` were copied
  byte-for-byte from PR #25 source. Both source/target OIDs and byte SHA-256
  values match in `SOURCE-TO-TARGET-COVERAGE.csv`. This stdlib-only producer
  does not implement baseline, disposition or aggregate gate behavior.
* Focused tests: `python -m pytest tests/test_git_mode_audit.py -q` — **2
  passed, 0 failed, 0 skipped**.
* Audit/report and release validator CLIs both pass. Their five existing
  governance regression tests pass (**5 passed, 0 failed, 0 skipped**).
* B2 historical closure verified **100/100** against exact Main
  `df7f50dc7ca0eddb0817b7f659297ed23c3541f3`: read the 100 CSV rows and for
  each path compared `git rev-parse <Main>:<path>` to `target_blob_oid` and
  SHA-256 of `git show <Main>:<path>` to `target_sha256`. The inherited 339-path
  provenance remains source-bound to the exact MI-03A Main and PR #25 SHAs;
  no path discovery was repeated.
* `git diff --check` passes. Independent Haiku review by
  `opencode-go/claude-haiku-5-5` passed with no blockers; its three non-blocking
  traceability notes were corrected.
* R01 source-only selected tests: **18 passed** in the isolated temp directory
  (15 named PR #25 tests plus three temporary probes). These are evidence
  about exact PR #25 source behavior only—not B1 target passes and not
  scanner runs. T07's probe confirmed source acceptance of `NOT_APPLICABLE`
  with no rationale, so that required contract is unmet rather than passed.
* R01 Haiku review rounds 1 and 2 returned BLOCK on traceability/status issues.
  The reported CSV and documentation issues have been corrected locally; no
  further review round is initiated under the two-round limit. Review evidence
  is recorded in `INDEPENDENT-REVIEW.md`. The initial pre-R01 review PASS is
  historical and does not establish R01 completion.

## OPEN / BLOCKED (R01 snapshot; R02 recovery update follows)

* **T01–T15: 15/15 blocked; 0/15 executed on B1 Main.** Their producer/report
  contracts are absent from Main. Selected PR #25 tests now have source-only
  results recorded in the test and function dependency matrices. T06/T07,
  T12/T14 and T15 still have incomplete source contracts; T07's requested
  rationale rejection is demonstrably absent. T11's source test covers a
  failed Gitleaks job without a Gitleaks artifact.
* The source-only `test_clean_scanners_have_complete_evidence_and_pass_gate`
  is listed for traceability but was not imported or run. No B1 test claims a
  complete Security-Gate PASS.
* Function-level review of the 37,062-byte `scripts/security_qa_report.py`
  shows `_load` feeds `collect`; `collect` owns schema/artifact completeness,
  finding normalization and stable identity; `_python_scanner_outcome`
  handles scanner-specific Python exit semantics; `write_report` composes
  completeness, job status, finding output, `compare_baseline`, and
  `evaluate_gate`. `compare_baseline` includes historical baseline semantics;
  `evaluate_gate` includes disposition and aggregate gate policy. There is
  no existing independently packaged A–C unit to transfer without extraction.
  The reporter was **not copied**. Its workflow and 34,669-byte source test
  were also not copied; no CI activation was made.
* `security.yml` contains one CodeQL workflow job that emits SARIF. No separate
  CodeQL check producer or source contract is evidenced in that workflow;
  T15's separate-source binding remains unresolved.
* The workflow records npm applicability but does not execute `npm audit`.
  Source tests cover a non-empty manifest case, but do not assert that a
  missing/blank `NOT_APPLICABLE` rationale is rejected. T06/T07/T14 are
  therefore not accepted as a complete runnable contract suite.
* The exact source-to-target disposition and residual dependencies are in
  `SOURCE-TO-TARGET-COVERAGE.csv` and
  `DEPENDENCY-AND-RESIDUAL-REGISTER.csv`.

## R01 dependency decision (historical snapshot)

The function-level mapping is in `FUNCTION-DEPENDENCY-MATRIX.csv`. Class
legend: **A** scanner/workflow producer and artifact parsing; **B** evidence
completeness and job/command status; **C** finding normalization, identity and
redaction; **D** baseline comparison; **E** finding dispositions; **F**
aggregate gate evaluation. Required
security invariants remain the existing source semantics: mandatory artifact
completeness, fail-closed malformed/missing evidence, scanner-specific exit
semantics, redaction, finding multiplicity/identity, status separation, and
historical baseline/approval inputs. No empty evidence or synthetic gate
success was introduced.

| Variant | Finding | Reuse / risk / DX | Decision |
|---|---|---|---|
| A — smallest existing independent functions | Only the Git-mode auditor is independent and already copied. `_load`, `_finding`, `_stable_ids`, `collect`, and `_python_scanner_outcome` are reporter-local functions; they are not a separately tested/packageable component. | Maximum reuse and smallest footprint for Git mode; does not make T01–T15 runnable. | Already applied for AUX-GIT-MODE; insufficient for requested contracts. |
| A2 — parity-only helper extraction with no reporter wiring | The A–C helpers could be placed in a new module and tested by parity, while leaving `write_report` unchanged. | Smaller diff than delegating the reporter, but tests would exercise a parallel module rather than the production call path; does not establish production-relevant T01–T15 behavior and risks duplicate implementations drifting. | Not a valid resolution of this objective. |
| B — copy complete reporter unchanged, unactivated | Would make selected tests runnable against the PR #25 implementation, but imports baseline comparison, disposition validation, aggregate gate, and historical approval semantics together with parsing. | Highest raw code reuse; 37,062-byte addition plus 34,669-byte test suite, larger scope and regression/security review burden; easy local invocation but couples B1 to D–F. No CI activation alone does not remove that implementation-scope expansion. | Not authorized under current bounded B1 scope. |
| C — extract and wire a semantic-preserving A–C component | Separate parsing/normalization, scanner outcome, applicability/completeness and job mapping while preserving reporter implementation behavior; have `write_report` delegate to it. `write_report` currently composes these with D–F, so extraction changes call boundaries and needs a parity/regression harness. | Best isolation/test DX while remaining on the production call path; requires code changes, broad source-test adaptation and review. T07 also requires an explicit source behavior change; T15 producer/source identity is unresolved. | Requires owner scope decision; do not implement automatically. |

### Owner decision request

Approve or reject this bounded follow-on scope before implementation:

1. Extract the existing PR #25 A–C behavior into an unactivated module without
   changing production semantics; keep D/E/F and workflow untouched.
2. Add parity tests against the exact PR #25 implementation for artifact
   parsing, completeness, redaction, finding multiplicity, scanner-specific
   exits, job status, and historical baseline/approval input preservation.
   Do not assert aggregate `PASS` as a substitute for scanner-contract
   assertions.
3. Decide whether B1's contract requires rejecting `NOT_APPLICABLE` without a
   non-empty rationale. The source currently accepts that case; enforcing it
   is a behavior change and cannot be called semantic-preserving.
4. Define what T15's “separate CodeQL evidence sources” means and identify its
   producer. PR #25 currently shows one CodeQL workflow job and SARIF evidence;
   no separate producer/source-binding test has been established.
5. Keep the module/tests outside CI, preserve all D/E/F behavior and historical
   evidence, and require a second review before any activation.

**Candidate diff if approved:** add one extracted module plus focused synthetic
contract/parity tests; adjust the reporter only to delegate to that module;
add no workflow or gate wiring. Retain the current matrices/register/handover
with source-to-target blob and digest evidence. No baseline, disposition,
finding, suppression, approval, ruleset or release changes.

**Candidate test plan:** run focused extracted-module tests for each T01–T15
where an unambiguous producer/contract exists; preserve T07/T15 as blocked
until decisions above; run the unchanged PR #25 reporter suite as regression
evidence only if its complete baseline/approval fixtures are reviewed; rerun
Git-mode 2/2, governance validators and regression tests 5/5, B2 closure
100/100, and diff/scope checks. Do not execute real scanners, AWS or Terraform.

## Acceptance and boundaries

Acceptance requires scanner-specific producer/exit/artifact contracts; real
deterministic positive and negative tests wherever the required implementation
is present or safely transferred; explicit BLOCKED statuses otherwise; both
governance validators and five regression tests; B2 closure 100/100; preserved
339-path provenance; `git diff --check`; source/review traceability; and a
scope-only diff review.

No actual scanner execution, scanner-policy/version change, baseline
activation, finding disposition, suppression, risk acceptance, full gate
implementation, CI activation, ruleset/AWS/Provider/release/version change or
PR #25 change is permitted in B1.

## Exact outcome

**R01 historical outcome: `MI-03B1 OWNER DECISION REQUIRED`.** This remains
the recorded R01 result and its review history is not reclassified. R02
subsequently authorized reporter recovery; current outcome is in
`REPORTER-RECOVERY-R03.md`. R02's fail-open result remains in its own report
and review record; R03 fixed that exact condition without changing other
reporter behavior.
