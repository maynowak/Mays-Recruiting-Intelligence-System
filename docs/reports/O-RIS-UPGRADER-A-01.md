# O-RIS-UPGRADER-A-01 — OLD installation and synthetic fixtures

**FINAL STATUS: BLOCKED — stopped before A03/A04 completion and GA1.**  
**Mode:** Orchestra A only; no work on B, C, or D.  
**Date:** 2026-12-06

## DID / DONE / NEXT

| Step | Status | Evidence / result |
|---|---|---|
| A01 — instructions, Git, installer/config review; isolated worktree | PASS | `feature/ris-upgrader-01` at `C:\Users\DCI-Student\.ris-workdirs\ris-upgrader-01`; base SHA `b6e309ec7cf136d5ed8c2dfcb41d4a01c66e2340`. Branch was absent before creation. No existing worktree was changed. |
| A02 — select older compatible RIS and Orders pin | PASS, provisional for OLD | RIS source `00363977ede1417c4992933b2639ac442a70a4b0`; its tracked Builder pin is `122ec65ac7ab5a044d2b2576ae6b7e4c325246b8`. The historical applied-release record `RIS-CONSENT-RELEASE-05.md` ties that RIS merge to eight Lambda updates and an Orders module artifact hash. The isolated historical source build and module `--check` previously passed. This is a deliberately selected OLD baseline, **not** a claim about what currently runs in RIS-DEV. |
| A03 — configure `ris-dev-old` | BLOCKED | Local installer accepts `ris-dev-old` as the workspace name, but no AWS collision/read-only inventory was done for that name, no dedicated backend/workspace/resource ownership is approved, and an isolated managed test identity needs a Cognito create. No project overlay was committed because the selected OLD source, builder pin, identity/Orders scope, and supported installation path must remain one coherent contract. |
| A04 — build/validate and read-only preflight with window/owners | PARTIAL / BLOCKED | Local name/workspace check passed. `python -m pytest tests/test_ris_plan_guard.py -q`: **15 passed**. A local plan-guard probe confirms an `aws_cognito_user_pool` create for `ris-dev-old` is rejected as a protected action. No AWS preflight or remote Terraform init/plan was run because there is no approved test window, budget, named test owner, cleanup owner, or cleanup deadline. |
| A05 — fresh install plan | NOT RUN | No saved plan and no plan SHA. GA1 has not been reached. |
| GA1 — owner approval for exact plan | NOT REQUESTED | No plan to approve. No Apply. |
| GA2 / A07–A08 — fixture authorization and synthetic records | NOT STARTED | No fixtures, users, partner data, or AWS resources created. |

## Concrete STOP condition

In `installer/ris.py`, the empty-workspace initial-create exception is
explicitly limited to `project_name=ris-dev2`. A read-only local probe using
`project_name=ris-dev-old` and a managed Cognito create returned:

```text
Protected resource action is forbidden: module.cognito[0].aws_cognito_user_pool.pool
```

Do not rename the requested workspace to DEV2, reuse an existing pool, or
bypass/change the guard within this Orchestra. The A contract explicitly
prohibits guard bypass. A supported, narrowly scoped `ris-dev-old` initial
install path would need to be separately designed, tested, and reviewed before
an install plan. The exact backend bucket/lock table and resource collision
baseline must also be authorized and verified.

The historical Orders hash in the old release report has no artifact path
specified; it cannot yet be reconciled byte-for-byte to the generated module
Lambda ZIP. This remains a provenance caveat, not grounds to substitute the
current Mays pin or merge a newer module contract into OLD.

## Safety, environment, and cost handoff

- **Mutations:** none. No AWS resource/state/data or partner/auth configuration
  was changed. No live plan, Apply, Main merge, or pin activation.
- **KEEP/protected:** RIS-DEV, RIS-Agent, shared infrastructure, existing
  Cognito pools/clients/domains, and production auth/CloudFront remain untouched.
- **DEV2 last read-only check (2026-12-06):** account `262370457690`, region
  `eu-central-1`, profile `default`; state lineage
  `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial 88, zero Terraform resources.
  Shared `ris-agent-dev-*` tables and `ris-agent-*`/DEV2 state, data, documents,
  health and CloudTrail buckets remain. DEV2 state emptiness is not proof of an
  empty account or an available `ris-dev-old` namespace.
- **Cost:** the latest Cost Explorer read was estimated and account/service
  level, not attributable to DEV2 or a future OLD environment. S3 and CloudTrail
  are visible cost categories. No incremental resources were created.
- **Live-test window:** not approved/recorded. **Test owner:** unassigned.
  **Cleanup owner/deadline:** unassigned. **Cleanup:** none authorized or run.
- **Blocked cleanup:** existing DEV2/data/CloudTrail disposition gates remain
  separate; no destroy or cleanup was attempted.

## Evidence and next action

- Task branch base: `b6e309ec7cf136d5ed8c2dfcb41d4a01c66e2340`.
- Selected OLD RIS/Mays pins: `00363977ede1417c4992933b2639ac442a70a4b0` /
  `122ec65ac7ab5a044d2b2576ae6b7e4c325246b8`.
- Test: `python -m pytest tests/test_ris_plan_guard.py -q` — **15 passed**;
  direct local guard probe — **PASS (refusal confirmed)**.
- NEXT: obtain the explicit test-window, budget, test-owner and cleanup-owner/
  deadline decisions; then resolve the supported `ris-dev-old` installer gate
  without weakening protections, and verify backend/resource ownership. Return
  to A03/A04. Only after a fresh reviewed plan may GA1 be requested. Stop at
  GA1; do not generate fixtures until GA2 is explicitly approved.
