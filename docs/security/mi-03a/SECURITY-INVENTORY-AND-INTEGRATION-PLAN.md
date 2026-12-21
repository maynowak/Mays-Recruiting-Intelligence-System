# MI-03A — Security inventory and incremental integration plan

**Status:** inventory/planning only; no security implementation or finding
disposition is authorized by this report.

## 1. Scope and provenance

This comparison is between Main `bab642e04b3fe8a776599d6b609e80f9ce71ddb6`
and PR #25 head `ca77948c0dfc39cd596aa06f929575fa5cf2f088`. PR #25 is OPEN;
its exact-head aggregate security run `50499404168` failed with incomplete
evidence. Main CI `50770877652` passed on the Main merge, but that is not a
security scan and does not establish a security-gate PASS.

`PR25-MAIN-PATH-PROVENANCE.csv` contains the direct two-revision diff (339
paths), change status, source/target Git blob OIDs, SHA-256 of each available
blob's bytes, and a conservative path-based triage label. Label totals are:
18 `DIRECT_SECURITY`, 210 `BOUNDARY_TRIAGE`, and 111 `OTHER_CHANGE`. These
labels are navigation aids, not findings, proof of semantic relevance, or
security judgments. Deleted files have
their source blob metadata and empty target metadata; added files have the
inverse. A reviewer should resolve classification by file-level behavior
before work begins.

The changed-path set is a two-revision comparison, not a merge-base review.
The inventory does not imply PR approval, Main applicability, or permission to
change PR #25. In particular, historical scanner populations are not current
Main findings.

## 2. Security and privacy surface

The highest-priority direct surface comprises the new security workflow,
`scripts/security_qa_report.py`, `scripts/git_mode_audit.py`, associated tests,
and the added `docs/security/` policy, register, baseline, approval and
proposal files. These define scanner orchestration, normalization,
completeness, baseline comparison, gate interpretation, and historic evidence.

Boundary-triage paths include runtime/agent privacy contracts and erasure,
tenant and order identity handling, installer and Terraform controls, Lambda
handlers, API/OpenAPI contracts, dependency manifests, and privacy evidence.
These can affect security or privacy without being security-scanner code.
Review them by trust boundary and runtime behavior; do not infer safety from
their documentation or test presence alone.

Other paths include broad integration, test, release, report, and development
changes. They remain in the provenance table so the 339-path comparison is
complete, but are not automatically in scope for the security remediation.

## 3. Historical evidence and approval boundaries

See `HISTORICAL-APPROVAL-REGISTER.csv` for the separated populations.

* The historical 2,684-finding run (`47414424714`, source
  `0e8d2262bb1e637da1ab9617b41796c3dffb299e`) is documented evidence only.
  Its baseline file is not present at that historical commit; do not represent
  the old population as reverified against a current file.
* The historical 2,120-ID approval hash is a distinct set, recorded in source
  evidence but not independently recomputed because its exact subset selection
  is not exposed as a filterable field. Its recorded approval does not activate
  the source baseline, which remains marked
  `PROPOSED_BASELINE_NOT_ACTIVE`, nor authorize matching findings in a new
  scan.
* PR #25 run `50063119328` has a 690-ID LOW/WARNING packet (676 LOW, 14
  WARNING); 612 B101 IDs are the specifically supported exact subset and
  three of the 615 B101 packet IDs remain open. The overall 690 packet remains
  pending, with 78 open. The 612-ID sorted-list hash is
  `662b49e61845b6e75cd69b8d24f7d9eee1315a20dc8a3c8f51cf86b2a0bc8102`.
  This is narrow exact-set evidence, not rule-wide approval, a blanket
  suppression, or approval of the remaining packet.
* CodeQL check `154340242346` is a distinct 147-alert population (12 HIGH, 2
  MEDIUM, 7 WARNING, 126 NOTE) on source
  `2f5a695a9796dc35b33054c577e56dde1c9b214a`. Its 12 HIGH overlap existing
  baseline IDs; reported overlap with the separate 690-ID packet is zero.
  Fourteen quality corrections await an exact-head rescan. Do not equate this
  check with the CodeQL workflow scanner-job result.
* AWS-0135 SQS and DLQ entries remain OPEN. The evidence concerns absence of
  customer-managed KMS configuration, not proof that at-rest encryption is
  absent. No owner risk acceptance or CMK implementation is implied.
* Exact PR #25 head run `50499404168` failed because evidence was incomplete.
  Preserve that result and its source binding; do not transfer it to Main.

Counts across these records overlap or come from different scan populations.
They must not be summed, substituted, or treated as a single active baseline.
MI-03A makes no finding disposition, suppression, risk acceptance, approval,
baseline activation, or scanner rerun.

## 4. Gate contract and gaps

`SECURITY-GATE-CONTRACT-MATRIX.csv` records the observed implementation and
the distinction between scanner execution, artifact presence, report
completeness, normalized findings, dispositions, and aggregate gate status.
The key verified gaps/constraints are:

1. The security workflow is not invoked by `ci-cd.yml`; Main's observed
   required check is `terraform-static`, not `security-gate`.
