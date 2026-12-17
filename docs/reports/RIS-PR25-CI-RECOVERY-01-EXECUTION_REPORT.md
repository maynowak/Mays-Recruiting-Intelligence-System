# RIS-PR25-CI-RECOVERY-01 — Execution Report

- Status: `PARTIAL` / `BLOCKED`
- Date/time and timezone: 2026-12-16; exact local time/timezone not verified
- Repository / branch: `maynowak/Mays-Recruiting-Intelligence-System` /
  detached recovery worktree at PR #25 source
- Baseline commit: `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9` (`origin/main`,
  verified 2026-12-16)
- Source commit: `9c282e8ee85d6652d22c76f20cd9f4f41fb568ba`
- Commander / model provenance: OpenCode, `openai/gpt-6-luna`
- Reviewer / model provenance: Not established
- Scope and exclusions: Recover PR #25 CI and locally verify focused fixes.
  No new provider analysis, architecture, pin changes, AWS mutation, security
  waiver, Main merge, tag, or release publication.
- Owner authorization and boundaries: Local PR recovery work authorized by the
  task. Merge/release remain conditional on passing required gates and existing
  authorization; neither was performed.

## DID / DONE / OPEN / BLOCKED
- DID:
  - Preserved the detached worktree at exact PR HEAD and the independent primary
    worktree's unrelated changes.
  - Added DEV2 destroy `--plan-only` handling, exact workspace/state/context and
    disposition gates, Root Data protection integration, and the narrowly
    scoped empty-workspace Cognito-create guard.
  - Formatted the two Terraform files identified by PR CI.
  - Removed a local smoke entry point's printing of the full Lambda response.
  - Added a fail-closed profile-resolution check in `scripts/unified_tests.py`.
  - Ran focused tests and a local `RIS_NATIVE` profile; recorded the latter's
    blockers without weakening any guards.
- DONE:
  - Focused installer/shared-infrastructure/plan-guard/security-report/profile
    tests: 113 passed.
  - `python -m py_compile installer/ris.py installer/shared_infra_guard.py
    scripts/unified_tests.py lambda/handler.py`: passed.
  - `python -m compileall -q installer lambda`: passed.
  - `terraform fmt -check -recursive`: passed.
  - `git diff --check`: passed.
- OPEN:
  - Review changed installer paths and complete security triage.
  - Obtain a compatible Linux/CI run with exact Mays source and generated
    artifacts; the current local Windows `RIS_NATIVE` run is not an acceptance
  run.
  - Rerun remaining blocked Native, Privacy, Mays-Module, Upgrader, and exact
    PR-head CI gates after resolving their independent prerequisites/findings.
- BLOCKED:
  - Local `RIS_NATIVE`: `BLOCKED`; 3,608 passed, 37 failed, 145 skipped.
    Provenance was blocked because the pinned integrated Mays checkout is absent.
    Failed cases also require built/generated artifacts or isolated profile
    inputs; one Root Data retirement expectation conflicts with the exact-DEV2
    fail-closed guard already present at the source commit. Preserved run output
    at `docs/reports/RIS-PR25-CI-RECOVERY-01-RIS-NATIVE.results.json`.
  - PR #25 exact-head CI remains failed at source HEAD: installer plan tests,
    terraform-static, Bandit/pip-audit job, Trivy Terraform scan, Security
    baseline gate, and CodeQL. `pip-audit` reported no known vulnerabilities;
    scanner/security findings remain unwaived. The recorded baseline summary
    had 528 OPEN findings and incomplete scanner evidence.
  - Historical RIS_PRIVACY, MAYS_MODULE, UPGRADE_GATE and other acceptance
    results remain blocked as documented in
    `docs/reports/RIS-MAIN-DSGVO-CONSOLIDATION-CHECKPOINT-CLOSURE-01-EXECUTION_REPORT.md`.

## Summary and changes

The PR's installer regressions and two Terraform formatting failures were
addressed locally, and focused checks pass. These changes have not been
committed or pushed, so GitHub checks still describe the unchanged source HEAD.
The broad local profile is not a valid green acceptance result in this Windows
worktree and exposed no basis for relaxing the guard contracts.

