# O-RIS-UPGRADER-B07 — Controlled OLD Cleanup

**Local result:** `PASS — READY FOR ORCHESTRA C`
**Base:** `0406854`
**Live cleanup:** `NOT RUN / NOT AUTHORIZED`

No AWS reads or mutations, CodePipeline execution, Terraform backend/state access,
destroy plan, destroy apply, or Main merge was performed during implementation.
The B07 CodePipeline stages remain **default-disabled**. No live cleanup result
is claimed.

## DID / DONE / NEXT

| Step | Result | Implementation/evidence |
|---|---|---|
| B07.1 reuse destroy/protection | **DONE** | `scripts/upgrade/cleanup.py` reuses `installer.ris.is_plan_safe` and `installer.shared_infra_guard.evaluate_plan`. Both must allow the exact Terraform destroy plan. Shared resources fail closed; no new state-edit or cleanup architecture was introduced. |
| B07.2 KEEP/REMOVE | **DONE** | Exact resource-address inventory from owner-provisioned OLD SecureString. Every KEEP must have transfer/external ownership evidence and be absent from OLD state. Every REMOVE must be owner-confirmed OLD-only, have V2 dependency clearance, and meet backup/GDPR disposition requirements. Identity/Cognito, DNS, ACM, CloudFront and shared destructive actions are protected. |
| B07.3 acceptance/rollback | **DONE** | Requires digest-valid B06 partner acceptance with every B06 group PASS, digest-valid completed V2 write-release/runtime evidence, plus an explicit rollback-window-close approval, reference and timestamp. Any missing/failed gate blocks cleanup. |
| B07.4 scoped saved plan | **DONE** | Owner-provided OLD account/region/backend and exact source archive+SHA are required. State must equal the approved REMOVE set exactly; KEEP must already be transferred out. Plan digest, OLD state lineage/serial, config digest and evidence digests are recorded. Only exact `delete` actions matching REMOVE are accepted. |
| B07.5 CodeBuild/manual approvals | **DONE** | Optional dedicated cleanup CodeBuild role/projects. Pipeline order: rollback closure approval → OLD cleanup plan → exact-plan manual approval → one apply → verification/report. Apply re-fetches owner config and revalidates the same saved plan against state/evidence; no automatic cleanup follows an earlier failed upgrade. |
| B07.6 verify/report | **DONE** | Post-apply state must contain zero managed OLD resources; a new destroy-only verification plan must have no actions. Compact report includes destroyed and remaining KEEP resources, owner cost estimates, retention/GDPR references, evidence digests, and states that AWS resources/costs were not independently discovered. |
| B07.7 local Pipeline validation | **PASS** | All **19** Pipeline buildspecs parse as YAML; all build commands pass Bash syntax checks; all **36** inline Python heredocs compile. Terraform root and upgrade Pipeline validate locally and format checks pass. B07 tests statically check stage ordering/artifact inputs and outputs, plus config/plan/apply/verify failure paths. |
| B07.8 local suite, commit, push | **PASS** | Full suite: **3376 passed, 145 skipped, 455 subtests passed** (one pre-existing timestamp deprecation warning). Commit/push follows only after all final local checks pass. No Main merge. |

## Owner prerequisites (intentionally absent here)

Before enabling B07, the owner must supply the OLD-account cleanup role and its
scope/trust evidence; OLD account/region, backend bucket/key/lock table; SSM
SecureString name; exact OLD Terraform source archive and SHA-256; full OLD
Terraform variables and digest; complete exact-address KEEP/REMOVE inventory;
KEEP transfer receipts; V2 dependency clearance for every REMOVE; backup
retention and GDPR clearances; per-resource cost estimates/evidence; successful
B06 and V2 write-release artifacts; and rollback-window closure reference/time.
These are not inferred from the current RIS checkout or AWS.

Cleanup is still a destructive live operation and needs the owner to enable the
optional B07 stage, run the Pipeline, review the exact scoped plan, and approve
it. This local result is not deployment authorization or live acceptance.
