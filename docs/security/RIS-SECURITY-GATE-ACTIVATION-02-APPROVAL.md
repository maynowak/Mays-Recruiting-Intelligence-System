# RIS security gate activation — approval packet

**Implementation base:** `bb9c70c96b42ef27578b1189759fffa9ebf7ac7c`
**Implementation commit:** `0cca773ae4fbac9bd6f956c0c977a179178018bb`
**Repository owner:** `maynowak`  
**Technical gate:** workflow-enforced; its result is independent of Security PASS.  
**Security PASS:** not asserted. Open HIGH/CRITICAL findings remain blockers.

## Bundled fixture-classification review

Request one reviewer decision for the existing evidence-backed baseline set;
no per-finding re-analysis is requested.

- Scope: exactly **2,120** baseline entries with disposition
  `EXPECTED_TEST_BEHAVIOR` or `FALSE_POSITIVE`.
- Finding-ID set SHA-256 (sorted IDs, UTF-8, newline-delimited):
  `86add4f04a47b5d5d769fdcbb40513b77ef925a278c689835a173516f1e02ad4`.
- Evidence: existing baseline references and
  `RIS-SECURITY-GATE-FINAL-01-REVIEW.md`; the additional eight Addition privacy
  assertions were verified by the recorded focused 2/2 test. No findings or
  scanner rows are removed.
- **Owner approval received:** `@maynowak` approves this exact set as one
  bundle under `RIS-SECURITY-GATE-ACTIVATION-03`; no individual re-review.
  The baseline records reviewer `maynowak`, baseline version `1.0.0`, count,
  SHA-256 of the sorted exact Finding-ID set, approval reference, date, and
  approval-record commit `e774b023f1d031d60c67c9797fbcc4171b6b40e1`. CI checks
  that commit is present, ancestral to the candidate, and contains the audit
  approval record. No PR review or additional reviewer is claimed.

## Open blockers and artifact handling

- Existing 20 Gitleaks HIGH and eight Trivy HIGH findings remain `OPEN`; no
  risk acceptance is requested. They must continue to fail the gate.
- The repository is **PUBLIC**. GitHub Actions artifacts are downloadable by
  users with repository read access; public visibility does not provide private
  artifact access. Existing Actions permissions allow all actions; artifact
  retention is configured to 30 days. Raw Gitleaks SARIF artifact upload is
  disabled in this workflow to prevent public exposure. The consolidated
  report is redacted and retains for 30 days. Do not retain raw Gitleaks data
  in this public repository; private 30-day raw retention needs an owner
  decision using an existing private GitHub repository/storage capability.
- The exact implementation CI run `47501387631` completed with complete
  scanner evidence. Its gate correctly returned **FAIL** due to pending batch
  reviewer approval, new findings, and unresolved HIGH/CRITICAL findings; this
  is not a Security PASS.
- **F02 approved:** keep raw Gitleaks SARIF out of this public repository and
  retain only the redacted consolidated report for 30 days. The 157 historical
  public Gitleaks SARIF artifacts were removed. This handling decision does not
  accept any security finding or authorize raw secret-bearing public artifacts.

## Proportionate `main` branch-protection proposal (not applied)

Current repository governance has one responsible owner, `maynowak`; avoid a
review requirement that the owner cannot satisfy on their own PR. Proposed
minimal GitHub branch protection for `main`:

| Setting | Proposed value |
|---|---|
| Require pull request before merging | `true` |
| Required approving reviews | `0` (no self-approval workflow/deadlock) |
| Require CODEOWNER review | `false` for current team size |
| Require status check | `terraform-static` (currently observed on `main`) |
| Require status check after rollout | add `Security baseline gate` once the security workflow is on `main` and its PR check is observable |
| Enforce for administrators | `true` |
| Allow force pushes | `false` |
| Allow deletions | `false` |
| Require branch up to date / change merge strategy | no change |

The baseline gate's open HIGH/CRITICAL risks continue to fail and block merges;
this proposal does not add bypasses. Independent reviews are a later governance
extension: when the team grows, name an authorized reviewer/team, add it to
CODEOWNERS, then consider one non-author approval and CODEOWNER review. Current
CODEOWNERS assignment remains useful for notification but is not made a merge
requirement.

`main` currently has no branch-protection configuration and no active ruleset.
This proposal is for review only; no setting is activated here.