Changed paths:
- `installer/ris.py`
- `installer/shared_infra_guard.py`
- `lambda/handler.py`
- `scripts/unified_tests.py`
- `terraform/main.tf`
- `terraform/modules/lambda/main.tf`
- This execution report and the appended audit entry

The canonical report/audit templates were not present in the exact-HEAD
recovery checkout; their required field structure was followed from the
templates available in the separate primary worktree. Those source files and
all other independent primary-worktree changes were left untouched.

## Verification evidence
| Check | Result (`PASS`/`FAIL`/`BLOCKED`/`NOT RUN`) | Exact evidence |
|---|---|---|
| Focused tests | PASS | `python -m pytest tests/test_ris_installer.py tests/test_shared_infra_guard.py tests/test_ris_plan_guard.py tests/test_security_qa_report.py tests/test_qa_workflow_provenance.py -q` — 113 passed |
| Python compilation | PASS | `py_compile` on changed Python files and `python -m compileall -q installer lambda` |
| Terraform formatting | PASS | `terraform fmt -check -recursive` |
| Diff whitespace | PASS | `git diff --check` |
| RIS_NATIVE local | BLOCKED | `python scripts/unified_tests.py RIS_NATIVE` — 3,608 passed, 37 failed, 145 skipped; task-specific evidence at `docs/reports/RIS-PR25-CI-RECOVERY-01-RIS-NATIVE.results.json`; Mays checkout missing and runtime reports provenance blocked |
| PR #25 checks | FAIL | `gh pr checks 25` at HEAD `9c282e8ee85d6652d22c76f20cd9f4f41fb568ba`; installer-plan-tests, terraform-static, Bandit/pip-audit, Trivy, baseline gate, and CodeQL failed |
| Main baseline | PASS | `git ls-remote origin refs/heads/main` returned `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9` |
| AWS/live environment status | NOT RUN | No AWS identity/resource query or mutation was performed in this recovery task; temporary environment status, costs, test window, and cleanup ownership remain unverified |
| Merge, tag, release | BLOCKED | Required CI and acceptance gates are not green; no merge or publication performed |

## Release impact
- Release classification: `UNRELEASED / BLOCKED`
- Version / tag impact: None; no version or tag changed.
- Commit / push / PR / merge impact: No recovery commit or push; PR #25 remains
  open and draft at the expected source HEAD. No Main merge.
- Deployment and live-acceptance status: None; no deployment or live acceptance.

## Risks and evidence gaps
- Security findings were not waived, hidden, or mitigated by architecture/pin
  changes. Exact current finding disposition still requires review.
- CI has not run on the local fixes because they are uncommitted and unpushed.
- `RIS_NATIVE` includes environment/prerequisite failures and is not accepted
  as a valid gate result; the complete result JSON is retained locally.
- Temporary AWS environment inventory, cost drivers, live-test window, and
  cleanup ownership were not checked; treat them as `UNKNOWN`.
- Historical checkpoint evidence remains as previously recorded; missing or
  unavailable evidence was not inferred.

## Resume point and next actions
- Review the six changed source/config paths and security scanner evidence.
- Run the required isolated QA profiles in a compatible environment with the
  exact Mays checkout/artifacts. Resolve only in-scope, genuine findings.
- Commit/push reviewed paths only when appropriate; rerun exact-head CI.
- Do not merge or publish until all required gates pass and authorization is
  verified.

## Final checkpoint addendum ? 2026-12-16

This addendum supersedes the earlier *pre-push* status statements above. The
reviewed source fixes were committed and pushed to draft PR #25:
`8c1038e0` (checkpoint test contracts) and `4a9b5474` (version-aware Mays
privacy verifier selection). Exact PR head and remote branch are
`4a9b5474b8106acd3f961bd08c7788c5d8b87e62`; PR #25 remains OPEN/DRAFT, base
Main `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9`.

### Final local/hosted evidence

- Focused checkpoint tests: **33 passed**.
- `RIS_NATIVE` on integrated source: **3,654 passed, 0 failed, 142 skipped,
  459 subtests passed**; profile remains **BLOCKED** because skips represent
  unmet/platform-specific prerequisites. Every one of the 37 historical Native
  failure nodes was repeated and passed; the matrix records all 37 individually
  as resolved. Direct-run-only observations remain separately classified.
