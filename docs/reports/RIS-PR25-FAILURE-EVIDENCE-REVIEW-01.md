# RIS PR #25 Failure Evidence Review 01

**Review date:** 2026-12-16
**Mode:** read-only evidence reconciliation; no runtime/guard fixes
**Expected PR head:** `f46a234dd7329215d9ad7e52d66df7ad8a38ac0e`
**Main baseline:** `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9`
**DSGVO parent:** `8b69ad34cf28e59e79ee2f89631e5371014652ad`
**Original test source:** `9c282e8ee85d6652d22c76f20cd9f4f41fb568ba`
**AWS provider lock:** `hashicorp/aws 6.67.0`, constraint `~> 6.0`
**Evidence commit date / SHA:** 2026-12-16 /
`8621e933` (`docs: record PR25 failure evidence review`)
**Pushed handoff commit:** `5a090be9c30b003df737559c211a9c79c9ca04f3`
on `integration/ris-dsgvo-main-consolidation-01` (documentation-only)
**Audit:** `docs/AI_AUDITLOG.md` (append-only entry added)
**Commander/model:** OpenCode, `openai/gpt-6-luna`; requested commander/reviewer
models were not available to this session; no independent reviewer established.
**Release impact:** `UNRELEASED / BLOCKED`; no merge, tag, release, or deployment authorized or performed.

## Executive disposition

**NOT DONE — the exact parent-node comparison is incomplete, exact row-level
first-seen security evidence is unavailable, and the direct failure run has no
committed JUnit trace.** Parent-wide exploratory runs are now recorded below;
they are not represented as focused regression proof. Functional failures are
enumerated and classified with the evidence that exists; unknowns remain
explicit rather than treated as passes.

PR #25 remains blocked. No finding was suppressed or blanket-accepted. This
review did not run an AWS command or create AWS resources. Temporary AWS
environment inventory, resources/cost drivers, live-test window, cleanup owner
and deadline, and last read-only inventory remain **UNKNOWN / NOT CHECKED**.

## A. Functional failure review

### Source and run provenance

The preserved `RIS_NATIVE` JSON says its run was `RIS_NATIVE` at source
`9c282e8ee85d6652d22c76f20cd9f4f41fb568ba`, Windows / Python 3.15.0, with
`hashicorp/aws` 6.67.0 in the source lockfile. It reports 3,608 passed,
37 failed, 145 skipped. Mays integrated-source provenance was BLOCKED because
the expected local checkout was absent. The runner source explicitly injects
`RIS_PRIVACY_LOCAL_SYNTHETIC=1` and `RIS_PRIVACY_NETWORK_DISABLED=1` only into
isolated RIS child jobs; this is job-scoped and network-guarded, not a global
permission setting.

The later 33-failure capture ran direct focused `pytest` commands on expected
HEAD `f46a234d` plus then-uncommitted local changes. It was not a named unified
profile, did not explicitly set either synthetic flag, and did not capture the
effective inherited environment. Its main repeated failure was
`ValueError: Kein geeigneter Agent (eligible=0, rejected=1)`, before worker
authorization assertions. It is not a valid permission acceptance run.
An earlier focused invocation of those five affected test files with both
synthetic environment flags explicitly set reported 173 passed; this supports
the configuration diagnosis, but it was a direct host `pytest` invocation
without proof of the unified runner's child-process/network isolation and is
not accepted as a QA gate. No global flag was enabled.

The machine-readable row-level matrix is
[`RIS-PR25-FAILURE-EVIDENCE-REVIEW-01-MATRIX.json`](RIS-PR25-FAILURE-EVIDENCE-REVIEW-01-MATRIX.json).
It records 70 run-specific failure observations, original IDs, file paths,
failure signatures, provider pin, flags, classification, and static test
presence against each parent. Eighteen tests appear in both captured runs;
19 are Native-only and 15 direct-run-only. The direct shell output is retained
in the local OpenCode shell capture, not as a committed JUnit report.

### Failure groups and classifications

### Parent execution evidence (scope limitation)

