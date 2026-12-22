# MI-03B1-R02 — Existing reporter recovery

**Status: `REPORTER RECOVERY BLOCKED`. B1 aggregate acceptance remains
incomplete.** The reporter and its existing regression test file are present
byte-for-byte in the local target, but a synthetic contract test exposed a
fail-open case. No source-code correction or operational activation was made.

## Scope and preservation

* Target base: `df7f50dc7ca0eddb0817b7f659297ed23c3541f3`.
* Exact source: PR #25 `ca77948c0dfc39cd596aa06f929575fa5cf2f088`.
* Existing branch/worktree retained; no discovery or signing recovery repeated.
* R02 owner scope authorized variant B, with gates/baselines/dispositions
  allowed to be present in code but not operationally activated. R01 review
  evidence is unchanged and remains historical.

## Recovered files and provenance

| Target file | Source blob | Bytes | SHA-256 | Result |
|---|---|---:|---|---|
| `scripts/security_qa_report.py` | `bfea077d7f391e9d1e771af2eb8af4c71530baa3` | 37062 | `7d454458fd12b87e8db8ee18c71a9de53186f7a4eecaa9294b1ee4cf04318b92` | Byte-identical |
| `tests/test_security_qa_report.py` | `c9adf74966fb0506bfd98b1a815a8616e93f34a0` | 34669 | `6dc8900d7bb73b7ed586e7ff2b1668356b1173ea24fed9d808b494e7f9214ced` | Byte-identical |

The only implementation dependency is Python standard library. Tests use
pytest and temporary directories. Target-authored synthetic characterizations
are in `tests/test_mi03b1_reporter_characterization.py`; SHA-256 and exact
working-tree state are recorded in `SOURCE-TO-TARGET-COVERAGE.csv`. These new
tests are not PR #25 source artifacts.

## Activation and historical-artifact boundaries

* The reporter has no import-time CLI call; its CLI is behind the
  `if __name__ == "__main__"` guard.
* No Main workflow or other Main runtime module references/imports this
  reporter. It is imported by tests only. No workflow was copied or enabled.
* No real scanner command was run. Synthetic JSON/SARIF, job-result
  environment variables, and temporary baselines are used only by tests.
* Historical baseline `docs/security/RIS-SECURITY-FINDINGS-BASELINE-V1.json`
  exists at the source head (blob `e2b51c74ccc2a8a079178cf9a80ec85bf43c06a5`,
  2,298,167 bytes, SHA-256
  `32b8328f2df83b109d0a39c11cee47924b75c8bfa3d11f2c083a5aa76b47b454`) but is
  absent from target Main and was not copied or read by the test run.
* The historical 612-item approval packet exists in PR #25 and is also present
  on Main; R02 did not copy or explicitly pass it. The reporter has a
  repository-relative default approval path. Tests that invoke `write_report`
  with a synthetic baseline and omit `approval_path` can therefore load the
  Main packet. Their synthetic baseline contains no findings tagged with those
  packet IDs, so `evaluate_gate` does not apply those approvals. Three tests
  that directly load the actual historical baseline/packet were deselected.
  No historical finding was dispositioned by this test run.
* Reporter invocation with `--baseline` can load the explicit baseline and,
  unless `--approval-manifest` is also specified, attempts a repository-relative
  default approval path. This default-loading behavior is retained from source;
  no workflow or production invocation was added. Gate test inputs remained
  synthetic and did not declare packet findings as applicable approvals.

## Target test results

The recovered regression file contains 38 tests. **35 passed** using synthetic
fixtures. Three tests that read the missing historical baseline and real
approval packet were deselected:

* `test_checked_in_owner_batch_approval_matches_exact_baseline_set`
* `test_separate_612_approval_hash_mismatch_blocks_gate`
* `test_separate_612_incomplete_baseline_evidence_blocks_gate`

The target-authored characterization suite currently reports **3 passed,
1 failed**. The failing test is an intentional negative contract test described
below; it is not counted as a pass. The successful cases characterize T07's
historical behavior, synthetic secret redaction, and the reporter's actual
CodeQL evidence inputs. Git-mode tests remain 2/2; governance validators pass;
the five governance regression tests pass. B2 closure is 100/100.

## Security stop: malformed Gitleaks evidence can pass the gate