- Integrated `RIS_PRIVACY`: **PASS**, 12 groups. Candidate `922e7e9` `RIS_PRIVACY`:
  **PASS**, 12 groups, 600 provider-original tests, 64 JWT-verifier tests and
  16 subtests. The worker/agent suite: **150 passed, 5 subtests passed**.
- All nine active synthetic-package privacy evidence records and reports were
  force-refreshed at source HEAD `4a9b5474...`; their hashes were verified.
  The producer reports package-input commit `6c28d541...`, which is retained
  accurately rather than rewritten to enclosing source HEAD. `analysis-agent`
  and `ats-agent` remain inactive without evidence.
- Hosted exact-source Candidate-922 Ubuntu MAYS_MODULE workflow
  [run 49794418904](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/49794418904)
  completed **success** on RIS head `4a9b5474...`, verified Mays commit
  `922e7e9...`, Linux/Python 3.14.10/Terraform 1.17.0. Results: lambda 600/600,
  module builder 149/149 (including symlink rejection and Terraform fmt/init/
  validate), installer 81/81, seed tools 28/28, Cognito backup 2/2; no skips.
  Downloaded exact report is at
  `evidence-review-01/linux-candidate-922/candidate-922-mays-module-4a9b5474b8106acd3f961bd08c7788c5d8b87e62/MAYS_MODULE-candidate-922.json`.
  Thus the two Windows-only module/credential failures are superseded by this
  successful exact-source Linux acceptance, not silently deleted.
- Exact-head PR checks are **not green**. Passing: CodeQL (Actions + Python),
  consolidated scanner evidence, Gitleaks, installer-plan-tests, terraform-static.
  Failing: Bandit/pip-audit job, Trivy Terraform misconfiguration scan, separate
  CodeQL check, and Security baseline gate. See workflow run
  `49794409943` at exact head `4a9b5474...`; the baseline retains 3,324 findings
  and parent-fingerprint reconciliation remains OPEN. No findings were waived.
  This is the latest exact-head CI observation; no later source change occurred.
- Main remains verified at `b1f8ddf...`; no merge, release, deploy, or AWS
  operation occurred. Temporary AWS resources/costs, live-test window, cleanup
  owner/deadline, and latest AWS read-only status remain UNKNOWN under the
  no-AWS boundary.

### Current disposition

`CHECKPOINT PUSHED / QA EVIDENCE UPDATED / RELEASE BLOCKED`. Candidate 922 remains
QA-only; provider pins and privacy gates are unchanged. Keep PR #25 draft and do
not merge or release until security failures and baseline reconciliation are
resolved through reviewed evidence, all required exact-head checks pass, and
existing authorization is verified. Raw scanner captures remain local and are
not included in this report commit.

## Security-cut reconciliation — 2026-12-16

- The earlier retained cut `49744925189` is historical, not exact-head:
  3,324 findings, baseline 2,708 total / 2,677 present, 647 new, 31 absent.
- Exact-tree evidence is run `49795842066`, workflow merge SHA
  `94b8eb6ee5abc969089d9a8b5c4c22204b8dec47`, PR head
  `fcbacfd26134396e9d592e99d246e56c4a861e57`, tree
  `275f70c3784ff0f88b39324bebdb5fa508ebda22`: 3,344 findings, 2,708
  baseline total / 2,678 present, 666 new, 30 absent. The differing cuts are
  not combined. Exact-tree gate is **FAIL** (`reports_complete=false`) with
  incomplete scanner evidence, new findings, and unresolved HIGH/CRITICAL
  blockers. Artifact directory:
  `%LOCALAPPDATA%\Temp\opencode\ris-security-cut-49795842066`.
- Register:
  `docs/security/RIS-PR25-SECURITY-FINDINGS-REGISTER.json`. It records the
  two new SQS AWS-0135 HIGHs as OPEN; do not add customer-managed KMS or
  cost-bearing resources without authorization. The six other Trivy HIGHs
  retain their historical baseline dispositions.
- `lambda/handler.py` sensitive-response logging was corrected by `0c4ea6b4`;
  exact-tree Python SARIF no longer reports `py/clear-text-logging-sensitive-data`.
