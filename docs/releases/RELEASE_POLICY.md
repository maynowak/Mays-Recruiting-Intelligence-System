# RIS source release policy

This policy governs RIS source releases only. Terraform deployment versions,
AWS deployment state, and Mays-Orders module pins are separate contracts.

1. `VERSION` is the single source version. It must be valid SemVer and match
   exactly one release-index entry and one changelog heading.
2. A candidate is not a published release. A tag and GitHub pre-release may be
   created only after the release validator, exact-commit CI, required QA,
   owner/reviewer approvals, and required repository rules are satisfied.
3. Published tags are immutable. Never move, delete, or recreate a release tag
   to hide a failed or superseded release. Correct the source and issue a new
   version.
4. The index records factual source commit, merge commit, PRs, date, CI/QA
   evidence, dependency/provider pins, open risks, deployment status, live
   acceptance, and audit/report references. Unknown values stay `null`,
   `UNKNOWN`, or `NOT_RUN`; they are not inferred.
5. Publication is not deployment. A source tag, CI pass, or technical
   acceptance does not establish production deployment or legal/privacy
   approval.
6. This repository's release validator is read-only. It never creates or
   modifies tags, GitHub releases, deployments, or infrastructure.
