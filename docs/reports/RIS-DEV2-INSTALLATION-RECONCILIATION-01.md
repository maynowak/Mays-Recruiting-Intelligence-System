# RIS-DEV2-INSTALLATION-RECONCILIATION-01

**Read-only observation:** 2026-12-07  
**Requested baselines:** DSGVO `69e649ad4a5c99492f7bf14645da0dc45eb65b05`;
Upgrade `65e16d0a7deb79e55ff64d129d58a2f0f54a9819`  
**AWS scope:** account `262370457690`, principal
`arn:aws:iam::262370457690:user/devnemo`, `eu-central-1`  
**Disposition:** **RIS-DEV2 is currently uninstalled (empty state), with retained
bootstrap/archive resources. `ris-dev-old` is a distinct, currently populated
source installation—not a renamed DEV2 target.**

## Executive determination

The requested DEV2 backend object was read in memory and summarized without
printing state values or output values. It has the historical DEV2 lineage
`a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial **88**, Terraform 1.17.0, and
**zero resource blocks/instances/outputs**. Its latest S3 object version is
`l7a1251EZR2l6HZks6bJvH9lKQo5vONT`, written `2026-12-06T08:00:51Z`.

The current populated resources are instead managed under the independent
`ris-dev-old` backend and state: lineage `f8d2714f-ff09-433d-1f87-0074d2c735d4`,
serial **12**, 258 managed state blocks / **261 managed instances** (275 total
state resource blocks including non-managed/data records), with embedded
`module.mays_orders[0]`. This matches the Upgrade repository's explicit
`ris-dev-old` → `ris-dev2` direction: OLD is the source; DEV2 is the proposed
target. The upgrade config explicitly says the target is not assumed to be
installed/live and requires separate owner-verified identity/backend inputs.
No evidence supports treating OLD resources as DEV2 resources or as a completed
target migration.

Therefore this is not “partially present DEV2” and not just alternate naming:
**DEV2's managed runtime is absent; its bootstrap and one residual archive
bucket remain; a separately named OLD source installation is actively
provisioned.** The state lineage/resource mapping is clear. Human data-owner,
archive steward and cleanup-owner assignments are not present in the evidence
and remain unresolved.

## Chronological reconciliation

| Date | Evidence | Reconciled interpretation |
|---|---|---|
| 2026-11-09 | `RIS-DEV2-STACK-DESTROY-01` / audit log: approved historical destroy removed 177 managed resources; state serial 30→36, same DEV2 lineage, zero resources. State bucket and lock table were intentionally retained. | First complete teardown; not the final state because a later rebuild is documented. |
| 2026-11-14 | `MO-RIS-RISDEV2-STATE-FORENSIC-01`: serial 36 / zero resources, unchanged lineage, same backend/key; no separate Orders state. | Correctly reconciled the post-November-9 empty DEV2 state at that date. |
| 2026-11-16 and later November | `docs/AI_AUDITLOG.md`: a separate 227-create DEV2 rebuild was applied, reaching serial 53 / 242 resources; subsequent live reports show serial 58/243, 64/266 and later serial 79. | DEV2 was later reinstalled; November-9 “destroyed” reports became historical. |
| 2026-12-05 | `RIS-ORCHESTRA-DEV2-FULL-LIFECYCLE-01-PHASE-A-PLAN.md` and audit entry: exact DEV2 state serial 79 / 274 managed resources; a 274-destroy plan was made but marked blocked/not approved/not applied. Data dispositions and safety guards remained open. | At the end of the recorded Phase A check, DEV2 still had a populated state. This report is not evidence of an apply. |
| 2026-12-06 07:56:55–08:00:51 UTC | Current DEV2 S3 state-version metadata shows sequential shrinking versions, ending at 8,708 bytes; latest state parses as serial 88 / zero resources. CloudTrail Event History records 20 `DeleteTable`, 10 `DeleteQueue`, and 2 `DeleteUserPool` events attributed to `devnemo` between 07:56:55 and 08:00:07 UTC. | A second destructive teardown occurred after the Dec-5 plan-only report. CloudTrail confirms selected deletions and actor; the checked-in Dec-5 report says no apply and no later apply/approval record was found in the reviewed audit trail. The authorization/provenance gap must be reconciled by the operator/owner; CloudTrail actor attribution is not proof of approval. |
| 2026-12-06/07 | Exact DEV2 state object now has serial 88 / zero resources. Direct name-scoped reads find no DEV2 Lambda, API, Cognito pool, DynamoDB runtime tables, SQS queues, IAM role, or stack. DEV2 lock table remains `ACTIVE`; state bucket remains versioned. | DEV2 runtime is currently uninstalled; bootstrap remains. State lineage remains recognizable, not replaced by a new state. |
| 2026-12-06/07 | Upgrade `docs/AI_AUDITLOG.md` records a distinct OLD recovery apply and synthetic fixture under `ris-dev-old`; current OLD state parses at serial 12 / 261 managed instances. AWS Resource Explorer and direct Lambda/table/queue/bucket reads corroborate OLD-prefixed resources. | Current resources belong to the separate `ris-dev-old` source state, not the DEV2 target. Upgrade work remains an OLD-source → DEV2-target plan, not completed migration. |

## Installation and ownership tuples

### DEV2 target — currently empty

| Field | Verified value |
|---|---|
| Account / region / principal | `262370457690` / `eu-central-1` / `devnemo` |
| Project / workspace | `ris-dev2` / `ris-dev2` |
| Backend | S3 `ris-dev2-tf-state-dev`; lock table `ris-dev2-tf-lock` |
| Effective key | `env:/ris-dev2/dev/terraform.tfstate` |
| State object | latest version `l7a1251EZR2l6HZks6bJvH9lKQo5vONT`; modified `2026-12-06T08:00:51Z`; 8,708 bytes |
| State identity | lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`; serial 88; Terraform 1.17.0 |
| State contents, metadata only | 0 total resource blocks, 0 managed blocks/instances, no output names |
| Remaining DEV2-named assets | State bucket; `ris-dev2-tf-lock` (`ACTIVE`, ItemCount 2; tag `Project=ris-dev2`); `ris-dev2-cloudtrail-archive-262370457690` (created Dec 5; tags `Project=ris-dev2`, `Owner=ris-dev2`, `Purpose=cloudtrail-90-day-archive`). `ris-dev2-trail` is not returned by CloudTrail `list/describe`; no trail status exists for it. Archive bucket has SSE-S3 (`AES256`), no versioning status enabled, and no lifecycle configuration. |

