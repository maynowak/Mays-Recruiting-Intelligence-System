# RIS-PR25-CI-RECOVERY-01 — Execution Report

- Status: `PARTIAL` / `BLOCKED`
- Date/time and timezone: 2026-12-16; exact local time/timezone not verified
- Repository / branch: `maynowak/Mays-Recruiting-Intelligence-System` /
  detached recovery worktree at PR #25 source
- Baseline commit: `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9` (`origin/main`,
  verified 2026-12-16)
- Original recovery source commit (historical pre-addendum):
  `9c282e8ee85d6652d22c76f20cd9f4f41fb568ba`. Later dated addenda record
  subsequent source/test heads; see the exact pushed-head reconciliation below.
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
  exact provider-candidate `UPGRADE_GATE` acceptance and other required gates
  remain outstanding. Candidate-922 MAYS_MODULE evidence does not satisfy it.
  Main merge and release remain **BLOCKED**.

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
- Security gate remains FAIL and separate provider-candidate `UPGRADE_GATE`
  acceptance remains outstanding. Candidate-922 is MAYS_MODULE only. Keep PR
  #25 OPEN/DRAFT. Main merge and release stay blocked until all required
  exact-head gates pass and existing authorization is verified.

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
  establishes MAYS_MODULE only, and its report marks the generated module
  artifact BLOCKED. It is not `UPGRADE_GATE` evidence. The separately registered
  `upgrade_candidate` provider (`452993aed2f9a1ad313194182de6c79f501dd79c`)
  still lacks an accepted exact-source `UPGRADE_GATE` PASS.
- Release impact: **UNRELEASED / BLOCKED**. PR #25 remains OPEN/DRAFT. Main
  merge and release remain blocked on security findings/gate and exact
  provider-candidate UPGRADE_GATE evidence. No new hosted scan, AWS/API operation,
  live test, deployment, merge, or release was performed. Temporary AWS
  resources/costs, live-test window, cleanup owner/deadline, last read-only
  check, and cleanup decision remain **UNKNOWN / NOT CHECKED**.

## Exact pushed-head checkpoint — 2026-12-17

- PR #25 remains **OPEN/DRAFT** against Main
  `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9`. The reviewed six-file security
  semantics change is pushed at exact PR HEAD
  `2f5a695a9796dc35b33054c577e56dde1c9b214a`, superseding expected head
  `3912fc504f6cdebd42521ea9a45cdb876bd1de4e`. No merge or release.
- Hosted Ground Zero CI run
  [50063119309](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/50063119309)
  succeeded (installer plan tests and Terraform static checks).
- Exact-head Security run
  [50063119328](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/50063119328)
  completed **FAIL**. Gitleaks, CodeQL scanner, Bandit/pip-audit, and Trivy
  scanner jobs succeeded. Consolidated artifact
  `ris-security-qa-caf7d6c6d0318ae3d2ec812607ed67664c35f4b7` was retained and
  inspected. It binds candidate SHA `caf7d6c6d0318ae3d2ec812607ed67664c35f4b7`
  to the PR source head; contains 3,369 findings, 2,677 baseline-present, 692
  new, and 31 no longer present. `reports_complete=true`; `scanner_failures=[]`.
  Bandit exit 1 is classified `FINDINGS`, not an operational failure; pip-audit
  exit 0 is clean. Gate blockers are `new` and
  `unresolved_high_or_critical_findings`.
- The consolidate job’s report-creation step exits nonzero because the
  configured CLI returns failure for a FAIL gate. It writes its outputs before
  exiting, and the summary artifact exists. The baseline gate also fails, as
  intended. Independent review found no false-PASS path for missing/invalid
  evidence, scanner failures, or new/unresolved HIGH/CRITICAL findings. That
  review (`opencode-go/claude-haiku-5-5`, session
  `ses_d7b8ac5e8ffeFY4P3OrDTUYLG0`) covered gate semantics, not the later
  692-row reconciliation. Final independent documentation/reconciliation
  review (`opencode-go/claude-haiku-5-5`, session
  `ses_d7b810cd7ffeCcwx8tGBjmUiqJ`) accepted the corrected aggregate accounting,
  test-contract disposition, parser qualification, checkpoint provenance, and
  report/register/index/audit consistency. It did not certify a security PASS;
  overall security status remains **FAIL**, not a report infrastructure
  failure.
