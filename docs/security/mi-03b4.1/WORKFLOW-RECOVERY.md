# MI-03B4.1 — recovered Security workflow, staged inactive

## Result and scope

This package recovers the exact Security workflow source from PR #25 at
`ca77948c0dfc39cd596aa06f929575fa5cf2f088` into
`.github/workflow-staging/security.yml.disabled`. This is the only staged
workflow copy. The staged Git blob is byte-identical to source blob
`22690901449632af3fbcc49defbcf9090b6e9076` (12,089 bytes,
SHA-256 `3d6a0782cb3c9279f9e0499da64b0fed321c8b0f07c2b855f4ed2034abf6e6f9`).
No scanner action, tool pin, producer, reporter policy, baseline or gate logic
is rewritten in this recovery.

The staged workflow is **not registered by GitHub**: it is outside
`.github/workflows/` and its final extension is `.disabled`, not `.yml` or
`.yaml`. Its source still contains `push`, `pull_request`, `workflow_dispatch`
and `workflow_call` triggers and a `security-gate` job. Those triggers and that
gate are deliberately retained byte-for-byte as implementation to recover,
but cannot execute from the staging path. Existing Main-CI has no reference to
the staging path. This is stronger than adding a `disabled` label to an
executable workflow.

`tests/test_security_qa_report.py`, `tests/test_git_mode_audit.py`, and
`scripts/git_mode_audit.py` already exist on Main. The Git Mode source blobs
match PR #25 exactly. The reporter test file differs from the historical
source because B2/B3 adapted its fixtures and added provenance/applicability
contracts; it is retained from Main, not overwritten with the older source.
No historical workflow test is separately copied or represented as a hosted
workflow test.

## Producer contract mapping

Static job IDs and display names below are source declarations, **not**
authenticated run-scoped job IDs. Run-scoped job IDs are not supplied by this
source. It does not resolve workflow jobs by run ID/attempt or construct the
independent B2 expected context.

| Producer | Static job ID / name | Tool or policy source | Artifact identity and declared report files | Result semantics and B2/B3 relationship |
|---|---|---|---|---|
| CodeQL | `codeql` / `CodeQL (Actions + Python)` | `github/codeql-action/init` and `analyze` at `915412ff23e8b7659517e607487dbeae018f2934`; languages `actions, python`, `build-mode: none`, `+security-and-quality` | `security-codeql`; `${{ runner.temp }}/codeql-results.sarif` | `CODEQL_RESULT` is later read from `needs.codeql.result`; SARIF and job result are from this same static producer. Candidate is `${{ github.sha }}` at report time, but runtime checkout `HEAD`, run/attempt, and run-scoped job ID are not compared. No separate GitHub CodeQL check is represented (MI-03G). |
| Bandit and pip-audit | `python-security` / `Bandit and pip-audit` | Python `3.14.10`; `bandit==1.9.4`; `pip-audit==2.9.0` | `security-python`; `bandit.json`, `pip-audit.json`, `scanner-status.json`, `npm-applicability.json`, `git-mode-audit.json` | Valid report plus exit 0 means clean or findings; exit 1 plus findings means findings; other combinations mean execution error. `PYTHON_RESULT` is the enclosing job result. B3 requires separate provenance context not supplied by this workflow. |
| Git Mode audit | Same `python-security` job; script `scripts/git_mode_audit.py` | Existing Main script and tests are byte-identical to PR #25; invocation `python scripts/git_mode_audit.py --output git-mode-audit.json` | Included in `security-python` as `git-mode-audit.json` | Existing producer; no independent job identity. B2/B3 expected-context binding remains unavailable here. |
| npm applicability inventory | Same `python-security` job; step `Record npm applicability` (`if: always()`) | Inventory of `package.json`, npm/yarn/pnpm lockfiles; no npm audit command | Included in `security-python` as `npm-applicability.json` | Historical object is only `status`, `reason`, and `manifests`; it does not meet B3 v1. Non-empty inventory does not prove audit execution. B3 remains `NOT_RUN` and blocking (`npm_audit_not_run_for_applicable_inventory`). Actual v1 producer and audit are B4.4. |
| Gitleaks | `gitleaks` / `Gitleaks secret scan` | `gitleaks/gitleaks-action` at `ff98106e4c7b2bc287b24eaf42907196329070c7` (`v2.3.9`); comments off, summary on | Canonical B1 identity `gitleaks-report` is conditional; this source sets `GITLEAKS_ENABLE_UPLOAD_ARTIFACT: "false"` and uploads no report artifact | `GITLEAKS_RESULT` comes from `needs.gitleaks.result`. Preserve R03’s success/no-report case only for exact successful producer; no artifact is not a scanner execution. |
| Trivy/Terraform | `terraform-security` / `Trivy Terraform misconfiguration scan` | `aquasecurity/trivy-action` at `ed142fd0673e97e23eac54620cfb913e5ce36c25` (`v0.36.0`), Trivy `v0.76.2`, filesystem scan of `terraform`, misconfig only, HIGH/CRITICAL, exit code `0` | `security-terraform`; `terraform/trivy-terraform.json` | `TERRAFORM_RESULT` comes from `needs.terraform-security.result`. The declared report is distinct from the job outcome. |
| Aggregate report | `security-report` / `Consolidate scanner evidence` | `needs: [codeql, python-security, gitleaks, terraform-security]`; reporter is the B3 Main implementation | Downloads to `${{ runner.temp }}/security-artifacts`; writes `${{ runner.temp }}/security-report/`; uploads `ris-security-qa-${{ github.sha }}` | Reads four static `needs.*.result` values and candidate `github.sha`. It passes baseline and owner-approval manifest and has no B3 `--trusted-provenance-context`; therefore it cannot satisfy current B2 completeness/gate requirements. It must remain inactive. |
| Aggregate gate | `security-gate` / `Security baseline gate` | `if: always()`; requires report success, completeness `true`, and gate status `PASS` | No report artifact | Existing source policy is retained but not activated. No baseline/disposition changes are made by this package. |

