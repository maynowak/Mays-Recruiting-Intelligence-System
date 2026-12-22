# MI-03B1 handover to B2/B3

## What B1 establishes

* Exact B1 base Main is `df7f50dc7ca0eddb0817b7f659297ed23c3541f3`; PR #25
  source is `ca77948c0dfc39cd596aa06f929575fa5cf2f088`.
* The source workflow and report implementation are source-only, not Main
  behavior. The full report script was not imported because it contains
  baseline, disposition and aggregate-gate behavior outside B1.
* The standalone Git-index mode audit and its two deterministic tests were
  copied byte-for-byte; the exact blob IDs and SHA-256 values are in
  `SOURCE-TO-TARGET-COVERAGE.csv`.
* No security scanner was executed. T01–T15 remain individually blocked from
  execution on Main in `CONTRACT-TEST-MATRIX.csv`; source-only tests do not
  count as B1 test passes.
* R01 established the function boundary in `FUNCTION-DEPENDENCY-MATRIX.csv`.
  PR #25 selected source tests were run in an isolated temporary directory;
  results are source evidence only. Existing reporter functions do not form
  an independently packaged A–C component: `write_report` composes those
  functions with baseline comparison and aggregate gate evaluation.
* Variant A is insufficient beyond the already transferred Git-mode unit.
  Variants B (whole reporter) and C (semantic-preserving extraction) require
  owner authorization. T07 is not met by PR #25 behavior: missing
  `NOT_APPLICABLE` rationale is accepted. T15's separate CodeQL producer
  remains undefined. See the owner decision request in the execution report.
* R02 recovered `scripts/security_qa_report.py` and its source test file
  byte-for-byte, but did not activate them. The file-level mapping and the
  missing-baseline carry gap are in `SOURCE-TO-TARGET-COVERAGE.csv`.
* R02 target tests found a fail-open edge: successful Gitleaks job plus a
  present malformed Gitleaks artifact is reported incomplete at scanner level
  but `reports_complete=true` and synthetic gate `PASS`. Do not treat copied
  code as technically/security verified until the minimal source correction
  is owner-authorized and regression-tested.
* R03 applied the owner-authorized one-condition correction and added
  malformed/missing/valid positive and negative tests. The R03 target tests now
  pass; the R02 finding remains in history, not as the current implementation
  result. Workflow contracts remain absent and unactivated.

## B2 provenance binding requirements supported by source review

These are proposed requirements, not implemented behavior. R01/R02 selected
source and target test results do not establish B2 provenance behavior:

1. Bind the report to the exact candidate commit SHA and source-checkout
   identity.
2. Record each artifact's producer job and workflow run, not only the
   aggregate report job result.
3. Validate artifact identity against the exact run; reject stale, mismatched,
   missing or ambiguous artifact sets rather than treating them as empty.
4. Keep job/command execution state, artifact presence/validity, normalized
   finding state, disposition/baseline state and aggregate gate result as
   separate fields.
5. Bind both CodeQL SARIF and the CodeQL job result. Do not equate any separate
   CodeQL check-run with the workflow job unless its producer identity is
   established.
6. Preserve Gitleaks successful clean/no-SARIF as a tool-specific case only
   when the exact job/run result is success; failure or missing evidence must
   remain distinct and blocking.
7. Carry explicit reason text for `NOT_APPLICABLE`; absence or malformed
   status is not a clean result. R02 found the reporter stores no reason field;
   track mandatory reason as `MI-03B3-DX-NA-RATIONALE`, not a silent B1 change.
8. Track `MI-03B2-CODEQL-PROVENANCE`: bind CodeQL SARIF and
   `CODEQL_RESULT` to the workflow run/job. The reporter consumes those two
   inputs from the CodeQL workflow job; it has no separate GitHub CodeQL
   check-run producer. Decide explicitly whether that separate check is in
   scope; never infer or synthesize it.

The PR #25 reporter receives a candidate SHA but does not demonstrate per-
artifact digests or producer-run identity. The Git-mode audit JSON itself does
not bind to a source SHA or workflow run. No provenance implementation or
manifest was added in B1.

## B3 execution manifest requirements supported by source review

The proposed future manifest should capture:

* candidate SHA and workflow/run/job identity;
* scanner/tool name and exact version/action reference;
* applicability status and reason;
* input inventory relevant to execution;
* artifact name, producer, format, digest, presence/parse status;
* exit code/job outcome, normalized scanner outcome, and report completeness;
* separate finding count/state, disposition/baseline state and aggregate gate;
* redaction-safe diagnostics and links/identifiers to source artifacts.

These fields derive from the observed independence of producer status,
artifacts, findings and gate. They are not a settled schema, and no manifest
was created in B1.

## STOP

T01–T15 are now individually mapped against the recovered R02 target in
`CONTRACT-TEST-MATRIX.csv` across R01 source, R02 target and R03 target
results. R03 technically closes the T05 fail-closed defect. Aggregate B1
acceptance remains incomplete because T07 is a new B3 rationale requirement,
T15's separate-check contract is undefined, and workflow producer contracts
are assigned to proposed B4. B2 must not silently turn source/target tests
into semantic acceptance. No B2/B3 code, manifest, CI activation, baseline or
gate logic was added.

## B2 local verification addendum

The bounded owner-authorized reporter change is implemented in the isolated
B2 worktree. `write_report` now requires a separately supplied expected
provenance context for completeness/gate PASS and validates actual checkout
identity, producer/job/result binding, artifact identity and report-file
digests. P01–P18 pass against synthetic contexts; the context is explicitly
unauthenticated and is not hosted-producer evidence. See
`../mi-03b2/LOCAL-VERIFICATION.md`.

The Security workflow and operational gate remain inactive. B4 still owns
trusted hosted producer-context acquisition and workflow integration. The
separate CodeQL check producer/API/permissions question remains an MI-03G
handoff; B2 binds only the existing SARIF plus `CODEQL_RESULT` producer pair.
The three historical artifact-dependent tests remain `DESELECTED_NOT_PASS`.