- The 692 new findings comprise 615 Bandit B101 test LOWs; 25 Bandit B404/B603/
  B607 LOWs in installer/scripts; 36 Bandit B404/B603/B607 LOWs in tests;
  14 CodeQL WARNINGs; and the two Trivy AWS-0135 HIGHs. Exactly two
  HIGHs and zero CRITICALs remain unresolved:
  `937ac5a0b65fdabe31f2-1` at `terraform/modules/sqs/main.tf:130` and
  `937ac5a0b65fdabe31f2-2` at `:144`. Both select AWS-managed `alias/aws/sqs`,
  not absent at-rest encryption. CMK policy requirement and deployed settings
  are unverified; preserve both findings OPEN/BLOCKED. No AWS operation,
  encryption change, cost-bearing resource, or suppression.
- SQS review confirms queue/DLQ configuration defaults and Terraform resource
  address implications, but does not establish deployed attributes, queue
  contents, IAM permissions, organizational policy, or safe live migration.
  Any remediation decision requires explicit policy/owner and state-safe,
  separately authorized analysis. No cross-owner Mays-Orders encryption
  change is implied.
- Parser canaries remain **11 SKIPPED**, not passed: Node exists, but
  `RIS_PARSER_CLI` is unset and no matching CLI is present in this RIS checkout.
  The separate Jobsearch CLI contract/source is locally available, but its
  exact canonical source pin and compatibility with the canary job input are
  not established. Do not configure it from the unpinned local checkout as
  acceptance evidence.
- Candidate-922 workflow run `49794418904` is **MAYS_MODULE only** and its
  report marks the module artifact BLOCKED; it is not Candidate-922
  `UPGRADE_GATE` acceptance. Exact candidate original tests, generated-module
  artifact/contract checks, and RIS XRepo contract/E2E profiles remain required.
- Local focused tests: **38 passed, 11 skipped**; Python compile, JSON/YAML
  validation, and `git diff --check` passed. No parser dependency was installed.
- Checkpoint signing is **BLOCKED**: the prior pushed commit is unsigned and
  GitHub reports it unverified with reason `unsigned`. No GPG tool, private
  signing key, or GPG signing configuration is available. The local ED25519
  key (`SHA256:IKfr0+8UbpmtOPc7H6DSQzuLwWBfl46jjgPafLFC0s0`) is registered as
  the “GitHub CLI” authentication key, not as a signing key. GitHub’s public
  signing-key listing shows only registered key “signkey”
  (`SHA256:Hu2gnLzluIvhwGuHD9toeQQDFmLq4voRaJu8jSQ4jRs`), whose private key is
  not available in this environment. No `allowed_signers` trust file or active
  SSH agent is configured. Do not amend or force-push; no signed follow-up was
  created or pushed. The source commit identity is
  `DCI-Student <dci-student@localhost>`, not the account's linked GitHub email;
  that identity would also need resolution before any GitHub-verified future
  checkpoint.
- Provenance distinction: source HEAD and current focused-test source HEAD are
  `2f5a695a9796dc35b33054c577e56dde1c9b214a`; Main is
  `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9`. The documentation/register/index
  delta is local and uncommitted, so it has no documentation checkpoint commit
  SHA or signed provenance.
- No AWS identity/resource query or mutation was performed. Temporary
  environment status, outstanding resources/cost drivers, named live-test
  window, cleanup owner/deadline, last read-only check, and cleanup decision
  remain **UNKNOWN / NOT CHECKED**. PR remains OPEN/DRAFT; merge/release remain
  blocked.

## Security baseline reconciliation 03 — all 692 findings

- Comparison scope: exact source heads `3912fc504f6cdebd42521ea9a45cdb876bd1de4e`
  (prior run) and `2f5a695a9796dc35b33054c577e56dde1c9b214a` (current run);
  both use approved baseline `docs/security/RIS-SECURITY-FINDINGS-BASELINE-V1.json`.
  The baseline file is unchanged between source commits. Its SHA-256 is
  `4B9589E7B19DAE1A65B1D43A8539FCAD55A67EFACF7225F292C556819102B1FE`;
  it contains 2,708 unique IDs and its batch-reviewer approval validates.
