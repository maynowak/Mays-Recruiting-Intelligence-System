# MI-03B2 — bounded owner decision request

**Status: OWNER AUTHORIZED; LOCAL IMPLEMENTATION VERIFIED; HOSTED PROVENANCE OPEN.**
The bounded completeness tightening is authorized. Reporter enforcement is
implemented in this isolated B2 worktree and locally tested with synthetic
contexts; this is not evidence of hosted producer authentication or activation.

## Verified starting point

* Isolated B2 worktree base and remote Main: `d2f22244f3d0deb07fc194aa40d7396ee36ae774`.
* Main-CI `50997754611`: PASS/PASS on that exact SHA; audit/report-reference
  and release-contract governance steps passed.
* PR #25 remains OPEN at `ca77948c0dfc39cd596aa06f929575fa5cf2f088`.
* B1 R03 fix and limited-integration evidence are present on Main. R03’s
  reviewer PASS and the B1 T01–T15/residual/handover records are unchanged.

## Existing production path and limitation

`scripts/security_qa_report.py::main` (`746–762`) accepts artifacts, output,
optional baseline/approval, and reads only `CANDIDATE_SHA` from the process
environment. `write_report` (`547–743`) receives that candidate string, reads
scanner-result environment variables, recursively finds scanner files by
filename, computes `reports_complete`, and, when a baseline is supplied,
passes `reports_complete` and scanner failures to `evaluate_gate`
(`152–160`, `590–710`).

The reporter does not independently read the checked-out Git SHA or repository
identity, and it has no workflow-run, attempt, producer-job, or per-artifact
digest contract. Multiple matching files are selected with `next(iter(...))`
in some paths; no duplicate identity or cross-producer ambiguity is rejected.
No field labels existing legacy artifacts as unverified provenance.

The PR #25 source workflow supplies `CANDIDATE_SHA: ${{ github.sha }}` and
scanner job results to the report step. It does not record run ID/attempt/job
identity or artifact digests in a trusted provenance manifest. Producer jobs
upload named artifacts, but the report job downloads them with
`merge-multiple: true`, leaving the reporter no producer-to-file binding.
Source workflow pins identify intended tool/action versions, not independently
verified runtime versions. The workflow is not present/active on Main.

For CodeQL, the source workflow job uploads SARIF as `security-codeql` and the
report step passes `needs.codeql.result` as `CODEQL_RESULT`. They are intended
to come from the same job in that workflow, but their producer/run/attempt
identity is not bound by the reporter. No separate GitHub CodeQL check producer
is defined; do not infer one.

## Why this requires an owner decision

Missing or mismatched provenance must block a report from being treated as
complete. In the existing implementation, completeness is a direct input to
`evaluate_gate`, and the CLI exit code reflects the resulting gate status.
Therefore making mandatory provenance failures block the usable reporter path
necessarily changes report completeness and/or gate blockers/results. A
sidecar “validation” result that does not affect that path would not satisfy
the blocking requirement.

## Minimal proposed contract if authorized

1. Add mandatory provenance validation to the existing `write_report` / CLI
   call path; do not add an optional bypass. A missing provenance object is
   `BLOCKED_MISSING_PROVENANCE`, not legacy PASS.
2. The validator takes a separately obtained trusted context (repository,
   expected candidate, actual checkout, workflow/run/attempt, and producer
   job identity) distinct from artifact-declared metadata. Metadata equality
   alone is not “verified”. Local synthetic context is test-only.
3. Require a unique mapping for every mandatory artifact to the trusted
   producer and candidate; reject stale, foreign, mixed, duplicate, malformed,
   or contradictory mappings. Compute SHA-256 over exact report-file bytes.
   If a downloaded archive digest is also supplied, record and verify it as a
   separate digest over the exact archive bytes; never compare archive and
   extracted-file digests as if interchangeable.
4. Preserve candidate identity as both expected SHA and actual checkout SHA.
   Bind job results (including `CODEQL_RESULT`) and artifacts to the same run
   and attempt. A separate CodeQL check is not equivalent unless its own
   producer and binding are explicitly defined.
5. Preserve the R03 Gitleaks exception only for a trusted successful Gitleaks
   producer with exact run/attempt/candidate binding and genuinely absent
   report. Malformed evidence remains `EVIDENCE_ERROR`; success from another
   producer/run cannot legitimize it.
6. Make provenance failure a named completeness blocker and gate failure in
   the existing reporter path. This is the one required semantic change
   needing owner approval before source implementation.
7. Leave acquisition of trusted hosted producer evidence to B4: define and
   verify actual Actions/run/job/artifact identity and digest source against
   the exact workflow. Do not claim a self-authored sidecar is independent
   attestation.

## Test plan if authorized

P01–P18 should exercise the existing reporter call path with a trusted-context
test seam and synthetic artifacts only: exact candidate; candidate/checkout
mismatch; foreign run; wrong attempt/job/tool; report digest mismatch; missing
metadata/artifact; duplicate/ambiguous mapping; malformed provenance; mixed
CodeQL SARIF/result; separate check not equivalent; exact-producer clean
Gitleaks no-SARIF; malformed and foreign-run Gitleaks; redaction-safe errors;
and legacy evidence explicitly unverified and blocking. The tests must assert
the named provenance state and fail-closed completeness/gate result. They must
not invoke scanners or imply actual hosted provenance.

Until B4 supplies trusted producer evidence, P01–P18 can establish only
validator behavior against synthetic trusted context—not that a real
candidate’s producer provenance was independently verified.

## Owner decision and local execution

Owner authorized mandatory provenance validation in the existing reporter
completeness/gate path. Missing or invalid provenance blocks
`reports_complete` and gate PASS. This work does not activate a workflow or
gate; B4 remains responsible for trusted hosted producer evidence.

* `tests/test_mi03b2_provenance_binding.py`: P01–P18, **18 passed**.
* Reporter regression and B1/R03 characterization: **61 passed, 3 deselected**;
  including the two Git-mode audit regressions, **63 passed, 3 deselected**.
  The three exact historical baseline-dependent tests remain
  `DESELECTED_NOT_PASS`.
* The suite uses synthetic report files and caller-supplied synthetic expected
  contexts; no scanner ran and `independently_authenticated` remains false.
* Trusted hosted context acquisition/integration remains a B4 follow-up.
  CodeQL SARIF and `CODEQL_RESULT` are bound to the existing producer in the
  tested contract; no separate GitHub CodeQL check producer was invented.

No Security workflow, scanner, operational gate, baseline, or finding
disposition was activated. No AWS/Terraform operation, commit, push, PR, or
merge occurred. Stop after local verification; B3 must not start automatically.
Release impact: **NONE**. Extra billing: **NONE**.