Exploratory, network-guarded whole-suite executions were performed in clean
parent worktrees with scoped synthetic flags and empty AWS config/credential
files: Main parent `b1f8ddf5`: 4,220 collected, 3,599 passed, 14 failed,
148 skipped; DSGVO parent `8b69ad34`: 4,202 collected, 3,559 passed,
35 failed, 145 skipped. One selector-format error inadvertently invoked each
whole suite instead of the selected nodes; these broad results are disclosed
and are not treated as isolated regression evidence. A subsequent focused
DSGVO selection resolved seven requested nodes: five passed and the two
privacy-package-material tests failed because their declarations were `None`.
The Main focused selection did not complete because pytest could not resolve
four selected node IDs; those results are not inferred. JUnit outputs and
console captures remain local under `docs/reports/evidence-review-01/` and are
excluded from the pushed, redacted handoff. The matrix gives each row's
full-suite observation where it could be mapped; `NOT_OBSERVED` is not a pass.
Exact focused comparisons for all 37 Native nodes against both parents remain
incomplete.

Recovery classification update (2026-12-16): Root Data is the 11th
`MERGE_REGRESSION`, not `EXPECTED_FAIL_CLOSED`, because Main records the
four-address retirement while the PR guard blocked the authorized lifecycle.
The correction does **not** make an unscoped delete safe: exact bucket
identity/type/action checks, the installer’s existing DEV2-ready predicate,
and explicit teardown intent remain required. Focused guard/storage tests pass
locally; exact-head CI remains unrun.

| Failure group | Count / run | Evidence and actual result | Classification |
|---|---:|---|---|
| Addition, AgentBody, worker, API-profile, order transport | 18 Native observations; 33 direct observations, 18 same test IDs | Native reports candidate rejection, `eligible=0`; direct run reports same rejection or downstream `assert False` / `KeyError: data`. Direct run fails before entitlement assertions. Current package/evidence loader returns no declaration for eight synthetic packages in this Windows checkout. | Native: `MISSING_ARTIFACT`; direct: `TEST_CONFIGURATION`. Positive and negative permission cases are not conflated: negative cases did **not** reach their intended authorization check and are inconclusive, not PASS. |
| Consent inspection/export | 3 Native | `AttributeError: handler has no attribute _privacy_consent_data`. Static source comparison confirms the helper exists in DSGVO parent `8b69ad34` but is absent from Main parent and merged `9c282e8`. The helper had been restored locally from DSGVO source; focused test evidence recorded separately as 11 passed. | `MERGE_REGRESSION` |
| Mays builder candidate / patch-free helpers | 7 Native | Tests call `validate_candidate_source` and `make_optional_lambda_log_output_safe`, which are missing from merged source; both exist in DSGVO parent. A portability test also observes hard-coded Windows Git executable path instead of PATH resolution. | `MERGE_REGRESSION` |
| Lambda bundle / generated module | 3 Native | Missing `terraform/lambda.zip` and generated `terraform/modules/mays_orders/outputs.tf`. | `MISSING_ARTIFACT` |
| Synthetic privacy evidence package | 2 Native | Privacy material tests receive `None` for Addition/dummy package declaration/evidence; hash-bound source/artifact material is absent or not current. | `MISSING_ARTIFACT` |
| Root Data retirement test | 1 Native | Historical test expected an unscoped `aws_s3_bucket.data` deletion to be safe. Corrected coverage permits only pure deletes at the four retired addresses for exact `ris-dev2-dev-data`, when the existing DEV2 lifecycle gate is ready and explicit teardown intent is supplied. | `MERGE_REGRESSION`; locally regression-tested; no broad guard relaxation |
| Lambda privacy flags contract | 1 Native | Assertion expects `tostring(var...)`; current flags are literal `"false"` defaults. Opt-in remains false, but the asserted expression shape is not the source contract. | `STALE_TEST_CONTRACT` |
| CloudFront OAC test | 1 Native | Test expects an unindexed OAC expression; source uses `health_public[0].id`. This is source/test expression-shape mismatch; no evidence here of a runtime OAC defect. | `STALE_TEST_CONTRACT` pending parent execution |
| Pipeline dependency constraint test | 1 Native | Assertion expects `types-all>=2024.1.0`, while source omits it; historical audit says that optional dependency constraint was invalid on PyPI and had been deliberately removed. | `STALE_TEST_CONTRACT` |
| Remaining unverified root causes | Included in the row matrix | Parent tests were not run on exact parent checkouts; static presence is not a behavioral result. | `UNKNOWN` where the evidence does not prove cause |