- Consolidated-summary evidence:
  - Current run `50063119328`, candidate `caf7d6c6d0318ae3d2ec812607ed67664c35f4b7`,
    artifact SHA-256 `B3E43D69D0751122E8C821EB350805A27E27DCA85377BF458DDF25B93B5FA221`.
  - Prior run `50013617125`, candidate `beb1c3acbf4f7149e5cba1cf5f003648523de404`,
    artifact SHA-256 `2F079808D97BFD4E4816E4AE3C7BA601336AC725F959670384BC9675D988939C`.
  - The workflow’s `CANDIDATE_SHA` is `${{ github.sha }}`. The run metadata binds
    the current source head to the current candidate; candidate merge objects
    are not present in the local repository, so the merge-to-source binding is
    retained as hosted-run evidence, not independently reconstructed offline.
- **Meaning of “new”:** 692 findings are absent from the approved baseline.
  Of these, 659 IDs (95.2%) are identical to the “new” set in prior exact-head
  run 50013617125; they are carry-forward baseline-new findings, not new
  run-to-run. The additional 33 IDs are all Bandit B101 LOWs in
  `tests/test_security_qa_report.py`; that path's B101 findings increase from
  9 to 42. The source diff for the file is +217/-6 lines. Scanner pins and scan
  scope did not change. The 33 occurrence-ordinal IDs are
  `324a05866cd70866996e-57` through `-89`; their individual assertion-line
  mapping is ambiguous, so all remain OPEN pending review.
- Aggregate arithmetic: current scan 3,369 findings = 2,677 baseline-present +
  692 baseline-new; 31 baseline findings are no longer present. Prior scan
  3,336 = 2,677 baseline-present + 659 baseline-new; the same 31 are absent.
  Both runs have identical baseline-present sets, absent sets, and disposition
  maps; 3,336 IDs are shared, none removed. There are no duplicate IDs in
  either summary. Among common IDs, 58 line-only changes are in the test file;
  no shared finding changed tool, rule, severity, path, or root cause.
- Baseline and scanner provenance:
  | Evidence | Current run | Prior run | Assessment |
  |---|---|---|---|
  | Baseline SHA-256 | `4B9589E7…9102B1FE` | same | Identical file at both source heads; no rebaseline |
  | Baseline approval | 2,120 reviewed-ID hash matches `86add4f0…e02ad4` | same decision map | Approved batch record and ancestor approval commit validate |
  | Bandit | `1.9.4` | `1.9.4` | Pin unchanged |
  | pip-audit | `2.9.0` | `2.9.0` | Pin unchanged |
  | CodeQL action | `915412ff…` v4 | same | Pin unchanged; CLI version not retained in summaries |
  | Trivy action / engine | `ed142fd…` v0.36.0 / v0.76.2 | same | Pin unchanged; prior raw artifact records engine version |
  | Gitleaks | `ff98106…` v2.3.9 | same | Pin unchanged; clean job signal, no SARIF |
  | Python | `3.14.10` | `3.14.10` | Pin unchanged |
- The complete aggregate accounting table follows; it accounts for every
  current finding by rule and component. “Prior” means present in the
  prior run’s baseline-new set; “delta” is run-to-run. R1 leaves the added test
  assertions OPEN pending reviewer disposition while preserving test contracts.
  R2 preserves prior review state and keeps findings OPEN unless an approved
  disposition exists; do not suppress/rebaseline to achieve PASS. R3 keeps the
  two HIGHs OPEN/BLOCKED pending an owner-approved policy decision and
  separately authorized read-only deployment/state evidence.