All action references remain pinned exactly as in the source. Top-level and
job-level permissions are source-preserved: top-level `contents: read`;
CodeQL additionally has `actions: read` and `security-events: write`;
Gitleaks has `pull-requests: read`; report has `actions: read`. This package
adds no permission. B4.2 must decide whether any trusted metadata query needs
an additional permission and request separate authorization before such a
change.

## Artifact, transport and trust boundaries

The four canonical B1 identities remain `security-python`, `security-codeql`,
`gitleaks-report`, and `security-terraform`. The first, second, and fourth are
actual upload names. `gitleaks-report` is not emitted by this source because
Gitleaks artifact upload is explicitly disabled; represent its report as
conditional/no-report under the existing R03 semantics, not as a fabricated
artifact.

The aggregate job uses `actions/download-artifact` v4 with
`merge-multiple: true` and `continue-on-error: true`. Current declared upload
file basenames are unique across the three upload-producing jobs; W07 checks
this. This local declaration check does not prove downloaded archive layout,
artifact membership, run ownership, or byte digests. B4.3 owns isolated
extraction, canonical naming, collision prevention at actual transport,
archive/file digest distinction, and provenance construction. Missing or
renamed artifacts must not be hidden by `continue-on-error`.

The current source provides `github.sha`, static job outcomes, action/step
declarations, artifact names/paths, and runner-local checkout availability.
It does **not** independently validate checkout `HEAD`, expose workflow run
ID/attempt, resolve per-run job IDs, fetch artifact metadata from the platform,
or calculate a digest over each report byte stream. Tool strings and artifact
paths in the workflow are declarations, not authenticated producer evidence.
An artifact’s `provenance.json` must never be its own trust anchor. No token or
API permission is added here.

The staged workflow is the only recovered source representation and does not
silently coexist with a second implementation. A future, separately authorized
B4.5 activation change should move/adapt this staged source into the active
workflow directory only after B4.2–B4.4 contracts pass; it must not maintain a
long-lived second active copy.

## W01–W15 local contract tests

The tests in `tests/test_mi03b4_1_workflow_recovery.py` parse and inspect the
actual staged workflow. They do not execute actions, scanner commands,
workflow triggers, baseline gate, or AWS operations.

| Case | Local assertion |
|---|---|
| W01 | Pinned source and target Git blobs have the expected identity, canonical byte length, and SHA-256; index is unchanged and the worktree is exact or matches only an allowed Git EOL checkout conversion. |
| W02 | Staged workflow parses as YAML and contains the six source jobs. |
| W03 | CodeQL, Python/Bandit/pip-audit, Git Mode, npm inventory, Gitleaks, Trivy, report, and gate source jobs/steps remain represented. |
| W04 | Existing action pins and scanner versions/policy literals are present and source bytes remain unchanged. |
| W05 | Canonical emitted artifact names and declared files are retained; Gitleaks non-upload is explicit. |
| W06 | Static producer results and report paths map to the reporter invocation; missing B3 trusted-context input is explicitly residual. |
| W07 | Actual declared upload file basenames are unique under the configured merge-multiple download. |
| W08 | Static job IDs are not described or used as run-scoped authenticated job IDs. |
| W09 | Staging path/suffix is outside GitHub’s recognized workflow directory and extension. |
| W10 | No active Main workflow references or invokes the staged Security workflow. |
| W11 | Existing workflow permission stanzas are preserved; no permission expansion is introduced. |
| W12 | The staged npm inventory is not an audit, and the B3 applicable-without-audit blocker remains in reporter code. |
| W13 | CodeQL SARIF and `needs.codeql.result` remain distinct inputs; no separate check-run producer is inferred. |
| W14 | Missing B4.2–B4.6 integrations explicitly block operational acceptance. |
| W15 | Baseline/approval/gate source behavior is preserved only as inactive staged content; no policy path is activated. |

## Ordered handover and acceptance limits

* **B4.2 — Trusted Context Provider:** runtime identity and actual checkout
  verification; run/attempt/job resolution; independently acquired trusted
  metadata; least-permission design; separate authorization for any permission
  change; independent expected context.
* **B4.3 — Artifact Transport and Digest Binding:** isolated extraction,
  canonical names/paths, artifact ownership, actual collision prevention,
  archive and per-file digests, and independently constructed provenance.
* **B4.4 — Applicability and npm Audit Producer:** v1 inventory record for
  empty/non-empty cases, actual npm audit input/command/report contract,
  provenance binding, and positive/negative tests. Applicable inventory
  without audit remains `NOT_RUN` and blocking until this package is accepted.
* **B4.5 — End-to-End Workflow Integration:** bind actual producer to reporter,
  supply B2 expected context and B3 inputs, generate the B3 manifest/Markdown,
  and prove failure behavior with synthetic workflow-contract tests. Requires
  separate owner approval for activation; B4.1 grants none.
* **B4.6 — Controlled Hosted Acceptance:** separate owner authorization,
  exact candidate, authenticated hosted evidence, negative hosted tests, cost
  transparency, and explicit operational acceptance.

Trusted hosted context and hosted provenance remain unverified; operational
acceptance is blocked.
`OPERATIONAL_ACCEPTANCE=BLOCKED` until B4.2–B4.6 dependencies and separate
owner acceptance are complete.
MI-03G separately owns any GitHub CodeQL check API/permissions contract. No
package after B4.1 is started automatically.