- Pinned `hashicorp/setup-terraform` in `.github/workflows/ci-cd.yml` to the
  existing SHA `b9cd54a3c349d3f38e8881555d616ced269862dd`. This local correction
  is **pending exact-head re-scan**, not yet a resolved scanner finding.
- Nine workflow trust-boundary warnings remain OPEN pending owner confirmation.
  Preserve B101 assertions and B103 negative tests; Linux/POSIX evidence for
  B103 is still required. Gitleaks says 30 commits/no leaks, but its recorded
  range has not been shown to cover this PR's changes or exact checkout/tree.
- No AWS status query or mutation was performed; temporary environment status,
  outstanding resources/costs, live-test window, and cleanup owner/deadline
  remain **UNKNOWN / NOT CHECKED**. No AWS resources were created.
- PR remains OPEN/DRAFT; merge and release remain BLOCKED. No security PASS is
  claimed. Exact-head CI, complete retained scanner evidence, and Candidate-922
  exact `UPGRADE_GATE` acceptance remain outstanding.

## Security remediation continuation — 2026-12-16

- Review scope: independent line-by-line review of the six Bandit B108 changes
  in `tests/test_composite_lifecycle.py` and
  `tests/test_plan_metadata_consolidation.py`. All are test-only fixtures.
  `tempfile.gettempdir()` preserves the intended temporary-root contract; the
  absolute-output-path case now uses an actual platform-absolute path, fixing
  the former Windows-inaccurate `/abs/...` fixture. No test or assertion was
  removed. No B101 assertion or B103 negative-test fixture was changed.
- Regression evidence: focused command
  `python -m pytest tests/test_composite_lifecycle.py
  tests/test_plan_metadata_consolidation.py -q` — **51 passed**. Local Bandit
  JSON on these two files reports **0 B108**; exit 1 remains because 43
  unrelated Bandit results remain in these files. This is local evidence only,
  not exact-HEAD hosted evidence.
- The pre-fix exact-source run `49801623711` scanned PR head
  `ebcc6c24012d266844d9df7a79877a4d57637387` via synthetic merge candidate
  `d28b30a45b43859b88e5ca3fbd810ce9fef6fba8`: 3,343 findings, 2,678
  baseline-present, 665 new, 30 absent. The six B108 findings are pending
  exact pushed-HEAD confirmation; do not claim them resolved before the new
  Bandit artifact is inspected.
- Next severity/root-cause group remains the two Trivy HIGH `AWS-0135` findings
  in `modules/sqs/main.tf` (queue and DLQ lack customer-managed-key
  encryption). They remain OPEN: no AWS access/evidence or approved CMK/cost
  change is authorized, and no safe state-preserving IaC correction was
  established. No SQS change or suppression was made.
- The exact-source Security run `49801623711` remains FAIL:
  `reports_complete=false`; Bandit exit 1 with report, Trivy failed with report,
  CodeQL and Gitleaks jobs succeeded, pip-audit exit 0. Gate blockers include
  incomplete evidence, new findings, and unresolved HIGH/CRITICAL findings.
- Main baseline read-only verification on 2026-12-16:
  `origin/main` = `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9`.
- PR #25 remains OPEN/DRAFT on `ebcc6c24012d266844d9df7a79877a4d57637387`
  before this continuation. Main merge and release remain BLOCKED.
- AWS status was NOT CHECKED; no AWS operation was performed. Temporary
  environment status, outstanding resources/costs, live-test window, and
  cleanup owner/deadline remain UNKNOWN / NOT CHECKED.

## Exact-head Bandit rescan — 2026-12-16

- Commit `94d8ab5ada56c01c67ee2f1f9338684e8b2e9308` was pushed to the PR #25
  branch and scanned directly by Security workflow dispatch run
  [49808194221](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/49808194221).
  The run's `headSha` and consolidated `candidate_sha` both equal this PR HEAD.
- Exact pushed-HEAD Bandit artifact: **2,978 findings; B108 = 0**. B103 = 4
  and B101 = 2,717 remain present; no negative tests or test assertions were
  removed. The six B108 findings are verified absent.
