# Installer Plan, Run and Metadata Contract — RIS reference

**Authoritative contract:** Mays Orders AWS, `docs/contracts/INSTALLER-PLAN-AND-METADATA-CONTRACT.md`.
**Pinned at:** `maynowak/mays-order-aws` commit `b6ecd5bb748f53d5a41d803a5fce5baed2f1a729`
(branch `feature/mo-qa-ephemeral-lifecycle-policy-01`, based on the accepted consolidation revision
`ae3037b` = PR #22; adds §14 *Ephemeral QA infrastructure policy*). Read the file at the pinned commit,
not on `main`: `main` (`e9e2926`) does **not** contain the report gates the contract describes (§10).

RIS does not own this contract and must not copy its rules into a second definition. This page only states how RIS applies it.

## What RIS applies

| Contract topic | RIS implementation | Status |
|---|---|---|
| Product root | `.ris-installer/` is the RIS product root; the run structure is the common logical contract | DOCUMENTED |
| Durable saved plans | `RisInstallContext.plans_dir` = `<workdir-base>/<project>/<env>/plans/`, a sibling of the wiped `terraform/` workdir | ENFORCED (MO-INSTALLER-PLAN-METADATA-CONSOLIDATION-01) |
| Plan output (plan and apply) | absent `--out` → `<plans_dir>/<workspace>-plan.tfplan`; relative `--out` → `<plans_dir>/<value>`; absolute as given | ENFORCED (`_plan_output_path`) |
| Saved-plan apply | `_verify_saved_plan` resolves `--out` by the same rule, then checks approval and SHA-256 | ENFORCED |
| Module entry point | `python -m installer` runs `installer.ris.main` | ENFORCED (previously exited 0 without action) |
| Run identity / manifest for RIS plans | none; RIS has no plan manifest and no sequence numbering | GAP (see below) |
| Orders artefact pins | `mays-orders-clone.pinned.json` (5cf50a0) and `mays-orders-builder.pinned.json` (db4f9e7) differ | GAP — owner decision |
| Dead run-artefact module | `installer/artifacts.py` (`RunArtifacts`) is not used by the CLI | GAP — decide wire or remove |
| Execution boundary order | RIS applies a saved plan through `_verify_saved_plan` → guards → `runner.run_and_get_result`; there is no `terraform init`-then-boundary sequence equivalent to the Orders `_verify_execution_boundary` | GAP (see 5) |
| Destroy manifest requirement | RIS `destroy` has no manifest; it relies on the shared-infra guard, approval ref and expected-identity flags | GAP (see 1) |
| Drift evidence binding | RIS has no manifest `drift_status`; the Orders 01E rule cannot be expressed | GAP (see 1) |

## Gaps (explicit)

1. **No RIS plan manifest.** RIS cannot bind a saved plan to account, backend, state serial or lineage beyond the runtime checks (`--expected-state-serial/-lineage`, `--approved-plan-sha256`). Adopting the Orders manifest is a design decision, not part of this consolidation.
2. **Two Orders commit pins** (`5cf50a0` clone, `db4f9e7` builder). They describe different Orders revisions. Not changed here.
3. **Artefact hash check is warning-only** (`build_mays_orders_module.py`). Not changed here.
4. **`artifacts.py` is dead code.** Its run-directory behaviour is documented, not active.
5. **No execution boundary equivalent.** The Orders contract requires `terraform init` → boundary
   (workspace, state binding, manifest/checksum) → execute. RIS verifies approval + SHA-256 and
   expected identity/state flags before execution, but its checks are per-command, not a single boundary.
   Aligning RIS would need a design decision; not done here.
6. **RIS destroy cannot be described as contract-conformant.** The contract requires a manifest for
   destroy; RIS has none. Until RIS adopts a manifest, its destroy path is a documented product-specific
   difference, not an implementation of the contract's destroy rules.

## Ephemeral QA infrastructure policy (RIS application)

Orders contract §14 is the authoritative operating rule. RIS applies it with the existing installer and
does not restate the full text.

- Development and regression run locally or in CI. A live RIS stack is built only for a prepared live test.
- One contiguous window per QA cycle: `package → plan → apply → verify → functional E2E → destroy →
  residual audit`, with the owner approval before `apply` and before `destroy` (shared teardown).
- No unused QA installation between development phases. `project_name` (= Terraform workspace) and
  `plans_dir` are dedicated per cycle; historical QA workspaces, states and saved plans are not reused.
- After a passed QA, prepare the destroy run immediately through the existing `destroy` path: safety
  gate on the generated destroy plan, shared-teardown approval (`--approval-ref`), expected
  serial/lineage (`--expected-state-serial`, `--expected-state-lineage`) where available. RIS destroy
  has no plan manifest (gaps 1/5/6 above); this rule does not claim one.
- On failure: establish the actual state and resources first (`--state-command list|inventory`, provider
  reads), then prepare a controlled cleanup. No repeated recovery while billable resources keep running.
- After cleanup, audit residuals: no QA resources in state, no resources carrying the QA project name,
  QA buckets/queues/log groups removed or empty, backend lock released.
- Protected: shared backend bucket and lock table, other workspaces' state history, production
  (`mays-ris`, dedicated Jobsearch pool) and foreign installations.
- Not covered: automatic deletion/expiry routines, approval bypass, `-destroy`/`-target` shortcuts.

## Relevant RIS commands (existing)

Positional command: `validate`, `plan`, `apply`, `preflight`, `install`, `state`, `destroy`, `package`, `lock`
(`python -m installer --help`, `installer/ris.py` `build_parser`).

```bash
python -m installer --help
# plan: stored under plans_dir; absent --out => <workspace>-plan.tfplan
python -m installer --project-name <PROJECT> --environment dev plan --out <name-or-abs>.tfplan
# saved-plan apply: verify approval and SHA-256 before any AWS call, then apply the exact file
python -m installer --project-name <PROJECT> --environment dev apply --out <name-or-abs>.tfplan \
  --apply-saved-plan --approval-ref <ref> --approved-plan-sha256 <64-hex> --yes
```

A relative `--out` is resolved against `plans_dir` for both `plan` and saved-plan `apply`.

## Alignment status (last check)

Orders contract revision `57c0fab8`: run membership fail-closed, single plan artefact, execution
boundary after init, destroy manifest required, 01E refresh evidence. RIS applies the plan-directory
and plan-resolution rules (§1–3 of the contract) and documents the remaining differences above.
No RIS behaviour was changed by the Orders integration.