Static inspection identifies the parents as Main/upgrader baseline
`b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9` and DSGVO
`8b69ad34cf28e59e79ee2f89631e5371014652ad`. This review did not execute the
failing test nodes against either parent. Matrix entries correctly state
`TEST_PRESENT_STATIC_ONLY` or `TEST_CASE_ABSENT`; they do not represent parent
PASS/FAIL.

### Synthetic privacy permission separation

The unified runner’s intended boundary is isolated RIS QA child process plus
network-disabled guard. Do not set these variables globally. Positive execution
tests may run only under that explicit synthetic profile and valid evidence.
Negative authorization tests must still assert the specific denial after
candidate selection; a synthetic eligibility rejection is not proof of
tenant/owner/subject denial. The captured 33 failures provide no positive or
negative authorization verdict.

## B. Security evidence review

### Exact CI evidence and completeness

Workflow run `49744925189` is on exact PR HEAD `f46a234dd7329215d9ad7e52d66df7ad8a38ac0e`.
The separate installer/Terraform workflow `49744925171` passed both
`installer-plan-tests` and `terraform-static`. In `49744925189`, Gitleaks and
the CodeQL workflow job passed; pip-audit reported no known vulnerabilities;
Bandit, Trivy and the security baseline gate failed. CodeQL check
`153243229201` failed and reported 129 new alerts (12 marked high by the
check). No suppression or risk acceptance is inferred.

Artifacts downloaded for analysis:

- `16972834116` — security-python
- `16972599894` — security-terraform
- `16974401994` — security-codeql
- `16973583116` — consolidated security QA artifact

The exact downloaded, redacted per-finding inventory is
[`RIS-PR25-FAILURE-EVIDENCE-REVIEW-01-SECURITY-FINDINGS.json`](RIS-PR25-FAILURE-EVIDENCE-REVIEW-01-SECURITY-FINDINGS.json).
Raw SARIF/Bandit reports are retained locally under
`docs/reports/evidence-review-01/`; raw scanner messages are not included in
the committed redacted inventory.

### Scanner inventory and dispositions

The consolidated artifact lists 3,324 normalized findings: Bandit 2,961
(2,704 B101 LOW, 2 HIGH and 2 MEDIUM B103, 6 B108 MEDIUM, plus remaining
LOW/MEDIUM rules), CodeQL 355 (all SARIF WARNING; 7 cache-poisoning, 2
untrusted-checkout, 1 unpinned action; the rest Python correctness/hygiene),
and Trivy 8 HIGH (4 AWS-0132, 2 AWS-0135, 1 AWS-0015, 1 AWS-0011).
pip-audit has zero advisories. Gitleaks job passed but emitted no SARIF.

