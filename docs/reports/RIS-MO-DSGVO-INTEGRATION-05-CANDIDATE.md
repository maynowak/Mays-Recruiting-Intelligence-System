# RIS–Mays DSGVO integration candidate 05

**Branch:** `feature/ris-mo-dsgvo-integration-05` (from owner baseline
`dbf8c3410c9860694b6d98e12d43abb638fa1052`)
**Mays candidate:** `mo-ris-dsgvo-integration-05`, `0.1.0-alpha.1`
**Candidate source tested:** `c0b39d4abf0ddc91f6335620c5286bbef07513b6`
**Status:** local integration candidate only; not approved for activation or
deployment.

## Implemented

- Builder supports `--candidate-source` plus matching `--candidate-id`. It
  requires the versioned `provider-candidate.json`, exact Git HEAD, expected
  Mays-Orders origin, and a clean checkout. Candidate mode does not check out
  or alter the active pin; regular mode remains pinned to `db4f9e7`.
- Generated Orders-Service contract requires the default-off ledger gate and
  externally managed HMAC secret ARN input, plus ledger table name/ARN outputs.
- RIS root Terraform passes the two ledger references to the generated module;
  `erasure_ledger_enabled` remains `false` by default. No secret value is
  accepted or stored in Terraform variables.
- Existing RIS owner/subject binding and agent result/dispatch transport remain
  separate contracts. The generated candidate module was built and validated
  at the local `terraform/modules/mays_orders/` builder target; generated
  artifacts are excluded from the intended source change set.

## Verification evidence — local only

- Candidate-source build resolved and verified candidate ID/version at the
  exact source SHA above. Generated module reported **27 outputs**, passed the
  RIS required input/output/IAM contract, `terraform fmt -check -recursive`,
  `terraform init -backend=false`, and `terraform validate`.
- RIS focused test set (owner contract, JWT identity selection, builder/output
  contract): **17 tests passed** using `MO_DSGVO_SOURCE` scoped to the candidate.
- Candidate Mays tests: full Lambda suite **587 passed**; combined synthetic
  Create → Inspect → Export → Erase → Ledger → offline Restore-Reconciliation
  **1 passed**; ledger tests **8 passed**; Module Builder contract **14 passed**.
- RIS `terraform fmt -check -recursive`, Python compile checks, and
  `git diff --check`: **passed**.
- The builder's post-generation Terraform initialization was explicitly
  `-backend=false`; there was no AWS plan, AWS API call, apply, deployment, or
  state operation.

## Blocker and boundaries

The worker's `_token()` may select WorkItem `auth.idToken`, payload auth, or
`ORDERS_ID_TOKEN`; no trusted production producer has been established. Thus a
worker/service JWT is **not** proven to represent the end-user DSAR subject.
The verified direct RIS API owner binding is tested separately and does not
resolve delegated worker identity. Do not claim complete worker-path DSAR
coverage until an explicit trusted subject-reference/delegation contract is
implemented and verified.

The active provider pin remains `db4f9e7`; default ledger and privacy secret
gates remain off. No retention duration was approved, no historical/legacy
record was mutated, restore reconciliation remains offline and non-mutating,
and there was no production activation, deployment, or merge to `main`.
