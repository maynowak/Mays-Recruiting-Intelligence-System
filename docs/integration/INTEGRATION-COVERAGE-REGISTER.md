# Integration Coverage Register

| Item | Scope | Source PR/head | Integrated PR/commit | Main CI | Status |
|---|---|---|---|---|---|
| RIS-MI-01 CI dependency bootstrap | `.github/workflows/ci-cd.yml` installs the existing root `requirements-pipeline.txt` in `terraform-static`; no runtime or infrastructure change | PR #25 source `ca77948c0dfc39cd596aa06f929575fa5cf2f088`; isolated implementation PR #26 head `d8e18cd9299a926613fa7d9c1e777436b3ed4195` | PR #26, merge commit `3ed55efb9b14942b905a9fc5d949217fb138005e` | Run `50521776495` on exact merge commit: `terraform-static` PASS; `installer-plan-tests` PASS | `INTEGRATED` |
| RIS-MI-02 A1 version anchor | `VERSION=0.1.0-rc.1` and matching `Unreleased` changelog entry; owner-pending, no release authorization | PR #25 source `ca77948c0dfc39cd596aa06f929575fa5cf2f088`; isolated implementation PR #27 head `ed6aed9bdd30cf9f17bf70a792c6613e77aaabb4` | PR #27, merge commit `c493d1ae09968439187a22febc6fbdac2e27c5b5` | Main run `50612427211` on exact merge commit: `terraform-static` PASS; `installer-plan-tests` PASS | `INTEGRATED` |
| RIS-MI-02 B1 audit/report foundation | Canonical audit/report templates; MI-01 final evidence preservation; A1 integration reporting | PR #25 source `ca77948c0dfc39cd596aa06f929575fa5cf2f088`; isolated PR #28 head `93ed46dc90a62fd30d35399c94fbd06b3ad1b2b0` | PR #28, merge commit `28b28701e6071c9042bc3d28ea2ea098da407d57` | Main run `50622155464` on exact merge commit: `terraform-static` PASS; `installer-plan-tests` PASS | `INTEGRATED` |
| RIS-MI-02 A2 release metadata | Release policy/index/status/notes; restore A1-deferred changelog reference; preserve B2 local post-Main documentation; no release publication or product change | PR #25 source `ca77948c0dfc39cd596aa06f929575fa5cf2f088`; isolated A2 preparation at Main `1a90d6791e77238d5b8ac7c190ca934bfca837f8` | None; local-only A2 | Baseline Main run `50627431402` PASS on `1a90d6791e77238d5b8ac7c190ca934bfca837f8`; A2 exact-head CI not run; focused release/audit validators and tests PASS; independent Haiku review round 2 PASS | `LOCAL VERIFIED` |

## Evidence and boundaries

- PR #26 merged against Main base `b1f8ddf57a3aff4a61c48ace7733beb3a236fbb9`; merge commit parents are that base and the exact PR head.
- The PR-head commit's historical GitHub signature status is `verified=false`, reason `no_user`. This was not a configured Main merge requirement (`required_signatures` disabled). The merge commit itself is GitHub-verified (`verified=true`, reason `valid`).
- PR #25 remains open and unchanged. MI-02 validator files and prerequisites were not included in MI-01.
- PR #27 exact-head checks both passed; its SSH-signed head was GitHub-verified `valid`. Main CI passed on merge commit `c493d1ae09968439187a22febc6fbdac2e27c5b5`.
- PR #28 exact-head checks both passed; its SSH-signed head was GitHub-verified `valid`. Main CI run `50622155464` passed both checks on exact merge commit `28b28701e6071c9042bc3d28ea2ea098da407d57`.
- A1 retains `VERSION=0.1.0-rc.1`, `CHANGELOG_STATUS=UNRELEASED`, and `RELEASE_STATUS=OWNER_PENDING`; these are source metadata only, not release or deployment approval.
- Release impact: `NONE`. No AWS operation, version change, runtime behavior change, force-push, or history rewrite.
