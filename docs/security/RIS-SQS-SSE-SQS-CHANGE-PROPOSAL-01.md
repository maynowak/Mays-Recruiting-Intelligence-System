# RIS-SQS-SSE-SQS-CHANGE-PROPOSAL-01

**Status:** `IMPLEMENTED LOCALLY AND VALIDATED — NOT PLANNED OR APPLIED`
**Baseline:** master orchestration commit `8977cc6`; branch `feature/ris-dsgvo-compliance-01`
**Architecture target:** SSE-SQS for all five queues; no blanket CMK. This is already confirmed and is not being reconsidered.

## Scope

Prepare the minimal Terraform source change to align `terraform/modules/sqs/main.tf` with the confirmed SSE-SQS target. This package changes no queue names, retention, redrive, visibility timeout, tags, IAM, outputs, provider constraints, or generated module. It does not authorize an apply, AWS mutation, deployment, or scanner suppression.

Affected resources (all currently set `kms_master_key_id = "alias/aws/sqs"`):

| Trivy row | Terraform resource | Current source | Proposed source |
|---|---|---|---|
| `AWS-0135` | `aws_sqs_queue.work_queue` | `main.tf:11` | `sqs_managed_sse_enabled = true` |
| `AWS-0135` | `aws_sqs_queue.dlq` | `main.tf:25` | `sqs_managed_sse_enabled = true` |
| `AWS-0135` | `aws_sqs_queue.agent_cv_queue` | `main.tf:35` | `sqs_managed_sse_enabled = true` |
| `AWS-0135` | `aws_sqs_queue.agent_ats_queue` | `main.tf:50` | `sqs_managed_sse_enabled = true` |
| `AWS-0135` | `aws_sqs_queue.agent_match_queue` | `main.tf:65` | `sqs_managed_sse_enabled = true` |

The exact intended edit for each resource is:

```diff
-  kms_master_key_id = "alias/aws/sqs"
+  sqs_managed_sse_enabled = true
```

The AWS provider is already constrained by `terraform/main.tf` to `hashicorp/aws ~> 6.0`; the repository lockfile remains authoritative. The sibling `terraform/modules/agent_transport/main.tf` already uses `sqs_managed_sse_enabled = true` for both its dispatch queue and DLQ. Do not add a provider, run `init -upgrade`, or hand-edit generated Mays-Orders files.

## Remaining preconditions before plan/apply or risk closure

Before any plan/apply or final risk disposition, the package owner must:

1. Confirm queue ownership and payload/use classification, including whether `agent_ats_queue` is unused as documented; retain that evidence even if unused.
2. Review the exact diff and local Terraform validation under the locked provider selection.
3. Generate a reviewed plan only in an explicitly identified installation context; this proposal does not identify or authorize an AWS account, profile, backend, workspace, or state.
4. Stop if the plan replaces/deletes a queue, changes unrelated resources, or has unexplained drift. Any plan must be newly reviewed and separately approved before apply.
5. Preserve queue/DLQ retention, redrive, producer/consumer IAM, message minimization, and incident access as independent controls.

The separately requested local-only implementation approval was explicitly granted in the continuation conversation on 2026-11-29. The five resource blocks now set `sqs_managed_sse_enabled = true` and no longer set `kms_master_key_id`. No Terraform plan/apply was run; no live queue attributes were queried. Source inspection does not establish deployed state or queue usage.

Local validation: root `terraform fmt -check -recursive` passed; root `terraform validate` passed with existing deprecation warnings. Root provider lock remains unchanged (`hashicorp/aws 6.67.0`); `terraform init -backend=false` reused that selection. To validate the root, the repository-required pinned Mays-Orders module builder regenerated the previously incomplete ignored module. Its isolated temporary-module validation selected `hashicorp/aws 6.74.0` under the generated module's `>= 6.0.0` constraint. No `init -upgrade` was run and no root provider selection changed, but this isolated provider resolution is recorded as a deviation from the no-provider-upgrade guardrail; do not repeat provider resolution without review. The temporary/generated module is ignored and not part of the SQS source change.

## Validation and evidence after a separately approved implementation

- Focused local checks: `terraform fmt -check -recursive`, `terraform init -backend=false`, and `terraform validate`, using the existing provider lock without upgrade.
- Review a fresh plan for the explicitly approved context; require no replacement/deletion and no unrelated changes. Do not apply as part of this package.
- Run the existing exact-SHA security workflow. Keep all five `AWS-0135` scanner rows visible and report their disposition; do not configure a suppression or claim Trivy clearance merely because source matches SSE-SQS.
- Record exact commit, plan/configuration provenance, focused validation, security run/report, owner evidence, and separate implementation/apply authorization.

## Approval separation

| Gate | State |
|---|---|
| Architecture target | **CONFIRMED:** SSE-SQS, no blanket CMK. |
| Queue/resource-owner evidence | **OPEN:** use, payload classification, IAM/redrive/retention proof and named owner records. |
| Terraform implementation approval | **GRANTED for local source change/validation only** by the user in this continuation; no plan/apply authority. |
| Plan/apply authorization | **NOT GRANTED:** requires a separately identified context, reviewed plan, and explicit approval. |
| Scanner disposition | **OPEN:** all five Trivy findings remain visible; no suppression or gate exception. |
