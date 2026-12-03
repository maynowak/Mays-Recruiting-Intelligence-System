# RIS-MAYS-ORDERS-LINUX-BUILDER-QA-01 Execution Log

## Checkpoint — hosted Linux run pending

- Status: RUNNER PORTABILITY FIX IMPLEMENTED; hosted Linux build pending.
- Date: 2026-12-03.
- Branch/base: `task/ris-mays-orders-linux-builder-qa-20261203`, created in an
  isolated worktree at exact RIS base
  `d0f6b7b0cccf66bcd899f32a91bbb6ac7a63b938`.
- Scope: run the documented full RIS Mays-Orders module builder on GitHub
  Actions Ubuntu using project `ris-dev2` and active upstream pin
  `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`.
- Finding: the wrapper hardcoded Windows Git executable paths and used
  Windows-only `where` for Terraform resolution. These prevent a genuine Linux
  runner from reaching its normal generation and validation path. Updated tool
  resolution to use PATH on all platforms; added two focused regressions.
- CI: existing workflows do not run the RIS wrapper; the existing
  `MODULE_BUILD_9` job directly calls upstream `module_builder`. A first
  standalone workflow was recognized on push but failed before creating jobs
  (`47153641567`, no job logs; GitHub reported a workflow-file issue). Replaced
  it with one task-branch-gated job in the already registered `ci-cd.yml`; its
  existing jobs are excluded only for this exact task branch. Main, PR, and
  manual-dispatch defaults remain unchanged.
- Local focused regression: `python -m pytest
  tests/test_build_mays_orders_transport_outputs.py -q` — **18 passed**.
- Hosted run: retry pending amended workflow commit/push. No Linux result
  claimed from the jobless first run.
- Terraform checks: not run locally; only the hosted builder will establish the
  requested full fmt/init/validate outcome.
- AWS/deploy/pin activation: none. Pin files and generated module were not
  edited manually.
- Git status: task changes only; other checkouts were not used.
- Classification: YELLOW pending hosted result.
- Resume: commit and push the amended workflow on this task branch, wait for
  the builder job,
  then capture run ID and complete logs including fmt/init/validate.
