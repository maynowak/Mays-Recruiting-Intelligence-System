# RIS-INSTALLER-PLAN-METADATA-CONSOLIDATION-01 — EXECUTION LOG (RIS side)

**Date:** 2026-11-30 · **Branch:** `feature/ris-installer-plan-metadata-consolidation-01` · **Base:** `origin/main` `f4e08ed`
**Note:** the local `main` checkout of this repository is divergent (12 local commits, not pushed; 280 remote commits not pulled). It was not modified. All work is on a worktree from `origin/main`.
**Mode:** EXISTING_CONTRACT_CONSOLIDATION. No AWS, no Terraform plan/apply/destroy, no state change, no main merge.

## Phase A — reconciliation (code read on origin/main)

Read-only audit of `installer/artifacts.py`, `identity_context.py`, `terraform_runner.py`, `orchestrator.py`, `ris.py`, `backend.py`, `state_mirror.py`, `shared_infra_guard.py`, `__main__.py`, and RIS runbooks/parameters. Findings:

| # | Finding | Evidence |
|---|---|---|
| 1 | `python -m installer` called a non-existent `RISInstaller.main`; exit 0, no action | `installer/__main__.py` (old) |
| 2 | Relative saved-plan `--out` resolved against cwd on apply, against the wiped runner workdir on plan | `ris.py` `_verify_saved_plan`, `_resolve_plan_path` |
| 3 | `_ensure_isolated_workdir` deletes `terraform/` on every new invocation; a plan written there is gone for the next process | `ris.py` `_ensure_isolated_workdir` (`shutil.rmtree`) |
| 4 | `installer/artifacts.py` (RunArtifacts, sanitize, retention) is dead code outside tests | grep; `tests/test_ris_installer.py` only |
| 5 | Two Orders commit pins: clone `5cf50a0`, builder `db4f9e7` | `installer/mays-orders-*.pinned.json` |
| 6 | Orders artefact hash mismatch is a warning only | `build_mays_orders_module.py` |
| 7 | RIS has no plan manifest and no sequence numbering | absence in code |

## Phase B/C — directory and metadata contract

RIS applies the Orders contract by reference: `docs/installer/PLAN-AND-METADATA-CONTRACT-REF.md` pins `maynowak/mays-order-aws` commit `27506ee`. The RIS product root stays `.ris-installer/`; the run structure is the common logical contract. Durable plan location is `plans_dir`.

## Phase D — minimal consolidation (existing routines only)

| Change | File |
|---|---|
| `python -m installer` delegates to `installer.ris.main` | `installer/__main__.py` |
| `RisInstallContext.plans_dir` (durable, sibling of `terraform/`) | `installer/ris.py` |
| `_plan_output_path` — one resolution rule for plan and apply | `installer/ris.py` |
| `_cmd_plan` writes to `plans_dir` | `installer/ris.py` |
| `_verify_saved_plan(..., plans_dir=)` and `_cmd_apply_saved_plan` pass `ctx.plans_dir` | `installer/ris.py` |

Not changed (decision pending): `artifacts.py` wiring or removal; Orders pin conflict; warning-only artefact hash; RIS manifest adoption.

## Phase E — regression and compatibility

| Check | Result |
|---|---|
| `tests/test_plan_metadata_consolidation.py` (new, 8 tests) | 8 passed; 1 collection error on the unchanged base (expected) |
| `tests/test_ris_saved_plan_apply.py`, `test_shared_infra_guard.py`, `test_ris_installer.py` | 94 passed after test-double and contract-expectation update (see below) |
| Full RIS `tests/` suite, changed branch | 3294 passed, 137 skipped, **6 failed** |
| Full RIS `tests/` suite, unchanged `origin/main` | 3286 passed, 137 skipped, **6 failed** |
| Failure set comparison | **identical** 6 pre-existing failures (missing built `terraform/lambda.zip`, orchestrator argument ordering, lambda packaging exclusions, profile provenance) |

Test changes that are deliberate:

- `FakeCtx` in `tests/test_ris_saved_plan_apply.py` gained `plans_dir` (the test double mirrors the new context attribute; it only reads it).
- `tests/test_shared_infra_guard.py`: `test_plan_reads_relative_out_from_runner_workdir` renamed to `test_plan_reads_relative_out_from_plans_dir`; expectation changed from the wiped runner workdir to `plans_dir` (contract change). The guard still reads the exact file terraform wrote.

## Phase F — documentation

- New: `docs/installer/PLAN-AND-METADATA-CONTRACT-REF.md` (pin and applied rules).
- New: this execution log; audit entry in `docs/AI_AUDITLOG.md`.

## Gaps that remain

1. No RIS plan manifest (design decision).
2. Two Orders pins (`5cf50a0` vs `db4f9e7`) — owner decision.
3. Artefact hash check warning-only.
4. `installer/artifacts.py` dead code — wire or remove (owner decision).
5. Local `main` divergence in the RIS clone (12 local commits, not pushed) — owner decision before any reset or push.

## Resume point

CI on the exact pushed head via draft PR; decide gaps 1–4.

## Follow-up 2026-12-01 — contract pin update and CI gate (FINAL-CONSOLIDATION-02, RIS side)

- **Pin:** `docs/installer/PLAN-AND-METADATA-CONTRACT-REF.md` now pins `maynowak/mays-order-aws`
  `57c0fab83c7dcb4539acbe9cd8a9e30e28114cfd` (contract after the 01A-01E integration).
- **Documented differences (unchanged behaviour):** no plan manifest, no single execution boundary,
  no drift-evidence binding, destroy not contract-conformant.
- **Tests at this head:** 4 installer suites 94 passed; full suite 3294 passed / 6 failed / 137 skipped
  (identical failure set to `origin/main`: 3286 / 6 / 137).
- **CI:** job `installer-plan-tests` added to `Ground Zero CI` (existing workflow). Head `fb0ad63`,
  run 46575293451 SUCCESS (2/2 checks). The full suite is intentionally not part of the gate.