| Tool / rule / severity / component | Current | Prior | Delta | Evidence / paths | Recommended action |
|---|---:|---:|---:|---|---|
| Bandit B101 / LOW / `tests/test_security_qa_report.py` | 42 | 9 | +33 | Added net 33 assertion statements; occurrence IDs `…-57`–`…-89`; exact assertion mapping ambiguous | R1 |
| Bandit B101 / LOW / other tests | 573 | 573 | 0 | Same finding IDs and fields across runs | R2 |
| Bandit B603 / LOW / tests | 17 | 17 | 0 | `test_unified_test_orchestrator.py` 11; `test_upgrade_pipeline_dependency_profile.py` 3; `test_upgrade_buildspec_shell.py` 2; `test_plan_metadata_consolidation.py` 1 | R2 |
| Bandit B607 / LOW / tests | 11 | 11 | 0 | `test_unified_test_orchestrator.py` | R2 |
| Bandit B404 / LOW / tests | 8 | 8 | 0 | `test_build_mays_orders_transport_outputs.py` 3; five other test paths | R2 |
| Bandit B603 / LOW / scripts | 7 | 7 | 0 | Upgrade `package_pipeline_source.py` 3; `preflight.py` 2; `unified_tests.py` 1; `local_buildspec_acceptance.py` 1 | R2 |
| Bandit B607 / LOW / scripts | 7 | 7 | 0 | Same four upgrade-script paths | R2 |
| Bandit B607 / LOW / installer | 5 | 5 | 0 | `installer/build_mays_orders_module.py` | R2 |
| Bandit B404 / LOW / scripts | 4 | 4 | 0 | Upgrade `acceptance_suite.py`, `local_buildspec_acceptance.py`, `package_pipeline_source.py`, `preflight.py` | R2 |
| Bandit B603 / LOW / installer | 2 | 2 | 0 | `installer/build_mays_orders_module.py` | R2 |
| CodeQL `py/unused-import` / WARNING / tests | 5 | 5 | 0 | Five tests: durable deletion ledger, Lambda packaging, upgrade buildspec, cleanup, runtime preflight | R2 |
| CodeQL `py/ineffectual-statement` / WARNING / scripts | 2 | 2 | 0 | `scripts/upgrade/restore.py:52,53` | R2 |
| CodeQL `py/unused-import` / WARNING / scripts | 2 | 2 | 0 | `scripts/upgrade/reconcile.py:17,18` | R2 |
| CodeQL `py/unused-local-variable` / WARNING / tests | 2 | 2 | 0 | `test_storage_consolidation.py:48`; `test_upgrade_delta.py:212` | R2 |
| Trivy AWS-0135 / HIGH / SQS | 2 | 2 | 0 | `terraform/modules/sqs/main.tf:130,144`; fingerprints `937ac5a0b65fdabe31f2-1/-2` | R3 |
| CodeQL `py/import-and-import-from` / WARNING / Lambda | 1 | 1 | 0 | `lambda/handler.py:2004` | R2 |
| CodeQL `py/mixed-returns` / WARNING / scripts | 1 | 1 | 0 | `scripts/upgrade/runtime_preflight.py:198` | R2 |
| CodeQL `py/unused-import` / WARNING / Lambda | 1 | 1 | 0 | `lambda/dispatch_ingress.py:22` | R2 |
| **Total** | **692** | **659** | **+33** | **676 LOW, 14 WARNING, 2 HIGH; zero MEDIUM/CRITICAL** | **R1: 33; R2: 657; R3: 2** |

- **Commander test-contract disposition (not a baseline disposition):**
  reviewed `tests/test_security_qa_report.py` from `3912fc50..2f5a695a`.
  The changed expectations are accepted as accurate regression contracts:
  the workflow validates a structurally valid Bandit JSON report and treats
  exit 1 plus findings as `FINDINGS`; its wrapper exits successfully for that
  finding outcome and fails only for `EXECUTION_ERROR`. Accordingly,
  `test_combined_python_job_reports_independent_scanner_results` and
  `test_finding_exit_does_not_make_valid_report_incomplete` expect a successful
  Python job and `findings:REPORT_FOUND`, and do not expect
  `bandit-exit-1`/`scanner_execution_failed`. They still require the gate to
  FAIL on `new` findings. Added coverage separately verifies exit 2, actual job
  failure, missing/invalid/incomplete evidence, and conflicting duplicate
  reports fail closed. The file's scanner B101 count changes from 9 to 42 (+33);
  raw line additions/removals are not treated as a one-to-one assertion-count
  mapping. No B101 finding is suppressed or dispositioned by this review. The
  33 new IDs remain OPEN; test contracts are preserved. This review changes no
  source or baseline.
