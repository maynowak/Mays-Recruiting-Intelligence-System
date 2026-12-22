# MI-03B1 completeness and DX review

## Scope and evidence boundary

This is a source review of five focused paths at Main
`df7f50dc7ca0eddb0817b7f659297ed23c3541f3` and PR #25 source
`ca77948c0dfc39cd596aa06f929575fa5cf2f088`:

- `.github/workflows/security.yml`
- `scripts/security_qa_report.py`
- `scripts/git_mode_audit.py`
- `tests/test_security_qa_report.py`
- `tests/test_git_mode_audit.py`

All five paths are absent at the specified Main commit and present at the
specified PR #25 source. Thus their PR-source behavior is not Main behavior.
This review did not execute scanners, workflow jobs, AWS, or Terraform. A test
present in source is test coverage, not evidence that the test or scanner ran.
No 339-path rediscovery is included.

## Status vocabulary

- **Artifact evidence**: a report/manifest exists and passes the relevant
  structural checks. It is not the scanner's execution status.
- **Execution status**: the job/command result (success/failure), distinct from
  whether valid findings were emitted.
- **Finding state**: scanner output normalized and compared to baseline IDs.
- **Disposition**: baseline decision (`OPEN`, `BACKLOG`, `FIXED`,
  `FALSE_POSITIVE`, `EXPECTED_TEST_BEHAVIOR`, or `ACCEPTED_RISK`); not a
  scanner result and not implied by an artifact.
- **Gate**: aggregate policy result. Completeness and execution blockers can
  fail the gate independently of findings; a clean scanner is not by itself a
  gate pass.

## T01–T15 assessment

The source bundle establishes the following contracts and their limits. These
are source/test observations only; no runtime outcome is claimed.

| Test | Review result |
|---|---|
| T01 — clean valid artifact | **Source:** collector validates scanner-specific structures and can classify zero-result reports as `REPORT_FOUND`; combined with successful job/status evidence this can yield clean outcomes. **Test present, not run:** `test_clean_scanners_have_complete_evidence_and_pass_gate` covers clean Bandit/pip-audit and a complete fixture set. This is not a scanner execution result. |
| T02 — valid findings artifact | **Source:** valid Bandit, pip-audit, Trivy and SARIF findings are normalized, with findings retained in report output. **Tests present, not run:** valid Bandit/pip-audit finding exits are covered; finding visibility is covered. No claim that these artifacts were produced by actual scanners. |
| T03 — scanner execution failure | **Source:** nonzero/contradictory scanner status is distinguished from a valid finding-producing exit and contributes a scanner failure/gate blocker. **Tests present, not run:** abort with report and failed scanner-job cases. |
| T04 — missing mandatory artifact | **Source:** missing reports start as blocked/missing, do not become clean, and mandatory evidence incompleteness blocks the gate. **Tests present, not run:** missing scanner report and all-reports-required cases. |
| T05 — damaged/unparseable artifact | **Source:** invalid JSON is `REPORT_INVALID`; structurally incomplete data is `REPORT_INCOMPLETE`; an invalid duplicate cannot be hidden by a valid matching report. **Tests present, not run:** invalid JSON, schema-invalid report and malformed duplicate cases. |
| T06 — explicit N/A | **Source:** npm applicability can be recorded as `NOT_APPLICABLE` with empty manifests. Neither workflow record nor consumer has a reason field; the helper fixture is `{"status":"NOT_APPLICABLE","manifests":[]}`. R01's source probe confirmed this mapping is accepted; it does not represent or validate a rationale. |
| T07 — N/A lacking reason | **Source gap confirmed by R01 probe:** the consumer checks status/manifests but does not read or require a reason. `NOT_APPLICABLE` without rationale is accepted, so the requested rejection is not implemented. |
| T08 — scanner success but missing evidence | **Source:** job status and required artifact checks are independent; scanner success does not fill a missing report. **Tests present, not run:** missing-report and combined Python independent-result cases. |
| T09 — artifact present but scanner failed | **Source:** report presence does not override failed job status; scanner failures are separately passed to gate evaluation. **Test present, not run:** `test_failed_scanner_job_blocks_gate_even_when_reports_exist`. |
| T10 — Gitleaks clean/no-SARIF | **Source:** successful Gitleaks with no SARIF can be represented as `CLEAN_NO_SARIF_EMITTED` and count as acceptable evidence. **Tests present, not run:** `test_finding_exit_does_not_make_valid_report_incomplete` asserts that coverage label; `test_clean_scanners_have_complete_evidence_and_pass_gate` asserts the corresponding clean scanner outcome. The label distinction is visible in source/test and should not be conflated. |
| T11 — Gitleaks failed/missing artifact | **Source:** Gitleaks is complete without a report only when its job status is success; failure or missing/invalid evidence is not clean. **Tests present, not run:** failed-job-with-reports and missing-evidence cases exercise related fail-closed paths; no distinct named test for every Gitleaks failure/missing combination was found in the PR25 test source. |
| T12 — secret redaction in report/errors/fixtures | **Source:** Gitleaks JSON `Secret`/`Match` fields are not copied; Gitleaks SARIF message text is replaced with a redacted explanation; workflow disables raw Gitleaks artifact upload. **Tests present, not run:** normalized Gitleaks JSON and SARIF synthetic-secret checks. Scope limit: these tests do not establish exhaustive redaction of every error string, fixture, scanner field, or uploaded non-Gitleaks artifact. |
| T13 — job status vs finding state vs aggregate gate | **Source:** job results, scanner outcomes/coverage, finding count/baseline comparison and aggregate gate are separately represented. A finding-producing exit can be valid evidence but still fail baseline policy. **Tests present, not run:** independent Bandit/pip-audit result and finding-exit-versus-gate cases. |
| T14 — conditional npm applicability | **Source:** workflow searches for npm manifests/lockfiles and emits `SCANNED` or `NOT_APPLICABLE`; report records status and manifest paths. **Test present, not run:** nonempty manifests are not mislabeled N/A. The consumer also treats missing applicability evidence as blocked. No runtime npm discovery was performed. |
| T15 — separate CodeQL evidence sources | **Source:** CodeQL findings are parsed from SARIF separately from CodeQL job result status; `CODEQL_RESULT` is mapped independently in the report. **Tests present, not run:** CodeQL fingerprint and severity normalization cases. The reviewed test source does not establish a dedicated test proving that multiple distinct CodeQL evidence sources are independently required or provenance-bound. |

