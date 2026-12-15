# RIS-MAIN-CONSOLIDATION-02 — Release consolidation packet

**Prepared:** 2026-12-15
**Status:** `MAIN VERIFIED / RC PACKAGE PREPARED / TAG AND DEPLOYMENT NOT AUTHORIZED`
**Updated:** 2026-12-15. PR #23 was merged without squash; main CI passed.
No release tag or deployment was performed. The live pipeline was not changed.

## Git reconciliation

| Item | Observed |
|---|---|
| Repository | `maynowak/Mays-Recruiting-Intelligence-System` |
| `origin/main` | `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9` |
| Integration branch | `integration/ris-upgrade-candidate-01` |
| Integration HEAD before this follow-up | `9d0c730baf1d1bb016a9c2bff6d22e8e9ebab0e4` |
| PR #21 history-preserving integration merge | `b195acd3644b31a8ce16bc176f21546898a8fb09` |
| Merge base | `f4e08edabfca38f5c86a72647a18dd963555f1a4` |
| PR #23 expected head | `b5e440bcd24c4dfaa33ef50320265730819383f0` |
| PR #23 merge commit | `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9` |
| Merge parents | `f4e08edabfca38f5c86a72647a18dd963555f1a4` and `b5e440bcd24c4dfaa33ef50320265730819383f0` |
| Merge method | Regular merge commit; full history preserved |
| Main CI | Run `49569731311`: `terraform-static` and `installer-plan-tests` passed |
| Live deployment / tag | Not performed / not created |

`origin/main` is an ancestor of integration and contains no main-only commits
to reconcile. This comparison is against the live fetched refs, not a local
branch assumption.

## Consolidation disposition

The integration branch is a broad, dependency-coupled candidate, not a
single-feature patch. It contains runtime/privacy lifecycle changes, health
and SQS/Terraform changes, installer and artifact-builder changes, and the
B03–B07 upgrade pipeline, alongside acceptance tests and execution evidence.
The integration branch has a **non-squash merge commit** from PR #21, preserving
its full commit history. Prefer one reviewed PR from this exact branch and a
**non-squash merge commit to main**
after release gates pass. Do not cherry-pick arbitrary subsets from the 165
commits: pipeline, installer, generated-artifact, Terraform, tests, and audit
records share provenance and contracts.

### Candidate for source consolidation after gates

* Runtime and Terraform changes with repository-local tests and default-off
  lifecycle gates, including the storage lifecycle and health/SQS changes.
* Upgrade B03–B07 and installer/backup/restore/reconcile contracts as source
  capability, not as evidence of a completed DEV2 migration.
* Existing candidate QA evidence and provenance records; retain their exact
  source/candidate SHA boundaries (see QA section).

This identifies merge candidates only. It does not assert production
deployment readiness, activate privacy or lifecycle flags, or approve
infrastructure changes.

### Release/deployment blockers

1. **Pipeline not end-to-end:** after installing the exact read-only refresh
   permissions, execution `441a6496-5c34-4974-a5ac-cc4b00bb44d1` passed
   Preflight, full CandidateEvidence/UPGRADE_GATE, BuildPackage, and Validate.
   Plan failed closed on an `update` to
   `module.health_plane.aws_lambda_function.health_publisher`; no saved plan,
   Apply, or Verify resulted. Plan logs retained only the address/action, not
   before/after attributes, so they are insufficient to approve that exact
   change. The likely code rationale is the candidate publisher package,
   which adds paginated private S3 listing and `cloudwatch_alarm` to its
   allowlist (source commit `3fb0041f`). This remains a candidate rationale:
   verify the exact saved-plan diff is limited to the intended Lambda update
   before any Apply approval. This is no longer an IAM read-denial blocker.
2. **Exact-head gate:** PR #23 head
   `4b0cc320c2dc8384da4c871cf6c494c01c96cfc2` passed
   `installer-plan-tests` and `terraform-static` in run `49566744430`, and
   read-only pinned-local QA in run `49566733202`. That QA verified candidate
   provenance, passed `UPGRADE_GATE`, and completed the local-only buildspec
   stages. A preceding QA run found one stale CloudFront guard assertion;
   it was corrected to check the centralized policy module and the rerun
   passed. This packet update changes docs only; the final documentation head
   was followed by CI on the exact approved merge head `b5e440bcd24c4dfaa33ef50320265730819383f0` in run `49567993229`; both required checks passed. Main CI then passed on merge commit `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9` in run `49569731311`.