- Exact consolidated count fell from 3,343 to **3,337**: baseline-present
  remains 2,678, new findings fell from 665 to **659**, and 30 baseline
  findings remain absent. The six-row delta matches the B108 group; no broader
  reduction is claimed.
- Regression tests remain **51 passed**. Register updated to resolve the B108
  group based on this exact-head evidence and to record run `49808194221`.
- The full security gate remains **FAIL** (`reports_complete=false`): Bandit
  exit 1 with report, Trivy failed with report, CodeQL succeeded with report,
  Gitleaks failed with no report, and pip-audit exit 0. Findings, incomplete
  evidence, and unresolved HIGH/CRITICAL blockers remain. No security PASS.
- Two SQS AWS-0135 HIGHs remain OPEN; no AWS operation, CMK, paid resource,
  state change, or suppression. Main baseline remains
  `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9`; PR remains OPEN/DRAFT and
  Main merge/release remain BLOCKED.

## Security remediation groups A/B/C — exact-head closeout — 2026-12-16

- Final PR HEAD is `ac30a8ecfb03abf94d2faa6878b99f47708db408`. Security run
  [49888823083](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/49888823083)
  records that `headSha`; its consolidated report is bound to candidate
  `bf67beae8c633992dada047a2ba678a11803dc66`. Ground Zero run
  [49888823114](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/49888823114)
  on the same HEAD succeeded (terraform-static and installer-plan-tests).
- Group A reviewed the exact-run Bandit B105/B106/B107 counts (66/7/3).
  Credential-format prefixes, omitted `None` secret fields, JWT claim values,
  Terraform output references, and test fixtures were not exposed credential
  values. No source changes or suppressions were warranted.
- Group B reviewed 15 B110 findings: best-effort paths retain their original
  exception/fail-closed behavior; other findings concern optional metadata or
  tests/cleanup. B112 at `agents/analysis/job_store.py` was corrected:
  `cleanup_expired()` now surfaces `head_object` metadata failures rather than
  silently skipping an object. The exact-head Bandit artifact has B112 = 0.
- Group C changed report semantics and regression tests: structurally present
  scanner reports count as report evidence independently of scanner exit
  status. Scanner failures are explicitly listed and independently block the
  gate. A successful Gitleaks job is accepted as its clean signal because this
  workflow disables SARIF/artifact upload and enables the action summary.
- Focused local regression command
  `python -m pytest tests/test_security_qa_report.py
  tests/test_analysis_canary_matrix.py -q`: **29 passed, 11 skipped**;
  `git diff --check` passed. B101 assertions and B103 negative-test contracts
  were preserved; no suppressions were introduced.
- Exact-run Bandit reports **2,977 findings**: B101=2,717, B103=4, B105=66,
  B106=7, B107=3, B108=0, B110=15, B112=0. Across all scanners the report
  contains **3,336 findings**: 2,677 baseline-present, 659 new, and 31 absent.
- `reports_complete=true` means required report artifacts and the configured
  Gitleaks clean job signal were available. It is not a security PASS:
  Bandit exit 1, Trivy job failure, and the Python security job failure are
  separately recorded; CodeQL and Gitleaks succeeded, and pip-audit exit was
  0. Trivy's log reports a failed Terraform module load (`main.tf:265-283`,
  missing directory). The exact-head gate remains **FAIL** with
  `new`, `scanner_execution_failed`, and
  `unresolved_high_or_critical_findings`.
- Both SQS AWS-0135 HIGHs remain independently OPEN/BLOCKED pending authorized
  configuration/state evidence and a separately authorized state-safe,
  cost-relevant proposal. No AWS query or mutation, paid-resource change, or
  SQS suppression was performed. Temporary AWS environment/resources/costs,
  test window, cleanup owner/deadline, and last AWS read-only check remain
  **UNKNOWN / NOT CHECKED**.
- Main was read-only verified at
  `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9`. PR #25 remains OPEN/DRAFT;
  exact Candidate-922 `UPGRADE_GATE` acceptance and other required gates remain
  outstanding. Main merge and release remain **BLOCKED**.

## RIS Security Remediation Batch 03 — 2026-12-17

