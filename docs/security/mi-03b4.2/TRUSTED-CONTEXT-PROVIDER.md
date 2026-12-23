# MI-03B4.2 — Trusted Context Provider (local contract)

## Result boundary

`scripts/trusted_context_provider.py` builds a separately sourced context from
three classes of inputs: platform runtime variables (A), the actual Git
checkout (B), and read-only GitHub Actions REST run/job metadata (C). Workflow
and tool declarations (D) provide the exact expected workflow path and static
producer/display-name mapping. Artifact-sidecar statements (E) are never read
by the provider. Tests use synthetic responses (F).

The provider does **not** make a hosted-authentication claim. In particular,
`context_kind=trusted_provider` is only the B2 caller contract label;
`hosted_authentication=NOT_CLAIMED` and
`independently_authenticated=false` remain explicit. B2's reporter compares
this context with `provenance.json` and file bytes but intentionally labels the
result as caller-context validation, not authentication.

## Runtime and checkout identity

Required runtime values: canonical `GITHUB_REPOSITORY`, `GITHUB_SHA`,
`GITHUB_WORKFLOW_REF`, `GITHUB_RUN_ID`, `GITHUB_RUN_ATTEMPT`, and
`GITHUB_EVENT_NAME`. Candidate SHA means runtime `GITHUB_SHA`; checked source
SHA means actual local Git `HEAD`; they must match. In a pull request,
`pull_request.head.sha` from the platform event payload is recorded separately
as `event_source_sha` and is not substituted for `GITHUB_SHA` or checkout
`HEAD`. The run API's `head_sha` is separately compared to candidate SHA.

The checkout's actual top-level directory, `HEAD`, and `origin` repository
identity are read by Git. Detached HEAD is accepted if it is the exact
candidate. A missing, nested/wrong-root, foreign-remote, invalid, or mismatched
checkout fails closed. No Git mutation or checkout is attempted. The staged
workflow itself is not a valid runtime workflow identity: the expected
production path is fixed to `.github/workflows/security.yml`; this provider
does not activate or move the staged file.

`GITHUB_WORKFLOW_SHA`, when supplied by runtime, is preserved as the workflow
source revision. API `referenced_workflows` entries are retained separately:
they describe referenced workflows and are not silently conflated with the
current workflow's source revision. Missing revision remains null.

## Run/attempt and producer resolution

The adapter reads only:

* `GET /repos/{owner}/{repo}/actions/runs/{run_id}/attempts/{attempt}`
* `GET /repos/{owner}/{repo}/actions/runs/{run_id}/attempts/{attempt}/jobs`

Each job must match numeric run ID, exact attempt, and run candidate SHA. The
adapter paginates with `per_page=100`, requires a stable `total_count`, and
fails if it cannot retrieve the complete bounded result set. A rerun's other
attempt is never queried or merged. The four exact source-declared display
names map to static IDs `codeql`, `python-security`, `gitleaks`, and
`terraform-security`; each must match exactly once. Numeric run-scoped job ID,
display name, and static YAML job ID are recorded separately. Duplicate names,
missing jobs, malformed metadata, identity mismatch, and incomplete status
block context completeness. A non-success conclusion is retained and is never
promoted to success.

GitHub's Jobs response documents numeric `id`, `run_id`, `run_attempt`,
`head_sha`, `name`, `status`, and `conclusion`; it does **not** expose the
static YAML `jobs.<id>` key in this endpoint. Therefore exact unique display
name mapping is a contract-dependent association, not proof that GitHub
authenticated a static YAML job ID. Before hosted use, B4.5 must bind this
mapping to the exact workflow revision and negative-test renamed/duplicate
names. No loose name heuristic is used.

Static scanner mapping remains: CodeQL→`codeql`; Bandit, pip-audit, Git Mode,
and npm inventory→one `python-security` producer; Gitleaks→`gitleaks`;
Trivy→`terraform-security`. This does not imply npm audit ran or that Gitleaks
emitted an artifact. No separate CodeQL check is synthesized (MI-03G).