The retained archive bucket is not treated as disposable. Its data/retention
owner is indicated by the bucket tag; current object contents and a named human
steward were not inspected/established. No object/version listing, purge,
bucket deletion, lock-table item read or cleanup was performed.

### `ris-dev-old` source — currently populated, separate state

| Field | Verified value |
|---|---|
| Project / workspace | `ris-dev-old` / `ris-dev-old` |
| Backend | S3 `ris-dev-old-tf-state-dev`; lock table `ris-dev-old-tf-lock` (`ACTIVE`, PAY_PER_REQUEST, ItemCount 2) |
| Effective key | `env:/ris-dev-old/dev/terraform.tfstate` |
| State object | latest version `gWlBzYOUZFt1QwIkiqduF8gCCpZZpzb5`; modified `2026-12-07T07:37:36Z`; 883,910 bytes |
| State identity | lineage `f8d2714f-ff09-433d-1f87-0074d2c735d4`; serial 12; Terraform 1.17.0 |
| State contents, metadata only | 275 total blocks, 258 managed blocks / 261 managed instances; 20 DynamoDB tables; API, Lambda, IAM, SQS, S3, Cognito, CloudTrail and monitoring resources; embedded Mays-Orders module; no attribute/output values disclosed |
| Current audit/resource corroboration | OLD Lambda/table/queue/S3 resources resolve; `ris-dev-old-trail` exists and is logging, latest successful delivery `2026-12-07T18:41:47+01:00`, no reported delivery error at query time |

The Upgrade source config names `ris-dev-old` as source and `ris-dev2` as
target. Mays-Orders is embedded in OLD's Terraform state; the checked-in
Upgrade report found no separate Orders state. This establishes Terraform
state ownership, not data-owner approval or permission to operate, migrate or
destroy the data/resources.

## Resource and cost evidence

- Exact Resource Explorer tag query `tag:Project=ris-dev2` returned only the
  DEV2 lock table and tagged CloudTrail archive bucket. Direct name-scoped
  service lists likewise find no DEV2 runtime. A plain-text Explorer search
  returned cross-project rows and is not used as ownership evidence. OLD
  resources were independently verified under OLD names, OLD tags, and the OLD
  state; Explorer `LastReportedAt` is only inventory metadata.
- The state bodies were downloaded only to an approved temporary path, parsed
  in-process, and the temporary files removed. Only Terraform version,
  lineage/serial, counts, resource types/addresses and output **names** were
  emitted; no state attribute, output value, secret, credential, row, object
  key or document content was printed or committed.
- Cost Explorer for 2026-12-01 through 2026-12-06 is account-wide. Both
  `Project=ris-dev-old` and `Project=ris-dev2` tag filters returned no cost
  groups; this is not proof of zero cost (allocation-tag activation, billing
  lag and untagged charges are not resolved). The account-wide daily service groups sum to approximately
  **USD 0.543** over that interval, including USD 0.09 tax and USD 0.04 Cost
  Explorer charge. Largest observed daily groups include S3 up to USD 0.103,
  CloudTrail up to USD 0.063 and Secrets Manager about USD 0.013; those are not
  attributable to DEV2 or OLD from this query.
- Current likely cost-bearing inventory is the active OLD runtime/state/trail,
  retained DEV2 and OLD state/lock infrastructure, and the DEV2-named archive
  bucket. No reliable DEV2-versus-OLD cost allocation or monthly run-rate can
  be asserted. The OLD plan-readiness estimate (<USD 2 expected / <USD 5
  conservative for a four-hour test) is a proposal, not a quote or measured
  current charge.

## Authority, responsibility and stop conditions

The records establish the DEV2 and OLD Terraform state boundaries and the
CloudTrail actor for sampled DEV2 deletion events. They do **not** establish a
named accountable resource/data owner, an approved Dec-6 destroy authorization,
an archive disposition, or a current live-test/cleanup window. The Dec-5
plan-only report and Dec-6 CloudTrail deletion events are an evidence gap that
must be referred to the approving operator/owner; do not infer retroactive
approval or edit historical evidence.

No install, restore, state push/import/migration, Terraform init/plan/apply,
activation, AWS mutation, cleanup, data access, or RIS-DEV operation was
performed. Preserve both state buckets, both lock tables, the DEV2-named archive
bucket and all OLD resources. Next permitted step is owner-confirmed
responsibility/provenance reconciliation and, if requested, a separately
scoped read-only inspection. No restoration or cleanup is implied.

**Last read-only check:** 2026-12-07, account `262370457690`, `eu-central-1`.
**Temporary environment:** DEV2 runtime absent from state/current name-scoped
inventory; bootstrap/archive remain. OLD is separately active/populated under
its own backend. **Cleanup owner/deadline and live-test window:** not established.
**RIS-DEV:** not queried or changed.
