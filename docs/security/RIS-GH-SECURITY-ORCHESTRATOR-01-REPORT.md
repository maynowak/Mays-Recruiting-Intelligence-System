# RIS-GH-SECURITY-ORCHESTRATOR-01 — Security QA report

**Status:** `PARTIAL — first candidate scan failed closed; remediation/re-scan pending`
**Baseline commit:** `63df15de97cd2a7720f3c802ad3b8c49c80099e1`
**Branch:** `feature/ris-dsgvo-compliance-01`
**Scope:** read-only GitHub configuration/alert review and local synthetic source/configuration review. No production authorization is implied.

## GitHub baseline (read-only)

Observed through GitHub REST API on 2026-11-28:

| Control | Observed state |
|---|---|
| Repository visibility | Public |
| Dependabot security updates | Enabled |
| Secret scanning | Enabled |
| Secret scanning push protection | Enabled |
| Secret scanning non-provider patterns | Disabled |
| Secret validity checks | Disabled |
| Dependabot alerts | 0 returned |
| Secret-scanning alerts | 0 returned |
| Code-scanning alerts / default analysis | API returned `404 no analysis found`; no CodeQL alert baseline exists |
| Actions allowed actions | `all` |
| Default workflow token permissions | `read`; PR review approval disabled |

No GitHub security setting, alert, or dismissal was changed. Current token lacks `admin:repo_hook`; any API data requiring that scope is unavailable and is not inferred. Public repository state plus API results are an observed baseline, not proof that every organization-level policy is known.

**CodeQL coverage/filter review is separate from fixture review:** GitHub reports default setup `not-configured` (language metadata `actions`, `python`); no tracked `.github/codeql` configuration or `paths-ignore` was found. The candidate workflow analyzes **Actions and Python** with `+security-and-quality` and defines no source-path exclusions. CodeQL is static and does not execute tests, so runtime fixtures cannot make it pass; actual CodeQL findings remain **BLOCKED pending first workflow execution**, not zero.

## Existing automation / dependencies

- `.github/workflows/ci-cd.yml` (`Ground Zero CI`): read-only Terraform fmt/module validation, `contents: read`; no app security scanners.
- `.github/workflows/mays-compatibility-qa.yml`: read-only isolated RIS/Mays unified QA, no AWS credentials, exact Mays pin; not a security scanner.
- `.github/workflows/xrepo-send.yml` and `xrepo-receive.yml`: transport-specific integration workflows, not general security scans.
- No existing RIS Bandit, pip-audit, npm audit, Gitleaks, Trivy/Checkov, or CodeQL workflow was found. GitHub lists a separate Dependency Graph workflow; it is not evidence that vulnerability scanning ran.
- RIS tracked source includes Python and Terraform. No `package.json`, npm lockfile, or JavaScript/TypeScript source was found; npm audit is **NOT APPLICABLE** unless that changes.
- `requirements.txt` contains unpinned Python runtime/test/development dependencies. Existing GitHub security alert APIs returned no Dependabot alert entries, but this does not replace pip-audit.
- Mays-Orders reference reviewed: its `security.yml` composes CodeQL and a custom dependency detector and has an explicit orchestration gate. RIS design uses that central-trigger/gate pattern, but scans actual Python dependencies, secrets, and Terraform misconfiguration and gates on scanner outcomes; it does not copy the custom detector or its “findings not evaluated” behavior.

## Privacy/security review map

| Area | Source under review | Required QA / primary risk |
|---|---|---|
| Eligibility and authorization | `agents/ecosystem/eligibility.py`, `agents/agent_body/executor.py`, `agents/runtime/pipeline.py` | Missing/ambiguous declaration/evidence must deny; caller callback cannot replace repository checks |
| Evidence integrity | `agents/ecosystem/local_privacy.py`, `agents/ecosystem/privacy_contract.py`, `installer/agent_install.py` | Exact manifest/contract/source/test-report/artifact binding; stale or tampered evidence denied |
| JWT/token handling | `agents/orders/function.py`, `agents/transport/`, `lambda/handler.py` | Never log tokens/secrets; preserve tenant/audience/token-use validation |
| Tenant/owner isolation | `agents/runtime/`, `agents/ecosystem/worker_authorization.py`, `jobsearch/` | Tenant/user binding and authorization re-check before execution |
| PII in logs | agent/runtime/handler logging paths | Static scan plus manual review; avoid payload/token dumps |
| AgentOrder/result payload | `agents/orders/`, `agents/transport/order_transport.py`, `agents/runtime/pipeline.py` | Allowlisted result fields; no claim of atomicity across external result delivery |
| Subject fence / erasure | `agents/runtime/subject_fence.py`, `agents/ecosystem/privacy_erasure.py`, `agents/runtime/pipeline.py` | Admission and result-write fence; existing lifecycle race regressions |
| IAM / Terraform | `terraform/` | Trivy HIGH/CRITICAL misconfiguration scan; review findings against intended ownership and least privilege |

No scanner findings are declared resolved in this baseline. The previous privacy checkpoint remains `PARTIAL`; the exact candidate has not yet passed RIS privacy/native or XRepo QA.

### Test-selection / fixture audit

