# RIS-MAYS-ORDERS-LINUX-BUILDER-QA-01 Execution Log

## Final checkpoint — PASS

- Status: **PASS — hosted Linux builder completed.**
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
- Hosted run `47154368037` on `c75e801a7af1100e0e932dd2a500f5d632d343c2`:
  actual Ubuntu `linux_amd64`, Python 3.14.10, Terraform 1.17.0. The wrapper
  cloned the exact upstream HEAD `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`,
  generated the `ris-dev2-mays-orders` module, and the full builder reported
  `fmt -recursive: OK`, `fmt -check: OK`, `init -backend=false -input=false
  -no-color: OK`, and `validate -no-color: OK` / `Success! The configuration
  is valid.` No WinError occurred. The job exited 1 only because the workflow's
  extra postcondition required a clean upstream clone; inspection of the pinned
  builder shows its normal build regenerates the tracked
  `lambda/dist/lambda.zip` in that disposable clone. This is generated build
  output, not an upstream source edit. A follow-up changes the assertion to
  confirm exact HEAD and report clone status, and creates the Terraform plugin
  cache directory before initialization (the first attempt emitted a harmless
  cache-dir warning).
- First standalone workflow run `47153641567` had no jobs/logs (workflow-file
  registration issue); the supported existing `ci-cd.yml` dispatch was used.
- Final hosted run `47154717356` on commit
  `3ede06e3c7c068fc78e598a2d24f6f45d002420d` completed successfully:
  https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47154717356
  Job `Mays-Orders module builder (Linux)` passed on Ubuntu 26.04 `linux_amd64`
  with Python 3.14.10 and Terraform 1.17.0. The documented command completed
  for `ris-dev2`; upstream source HEAD was exactly
  `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`. Evidence log:
  `docs/reports/evidence/RIS-MAYS-ORDERS-LINUX-BUILDER-QA-01-run-47154717356.log`.
  Builder output confirms component name `ris-dev2-mays-orders`, patch-free
  upstream contract, and successful generation. Terraform gates:
  `fmt -recursive: OK`; `fmt -check: OK`; `init -backend=false -input=false
  -no-color: OK` / “Terraform has been successfully initialized!”;
  `validate -no-color: OK` / “Success! The configuration is valid.” The
  disposable upstream checkout reports only ` M lambda/dist/lambda.zip`, its
  expected regenerated archive; HEAD remains the exact pinned SHA. No WinError.
- Run `47154368037` was the initial Terraform-pass run whose added cleanliness
  assertion failed because of that archive regeneration. The final jobless
  standalone-workflow attempt was `47153641567`; it was replaced with the
  task-gated job in registered `.github/workflows/ci-cd.yml`.
- Terraform checks: not run locally; only the hosted builder will establish the
  requested full fmt/init/validate outcome.
- AWS/deploy/pin activation: none. Pin files and generated module were not
  edited manually.
- Git status: task changes only; other checkouts were not used.
- Classification: **GREEN for requested hosted module-builder verification**.
- No deployment, AWS CLI operation, Terraform plan/apply, pin change, or
  generated-module hand edit. Workflow defaults on main/PR/manual dispatch are
  preserved; the added job is gated to the task branch.