| Scanner / Rule(s) | Location / line | Finding context and risk | Baseline / first-seen | Disposition |
|---|---|---|---|---|
| Bandit B103 HIGH/MEDIUM | `tests/test_ris_admin_credentials.py` lines 159, 176, 273, 317 | Deliberately permissive permission fixtures test rejection of unsafe authorization files/output paths. These are test inputs, not evidence that production files are written permissively. POSIX behavior still requires POSIX test execution. | Historical Dec-03 review already identified B103 negative fixtures; exact line/fingerprint correspondence for all four rows not proven. Comparator classifies 647 findings as new vs its embedded baseline; not equivalent to first-ever appearance. | Keep fixtures and findings visible; verify the exact tests on POSIX. No suppression. |
| Bandit B101 | `tests/**` (2,704 findings) | Assertion heuristic in test suite; does not by itself establish a production vulnerability. | Historic suite already had thousands of B101; individual first-seen IDs unavailable from Dec-03 aggregate. | Open; no mass acceptance/exclusion. |
| Bandit B105/B106/B107/B108/B110/B112/B311/B404/B603/B607 | Exact files/lines in redacted JSON | Heuristic findings; secret-like literals, filesystem mode, exception handling, randomness, and subprocess usage need per-context validation. Not all imply exploitable behavior. | Comparator inventory only; first appearance against Dec-03 exact row IDs not established. | Open, row-level review required. |
| CodeQL `py/clear-text-logging-sensitive-data` | `lambda/handler.py:7029`, smoke `__main__` response print | Potential disclosure of sensitive handler response to stdout/logs if invoked. A real confidentiality risk; do not print full response. | Historical security audit called out this smoke output; current exact-head row is observable in SARIF. | Open, fix/re-scan under separate implementation authorization; no waiver. |
| CodeQL `actions/cache-poisoning/poisonable-step` | 7 rows across candidate/compatibility workflows | Potential cache contamination through dispatch-controlled exact-source checkout; workflow is read-only and no `actions/cache` step was found, but checkout trust, runner isolation and artifact boundary still need owner review. | Embedded comparator classifies some rows; no exact Dec-03 first-seen proof. | Open; validate permissions/dispatch/ephemeral runner boundary. |
| CodeQL `actions/untrusted-checkout/medium` | 2 rows, same QA workflows | Executes caller-selected source in non-privileged workflow; risk depends on token permissions and runner isolation. | Same limitation. | Open; verify trust boundary. |
| CodeQL `actions/unpinned-tag` | `.github/workflows/ci-cd.yml:34` | Mutable third-party action reference weakens reproducibility/supply-chain assurance. | Exact first-seen not established. | Open; review pinning policy and re-scan. |
| CodeQL remaining Python rules | Rule/file/line/function in redacted inventory | Mostly unused imports/locals, cycles, exception handling, assertions and correctness warnings. Findings are not automatically vulnerabilities; individual flow still needs review. | Embedded comparator status recorded per row; historic first-seen not proven. | Open, rule/context-specific review. |
| Trivy AWS-0132/AWS-0135/AWS-0015/AWS-0011 | 8 findings in S3, SQS, CloudTrail and public-health Terraform; exact path/line in JSON | HIGH posture alerts. Dec-03 security evidence already listed eight Trivy HIGH findings; severity must remain visible. | Historical group confirmed before this run; exact fingerprint-to-line mapping is not fully proven. | Open; binding no-new-CMK/no-WAF/no-paid-resource direction remains. No Terraform/AWS mutation or scanner suppression. |
| pip-audit | `requirements.txt` | No known vulnerable dependencies in this run. | Current exact-head report. | PASS for vulnerability audit only; does not clear other scanners. |
| Gitleaks | Whole repository | Job PASS, but action emitted no SARIF (`CLEAN_NO_SARIF_EMITTED`), therefore consolidated report completeness is false. A successful scan without machine-readable evidence is not adequate evidence. | Run exact HEAD; no secret values copied. | No finding declared absent/closed; generate evidence through existing workflow configuration only if authorized. |

**Concrete incomplete-evidence cause:** security report says
`reports_complete=false`; scan coverage is
`gitleaks=success:CLEAN_NO_SARIF_EMITTED`, and the baseline gate explicitly
failed with `mandatory_scanner_evidence_incomplete`, `new`, and
`unresolved_high_or_critical_findings`. Separately, the downloaded consolidated
report claims `candidate_sha=612c623ee99b0ac647b5e43c541c9449b1129fdb`, which is
not present in this checkout (`git cat-file` cannot resolve it) and does not
match workflow HEAD `f46a234d`. Consequently its baseline comparison (647
`new`, 2,677 embedded baseline decisions) is not accepted as exact-source
provenance. This mismatch and the absent Gitleaks SARIF are concrete evidence
gaps; neither is repaired by assuming the artifact corresponds to HEAD.