2. The latest exact PR #25 security run reports incomplete evidence. A
   successful individual scanner job or a clean scan cannot substitute for
   mandatory artifact completeness.
3. Gitleaks clean/no-SARIF, scanner failure/missing artifact, normalized
   finding state, and final gate state are distinct. Secret matches must stay
   redacted.
4. Static Trivy evaluates repository IaC and does not establish deployed AWS
   posture. No live AWS evidence or operation is in scope.
5. Baseline comparison and exact-set approval are separate. A disposition
   cannot erase a finding, and an exact approval cannot expand beyond its IDs.
6. `FIXED` findings observed again are treated as reopened. Policy owners
   should explicitly confirm this contract before any future change.
7. Generated Mays-Orders module scanning/provenance and the current root
   Terraform absent-module skip are separate acceptance boundaries.

## 5. Root-cause and integration proposal

`ROOT-CAUSE-GROUPING-PROPOSAL.csv` groups evidence for review only. It
preserves per-run populations and does not merge or disposition findings.
Candidate review groupings include B101 expected assertions, subprocess
execution patterns, secret/diagnostic rules, CodeQL workflow trust boundaries,
test-only CodeQL alerts, Gitleaks artifact/redaction behavior, and the paired
SQS/DLQ AWS-0135 design decision.

Proposed small dependency-ordered packages:

| Package | Proposed focus | Exit evidence (future work only) |
|---|---|---|
| MI-03B | Security workflow, inputs, scanner/tool versions, artifact provenance and exact candidate binding | Deterministic contract tests for artifact completeness, source SHA, and applicable inputs |
| MI-03C | Normalization, stable IDs, redaction, source-to-finding reconciliation | Fixture tests covering all scanners, missing/empty artifacts, multiplicity, and run separation |
| MI-03D | Baseline lifecycle and fail-closed gate semantics | Explicit baseline activation authority; tests for all status transitions including reopened/expired/open |
| MI-03E | Exact approval/disposition schema and owner decision records | Canonical IDs, hash, scope, approver identity and evidence verified; no wildcard/rule-wide expansion |
| MI-03F | Owner-selected remediation by root cause | Each change mapped to exact findings; regression tests and fresh exact-candidate scan before closure claims |
| MI-03G | CI required-check/provenance and full acceptance integration | Explicit branch-protection decision, complete reports, aggregate gate, native/provider/XRepo boundaries all source-bound |

Dependency order and external boundaries are in `DEPENDENCY-GRAPH.csv`.
MI-04 through MI-09 are not repository-defined work packages; ownership,
scope, and mapping to the proposed MI-03 packages remain unresolved and need
owner confirmation. The graph is therefore a proposal, not an execution
authorization.

## 6. Owner decisions required before implementation

1. Confirm package names/owners, especially the unresolved MI-04..MI-09
   mapping and cross-repository Mays-Orders responsibilities.
2. Decide whether and when `security-gate` should be a required Main check;
   no ruleset or workflow wiring change is authorized here.
3. Identify the authority and process for proposed baseline activation and
   exact finding approvals, including approver identity/signature provenance.
4. Decide AWS-0135 SQS/DLQ encryption requirements and evidence. No customer
   KMS change or risk acceptance is recommended or performed by this report.
5. Confirm the intended `FIXED` reappearance/reopened semantics.
6. Define generated Mays-Orders artifact scan inputs and provenance, and how
   provider/XRepo acceptance is evidenced.
7. Keep release/version state and live AWS posture outside this work unless
   separately and explicitly scoped.

## 7. DX assessment

The current evidence model is safer when it binds every report to candidate
SHA, workflow/job identity, artifact identity and scanner outcome, and reports
missing/inapplicable evidence explicitly. Its main operator risks are
population drift across runs, unclear relationships between scanner jobs and
aggregate checks, incomplete-artifact failures, and easy misreading of narrow
approval scopes as global clearance. Proposed DX improvements for MI-03B/C
are a single machine-readable run manifest, concise per-tool status
(`success`/`failed`/`missing`/`not-applicable` with reasons), links from each
finding to artifact and candidate, and a summary separating counts from
dispositions. Any improvement must preserve redaction and fail-closed
behavior; this is a proposal, not an implementation.

## 8. MI-03A closure criteria

This phase is complete only when path provenance, historical records,
gate-contract distinctions, dependency/owner decisions, and the proposed
sequence are independently reviewed; both governance validators pass; B2
closure remains 100/100; and `git diff --check` passes. It stops before MI-03B.
No scanner, Terraform/AWS operation, implementation, finding disposition,
release/version change, provider promotion, or PR #25 change is part of this
phase.

## 9. Controlled integration scope

The controlled integration carries only the MI-03A inventory/planning and
post-MI-02E evidence-documentation deltas into a signed checkpoint based on
Main `bab642e04b3fe8a776599d6b609e80f9ce71ddb6`. It does not import, cherry-pick,
or modify PR #25 content. The expected deliverables are this report, the five
CSV evidence/plan files under `docs/security/mi-03a/`, and the corresponding
audit log, integration coverage register, report index, and MI-02E evidence
report updates. This is documentation and inventory only; no scanner, AWS,
Terraform, finding or release action is included.