- **Documentation/evidence provenance:** commit `2f5a695a…` already contains
  prior edits to `docs/AI_AUDITLOG.md`,
  `docs/reports/RIS-PR25-CI-RECOVERY-01-EXECUTION_REPORT.md`, and
  `docs/security/RIS-PR25-SECURITY-FINDINGS-REGISTER.json`, alongside the
  workflow, reporter, and tests. The present reconciliation addenda in those
  three docs and the new entry in `docs/reports/REPORT_INDEX.md` are local and
  uncommitted; none is part of `2f5a695a…`. All 27 pre-existing untracked files
  under `docs/reports/evidence-review-01/` remain untracked and preserved,
  including prior candidate/Native/Privacy evidence, parent JUnit/XML files,
  and `security-codeql/`, `security-python/`, `security-consolidated/`, and
  `security-terraform/` captures. They were not staged, deleted, or represented
  as the current run 50063119328 artifact. Current and prior consolidated
  summaries used for this reconciliation remain in the recorded local Temp
  paths; the summary paths/digests are listed above.
- No finding in this table is approved for suppression or rebaseline. The
  baseline-new 659 have prior-run evidence but remain gate blockers until
  appropriately dispositioned. The 33 added B101 rows remain ambiguous by
  occurrence-to-line identity; the two AWS-0135 HIGHs remain the only unresolved
  HIGH/CRITICAL findings in this run.
- This reconciliation is not a claim that the 657 carried-forward LOW/WARNING
  findings are vulnerabilities or false positives; they were compared for
  identity, severity, and component, not individually adjudicated here. The
  actual unresolved HIGH control findings are the two AWS-0135 items. All 692
  remain policy gate blockers because they are absent from the approved
  baseline and no new disposition was authorized.

## Parser and upgrade evidence reconciliation

- The canonical adapter contract is `agents/parsers/node_adapter.py`. The
  parser implementation/CLI owner is `maynowak/mays-jobsearch`, CLI
  `scripts/ris-parser-cli.mjs`, wrapping `api/_lib/analysis/service.mjs`.
  RIS requires Node, `RIS_PARSER_CLI` pointing at a file, and the versioned
  JSON envelope for `parse.cv`, `parse.job`, and `parse.ats`.
- Parser provenance is inconsistent and unresolved: RIS installation
  reference pin `29d8b730…` lacks the CLI; parser-agent manifest pin
  `aaa260c…` has the CLI but not the deployment handler/artifact; analysis
  manifest uses `e77ee94…` with artifact source `c40bf78…`. The documented
  Linux ARM64 artifact (`docs/operations/RIS-ANALYSIS-PARSER-ARTIFACT.md`)
  expects 412 files, 17,937,176 bytes, SHA-256
  `fb741fb25e7cd29232a43a63137a6e2a8ca0e948cc2efdf6764b8779119f301a`,
  but artifact and sidecar are absent in this checkout. Local Jobsearch
  `e77ee94…` CLI is unpinned relative to these contracts and was not configured
  through `RIS_PARSER_CLI` for the 11 canaries. Historical Native report
  `docs/reports/evidence-review-01/RIS_NATIVE-final-4a9b5474.json` shows two
  distinct integration tests (`test_real_cli_parses_cv_pdf`,
  `test_real_cli_parses_job`) passed at source `4a9b5474…`. The test code at
  both `4a9b5474…` and current `2f5a695a…`
  (`tests/test_parser_agents.py:31-33,197-219`) has a hard-coded local CLI
  fallback when `RIS_PARSER_CLI` is unset. The historical run's environment
  does not record whether that fallback or an explicit env value was used, so
  the CLI revision for those two passes is unverified; neither pass establishes
  pinned parser acceptance.
  Owner approval of exact source/release/license, reproducible Linux ARM64
  artifact, and locked dependencies is required before rerunning the 11 canaries.