Target test:
`tests/test_mi03b1_reporter_characterization.py::test_t05_malformed_gitleaks_report_fail_closes_even_if_job_succeeded`

With synthetic complete artifacts, `GITLEAKS_RESULT=success`, a malformed
`gitleaks.json`, and an empty synthetic baseline, the unchanged reporter
returns:

* `scan_coverage.gitleaks = REPORT_INVALID`
* `scanner_outcomes.gitleaks = EVIDENCE_ERROR`
* `reports_complete = true`
* `gate.status = PASS`

This violates mandatory-artifact completeness and fail-closed behavior. The
cause is `scanner_artifacts_complete` allowing Gitleaks whenever its job result
is `success`, without checking whether the Gitleaks report is missing versus
present-but-invalid/incomplete. The clean/no-SARIF exception is valid only for
an absent report after successful job completion.

**Minimal proposed source diff (not applied):**

```python
or (name == "gitleaks" and statuses[name] == "success"
    and report_status[name] == "BLOCKED_MISSING_REPORT")
```

The clean/no-SARIF exception must remain limited to
`BLOCKED_MISSING_REPORT`, not invalid/incomplete evidence. A negative test must
prove malformed JSON/SARIF yields incomplete evidence and a failing synthetic
gate; existing clean/no-SARIF tests must continue passing. This changes neither
finding normalization nor disposition policy, but it does alter source gate
behavior. R02 authorizes recovery while requiring gate semantics/invariants to
be preserved; do not make that source correction without explicit owner
approval of this narrowly scoped security fix.

## T01–T15 reconciliation

The detailed row-level source/target mapping is in
`CONTRACT-TEST-MATRIX.csv`.

* T01–T04: target tests pass for clean/valid artifacts, finding exits,
  scanner failure, and missing required evidence.
* T05: **partial / security defect**. Existing malformed Bandit cases pass,
  but malformed Gitleaks evidence with a successful job can produce gate PASS.
* T06: target tests characterize historical `NOT_APPLICABLE` mapping only;
  no rationale is represented.
* T07: historical acceptance of missing rationale is characterized, not passed
  as the new requirement. Register `MI-03B3-DX-NA-RATIONALE` for B3.
* T08–T14: selected target contracts pass under synthetic fixtures, with T12
  limited to tested redaction paths and T14 representing applicability only
  (no npm audit execution).
* T15: reporter consumes a CodeQL SARIF artifact and `CODEQL_RESULT` separately;
  both are associated with the one CodeQL workflow job. It has no separate
  GitHub CodeQL check-run input. The requested “separate CodeQL evidence
  sources” contract is **UNDEFINED_CONTRACT**, not PASS.

Propose `MI-03B2-CODEQL-PROVENANCE` for B2 ownership: establish source/run/job
identity for the SARIF artifact and workflow result; decide whether an
independent GitHub CodeQL check is required; prohibit inferring that check from
the workflow job. No such evidence source is invented in R02.

## Roadmap state

| Component | State |
|---|---|
| Reporter code | `CODE_PRESENT` |
| Reporter contracts | `TECHNICALLY_VERIFIED=PARTIAL/BLOCKED` (T05 defect; T07 new requirement; T15 undefined) |
| Baseline/disposition/gate code | `CODE_PRESENT`; synthetic tests only; no semantic approval |
| Semantic security acceptance | `NOT_ACCEPTED` pending T05 fix decision, T07 B3 requirement, and T15 contract definition |
| Operational enablement | `NO` — no workflow, branch rule, baseline or gate activation |

Keep roadmap order B → C → E → F → D → G. Later packages should verify and
extend present code rather than import it again; code presence is not security
approval or activation.

## Owner decision and stop

R02 stopped before any production-source change. Owner decision requested:

1. Approve or reject the exact two-condition Gitleaks fail-closed correction
   and its focused positive/negative tests.
2. Keep `MI-03B3-DX-NA-RATIONALE` and `MI-03B2-CODEQL-PROVENANCE` as future
   requirements; do not silently change the historical N/A reporter contract
   or invent another CodeQL producer.

Release impact: **NONE**. Extra billing: **NONE**. No scanner, AWS, Terraform,
workflow activation, commit, push, PR, merge, or MI-03B2 execution occurred.
