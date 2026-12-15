# RIS-MAIN-CONSOLIDATION-02 — Release consolidation packet

**Prepared:** 2026-12-15  
**Status:** `CONSOLIDATION PREPARED / OWNER MERGE AND TAG APPROVAL REQUIRED`  
**No merge, tag, deployment, or pipeline interruption was performed.**

## Git reconciliation

| Item | Observed |
|---|---|
| Repository | `maynowak/Mays-Recruiting-Intelligence-System` |
| `origin/main` | `f4e08edabfca38f5c86a72647a18dd963555f1a4` |
| Integration branch | `integration/ris-upgrade-candidate-01` |
| Integration HEAD | `eafaaa77161f093e23ac8d3a5f499733fd4c0f9a` |
| Merge base | `f4e08edabfca38f5c86a72647a18dd963555f1a4` |
| Ahead / behind | 165 / 0 commits |
| Changed files | 213; +25,072 / -689 lines |
| Working tree | Clean at preparation start; branch was fetched from origin |

`origin/main` is an ancestor of integration and contains no main-only commits
to reconcile. This comparison is against the live fetched refs, not a local
branch assumption.

## Consolidation disposition

The integration branch is a broad, dependency-coupled candidate, not a
single-feature patch. It contains runtime/privacy lifecycle changes, health
and SQS/Terraform changes, installer and artifact-builder changes, and the
B03–B07 upgrade pipeline, alongside acceptance tests and execution evidence.
Prefer one reviewed PR from this exact branch and a **non-squash merge commit**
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

1. **Pipeline not end-to-end:** exact-source execution
   `35208c99-de03-4563-bd76-43d497059969` passed Preflight,
   CandidateEvidence/UPGRADE_GATE, BuildPackage, and Validate, then terminated
   `Failed` in Plan during read-only Terraform refresh. Denials included
   `logs:ListTagsForResource` on the health-writer and health-publisher log
   groups and `lambda:GetFunctionCodeSigningConfig` on the dev-agent function.
   No saved plan was produced; no Apply or Verify occurred. The current source
   pipeline is therefore not verified through Plan/Apply/Verify. Do not treat
   a future permission proposal or local test as closure of this blocker.
2. **No current exact-head release gate:** the successful hosted compatibility
   QA run is for code commit `83d5536b6b7181186103f6f5d5c56bd2a90c12e5`;
   integration HEAD is later and contains documentation/evidence updates.
   Re-run required CI on the proposed PR head and review its exact checks before
   merge.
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

## Open PR dependencies

No open PR has `integration/ris-upgrade-candidate-01` as its head.

* [PR #21](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/pull/21)
  is a draft installer plan-metadata consolidation with successful focused CI,
  but its head is not an ancestor of this branch and overlaps
  `installer/ris.py` and plan tests. Compare its durable `plans_dir` contract
  with the integrated implementation before either merging it or closing it;
  do not merge both blindly.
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

1. Open or update one PR from `integration/ris-upgrade-candidate-01` to `main`;
   link this packet, the upgrade release matrix, candidate recovery report,
   and QA run/evidence above. Keep the 165-commit history; use a regular merge
   commit (no squash/rebase/force push).
2. Before asking for merge approval, reconcile PR #21 overlap and state the
   disposition of PRs #19/#14/#11. Run required CI against the exact PR head;
   examine all failures and skips rather than relying on an aggregate green.
3. Release notes should state source-only scope, default-off lifecycle/privacy
   gates, active Mays pin, candidate-vs-active provenance boundary, known
   skips, and that DEV2 pipeline Plan/Apply/Verify is incomplete. Do not claim
   DEV2 deployment, complete erasure, legal approval, or production readiness.
4. Owner selects/approves the release version. If SemVer is accepted, proposed
   label is `0.1.0-rc.1`; do not create a tag or GitHub Release before approval
   and successful exact-head checks.
5. After an approved merge, verify both parents and resulting `origin/main`,
   then prepare (but do not create) the version tag/release notes for the
   separately approved release action.

**Decision:** consolidation preparation is complete; `MAIN CONSOLIDATED` is
not yet true because no merge was authorized or performed. Source merge
readiness is conditional on exact-head CI and PR dependency reconciliation.
The branch is not end-to-end deployment/release ready while the blockers above
remain open.
