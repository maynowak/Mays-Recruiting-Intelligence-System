# RIS-GH-SECURITY-ORCHESTRATOR-01 — Security QA report

**Status:** `PARTIAL — two exact-candidate scans failed closed; targeted fixes pending re-scan`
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

**CodeQL coverage/filter review is separate from fixture review:** GitHub reports default setup `not-configured` (language metadata `actions`, `python`); no tracked `.github/codeql` configuration or `paths-ignore` was found. The candidate workflow analyzes **Actions and Python** with `+security-and-quality` and defines no source-path exclusions. CodeQL is static and does not execute tests, so runtime fixtures cannot make it pass. Actual findings are recorded below; they are not zero.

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

The follow-up candidate corrects the Trivy action reference, uses Bandit 1.9.4 for Python 3.14 compatibility, and pins third-party GitHub Actions to verified immutable commit SHAs. Gitleaks SARIF messages are forced to a generic redacted description. This only makes subsequent coverage possible; the failed first candidate remains in the audit trail and must not be represented as a clean scan. The optional `types-all>=2024.1.0` declaration was later found impossible (PyPI has only release 1.0.0) and is removed in the current follow-up; a fresh pip-audit report is still required.

### Second candidate scan — commit `70707f59e2b48e5ee6e41c6972838e38b9a89f78`

Run `46189757447` failed closed: https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46189757447

