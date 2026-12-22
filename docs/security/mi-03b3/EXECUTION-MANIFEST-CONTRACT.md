# RIS security execution manifest contract — v1

The reporter writes `execution-manifest.json` using the JSON Schema in
`execution-manifest.schema.json`. The same in-memory manifest is embedded in
`summary.json`; `summary.md` is rendered from that evaluated summary and
manifest. No second finding normalization, baseline comparison, or gate
evaluation occurs.

## Fields

* `execution_identity`: repository/candidate/actual checkout and workflow
  identity when available; absent values are `null`. `trust_status` separates
  synthetic, caller-context, authenticated, and unverified evidence. This
  implementation never infers authentication from matching metadata.
* `scanner_inventory`: the existing reporter's required CodeQL, Bandit,
  pip-audit, Gitleaks, and Trivy inputs. Job outcome, scanner outcome, report
  evidence, command exit code and finding count remain distinct. An unavailable
  count is `null`, not zero. Gitleaks zero without a report is labeled with the
  existing R03 success/no-report exception.
* `applicability_evaluation`: the existing npm manifest-inventory decision.
  `scanner_execution` is always `NOT_RUN`: this repository has no npm audit
  producer, and inventory is not represented as a completed vulnerability
  scan.
* `artifact_evidence`: per-file presence, format, parse state, producer and
  tool identity when supplied by expected context, SHA-256 over report-file
  bytes, and per-file provenance validation. Archive digests are explicitly
  `NOT_PROVIDED`; they are not substituted for file digests.
* `security_evaluation`: reporter finding state, existing completeness,
  final completeness, baseline/disposition evaluation state, aggregate gate
  state, and the gate's existing blocking reason codes.
* `diagnostics`: stable reason codes, fixed redaction-safe descriptions, and
  relative original-evidence references. Raw rationale text and parser
  exception messages are not emitted.

## Applicability rules

Only the existing npm manifest inventory is modeled:

* `npm-manifest-inventory-present-v1` requires a non-empty, unique,
  safe-relative `manifests` list and matching count/path evidence. It means
  `APPLICABLE`; it does **not** mean npm audit ran. The compatibility summary
  field `npm_applicability: SCANNED` is retained for existing consumers, while
  v1 manifest and Markdown explicitly say execution was `NOT_RUN`. Since no
  npm audit producer exists, applicable inventory has
  `completeness_satisfied: false` and blocks report completeness.
* `npm-manifest-inventory-empty-v1` is the only allowed `NOT_APPLICABLE` rule.
  It requires an empty manifest inventory, exact count/path evidence, reason
  code `NO_SUPPORTED_NPM_MANIFESTS`, its canonical explanatory rationale, a
  successful Python-security producer job, and valid B2 provenance binding.

Unknown rules, missing/empty/altered rationale, mismatched evidence, failed
producer jobs, and invalid provenance block completeness. A valid applicability
record cannot repair any other missing/invalid scanner report or provenance
failure. The producer currently observed in PR #25 emits only the older
manifest list; B4 must update and authenticate the hosted producer contract
before hosted use.

## Trust and archive boundary

`provenance.json` is self-declared artifact metadata. The reporter validates it
against the separately supplied expected context and actual file bytes, but a
synthetic or caller-supplied context is not itself authenticated. Hosted
workflow/run/attempt/job acquisition remains B4-owned. Archive digest and
archive membership are `NOT_PROVIDED` unless a future authorized producer
contract supplies them.

## Example

The checked-in schema is normative. This abbreviated synthetic example shows
the distinction between applicability and execution; omitted values remain
`null`/`UNKNOWN`, not inferred:

```json
{
  "schema_version": 1,
  "manifest_type": "ris.security.execution",
  "execution_identity": {
    "repository": "github.com/example/ris",
    "candidate_sha": "0123456789abcdef0123456789abcdef01234567",
    "checkout_sha": "0123456789abcdef0123456789abcdef01234567",
    "workflow_identity": null,
    "workflow_run_id": null,
    "run_attempt": null,
    "evidence_mode": "synthetic_test_context",
    "trust_status": "SYNTHETIC_UNAUTHENTICATED",
    "provenance_validation_status": "VALIDATED_SYNTHETIC_CONTEXT"
  },
  "applicability_evaluation": {
    "valid": true,
    "completeness_satisfied": true,
    "completeness_blockers": [],
    "status": "NOT_APPLICABLE",
    "rule_id": "npm-manifest-inventory-empty-v1",
    "reason_code": "NO_SUPPORTED_NPM_MANIFESTS",
    "rationale": "No supported npm manifest files were inventoried.",
    "manifest_count": 0,
    "manifest_paths": [],
    "scanner_execution": "NOT_RUN",
    "execution_note": "No npm audit command or producer is implemented.",
    "errors": []
  }
}
```

The example is illustrative only; its identity values are not real hosted
evidence.
