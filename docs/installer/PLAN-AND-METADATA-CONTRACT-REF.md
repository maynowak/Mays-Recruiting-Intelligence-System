# Installer Plan, Run and Metadata Contract — RIS reference

**Authoritative contract:** Mays Orders AWS, `docs/contracts/INSTALLER-PLAN-AND-METADATA-CONTRACT.md`.
**Pinned at:** `maynowak/mays-order-aws` commit `27506ee` (branch `feature/mo-installer-plan-metadata-consolidation-01`; file at that commit).
Until that branch is merged to Orders `main`, read the file at the pinned commit, not on `main`.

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

## Gaps (explicit)

1. **No RIS plan manifest.** RIS cannot bind a saved plan to account, backend, state serial or lineage beyond the runtime checks (`--expected-state-serial/-lineage`, `--approved-plan-sha256`). Adopting the Orders manifest is a design decision, not part of this consolidation.
2. **Two Orders commit pins** (`5cf50a0` clone, `db4f9e7` builder). They describe different Orders revisions. Not changed here.
3. **Artefact hash check is warning-only** (`build_mays_orders_module.py`). Not changed here.
4. **`artifacts.py` is dead code.** Its run-directory behaviour is documented, not active.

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
