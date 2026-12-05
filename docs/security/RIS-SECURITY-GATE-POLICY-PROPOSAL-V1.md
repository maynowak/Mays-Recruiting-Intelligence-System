# RIS security findings gate policy — proposal v1

**Status: Enforced by CI (technical activation); Security PASS is separate.**
The workflow evaluates the baseline and fails closed on incomplete evidence,
unapproved classifications, new/changed findings, expired decisions, or open
HIGH/CRITICAL findings. A failed gate is expected while these blockers remain.

## Baseline and identity

`RIS-SECURITY-FINDINGS-BASELINE-V1.json` is the proposed, versioned baseline
for source `0e8d2262bb1e637da1ab9617b41796c3dffb299e`, Security QA run
`47414424714`. It retains all 2,684 normalized findings and references the
original scanner artifacts. Gitleaks values are never stored. Each item has a
stable ID, scanner/rule, code area, cause group, severity, location for
navigation, disposition, and evidence references. IDs omit source line numbers;
CodeQL uses its SARIF partial fingerprint and other scanners use rule/path/cause
anchors. Repeated indistinguishable hits retain a countable occurrence suffix.

Baseline dispositions do not suppress scanners or erase raw findings. Entries
without adequate evidence remain `OPEN`. The initial baseline only reuses
supported test evidence: Bandit B101 under `tests/`, plus Bandit B103 and
CodeQL overly-permissive-file permission-negative fixtures in
`tests/test_ris_admin_credentials.py`, are
`EXPECTED_TEST_BEHAVIOR`. All other entries, including every Gitleaks item and
all eight Trivy HIGH findings, remain `OPEN`. This does not constitute
credential or residual-risk acceptance.

## Proposed blocking behavior

1. Missing, malformed, incomplete, or source-mismatched scanner evidence blocks
   the run. Preserve full raw scanner artifacts and redacted consolidated
   output.
2. Block every new finding and every existing finding whose rule/severity or
   security-relevant fingerprint worsens. Block unresolved relevant HIGH and
   CRITICAL findings. Dependency advisories, secret detections, and
   infrastructure misconfigurations are evaluated in their own scanner
   namespaces, not discounted by low-severity counts from another scanner.
3. An unchanged finding may cease to be an *unreviewed blocker* only when its
   stable ID matches a valid, unexpired, evidence-backed baseline decision.
   `OPEN` and `BACKLOG` remain visible; unresolved HIGH/CRITICAL entries block.
   A `BACKLOG` item with `UNKNOWN` severity also blocks until its severity is
   established; unknown severity must not be used to bypass review.
   `FIXED` requires a fresh scan proving absence. `FALSE_POSITIVE` and
   `EXPECTED_TEST_BEHAVIOR` require specific reproducible evidence and reviewer
   identity. No bulk rule-level exception is permitted.
4. `ACCEPTED_RISK` requires the accountable owner, rationale, concrete scope,
   approval reference, compensating controls, decision date and expiry. It
   cannot cover a changed fingerprint, newly exposed component, severity
   increase, or changed data/credential context without re-review.
5. Re-review on a new finding ID, rule or severity change, changed fingerprint,
   material code/resource/data-flow change, changed scanner coverage, expired
   decision, or new evidence contradicting the decision. Expired decisions
   revert to `OPEN` and block when relevant HIGH/CRITICAL.
6. Gitleaks rows stay individual and `OPEN` until issuer status or direct
   fixture-rejection evidence is attached. Never accept unresolved secret
   findings wholesale or retain matched values in the baseline.

The report retains the comparison result and separately emits an enforced
`gate` status. The bundled fixture classifications require a single
reviewer-approval envelope covering the exact sorted finding-ID set (count and
SHA-256); until this signed-off metadata is committed under CODEOWNERS review,
those findings remain gate blockers. Raw Gitleaks SARIF artifact upload is
disabled because this repository is public. GitHub artifacts require repository
read access, so public-repository artifacts are not an access-controlled place
for secret-bearing raw data. The redacted consolidated report remains subject
to the configured 30-day retention. Private retention of raw Gitleaks evidence
requires a separate owner-approved storage decision; no new paid service is
introduced here.
