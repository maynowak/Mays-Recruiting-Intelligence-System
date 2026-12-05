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
  `f65e5f762fbdba7165ef38be3d495b2ba39b69896fa5f442d5ade0f3509742ed`.
- Evidence: existing baseline references and
  `RIS-SECURITY-GATE-FINAL-01-REVIEW.md`; the additional eight Addition privacy
  assertions were verified by the recorded focused 2/2 test. No findings or
  scanner rows are removed.
- **Pending:** reviewer `@maynowak` to approve this exact set in a protected PR;
  record the PR/approval reference and date in the baseline's batch
  `reviewer_approval` envelope. Until then all 2,120 remain unapproved gate
  dispositions. CODEOWNERS assigns the baseline and gate files to `@maynowak`.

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

## Minimal `main` branch-protection proposal (not applied)

1. Require pull requests; require one approval from someone other than the PR
   author; dismiss stale approvals and require approval of the latest reviewable
   push.
2. Require CODEOWNER review for the security files and require the exact status
   check **`Security baseline gate`**. Do not allow bypass for routine pushes.
3. Keep the existing merge strategy and do not require branch-up-to-date checks
   unless repository owners confirm the CI cost/process. Do not add a blanket
   admin bypass or weaken existing protections.
4. Because `@maynowak` may author the PR and cannot approve their own PR, name at
   least one additional authorized security reviewer before enabling required
   CODEOWNER review. This avoids self-approval and a single-owner merge deadlock.

**Pending approvals before ruleset activation:** `@maynowak` approves the batch
fixture set and policy/baseline revision; repository owner approves the 30-day
raw-artifact handling decision; repository owner names the independent security
reviewer and approves the proposed `main` required-check rules. No ruleset or
branch protection is activated by this packet.
