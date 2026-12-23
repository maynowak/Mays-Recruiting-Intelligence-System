# MI-03B3 handover to B4 — trusted workflow producer contract

## Status boundary

B3 locally validates the reporter's deterministic manifest and the exact
applicability contract below. The reporter still receives `provenance.json` as
an artifact sidecar plus a separate expected context; matching them does not
authenticate a caller. No Security workflow was enabled and no scanner ran.
B4 owns production acquisition and authentication of producer context.

The normative manifest contract is
`docs/security/mi-03b3/execution-manifest.schema.json`, documented in
`EXECUTION-MANIFEST-CONTRACT.md`.

## Expected trusted context

Before the report job evaluates artifacts, B4 must provide expected context
independently of downloaded artifact metadata. The provider must bind:

* canonical repository identity;
* requested candidate SHA and actual checked-out `HEAD` SHA;
* workflow identity/ref, run ID and run attempt;
* each producer's actual run-scoped job identity and result;
* artifact identity/name, exact file paths, producer job, scanner/tool identity,
  presence, report-file digest and digest scope.

Use the run ID plus attempt when resolving producer jobs. A static workflow
job name alone is not a unique run-scoped job identity. Fail closed if the API
or provider cannot establish the exact job. The checkout SHA must come from
the actual checked-out workspace and be compared with the candidate; a
workflow input or artifact declaration alone is not checkout evidence.

The `provenance.json` artifact is self-declared data and must never be its own
trust anchor. The trusted context must be constructed from workflow/runtime
values and independently obtained producer results. Do not copy the sidecar
and then pass it back as expected context.

## Artifact and digest contract

Keep stable canonical artifact identities from the existing B1 source matrix:
`security-python`, `security-codeql`, `gitleaks-report`, and
`security-terraform`. Preserve the exact report-file paths and the existing
Python status/mode/applicability files; do not rely on `merge-multiple` to
silently overwrite same-named files. Before activation, compare actual
upload/download names and paths to the manifest's `report_file_identity`.

For each extracted report file, record SHA-256 over the exact bytes consumed by
the reporter (`digest_scope=report_file_bytes`). If the workflow also records
the uploaded artifact archive digest, retain it as a separate field and
never substitute it for the extracted file digest. If unavailable, emit
`NOT_PROVIDED`, not a fabricated hash. Missing artifacts and malformed reports
remain distinct.

The CodeQL SARIF and `CODEQL_RESULT` must bind to the same CodeQL workflow job
and attempt. Do not synthesize a separate GitHub CodeQL check. Its producer,
API and permissions remain MI-03G.

## Applicability producer contract

The current observed producer inventories npm manifests in the
`python-security` job and does not run npm audit. The old manifest-list-only
record cannot satisfy the v1 reporter contract.

To emit v1 applicability evidence, the producer must write
`npm-applicability.json` with:

* `schema_version: 1`;
* deterministic unique safe-relative `manifests` paths;
* an `applicability` object whose `status`, `rule_id`, `reason_code`,
  canonical `rationale`, and `evidence.manifest_count` /
  `evidence.manifest_paths` agree exactly;
* producer identity and report-file bytes/digest in the separate provenance
  contract.

Only these existing inventory outcomes are accepted:

* Empty inventory: rule `npm-manifest-inventory-empty-v1`, status
  `NOT_APPLICABLE`, reason `NO_SUPPORTED_NPM_MANIFESTS`, count zero and empty
  paths. The `python-security` producer job must succeed and the artifact must
  pass provenance validation.
* Non-empty inventory: rule `npm-manifest-inventory-present-v1`, status
  `APPLICABLE`, positive count and matching paths. This does **not** mean an
  npm audit ran. Until an actual audit producer exists under separately
  authorized scope, reporter completeness is blocked with
  `npm_audit_not_run_for_applicable_inventory`.

Free text without the known rule, reason code and matching inventory is not
evidence. A failed producer job cannot be neutralized by either status.

## Negative workflow acceptance tests required before hosted use

At minimum, test against the actual workflow producer/job outputs:

1. candidate/actual checkout mismatch;
2. run ID, attempt or producer job from another run;
3. missing/duplicate/renamed/overwritten artifact;
4. archive digest confused with report-file digest;
5. modified report bytes after provenance generation;
6. malformed report and failed producer despite valid-looking sidecar;
7. absent, empty, unknown or mismatched applicability reason/rule/evidence;
8. non-empty npm inventory with no audit producer remains incomplete;
9. Gitleaks successful no-SARIF accepted only for its exact successful
   producer; malformed or failed evidence blocks;
10. CodeQL SARIF/result share the same source/run/job; no separate check is
    assumed.

## Activation and acceptance limits

B4 must independently review the provider trust boundary, exact producer
names/pins, artifact lifecycle and run-scoped IDs, then run its workflow
contract tests. Do not activate Security CI or the gate as part of B3. Hosted
provenance remains unverified until B4 demonstrates those bindings from actual
hosted producer evidence. Full Security-CI acceptance remains separate; no
AWS/Terraform, baseline, disposition, suppression or risk-acceptance change is
authorized by this handover.

## B4.2 local implementation update

The local provider and exact endpoint contract are documented in
`docs/security/mi-03b4.2/TRUSTED-CONTEXT-PROVIDER.md`. It validates actual
checkout `HEAD`, runtime identity and a separately fetched exact run attempt,
then paginates that attempt's jobs. It retains B2's context field names and
producer record shape. The provider has no artifact records until B4.3 binds
run artifacts to individual jobs, extracted file paths and report-file bytes.

Important limitation: the GitHub Jobs endpoint returns numeric run-scoped job
IDs and display names, but does not return the static YAML `jobs.<id>` key.
B4.2 therefore requires a unique exact display-name match and marks its
mapping basis as non-authenticated. B4.5 must bind that exact mapping to the
workflow source and negative-test renamed/duplicate names. Do not describe the
static-id mapping itself as platform authenticated.

Local TC01–TC30 pass only against synthetic API responses. The code does not
perform authenticated hosted API calls, and its context explicitly says
`hosted_authentication=NOT_CLAIMED`. B4.3 artifact/job ownership plus separate
archive and report-file digest validation, B4.4 npm audit, B4.5 integration,
and B4.6 hosted acceptance remain open. No Security workflow activation or
permission change is authorized by this handover.