## B2/B3 compatibility and B4.3 boundary

The returned object retains B2's existing identity keys and `producer_jobs`
shape (`job_id`, `result`) for `scripts/security_qa_report.py`. `artifacts` is
deliberately empty and context completeness is
`INCOMPLETE_B4_3_ARTIFACT_BINDING_REQUIRED`. B4.3 must supply independent
platform artifact identity/ownership, canonical paths, exact report-file
SHA-256 and separately scoped archive digest information before this can
validate the B2 manifest. A workflow run containing an artifact alone does
not prove which producer job emitted it. `provenance.json` cannot fill this
gap or serve as its own trust anchor.

Current GitHub Actions artifact APIs can describe run-scoped artifacts and
their names, IDs, sizes, expiry, and archive digest where available. Those
fields establish run membership, not job-to-artifact ownership or
report-file-byte digest. The provider does not call artifact endpoints and
does not fabricate unavailable digests. B4.3 owns artifact download,
isolation, collision handling, archive/file digest distinction, and producer
binding.

## API safety and permissions

The standard-library adapter uses only HTTPS to the fixed `api.github.com`
host; path components are validated, all requests are GET, redirects are
rejected, response bodies and pagination are bounded, timeouts are five
seconds, and retries are at most two with bounded backoff. It never follows
URLs from artifact metadata. Error outputs are fixed reason codes and do not
include URL, response body, token, or exception text. The token exists only in
adapter memory and is never serialized.

| Endpoint | Method | Read requirement | Existing staged permission |
|---|---|---|---|
| Get workflow run attempt | GET | repository read; Actions metadata read | `actions: read` on `security-report` |
| List jobs for workflow run attempt | GET | repository read; Actions metadata read | `actions: read` on `security-report` |

The existing `security-report` `actions: read` permission is sufficient in the
documented GitHub Actions token model for these read endpoints. No new
permission, PAT, GitHub App, secret, token, workflow registration, or credential
was created or changed. This task made no live authenticated API call. If
actual target-repository authorization differs, stop and request a separate
owner decision naming the exact endpoint and minimal permission; do not broaden
permissions here. Existing CodeQL `security-events: write` and Gitleaks
`pull-requests: read` source declarations remain unchanged.

## API contract and limits

References (GitHub REST API, accessed 2026-12-23):

* [Get a workflow run attempt](https://docs.github.com/en/rest/actions/workflow-runs#get-a-workflow-run-attempt)
* [List jobs for a workflow run attempt](https://docs.github.com/en/rest/actions/workflow-jobs#list-jobs-for-a-workflow-run-attempt)
* [Artifacts REST API](https://docs.github.com/en/rest/actions/artifacts)

The documented attempt route is used directly, rather than filtering all-run
jobs by a caller-provided attempt. The jobs endpoint is paginated and its
response includes each run-scoped numeric job ID and conclusion. This is not a
cryptographic attestation of the caller or artifacts. The provider's
`workflow_identity` comes from platform runtime `GITHUB_WORKFLOW_REF`, checked
against the expected repo/path; the API attempt `path` is checked independently.

Stable error codes include `authentication_failure`, `permission_denied`,
`rate_limited`, `api_timeout_or_network_error`, `missing_run_or_attempt`,
`missing_producer_job:<id>`, `ambiguous_producer_job:<id>`,
`producer_identity_mismatch:<id>`, `run_identity_mismatch`,
`workflow_identity_mismatch`, `invalid_response`, and
`incomplete_metadata`.

## QA record

`tests/test_mi03b4_2_trusted_context_provider.py` exercises TC01–TC30 against
actual provider functions using temporary Git repositories and synthetic API
responses only. No scanner, hosted workflow, authenticated API request, AWS,
or Terraform command was run. See `LOCAL-VERIFICATION.md` for exact results,
retained evidence and residual maturity state.
