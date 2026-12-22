# MI-03B1-R03 — Targeted fail-closed correction

**Reporter recovery: `LOCAL VERIFIED` for the targeted Gitleaks correction.**
**B1 limited recovery scope: OWNER ACCEPTED. B1 original aggregate acceptance:
INCOMPLETE.** No Security requirement is removed or weakened. T07's new
rationale requirement and T15's separate CodeQL-check contract remain open;
workflow producer contracts are assigned to B4.

## DID / implementation

Resumed the existing worktree at base Main
`df7f50dc7ca0eddb0817b7f659297ed23c3541f3`. R01 and R02 reports/reviews remain
historical and unchanged.

Applied the owner-authorized single-condition change in
`scripts/security_qa_report.py::write_report`:

```diff
     scanner_artifacts_complete = all(
         report_status[name] == "REPORT_FOUND"
-        or (name == "gitleaks" and statuses[name] == "success")
+        or (name == "gitleaks" and statuses[name] == "success"
+            and report_status[name] == "BLOCKED_MISSING_REPORT")
         for name in report_status
     )
```

The successful-Gitleaks/no-SARIF exception now covers only a genuinely missing
report. Present malformed/incomplete evidence stays incomplete. No finding,
redaction, scanner exit, baseline, disposition, approval, gate-policy, or
workflow code changed.

## R03 synthetic regression tests

Added to `tests/test_mi03b1_reporter_characterization.py`; all invoke the
recovered reporter with synthetic artifacts:

| Case | Expected/observed |
|---|---|
| Malformed Gitleaks report + SUCCESS | `reports_complete=false`, synthetic gate `FAIL`, outcome `EVIDENCE_ERROR` |
| Malformed report + FAILED | `reports_complete=false`, gate `FAIL`, outcome `EVIDENCE_ERROR` |
| Missing report + SUCCESS | Existing exception retained; complete evidence and `CLEAN_NO_REPORT` |
| Missing report + FAILED/UNKNOWN | `reports_complete=false`, gate `FAIL`, `EXECUTION_ERROR` |
| Valid empty report (`[]`) | Complete evidence, `REPORT_FOUND`, `CLEAN` |
| Synthetic secret in malformed report | Secret absent from JSON/Markdown summary; outcome remains evidence error |

Target characterization suite: **8 passed**. The previously failing malformed-
Gitleaks/SUCCESS test now passes. No real scanner command was run.

## Recovered reporter regression and governance QA

* `tests/test_security_qa_report.py`: **35 passed, 3 deselected**. The three
  deselected tests directly load the actual historical baseline/approval
  artifacts; the baseline is absent from Main. Some tests with synthetic
  baselines may load the Main approval packet through the reporter's existing
  default path, but the synthetic rows do not reference the packet IDs and no
  historical approval was applied. The 612-item approval packet is tracked on
  Main at the reporter's repository-relative default path; it is loaded only
  when a baseline is supplied and the caller omits `approval_path`.
* Git-mode tests: **2 passed**.
* Audit/report validator: **PASS**; release validator: **PASS**.
* Governance regression tests: **5 passed**.
* B2 Historical Evidence Closure: **100/100**, rechecked against exact Main
  blob IDs and SHA-256 values.
* All five MI-03B1 CSVs parse with consistent field counts; index inventory is
  1242 physical report files and 27 security references.
* `git diff --check`: **PASS**.

The earlier R02 `3 passed, 1 failed` characterization result is preserved in
the R02 report. R03 reran that failing case and the three new edge variants;
the current suite result is 8/8 pass.

## Source provenance and activation

The recovered reporter retains its PR #25 provenance; its target differs by
only the one R03 condition above. The existing source regression file and
Git-mode implementation/tests remain byte-identical to PR #25. Exact source
and target digests are in `SOURCE-TO-TARGET-COVERAGE.csv`.

The reporter remains test-only in this target: it has no import-time CLI call,
no Main runtime or workflow references it, and no workflow file was recovered.
Its `main` entrypoint is guarded. Synthetic tests call `write_report`; they do
not invoke scanners. No baseline file was copied or activated; no actual
finding was dispositioned. Source behavior that loads the repository-relative
approval default when a baseline is supplied is unchanged and documented in
the R02 report. The approval packet exists on Main; tests using synthetic
baselines can load it through that default, but synthetic findings do not
reference its IDs, so it is not applied.

## T01–T15 disposition