The T labels above use the user's B1 definitions. R01 ran 15 named PR #25
source tests and three temporary probes in an isolated Temp directory. These
are source-only results, not Main target passes. An artifact can be present while its scanner failed, and
scanner success can coexist with findings and a failing gate.

## Fail-closed and redaction observations

Positive source evidence: invalid/missing required reports are distinct from
clean results; report completeness feeds the gate; scanner failures are a
separate blocker; invalid baseline handling produces a failing summary; and
the workflow's final gate requires report success, complete reports and a
passing baseline gate. Gitleaks does not upload raw artifacts, and the
normalizer's tested Gitleaks SARIF path replaces secret message content.

Limits: artifact download is `continue-on-error`, while upload steps use
`if-no-files-found: warn`; fail-closed behavior depends on the report's
completeness checks and the report job actually producing its summary/outputs.
The source workflow's `test -f summary.json` and later output extraction can
fail if report generation fails before writing the summary. The git-mode audit
audits Git index executable modes and fails on unexpected executable paths,
but it does not itself bind its output to a source SHA or workflow run. No
claim is made here about end-to-end redaction of every report field or the
contents of raw non-Gitleaks scanner artifacts.

## Supported future handover requirements

**B2 provenance (proposal, not implemented or verified):** the prior MI-03A
plan calls for exact candidate source SHA and originating job/run identity;
rejecting stale, mismatched or ambiguous artifacts; and representing scanner
job status, evidence completeness and aggregate gate status independently.
The reviewed PR #25 files show candidate SHA passed to the report process and
an output artifact name containing that SHA, but do not show per-artifact
source/run provenance or digest verification. These requirements therefore
remain future work, not completed behavior.

**B3 manifest (proposal, not implemented or verified):** the prior plan asks
for one concise machine-readable run manifest and human-readable summary with
per-tool states, artifact references and reasons, keeping finding counts
distinct from dispositions and baseline state. It further proposes recording
workflow/job/run identity, tool/version, applicable input manifest, artifact
name/digest, scanner exit/outcome and explicit success/failed/missing/not-
applicable state. The PR source has summary fields and npm applicability
metadata, but no demonstrated unified manifest with those provenance fields
and artifact digests. Treat any additional manifest schema or exact digest
policy as an assumption requiring confirmation; do not describe it as present.

## Disposition

**DX review only; no implementation or gate decision.** Main at the specified
revision does not contain these five focused PR #25 source files. This comparison
supports neither a claim of Main integration nor a claim that PR #25 scanners
or tests executed. Finding state, baseline disposition, artifact evidence,
execution status and aggregate gate must remain separate in any later
handover.

## R02 target recovery addendum

The PR #25 reporter and its existing regression tests were recovered
byte-for-byte in the R02 target, without workflow wiring. The recovered target
suite passed 35 synthetic/fixture tests; three tests reading the actual
historical baseline/approval artifacts were deselected because the baseline is
absent from Main and the approval packet must not be applied. A target-authored
characterization exposed a fail-open Gitleaks case: malformed present evidence
plus successful job status can produce `reports_complete=true` and synthetic
gate `PASS`. Therefore copied code presence is not end-to-end technical or
semantic acceptance. R02 stopped before modifying the source reporter.

The table above is an R01 source-only snapshot: “Tests present, not run”
describes that review point and is not the current target test status. R03's
current per-contract target results are in `CONTRACT-TEST-MATRIX.csv`.

R03 subsequently applied the owner-approved single-condition Gitleaks
completeness correction. The target-authored malformed/missing/valid Gitleaks
matrix passes 8/8; positive successful-no-SARIF behavior and malformed
fail-closed behavior are both covered. The reporter still has no workflow
activation, and T07/T15/B4 residuals remain as recorded in the R03 report.