### Historical baseline (2026-12-03)

The DSGVO master records a previous aggregate security run with 2,605 alert
rows: Bandit 2,235, CodeQL 343, Trivy 8 HIGH, Gitleaks 19, and pip-audit zero
advisories. It records all eight Trivy HIGH findings as open and identifies
intentional permission-negative fixtures. Current aggregate counts are not
directly comparable because scanner/report revisions and source differ.
Historical aggregate evidence does **not** establish exact per-finding first
appearance, close a finding, or justify accepting risk. No secret values were
copied into this report.

## C. Existing local fix review (no implementation)

### Consent helper

The prior local restoration copies `_privacy_consent_data` from DSGVO parent
`8b69ad34`; the original PR tree had removed it even though inspection/export
callers/tests required it. Static helper construction scopes the repository
context to user, tenant, partner application, and issuer; storage failures are
surfaced as unavailable/partial instead of silently reporting an empty consent
set. This is consistent with fail-closed consent reporting and does not bypass
tenant/owner/subject checks. Local focused test evidence is 11 passed. No
current-source parent execution or independent review is claimed.

### Shared-infrastructure guard and lifecycle

No evidence authorizes weakening the guard. Binding requirements remain:

- DEV2 destroy is **plan-only** until an exact fresh plan is reviewed and
  explicitly approved; deletion is not authorized by the `EPHEMERAL` label.
- Shared teardown still requires its reviewed intent and exact plan digest.
- Data disposition/owner approval is required; absent inventory is not proof
  that deletion is safe.
- Cognito remains create-only in the narrowly scoped lifecycle guard; no
  Cognito update/replacement or other shared-resource mutation is authorized.
- Tenant, owner, and subject isolation must be preserved.
- Consent storage failure remains unavailable/partial, never silently empty.

The test that expects arbitrary `aws_s3_bucket.data` deletion to pass conflicts
with the fail-closed guard at the PR source. The currently dirty local
`installer/shared_infra_guard.py` change broadens the non-DEV2 bucket exception
relative to the captured PR source. It is **uncommitted, not approved by this
review, and must not be used to satisfy the test**. It was not reverted because
preserving user work is mandatory. Stop and obtain source/owner review before
any future guard edit or use.

## Main baseline and branch state

Read-only `git ls-remote origin refs/heads/main` returned
`b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9`. The initial evidence commit
`8621e933c363b702deb0646e180239c7a53076d9` and metadata follow-up
`5a090be9c30b003df737559c211a9c79c9ca04f3` were pushed to the PR branch.
Implementation files `installer/shared_infra_guard.py`, `lambda/handler.py`,
`scripts/unified_tests.py`, and `tests/test_shared_infra_guard.py` remain dirty
and were excluded. Untracked earlier execution report and raw downloaded scan
artifacts were also excluded.

After the documentation push, GitHub started new checks on the pushed SHA:
Gitleaks passed; Bandit/pip-audit, Trivy, installer plan tests, Terraform
static and CodeQL were pending at the last query. These are not acceptance
results and do not supersede run `49744925189`'s exact-`f46a234d` findings.
The later documentation-only commit
`f0db146c0b422e2a5bd6bb8b089375dcdbd44d2a` was also pushed. The last query
for that SHA reported Bandit/pip-audit, CodeQL, Gitleaks, Trivy,
installer-plan-tests, and terraform-static all **pending**. No latest-head CI
result is represented as PASS.
Parent-suite evidence/caveats were subsequently committed and pushed as
`410b19dc75f79f75b54774eedfdb1d71d543b3a1`. The check query for that SHA
reported all six checks pending (runs `49752178491` and `49752178303`).

## Decision / next authorized work

Status: **BLOCKED / NOT DONE**. Required independent reviewers must validate the
matrix, resolve the report artifact SHA mismatch, and obtain valid parent-run
and exact-head scanner evidence. Keep PR open; no Main merge/release. No
implementation, security suppression, blanket risk acceptance, or AWS
resource creation is authorized by this reconciliation.