- Historical RIS_NATIVE evidence on source `4a9b5474…` reports 3,654 passed,
  zero failed, 142 skipped, 459 subtests and `BLOCKED`. The 11 parser cases are
  included in the 142 (not additional): 62 Mays/module/source prerequisites,
  39 DynamoDB Local, 11 parser CLI, 16 Windows/POSIX capabilities, 8 live AWS
  credentials, 4 captured plans, and 2 isolated XRepo scope. This is not a
  current `2f5a695a…` Native run. All 37 previously closed Native regression
  nodes remain CLOSED and were matched to PASS in that historical report;
  33 direct-run observations remain `TEST_CONFIGURATION`.
- Exact UPGRADE_GATE matrix requires RIS_NATIVE; candidate original MAYS_MODULE
  groups; XREPO_CONTRACT; XREPO_E2E; MODULE_BUILD including builder, installer,
  RIS builder contract, and generated-module artifact; verified candidate
  provenance and artifact source/SHA match. The registered
  `upgrade_candidate` is Mays commit
  `452993aed2f9a1ad313194182de6c79f501dd79c`. Current checkpoint evidence is
  BLOCKED, with failing/missing component groups and no accepted exact-source
  PASS.
- A separate pipeline candidate key `upgrade_candidate_remediated_v5`
  (`6a52bb3c…`) has a compatibility gap: current `scripts/unified_tests.py`
  permits upgrade-candidate status only for exact key `upgrade_candidate`,
  while pipeline provenance expects the v5 key. Historical pass evidence at
  RIS `82cfee9…` does not cure that current-source mismatch; it requires
  reviewed code/contract reconciliation and fresh evidence.
- Candidate-922 (`922e7e987…`) hosted run `49794418904` is MAYS_MODULE only;
  its report marks the module artifact BLOCKED. It cannot satisfy either the
  `452993a` UPGRADE_GATE or the separate v5 pipeline-candidate acceptance.

## Local final checkpoint — CodeQL alert mapping

- Date: 2026-12-17. This documentation-only addendum records the existing local
  worktree at source HEAD `d882aca56bfcb679217ac64fa75eb9432e559fdb`; the
  workflow/test edits described below are uncommitted. No new findings
  discovery, pipeline work, AWS operation, or KMS resource was performed.
- The locally retained SARIF maps the 14 specified alerts by category:
  **7 HIGH** `actions/cache-poisoning/poisonable-step` results in the two
  workflow files, **2 MEDIUM** `actions/untrusted-checkout/medium` results in
  those same workflows, and **5 HIGH** `py/overly-permissive-file` results in
  `tests/test_ris_admin_credentials.py`.
- Existing local workflow edits restrict the exact-source jobs in
  `.github/workflows/candidate-922-mays-module-ubuntu.yml` and
  `.github/workflows/mays-compatibility-qa.yml` to non-default branches. This
  is the recorded mitigation correspondence for the 9 workflow alerts; it is
  not scanner confirmation. In particular, the local evidence does not prove
  that the two untrusted-checkout alerts are cleared.
- The five test alerts map to the existing test edits in
  `tests/test_ris_admin_credentials.py`: synthetic `os.lstat` mode fixtures
  replace real permissive `chmod` calls, and the permissive `os.open` mode
  fixture was changed to `0o600`. Negative rejection behavior remains tested.
  Their existing dispositions were not changed.
- Prior focused regressions on these local edits were **111 PASS / 16 SKIP**
  (54 passed / 16 skipped and 57 passed across the two recorded commands).
  They are local regression evidence only; this documentation-only step did not
  rerun tests.
- **Evidence gaps:** the saved SARIF files do not bind these results to a new
  GitHub CodeQL check run or exact-head rescan; no alert IDs/fingerprints for a
  post-edit scan are available. Therefore none of the 14 alerts is claimed
  resolved. The 95 new gate findings, 644 open/unreviewed findings, and two
  Trivy AWS-0135 HIGHs remain unresolved per the recorded scan evidence.
- Checkpoint prepared locally in this report, audit log, and findings register.
  No commit, signature, push, merge, or release was performed; signing
  authorization/key availability remains unverified/blocked. All pre-existing
  untracked evidence under `docs/reports/evidence-review-01/` is preserved and
  unstaged. `ALLOW_EXTRA_BILLING=false`; no AWS or billing operation occurred.