| Scanner/check | Observed result |
|---|---|
| CodeQL Actions + Python | Succeeded; **400 findings**, including two clear-text-sensitive-logging findings in `agents/ecosystem/health_plane.py` and the local `lambda/handler.py` smoke output, plus unpinned Terraform actions in two workflows. The current worktree removes the logged health reason and handler response and pins those Terraform actions; these are not yet scanned. |
| Bandit | **Failed with 2,111 findings**: 1,923 B101 assertions (predominantly tests), plus 188 further findings. Relevant non-test items include B310 URL-open checks in `agents/ats_agent/agent.py` and `agents/orders/real.py`; HIGH B103 findings are in test permission-mode fixtures. Full report remains required; no test-path exclusion or finding suppression is applied. |
| pip-audit | **BLOCKED/no report**: `types-all>=2024.1.0` cannot be resolved from the configured package index (only `1.0.0` offered). |
| Gitleaks | Succeeded; report present. |
| Trivy | Ran using its default Trivy **v0.70.0** (the action's input key is `version`, absent from this run); **13 HIGH Terraform findings**, including customer-managed-key expectations for S3/SQS/CloudTrail and WAF on the public distribution. No IaC/AWS changes are authorized as a scanner workaround. Current worktree explicitly supplies `version: v0.76.2` for the next scan; this needs verification from the resulting log. |
| Consolidated gate | **FAIL**, report completeness `false`, **2,524 normalized findings**: Bandit 2,111, CodeQL 400, Trivy 13. Bandit and Trivy failed on findings; pip-audit report missing. |

The Trivy findings describe security posture and require architecture/ownership review before changing Terraform. They are recorded, not dismissed or fixed by weakening scanner severity. Bandit assertions remain visible rather than being hidden through path exclusions.

### Third candidate scan — commit `ad343b1c4e4fce36276ad6c436fae682c2c572ef`

Run `46190320123` failed closed: https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46190320123. CodeQL (Actions + Python) and Gitleaks jobs succeeded; Bandit and Trivy ran and failed on findings. Trivy's log confirms binary `v0.76.2` and 12 detected Terraform files. The consolidated report has **2,521 findings**: Bandit 2,112; CodeQL 396; Trivy 13. `pip-audit` has no report, therefore dependency coverage is `BLOCKED`; report completeness is false. CodeQL's clear-text logging and unpinned Terraform-action findings from the prior candidate no longer appear in this report; this is candidate-specific scan evidence. Trivy HIGH findings remain. Report artifact: `ris-security-qa-ad343b1c4e4fce36276ad6c436fae682c2c572ef`.

Run `46190877799` on exact candidate `8977fbb7a8676c81a74fb09f46f96ca5491526ca` includes `security-python/pip-audit.json` and `scanner-status.json`: pip-audit exit 0, **53 resolved dependencies, zero advisories**. Dependency scanner execution/report coverage is now evidenced for that SHA. The consolidated `scan_coverage.pip-audit` field says `failure:REPORT_FOUND` because it inherits the combined Bandit + pip-audit job result; the separate scanner status proves pip-audit itself succeeded. Do not treat the combined job or security gate as passing: Bandit findings and 13 Trivy findings remain, CodeQL/Gitleaks succeeded, and the overall gate failed. The invalid optional `types-all>=2024.1.0` cause was removed without replacing it with an exclusion.

### Exact checkpoint scan — `7538f25ebd3547ff4e47f33762ee76b1d83a6e93`

Run `46191234307` scanned the exact checkpoint SHA. All report artifacts are present (`reports_complete: true`); the overall gate failed closed. Absolute inventory: **2,520 alerts** = Bandit 2,112 (2 HIGH, 11 MEDIUM, 2,099 LOW), CodeQL 395 WARNING, Trivy 13 HIGH. Gitleaks succeeded; pip-audit succeeded independently (`pip_audit_exit: 0`, 53 dependencies, 0 advisories); Bandit and Trivy failed on findings. The report currently attributes the combined Python job failure to both Bandit and pip-audit (`failure:REPORT_FOUND`); a follow-up changes the normalizer to use per-scanner exit codes, and must be verified on a subsequent exact candidate.

CodeQL coverage configured at this checkpoint: GitHub Actions + Python, `build-mode: none`, `+security-and-quality`; Python SARIF has 395 results across 17 query IDs, Actions SARIF has zero results. This does not cover Terraform/JavaScript; Terraform is separately scanned by Trivy. Rule-level counts are in the machine report. The 2,520 alert rows represent 2,489 distinct file/line locations and 2,518 scanner/rule/location tuples; overlap/repeated alerts must not be called unique vulnerabilities. There are 34 scanner/rule groups (13 Bandit, 17 CodeQL, 4 Trivy), a useful grouping baseline rather than a count of confirmed root causes. Trivy’s 13 findings remain the same reported Terraform controls: six S3 CMK, five SQS CMK, one CloudTrail CMK, one WAF association. They are RIS-owned configuration paths; no finding in this scan is attributed to the generated Mays-Orders module or to a provider-owned implementation.

Detailed rule, severity, code-context, duplicate, root-cause and confidence triage is recorded in `docs/security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md`.

The runtime `B310` URL-open root cause has a targeted code fix in the next candidate: ATS and Orders base URLs require HTTP(S) with a valid host and reject embedded userinfo/query/fragment values; the stdlib fallback uses an explicit HTTP/HTTPS-only opener and rejects other schemes at the request boundary. Focused regression suite: 66 passed; the two remaining loopback test uses were then changed to direct `http.client.HTTPConnection` on fixed loopback plus request path. `tests/test_partner_addition_demo.py`: 15 passed, 4 subtests passed. Run `46193268418` on `c668aa2` confirms **zero B310 findings**.

### Consolidated remediation candidate — `92f2bbdbb104a043c4bebd2c20ea31cba56006ea`

Run [46192449581](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46192449581) scanned all mandatory scanners at this one exact SHA; reports are complete, overall gate failed. Inventory: **2,521 alerts** (Bandit 2,113: HIGH 2, MEDIUM 9, LOW 2,102; CodeQL 395 WARNING; Trivy 13 HIGH). Coverage: CodeQL, Gitleaks, and pip-audit succeeded; Bandit and Trivy ran and failed on findings. pip-audit: exit 0, 53 dependencies, 0 advisories. CodeQL remains Python 395/17 query IDs, Actions 0. The two runtime Bandit B310 alerts disappeared; only two loopback test-harness B310 alerts remain. Absolute count is one higher than `7538f25` despite two runtime B310 removals because the new security regression tests add Bandit assertions; alert counts are not unique vulnerabilities. Trivy's 13 Terraform alerts are unchanged. No Trivy/provider/pin or AWS changes were made. The report normalizer now records independent Bandit/pip-audit exit codes; this run verifies `bandit=failure:REPORT_FOUND` and `pip-audit=success:REPORT_FOUND`.

Addition bootstrap remains `BLOCKED` under the existing test/evidence contract: the original complete test set cannot simultaneously depend on final evidence and be the prerequisite for producing that same evidence. No test selection, provisional/fake evidence, or runtime authorization bypass was introduced. The contract needs an explicit approved redesign before work can proceed safely.

The architecture review confirms the blocker is not solved by splitting “build proof” from final evidence alone. `generate_privacy_evidence` runs the manifest-selected tests before issuing the report/evidence; `load_local_privacy_material` verifies those hashes; capability eligibility and Addition registration require verified `tests_passed` evidence. The original worker/order tests execute Addition through that runtime gate. Build proof can establish artifact identity but cannot authorize those executions under the requirement that it remain non-authorizing. The cross-repository handoff suite also requires job-scoped `MO_ORDERS_SRC`; an unset value would skip integration coverage. Full original tests, post-check final evidence, and unchanged fail-closed runtime semantics cannot all bootstrap from no valid evidence. No safe first-run implementation exists without an approved change to a legitimate contract boundary or an independent trusted runtime attestation. No bypass, synthetic evidence, filter, or premature final evidence was introduced.

### Loopback test fix candidate — `c668aa26f4f8df5ccc1fddb00b3afc99ab81d257`

Run [46193268418](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46193268418) scanned the exact commit, with all reports present. Inventory **2,519 alerts**: Bandit 2,111 (2 HIGH, 7 MEDIUM, 2,102 LOW), CodeQL 395 WARNING, Trivy 13 HIGH. CodeQL, Gitleaks, and pip-audit succeeded; Bandit and Trivy ran and failed on findings. pip-audit: 53 dependencies, 0 advisories. Crucially, Bandit **B310 is now zero** (down from two loopback-only hits); no test exclusions or suppressions were used. CodeQL remains Actions + Python (395 Python results, 17 query IDs, zero Actions results); Trivy remains the 13 Terraform controls. The absolute reduction from 2,521 to 2,519 is exactly the two B310 alerts removed; no other finding group changed.

### Final documented candidate — `1fb69e4a1ad580abbb94d221b4d304cbcae5eaab`

Run [46193530565](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46193530565) scanned all mandatory scanners at this exact SHA; reports are complete and the security gate failed closed. Inventory is **2,519 alerts**: Bandit 2,111 (2 HIGH, 7 MEDIUM, 2,102 LOW), CodeQL 395 WARNING, Trivy 13 HIGH. CodeQL/Gitleaks/pip-audit succeeded; Bandit/Trivy failed on reported findings. Independent exit codes are Bandit 1 and pip-audit 0; pip-audit covered 53 resolved dependencies with zero advisories. B310 remains zero. Trivy is unchanged (6 S3 CMK, 5 SQS CMK, 1 CloudTrail CMK, 1 WAF); CodeQL is unchanged (Python 395/17 query IDs, Actions zero). No scanner coverage is missing. This is complete scan evidence, not security acceptance: Addition bootstrap and CMK/WAF approvals remain blockers.

## Evidence bootstrap — Addition only

**Status: `BLOCKED`; no provisional or final evidence was issued.** On the clean pushed candidate `70707f59e2b48e5ee6e41c6972838e38b9a89f78`, the unfiltered Addition selection ran **34 tests: 32 passed, 2 failed**. Both failures are the original runtime-success assertions in `tests/test_addition_agent.py` (lines 152–173); `register_addition_agent` calls `load_local_privacy_material`, and the current candidate has no valid final package evidence. The stale historical `-k not ...` record is not used. The failures are preserved as blockers, not excluded or substituted with fake package evidence.

The independent deterministic artifact build did succeed: `terraform/lambda.zip`, 118 entries, SHA-256 `ed4c1f84289322f13046565abd9a0871c599b561f3af74620819adf361d776b1`; required Addition/privacy runtime modules were present. This is artifact validation only, **not** a provisional runtime credential or privacy evidence.

The phase review found a real cycle in the current contract: these two mandatory integration assertions require successful package runtime eligibility, while eligibility intentionally requires final evidence; final evidence generation in turn requires all declared tests to pass. Emitting provisional evidence that runtime accepts, injecting synthetic package evidence, bypassing the loader, or filtering either test would violate the explicit constraints. Therefore the preliminary proof and final-evidence phases were not implemented by weakening the gate. A safe recovery requires an approved test-contract redesign that distinguishes pre-evidence fail-closed/contract tests from package activation acceptance while preserving the latter as a mandatory check; until then do not issue evidence for Addition or any of the other ten capabilities.