## 10. Actual proposed B–G integration order

The graph dependencies yield this safe linear integration order:

1. **B — scanner workflow and provenance**: define exact candidate inputs,
   applicable scanner jobs, tool versions, artifacts and source binding.
2. **C — evidence normalization and reconciliation**: consume B's artifacts;
   normalize/redact, establish stable IDs and keep run populations distinct.
3. **E — owner approvals and dispositions**: validate canonical exact IDs,
   recorded scope, approver identity and evidence before matching the current
   normalized population.
4. **F — owner-selected root-cause remediation**: use C's exact finding
   mappings and E's decisions; source edits alone never close findings.
5. **D — baseline and aggregate gate**: after C/E contracts are established,
   validate lifecycle and fail-closed gate behavior, including reopened,
   expired and unresolved states.
6. **G — CI and integrated acceptance**: bind the aggregate gate and evidence
   to exact candidate CI, branch-protection decisions, and native/provider/
   XRepo acceptance.

This order satisfies the recorded edges B→C; C→E/F/D; E→D; D/F→G. E and F may
be developed in parallel after C if separate review lanes exist, but the
checkpoint order above is the conservative serial sequence. This is a
proposed dependency order, not owner authorization to start any package.

## 11. Reusable owner-approval evidence

Reuse means reusing narrowly scoped historical evidence for verification; it
does not automatically apply an old disposition to a new scan:

* **Potentially reusable after exact identity and owner confirmation:** the
  612-ID B101 expected-test subset and hash
  `662b49e61845b6e75cd69b8d24f7d9eee1315a20dc8a3c8f51cf86b2a0bc8102`. Reuse
  only if the canonical current finding IDs, evidence scope and approval
  identity match exactly. It is not a B101 rule-wide approval.
* **Not reusable until the exact set is independently identified:** the
  historical 2,120-ID hash is recorded but not independently recomputed; its
  subset selection is not exposed as a filterable field.
* **Not reusable as approval:** the 690-ID LOW/WARNING packet remains pending
  overall; its 78 open findings remain open. The 3 unsupported B101 IDs and 75
  other open IDs are not cleared.
* **Not reusable as closure:** the 12 CodeQL HIGH alerts and 14 proposed
  quality corrections require the relevant exact-source rescan/reconciliation;
  test behavior or overlap records do not substitute for owner approval.
* **No reusable disposition:** both AWS-0135 SQS/DLQ findings remain OPEN and
  have no owner risk acceptance.

No old approval is broadened, silently transferred to Main, or used to
suppress a current finding by category, rule, severity, or path.

## 12. Concrete MI-03B execution proposal

**Objective:** make security workflow evidence deterministic and candidate-
bound without changing scanner policy or dispositions.

**Proposed bounded scope:** inspect and test only the workflow orchestration,
artifact-producing jobs, merged report job, and relevant fixtures/tests. Bind
the workflow run to its exact checkout SHA; record workflow/job/run identity,
tool/version, applicable input manifest, artifact name and digest, scanner
exit/outcome, and explicit `success`/`failed`/`missing`/`not-applicable`
status. Preserve secret redaction, fail-closed mandatory-artifact behavior,
existing permissions and all existing CI checks. Do not edit the baseline,
approval records, findings, branch rules, or scanner source fixes in B.

**Execution slices and acceptance evidence:**

1. **B1 inventory and contract tests:** enumerate required and conditionally
   applicable evidence producers, including CodeQL, Bandit/pip-audit, Gitleaks,
   Trivy, git-mode audit and npm applicability. Add deterministic fixtures for
   present, empty-clean, failed, missing and not-applicable outputs. Prove a
   missing mandatory artifact fails completeness and no secret match value is
   emitted.
2. **B2 provenance binding:** ensure each artifact/report records the exact
   source SHA and originating job/run; reject stale, mismatched or ambiguous
   artifacts. Test that scanner-job success, report completeness and aggregate
   gate status remain independently represented.
3. **B3 execution/manifest summary:** emit one concise machine-readable run
   manifest and a human-readable summary with per-tool states, artifact
   references and reasons. Keep finding counts distinct from dispositions and
   baseline state. Avoid adding runtime dependencies or unrelated CI changes.
4. **B4 workflow-level validation:** run focused local contract tests and
   workflow/YAML structural checks; then exact-head hosted CI with audit/report
   and release governance validator steps. Review the diff for permissions,
   failure suppression and unrelated changes. No scanner execution beyond the
   explicitly approved exact-head CI workflow.

**Stop conditions:** any need to change baseline activation, finding
disposition, suppression, risk acceptance, scanner logic, branch protection,
AWS posture, PR #25, or release/version state stops B for a separate owner
decision. A scanner execution with additional cost requires separate explicit
approval; included quota may be used only for the authorized exact-head
workflow.

**Dependencies:** B precedes C. C consumes B's exact candidate-bound artifacts;
E cannot match approvals until C canonicalizes IDs; D cannot safely evaluate
baseline/gate status until C/E semantics are stable. B completion alone does
not constitute a security-gate PASS or establish deployed AWS posture.