## Checkpoint finalization ? 2026-12-16

The historical 37-row Native failure cut is retained unchanged as history. Each
of its 37 exact test IDs was matched to and passed in the current, process-isolated
`RIS_NATIVE` run at source `4a9b5474b8106acd3f961bd08c7788c5d8b87e62`:
**3,654 passed, 0 failed, 142 skipped, 459 subtests passed**. All 37 rows now
carry an individual `current_retest` result and are `RESOLVED` only on that PASS.
The separate 33 direct-run observations remain `TEST_CONFIGURATION`; they are
not closed by the Native profile. The exact run and mutually exclusive skip
reasons are retained in `evidence-review-01/RIS_NATIVE-final-4a9b5474.json` and
the machine-readable matrix.

The 142 skips are not passes. Exact pytest reasons group them as: 62 Mays source,
consumer, module, or validator prerequisites; 39 local DynamoDB endpoint;
11 parser CLI/Node; 16 Windows symlink/POSIX permission capabilities; 8 explicitly
live AWS credentials; 4 saved/captured plan files; and 2 tests assigned to the
isolated XRepo scope. These mutually exclusive groups total 142; all 142 exact
node-level reasons are in the linked JSON. None was silently removed or inferred
as PASS.

Current privacy evidence and profiles: all nine active synthetic packages
verify against their report and `terraform/lambda.zip` SHA-256
`16bcbc2f51a0cfc4232e02f0aca27e0f2b7e3218afe14b77a1cd3da075d35a32`.
Their declared package-source commit is `6c28d541ac379ddefc60c3552a2dd550f4c61ca0`
(the evidence producer binds the latest commit of the declared package source
files; the enclosing reviewed RIS source is `4a9b5474...`). `analysis-agent` and
`ats-agent` remain inactive and have no generated evidence. Integrated `RIS_PRIVACY`
passes all 12 groups. The exact Candidate-922 `RIS_PRIVACY` profile also passes:
12 groups, 600 provider-original tests, 64 verifier tests, and 16 verifier
subtests. Separately, the network-guarded synthetic worker/agent test set passes
150 tests and 5 subtests.

The Candidate-922 source commit is `922e7e9873550b4e2a08e847230a57d94c03f4e7`
(2026-12-04 12:00:05 +01:00). Its actual test tree contains
`lambda/tests/test_order_access_authorization.py` and `lambda/tests/test_index.py`,
not `lambda/tests/test_ownership.py`. The version-aware selector now runs the
existing ownership/authorization test for each exact checkout and keeps the
index test; it blocks if neither contract file or the index test is present and
never runs provider tests on unverified provenance. Exact integrated and 922
privacy reports are retained. The source selector has an independent review;
a non-current medium future-proofing note remains because selection currently
uses file presence (both files in a future checkout would need explicit handling).

The Candidate-922 Windows `MAYS_MODULE` profile remains blocked locally: its
lambda, seed, and Cognito groups pass (600, 28, and 2 tests); builder tests report
147 pass and 2 environment failures (Windows symlink privilege and Terraform's
S3-backend credential resolution with empty AWS credentials); installer reports
80 pass and 1 skip. Exact Linux Candidate-922 `MAYS_MODULE` is running via the
existing Ubuntu workflow; see the execution report for the run ID/result. No AWS
call was made or permitted by that workflow.

The existing security register remains at **3,324 findings**. No scanner rerun,
new discovery, blanket suppression, or risk acceptance was performed. Parent
fingerprint reconciliation remains OPEN; historical findings and new checkpoint
findings remain separate. Provider pins are unchanged, and Candidate 922 remains
QA-only. `main` was verified read-only at
`b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9` on 2026-12-16; PR #25 remains draft.
No merge, release, deployment, or AWS operation occurred. Temporary AWS
resources/costs/window/cleanup ownership remain UNKNOWN because this task
prohibited AWS operations.