- Status: **PARTIAL / BLOCKED**. Execution date: 2026-12-17. Execution
  environment: Windows local recovery worktree; PR branch checked out detached
  at expected source HEAD `a80e4c240c8378c27e71851e63f54631ea15d503`.
  Commander provenance: OpenCode, `openai/gpt-6-luna` (requested commander
  label was `opencode-go/deepseek-v4.1-flash`; runtime model switching was not
  available). Independent reviewer provenance: not established; no reviewer
  model was invoked.
- DID: Continued the existing PR #25 register without a new full discovery;
  line-reviewed the already-recorded Bandit B110 and B105/B106/B107 results;
  classified every skip from the required focused tests; inspected exact-head
  Security run `49890033656` and its consolidated artifacts. No source-level
  fix was warranted by this evidence, so no behavior was changed to silence a
  heuristic.
- Group A — B110, exact-head count 15 (10 source locations, 5 test locations):
  reviewed each source context. Cleanup operations preserve the primary result
  while remaining best-effort; privacy-profile and S3 error paths re-raise or
  fail closed; connectivity diagnostics and optional installer git/package
  metadata are non-authoritative; cursor expiry still raises `CursorError`;
  document multipart completion re-raises the original error if the existence
  check fails. No path was found to turn a security failure into success.
  Result: **reviewed; no safe corrective behavior change established**.
- Group B — B105/B106/B107 exact-head counts 66/7/3: reviewed the existing
  credential module matches. `SECRET_PREFIX` is a format marker, idempotent
  replay explicitly returns `secret: None`, and
  `module.agent_transport[0].result_hmac_secret_arn` is a generated Terraform
  output identifier, not secret material. Other reviewed matches are test or
  example fixtures. Result: **no production credential exposure established;
  no corrective edit or suppression**. B101 assertions and B103 negative
  test-contract cases were preserved.
- Group C — Focused command:
  `python -m pytest tests/test_security_qa_report.py
  tests/test_analysis_canary_matrix.py -q -rs` — **29 passed, 11 skipped**.
  All 11 skips are parser-dependent cases in
  `tests/test_analysis_canary_matrix.py`; each skip reason is
  `RIS_PARSER_CLI/RIS_PARSER_NODE not configured`. Classified as unavailable
  optional parser prerequisites; not scanner gaps and not counted as passes.
  No parser environment or extra dependency was installed.
- Exact-head Security workflow
  [49890033656](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/49890033656)
  has `headSha=a80e4c240c8378c27e71851e63f54631ea15d503`; consolidated
  candidate is `ce62f2846144a4397923741e94382f79db71c86b`. It reports 3,336
  findings, 2,677 baseline-present, 659 new, and 31 no longer present.
  `reports_complete=true`: required artifacts are available. This is not a
  scanner PASS. Bandit exit 1, Python security job failure, and Trivy failure
  remain explicit; CodeQL and Gitleaks jobs succeeded; pip-audit exit 0.
  Trivy again reports failure loading the Terraform module at
  `main.tf:265-283` because a referenced directory is missing. Gate remains
  **FAIL**: `new`, `scanner_execution_failed`,
  `unresolved_high_or_critical_findings`.
- Exact-head Bandit: 2,977 findings; B101=2,717, B103=4, B105=66, B106=7,
  B107=3, B108=0, B110=15, B112=0. B108 and B112 remain CLOSED. The original
  37 Native regression dispositions remain CLOSED; this batch did not modify
  their evidence or status.
- Verification evidence: focus tests **29 passed / 11 skipped** as classified
  above; JSON register validation and `git diff --check` are recorded for the
  documentation commit below. No broader test suite was run.
- Git references as read-only verified on 2026-12-17: source PR HEAD
  `a80e4c240c8378c27e71851e63f54631ea15d503` (commit timestamp
  2026-12-16T20:53:29+01:00); `origin/main` /
  `refs/heads/main` `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9` (commit
  timestamp 2026-12-15T15:58:40+01:00). PR #25 remains OPEN/DRAFT.