3. **Privacy/legal and live acceptance remain blocked:** the existing
   `RIS-UPGRADE-ORCHESTRA-C-01-RELEASE-MATRIX.md` remains authoritative.
   Legal basis, purposes/transparency, transfers, retention, full erasure,
   backup/PITR restore reconciliation, fresh owner-authorized live evidence,
   target state identity, and B03–B07 gates are not closed by synthetic QA.
   This blocks production activation/migration, not necessarily a source-only
   merge whose release notes preserve these boundaries.
4. **No release version/tag exists:** repository tags and GitHub Releases
   were not found. Use `0.1.0-rc.1` as a proposed first consolidated
   pre-release identifier only if the owner accepts adopting SemVer; it is
   not an existing project version and must not be tagged without approval.

## Existing QA evidence to reuse

* Hosted read-only compatibility QA run
  [49536568371](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/49536568371)
  succeeded for exact source commit `83d5536b6b7181186103f6f5d5c56bd2a90c12e5`.
  It ran upgrade-pipeline regression contracts, clean candidate source
  selection, independent deterministic bundle builds, `UPGRADE_GATE`, actual
  buildspec stages through a local-only source shim, and uploaded machine-
  readable evidence. It did not perform AWS mutations or a live deployment.
* Committed Linux acceptance evidence under
  `docs/reports/evidence/RIS-UPGRADE-LINUX-FINAL-ACCEPTANCE-01/` remains useful
  with its original provenance: RIS commit
  `82cfee9987293fe33aa596ddc31cae26f2b6d095`, QA-only Mays candidate
  `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`, RIS Native 3,410 passed /
  134 skipped / 455 subtests, Mays Lambda 577 passed. The report states
  `LOCKED_NOT_EXECUTED` for live tests. These totals are historical, source-
  bound evidence—not exact-HEAD CI and not live acceptance.
* The active Mays integration pin remains
  `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`; QA-only candidate PASS does not
  authorize promotion.

Preserve all skip classifications as skips; in particular CloudFront OAC,
live credentials, unavailable exact test dependencies, and planned privacy
capabilities are not PASS results.

## PR overlap and dependencies

