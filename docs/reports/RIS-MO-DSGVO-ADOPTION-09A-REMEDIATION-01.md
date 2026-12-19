# RIS-MO-DSGVO-ADOPTION-09A — remediation and provider change requests

**Status: BLOCKED; no adoption acceptance.** Baselines: RIS `b3fb8a4`;
Mays candidate `ae24b696da17cff0d0896577c9f1857853bcec8b`. The active Orders
pin remains `db4f9e7`. No provider source was changed.

## RIS-owned corrections and focused recheck

- Removed the runner's pre-test candidate Lambda ZIP rebuild. It modified the
  detached candidate checkout and invalidated Builder provenance.
- Corrected invocation: capability business data now comes from WorkItem
  `payload`; source `workId` travels separately. Updated existing worker,
  entitlement, and invocation fixtures to follow verified synthetic privacy
  contracts and use the injected registry.
- Corrected privacy-evidence baseline verification to compare Git-normalized
  objects under `core.autocrlf`; refreshed all nine active evidence pairs with
  the existing installer workflow.
- Focused RIS recheck: **80 passed, 1 skipped** across health, multi-agent,
  worker, invocation, privacy material, candidate-bound contract, and runner
  tests. The scope skip is the candidate contract test outside an XRepo job.
  The refreshed RIS worker ZIP is `9a5b4ad4…`; it is distinct from the
  candidate-generated Orders module artifact.

## Cause classification

| Cluster | Classification | Evidence / disposition |
|---|---|---|
| RIS health/worker/multi-agent failures | RIS contract mismatch plus stale evidence | Full WorkItem metadata reached capability validation; `reference.echo` correctly rejected it. Invocation fixed; focused tests pass. |
| RIS evidence baseline on Windows | Test-environment checkout normalization | CRLF worktree bytes differed from Git objects under `core.autocrlf=true`; verifier now compares Git-cleaned object IDs. |
| Mays Builder provenance failures in original run | RIS runner defect | Runner rebuilt ZIP in exact detached candidate checkout. Rebuild removed; recheck provenance is VERIFIED. |
| Mays symlink test | Test-environment privilege limitation | Windows `WinError 1314`; symlink privilege unavailable. No test was skipped or weakened. |
| Mays artifact/encoding/reproducibility failures | Provider-owned Builder defects | Cognito backup rebuilt SHA differs; UTF-8 Terraform is read as CP1252; repeated generated trees/ZIPs are nondeterministic. |
| Mays module/output/privacy/SQS expectation failures | Provider contract/test drift | Original assertions disagree with generated output for ledger variables/outputs, IAM/SQS wiring, privacy-secret wiring, README, and external-Cognito output/tag counts. |
| Builder errors in Unified recheck | Unresolved; exact trace needed | Unified records 47 errors as well as 19 failures. Direct guarded exact-candidate originals give 121 passed/13 failed. Keep these results distinct; request provider reproduction with complete output. |
| Installer BLOCKED at 80 PASS | Required coverage unavailable | `test_terraform_validate` skips after any failed `terraform init -backend=false`. Unified blocks non-loopback network, so Terraform provider installation is unavailable; validation remains uncovered. |
| Historical RIS baseline failures | Not newly waived or declared fixed | This checkpoint reran only affected groups; no global suppression or baseline waiver. |

## Mays-Orders change requests — provider-owned

1. **MO-CR-09A-01 (P0), Windows symlink test:** preserve the security assertion
   without requiring ungranted `SeCreateSymbolicLinkPrivilege`, or document and
   provide an approved privileged test environment. Do not silently skip it.
2. **MO-CR-09A-02 (P0), Cognito backup reproducibility:** make generated
   `build_cognito_backup_zip.py` produce a byte-identical ZIP to the source
   artifact; normalize ordering, timestamps, and host-dependent content.
3. **MO-CR-09A-03 (P0), text encoding:** use explicit UTF-8 or byte-safe scans
   for generated Terraform/text. `test_no_original_repo_dependency_in_terraform`
   currently raises CP1252 `UnicodeDecodeError` on Windows.
4. **MO-CR-09A-04 (P0), deterministic packaging:** repeated builds must yield
   byte-identical trees and ZIPs, with normalized ZIP metadata and timestamps.
5. **MO-CR-09A-05 (P0), Builder contract reconciliation:** reconcile original
   tests and generated behavior for module selection, ledger variables/outputs,
   IAM/SQS wiring, README SQS notice, privacy-secret wiring, and external
   Cognito output/tag counts. State the authoritative contract and add
   candidate-owned regression coverage; do not delete/weaken assertions.
6. **MO-CR-09A-06 (P0), installer coverage:** retain required Terraform
   validation and supply a controlled offline/cache-backed provider install, or
   emit an explicitly environment-blocked outcome. Current skip masks missing
   validation coverage.
7. **MO-CR-09A-07 (P0), Unified Builder reproduction:** reproduce exact
   candidate originals in the Unified process and resolve 47 errors separately
   from 19 failures. Attach untruncated output and Python/Terraform versions;
   current direct guarded run differs (121/13 versus Unified 68/19/47).

## Evidence and disposition

- Original full candidate report
  [`RIS-MO-DSGVO-ADOPTION-09A-UPGRADE-7941833.json`](RIS-MO-DSGVO-ADOPTION-09A-UPGRADE-7941833.json)
  remains BLOCKED; full `UPGRADE_GATE` was not rerun.
- Affected Mays profile recheck
  [`RIS-MO-DSGVO-ADOPTION-09A-MAYS-MODULE-RECHECK.json`](RIS-MO-DSGVO-ADOPTION-09A-MAYS-MODULE-RECHECK.json): provenance VERIFIED;
  Lambda 587/587, seed tools 28/28, Cognito backup 2/2; Builder FAIL and
  installer BLOCKED.
- Original generated Orders-module artifact proof remains 9/9 in the original
  report. The new RIS worker ZIP hash is separate and does not replace that
  proof or establish adoption.
- Rerun affected Builder/installer and RIS groups after provider remediation;
  run full `UPGRADE_GATE` only once causes are reconciled. No gate weakening,
  exclusions, provider pin change, AWS mutation, deployment, or main merge.