- The **tracked baseline** `agent-installations/addition-agent/privacy-evidence.json` and `privacy-test-report.json` include `-k "not executes_through_existing_agent_body and not body_routes_by_capability"`; the report records **32 passed, 2 deselected**, while `requiredTestsSkipped` is false. That is a real test-masking defect in the historical evidence record. It is stale against the current manifest/source and therefore rejected by runtime source-digest validation; it is not accepted as current evidence.
- Commit `71a2a85` removed that Addition `-k` exclusion from the manifest. Running the full declared Addition selection against that code fails both previously excluded original tests, so the functional regression remains open rather than masked.
- The security candidate adds installer validation rejecting negative/boolean `-k`, `--ignore`, `--deselect`, and pytest marker/last-failed selectors from privacy evidence arguments; positive single class selectors remain available for shared CV/Job test modules. The evidence report now records deselected counts separately. Dedicated tests cover both rejection and package-scoped positive selection.
- A second concrete false-green path exists in `scripts/unified_tests.py::parse_result`: pytest may exit `0` for a non-strict `XPASS`, and the runner previously set status only from the process exit code. The candidate now marks any parsed `xpassed > 0` as `FAIL`, with a regression test using a successful pytest exit code plus an XPASS summary. Explicit scoped positive `-k` groups still report their deselection counts; those counts are not hidden.
- The only remaining manifest `testArgs` are CV/Job class selectors for the shared `tests/test_parser_agents.py` file. They scope evidence to each package's own test class; they do not mark tests skipped or xfailed. The full parser file is independently included in unified privacy QA. This selection must remain visible in each evidence report.
- The in-memory `PrivacyEvidence` values in `tests/test_ecosystem_privacy_contract.py` are unit fixtures for field/eligibility logic only; their placeholder digests are not package/build evidence and are never returned by `load_local_privacy_material`. A new assertion verifies the synthetic fixture is ineligible without both isolated-test environment guards and only eligible when both are explicitly set. Package evidence is separately checked by `tests/test_privacy_package_material.py`. No `xfail`, broad ignore, or blanket `skip` rule was added by this security change.
- Git-index inspection exposed a second fixture issue: `source/outputs/test.txt` was committed as mode `100755` even though it is plain Terraform `local_file` content (`test content`). This Windows checkout has `core.filemode=false`, so host chmod observations do not reliably show Git mode changes. Corrected only the index mode to `100644`; the content is unchanged. A Git-index mode audit now permits only the four existing executable shell/CLI scripts and is included in CI. The current Git index audit passes with exactly those four executable paths.

## Consolidated workflow

`.github/workflows/security.yml` composes CodeQL (Actions + Python), full Bandit JSON output, pip-audit, Gitleaks and Trivy Terraform configuration scanning. It has least-privilege job permissions, no AWS credentials, and a required scanner-result gate. It records npm manifest/lockfile applicability from a CI-generated inventory. The consolidated report requires each scanner report, npm inventory and Git-index mode report; a successful Gitleaks run without SARIF is explicitly called out. Scanner tools run in CI; they are not added to application runtime dependencies. No broad ignore/suppression file is introduced.

### First candidate scan — commit `0111678aac0964fdc519a903c756003a7f300f23`

Run `46189227182` failed closed: https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46189227182

| Scanner/check | Observed result |
|---|---|
| CodeQL Actions + Python | Job succeeded; both SARIF reports present. **401 findings** (all SARIF level WARNING): notable rules include 2 `py/clear-text-logging-sensitive-data`, 4 `actions/unpinned-tag`, and 4 `py/overly-permissive-file`; remaining findings are primarily quality/test hygiene and require review. No finding is declared resolved. |
| Bandit | **BLOCKED/failed**: Bandit 1.8.6 crashed on Python 3.14 (`ast.Num` removed) across test files; JSON had 4 low-confidence-impact `B101` assert findings in `tests/test_browser_failclosed.py`. That incomplete report is not a clean scan. |
| pip-audit | **BLOCKED/no report**: resolver could not install declared `types-all>=2024.1.0` (index exposed only 1.0.0). Dependency coverage is incomplete. |
| Gitleaks | Job succeeded; SARIF artifact present. No secret finding in the normalized report. |
| Trivy | **BLOCKED/no report**: action reference omitted the tag's leading `v`, so setup could not resolve `0.28.0`; Terraform was not scanned. |
| Git index / npm | Mode audit passed (exact four expected executable paths); npm inventory `NOT_APPLICABLE`, no npm manifests/lockfiles. |
| Consolidated gate | **FAIL**; report completeness `false`, normalized findings `405` (401 CodeQL + 4 Bandit). Missing pip-audit/Trivy reports and scanner job failures remained blockers. |

The follow-up candidate corrects the Trivy action reference, uses Bandit 1.9.4 for Python 3.14 compatibility, and pins third-party GitHub Actions to verified immutable commit SHAs. Gitleaks SARIF messages are forced to a generic redacted description. This only makes subsequent coverage possible; the failed first candidate remains in the audit trail and must not be represented as a clean scan. pip-audit remains blocked until the declared `types-all` requirement can be resolved without excluding it or changing project dependencies outside scope.