* [PR #21](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/pull/21)
  was checked at file and semantic level. It adds durable `plans_dir`, a single
  plan-output path rule, and the module CLI entry point; those contracts were
  not already present in integration. The PR and integration both changed
  `installer/ris.py` and saved-plan tests, but Git auto-merged those code files;
  the only textual conflict was append-only `docs/AI_AUDITLOG.md`, resolved by
  retaining both histories. Four focused installer suites now pass
  **96 tests**. PR #21's commits are integrated through merge commit
  `b195acd3`; do not merge those changes a second time. PR #21 was closed as
  superseded by PR #23.
* [PR #19](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/pull/19)
  is draft privacy-evidence bootstrap work. Its stated scope is CI-only; its
  recorded Bandit/pip-audit and Trivy/security-gate checks failed. Keep it
  separate; resolve/re-run its security gate before any separate merge.
* [PR #14](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/pull/14)
  and [PR #11](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/pull/11)
  are draft cross-repository consent evidence reports with dirty merge states.
  Their authenticated live E2E / Terraform-plan limitations remain explicit.
  Reconcile their evidence against current main if needed; they are not
  prerequisites to silently fold into this release.

## Proposed release package and merge sequence

1. PR [#23](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/pull/23)
   is merged to `main` by regular merge commit
   `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9`;
   link this packet, the upgrade release matrix, candidate recovery report,
   and QA run/evidence above. Keep the 181-commit history; use a regular merge
   commit (no squash/rebase/force push).
2. PR #21 remains superseded; PRs #19/#14/#11 remain separate drafts. Required
   PR-head checks and main CI passed; see the exact run IDs above.
3. Release notes should state source-only scope, default-off lifecycle/privacy
   gates, active Mays pin, candidate-vs-active provenance boundary, known
   skips, and that DEV2 pipeline Plan/Apply/Verify is incomplete. Do not claim
   DEV2 deployment, complete erasure, legal approval, or production readiness.
4. RC `0.1.0-rc.1` release notes are prepared in
   `docs/releases/0.1.0-rc.1.md`; this does not create a tag or GitHub Release.
5. Tag creation, GitHub Release publication, and any deployment require
   separate approval. This merge verifies source consolidation only.

**Decision:** `MAIN VERIFIED` is true for source consolidation: expected PR
head/base, required checks, regular merge parents, `origin/main`, and main CI
were verified. This is not evidence of live pipeline success, DEV2 upgrade
acceptance, production readiness, or tag authorization. The operational and
privacy/legal blockers above remain open.

## Pipeline permission correction and stop result

The owner requested the two final least-privilege read permissions. The
exact supplemental policy candidate is
`docs/reports/evidence/RIS-CODEPIPELINE-CANDIDATE-RECOVERY-01/plan-refresh-gap-policy-03.json`
(662 bytes; SHA-256
`0debb647e65d1c451e998c7aca53cd1407e409852372b5e0ddddfcfba2ebe684`).
IAM Access Analyzer validation returned no findings. It allows only:

* `logs:ListTagsForResource` on the exact health-writer and health-publisher
  CloudWatch log-group ARNs.
* `lambda:GetFunctionCodeSigningConfig` on the exact dev-agent function ARN.

It was created as managed policy
`arn:aws:iam::262370457690:policy/ris-dev2-plan-refresh-read-terraform-gap-03`
v1 and attached only to `ris-dev2-upgrade-execution`. Existing refresh policy
v3 and Gap-01/02 v1 were unchanged; no resource-scope wildcard was added.

Pipeline execution `441a6496-5c34-4974-a5ac-cc4b00bb44d1` used pinned source
S3 VersionId `JtojVJVw4doXl8LhW69H7ZtZ6IDAP8kK`; ExecutionAuthorization was
approved through Plan only. Provider refresh proceeded with the added reads,
but the pipeline's existing create-only guard stopped on the health-publisher
update. The execution is terminal Failed without a saved plan, Apply, or Verify.
No further IAM grants were made. The source change below does not affect that
completed run or the live target configuration.

## Install/upgrade plan guard closure (source change; not active in AWS)

* `deployment_mode=install` (legacy target-config default) remains create-only
  and requires the owner-approved empty DEV2 state.
* `deployment_mode=upgrade` requires an existing non-empty state. It permits
  creates plus only `aws_lambda_function` updates whose exact Terraform
  addresses appear in `approved_in_place_update_addresses` with a non-empty
  `in_place_update_approval_id`.
* Deletes, replacements, protected CloudFront/CloudTrail/WAF/KMS/Cognito/
  Route53/ACM resources, and Mays-Orders module resources remain forbidden in
  either mode. Unused allowlist entries and unlisted updates also fail closed.
* The saved-plan manifest binds mode, allowed addresses, approval reference,
  source, state identity, and plan SHA. The later exact-plan manual approval
  remains mandatory and now directs reviewers to examine every action and the
  publisher before/after diff. The policy reference is not Apply authorization.

Observed publisher action:
`module.health_plane.aws_lambda_function.health_publisher: ["update"]`.
The intended code rationale is the candidate publisher package change
(paginated private S3 listing and `cloudwatch_alarm` allowlist), but the failed
Plan did not retain the binary plan or before/after attribute diff. This is a
candidate rationale, not verified evidence that only the code package changes.
The exact next saved-plan diff must be reviewed before Apply approval.

No DEV2 target SSM configuration, pipeline stack, or application resource was
changed by this source edit. Activating upgrade mode requires explicit target
configuration for the publisher address and an approval reference, then a new
exact-source ExecutionAuthorization through Plan. Apply/Verify remain
separately gated.

## Approval bundle required to continue

1. **PR #23:** review and approve the proposed non-squash merge only after
   exact-head CI is green. PR #19/#14/#11 remain separate; PR #21 is superseded.
2. **Target upgrade intent:** before a new execution, explicitly configure the
   DEV2 target with `deployment_mode=upgrade`, allow only
   `module.health_plane.aws_lambda_function.health_publisher`, and record an
   owner approval reference. This source change has not updated the live SSM
   target parameter or pipeline stack.
3. **New execution authorization:** authorize only the exact pinned source
   execution through Plan. This does not authorize Apply.
4. **Exact saved-plan approval:** once Plan emits the manifest and safe
   before/after summary, review source/version, account/workspace, state
   lineage/serial, plan hash, every action, and publisher attributes. Approve
   only that exact plan at the existing manual Approval stage. Reject deletes,
   replacements, protected-resource actions, unlisted updates, or unexplained
   publisher changes.
5. **Apply/Verify:** only after exact-plan approval; then inspect Verify
   evidence. No approval is implied by this packet.

The branch is not yet `PIPELINE SUCCESS` or `RELEASE READY`.