See `CONTRACT-TEST-MATRIX.csv` for each historical source contract, source
test, actual target function, target test/result and residual.

* T01–T06 and T08–T14: target-level reporter tests pass for their stated
  synthetic/artifact contracts. T05's malformed Gitleaks/SUCCESS gap is fixed
  and covered by positive/negative tests. T12's redaction claim remains limited
  to exercised JSON/SARIF/summary paths. T14 is manifest applicability only;
  no npm audit is performed.
* T06 maps the historical source contract: empty manifests produce
  `NOT_APPLICABLE`; there is no rationale field.
* T07's historical no-rationale acceptance is characterized but is **not**
  PASS for the new quality requirement. Keep
  `MI-03B3-DX-NA-RATIONALE` OPEN for B3.
* T15 confirms that the reporter consumes CodeQL SARIF and `CODEQL_RESULT` from
  the same CodeQL workflow job and keeps finding/job outcome separate. A
  separate GitHub CodeQL check-run producer is not consumed or defined;
  `MI-03B2-CODEQL-PROVENANCE` remains OPEN.

## Missing workflow contracts — B4

The reporter can be tested locally, but Main has no security workflow producer.
The source workflow contracts that remain absent—scanner job wiring/tool pins,
artifact naming/upload/download and run/job provenance, applicability producer,
and report/gate job orchestration—are assigned as a proposal to
`MI-03B4-WORKFLOW-CONTRACTS`. This is a package mapping, not a workflow copy or
activation. B4 acceptance must define the job/run/commit binding, mandatory
artifacts, tool/action pins and conditions, and test those contracts without
claiming a gate is operationally enabled.
The R03 T05 tests bind scanner identity through the reporter's filename
recognition. A malformed Gitleaks artifact under an unrecognized filename may
be treated as absent; this is pre-existing behavior, not changed by R03.
Define and test canonical artifact naming and producer-to-consumer identity in
B4 before an activated workflow relies on this exception.

## Roadmap and bounded B1 integration proposal

| Dimension | State | Boundary |
|---|---|---|
| Code presence | `CODE_PRESENT=YES` | Reporter, Git Mode Audit, tests, and baseline/disposition/gate functions are in the local target |
| Technical verification | `TECHNICALLY_VERIFIED=ONLY_MATRIX_LISTED_CASES` | T05 is confirmed only for the specific matrix-listed malformed/missing/valid cases; no wider behavior claim |
| Semantic acceptance | `SEMANTICALLY_ACCEPTED=NO` | T07 rationale, T15 provenance, and workflow contracts remain open; no requirement is dropped |
| Operational enablement | `OPERATIONALLY_ENABLED=NO` | No workflow, ruleset, baseline, or gate activation |
| B1 scope decision | `B1_LIMITED_RECOVERY_SCOPE=OWNER_ACCEPTED` | Limited local recovery integration only |
| Original B1 aggregate | `B1_ORIGINAL_AGGREGATE_ACCEPTANCE=INCOMPLETE` | Retained until all original requirements are separately satisfied |

T07 remains `MI-03B3-DX-NA-RATIONALE`; T15 remains
`MI-03B2-CODEQL-PROVENANCE`. Workflow producer contracts are proposed for
`MI-03B4-WORKFLOW-CONTRACTS`.

Preserve roadmap order B → C → E → F → D → G. Later packages should verify and
extend code already present, not import it again. A bounded B1 integration
proposal may accept reporter recovery and test evidence as local technical
work, but must explicitly retain the T07/T15/B4 residuals and distinguish
`CODE_PRESENT`, `TECHNICALLY_VERIFIED`, `SEMANTICALLY_ACCEPTED`, and
`OPERATIONALLY_ENABLED`. Do not silently reduce the original B1 acceptance
criteria or mark aggregate B1 fully accepted until the owner accepts that
residual split.

## Review, boundaries, and final status

R03 independent review evidence is in `REPORTER-RECOVERY-R03-REVIEW.md`.
R01 and R02 review outcomes are not reclassified.

**Reporter recovery result: `REPORTER RECOVERY LOCAL VERIFIED`.**
**B1 limited recovery scope: `OWNER ACCEPTED`; original aggregate remains
`INCOMPLETE`.** T07, T15, B4, and other matrix-mapped contracts remain open.

Release impact: **NONE**. Extra billing: **NONE**. No scanner, AWS, Terraform,
CI workflow, gate, baseline, or approval activation occurred. No commit, push,
PR, merge, or B2 execution occurred. Stop here.
