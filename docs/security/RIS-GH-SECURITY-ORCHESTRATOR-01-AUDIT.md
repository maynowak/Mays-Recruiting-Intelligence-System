# RIS Security QA audit log

| Date (UTC) | Candidate / baseline | Event | Outcome |
|---|---|---|---|
| 2026-11-28 | `63df15de97cd2a7720f3c802ad3b8c49c80099e1` | Read-only GitHub security settings and alert baseline; existing workflow/dependency inventory | Dependabot alerts 0; secret alerts 0; CodeQL API `404 no analysis`; no settings changed. |
| 2026-11-28 | Baseline `63df15d` | RIS source/config review map and scanner workflow preparation | Partial. Local scanner binaries unavailable; no scan result inferred. |
| 2026-11-28 | Tracked evidence at `63df15d`; corrected manifest at `71a2a85` | Test-selection audit | Historical Addition evidence used `-k not ...` and recorded 2 deselected tests as non-skipped. Current manifest removed the filter; both original tests now fail openly. Stale historical evidence remains invalid and must not authorize execution. |
| 2026-11-28 | Security candidate (uncommitted) | Negative test-selection guard | Added validation to reject negative/boolean pytest selectors and report deselection counts; focused tests pending. |
| 2026-11-28 | Git index at security candidate | Tracked mode audit | Found `source/outputs/test.txt` committed `100755`; corrected index to `100644` without changing content. `core.filemode=false` in this Windows checkout; Linux CI index audit added. |
| 2026-11-28 | GitHub CodeQL baseline | Query/source-filter review | Default setup `not-configured`; no existing code-scanning alerts or tracked CodeQL path-exclusion config. Candidate workflow includes Python `security-and-quality` without path exclusions; results pending execution. Fixture-test findings are tracked separately from static CodeQL coverage. |
| 2026-11-28 | Unified QA result parser | XPASS false-green review | Confirmed non-strict pytest XPASS can return exit code 0, while the runner previously used exit code alone for PASS. Candidate now fails on any parsed XPASS; regression test passes. In-memory privacy evidence fixtures remain unit-level only and are not accepted as package-bound evidence. |
| 2026-11-28 | Security workflow candidate | Coverage and report-integrity review | CodeQL scope expanded to Actions + Python, no source path excludes; Bandit emits unthresholded JSON; reporter requires CodeQL/Bandit/pip-audit/Trivy evidence, npm inventory and Git-index audit. Reusable workflow permissions are explicit; actions use major/minor version tags (not immutable SHAs). First remote candidate scan is pending. |

Append one row per exact committed candidate and scanner run. Include blocked/skipped scanners and finding counts; never record an unavailable alert endpoint as zero findings.