- AWS and cost boundary: no AWS CLI/SDK/API, account identity, resource or
  state query, mutation, or live test was performed. Temporary AWS environment
  status, outstanding resources/cost drivers, live-test window, cleanup owner
  and deadline, last AWS read-only check, and blocked cleanup decision remain
  **UNKNOWN / NOT CHECKED**. No additional paid resources or dependencies were
  introduced. SQS AWS-0135 queue and DLQ HIGHs remain separately
  **OPEN/BLOCKED**; no suppression or CMK change.

## Release impact — Batch 03

- Classification: **UNRELEASED / BLOCKED**.
- No version/tag, deployment, merge, or release changed or occurred.
- Security gate remains FAIL and separate Candidate-922 `UPGRADE_GATE`
  acceptance remains outstanding. Keep PR #25 OPEN/DRAFT. Main merge and
  release stay blocked until all required exact-head gates pass and existing
  authorization is verified.

## Exact expected-head reconciliation — 2026-12-17

- Corrected the working evidence association to expected PR HEAD
  `3912fc504f6cdebd42521ea9a45cdb876bd1de4e`. PR #25 was verified
  OPEN/DRAFT at that SHA; Main remains
  `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9`. The prior Batch 03 section above
  records an older cut and is not substituted for this exact-head evidence.
- Exact-head Security run
  [50013617125](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/50013617125)
  is failed and has candidate `beb1c3acbf4f7149e5cba1cf5f003648523de404`,
  3,336 findings, 2,677 baseline-present, 659 new, and 31 no longer present.
  Reports are structurally complete, but scanner/gate success is not implied.
  Recorded scanner failures: Bandit exit 1 / Python-security job failure and
  Trivy; CodeQL and Gitleaks succeeded; pip-audit exit 0.
- The 659 new rows group to: Bandit B101 tests/LOW 582; B603 tests 17,
  scripts+installer 9; B607 tests 11, scripts+installer 12; B404
  scripts+tests 12; CodeQL warnings 14 (unused-import 8; other rules 6); and
  Trivy AWS-0135 SQS/HIGH 2. B101 assertions remain intact. Eight other HIGHs
  are not new and retain their prior valid dispositions: two B103 negative
  tests (`EXPECTED_TEST_BEHAVIOR`) and six Trivy rows (`ACCEPTED_RISK`).
- Exactly two HIGHs, and no CRITICALs, remain unresolved:
  `937ac5a0b65fdabe31f2-1` (`modules/sqs/main.tf:130`) and
  `937ac5a0b65fdabe31f2-2` (`modules/sqs/main.tf:144`), both AWS-0135.
  Keep them separate and OPEN/BLOCKED. No customer-managed KMS change,
  suppression, or broad risk acceptance is authorized.
- Implemented local QA hardening in `scripts/security_qa_report.py`,
  `.github/workflows/security.yml`, and `tests/test_security_qa_report.py`:
  valid finding-signaling exits are represented as findings, not execution
  failures; operational errors, failed jobs, missing/malformed reports and
  conflicting duplicate artifacts remain blocking; scanner findings remain an
  independent gate input; and the report CLI now exits nonzero when its
  enforced gate is FAIL. Trivy findings are left for consolidated policy
  evaluation while scanner failure and invalid evidence remain blocking.
  These edits have not been run in a hosted workflow or exact-head rescan.
- Focused security-report tests: **33 passed**. Combined parser canary/report
  command: **38 passed, 11 skipped**. The skips require the RIS-specific
  `RIS_PARSER_CLI` and a usable Node executable. Node is present on PATH, but
  the CLI variable is unset and no matching CLI was found in the repository
  locations checked; no dependency was installed. Skips are not
  passes and do not establish parser acceptance.
- Candidate-922 run
  [49794418904](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/49794418904)
  establishes MAYS_MODULE only. No exact Candidate-922 `UPGRADE_GATE` PASS was
  found; do not treat the module result as upgrade acceptance.
- Release impact: **UNRELEASED / BLOCKED**. PR #25 remains OPEN/DRAFT. Main
  merge and release remain blocked on security findings/gate and exact
  Candidate-922 UPGRADE_GATE evidence. No new hosted scan, AWS/API operation,
  live test, deployment, merge, or release was performed. Temporary AWS
  resources/costs, live-test window, cleanup owner/deadline, last read-only
  check, and cleanup decision remain **UNKNOWN / NOT CHECKED**.
