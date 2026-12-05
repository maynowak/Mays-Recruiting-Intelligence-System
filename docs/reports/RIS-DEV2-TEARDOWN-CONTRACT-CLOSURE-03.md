# RIS-DEV2-TEARDOWN-CONTRACT-CLOSURE-03

## Outcome: lifecycle contract closed; current destroy remains disposition-blocked

This work completes the installer lifecycle contract for an explicitly
authorized, state-owned DEV2 teardown. It does not approve or perform Destroy.
No AWS resource/data mutation, Terraform Apply, pin activation, or Main merge
occurred. The former 274-delete plan remains non-applicable.

## Contract changes

- DEV2 teardown protection is available only in the `destroy` path for exact
  project/workspace `ris-dev2`, environment `dev`, AWS account `262370457690`,
  region `eu-central-1`, with explicit teardown intent and data/CloudTrail
  disposition references. It does not weaken plan, upgrade, install, or apply
  protections.
- The plan gate permits only pure deletes for Cognito resources under the RIS
  managed Cognito module and the generated Mays-Orders Cognito module in the
  same RIS workspace. Existing exact Health CloudFront allowlist remains
  delete-only. DNS/ACM, replacements, creates/updates, other CloudFront
  addresses, and non-DEV2 contexts remain blocked. Production-prefix checks
  remain active.
- Root Data is admitted only as a pure delete of the exact prior-state bucket
  name `ris-dev2-dev-data` in the fully authorized DEV2 lifecycle. It is not a
  general shared-resource exception. Evidence reviewed: zero object versions
  and delete markers, no runtime caller in repository wiring, and no external
  bucket policy/replication/access points/logging; DEV2 Lambda/IAM permissions
  are in the same workspace and remain part of the planned teardown.
- Before planning, installer now verifies the exact workspace already exists
  (does not create it), captures state lineage/serial and address inventory,
  and after planning requires unchanged state identity/address inventory and
  every destructive plan address to exist in that state. All gates are run and
  reported together; a failure stops before Apply.
- CloudTrail destruction is not enabled by the general teardown reference.
  The contract requires an explicit CloudTrail owner disposition reference
  declaring either `archive-and-source-emptied` or
  `delete-approved-and-source-emptied`. The source-empty assertion matters:
  versioned objects otherwise prevent bucket deletion. This task supplied no
  such retention/deletion decision, so CloudTrail remains protected.
- Data disposition has a separate required owner reference for the current
  DynamoDB, Cognito, DLQ and Health Public records. Evidence labels or
  DEV2-looking names alone are not authorization to delete them.

## One complete plan review

| Binding | Verified value |
|---|---|
| Branch / base HEAD | `feature/ris-mo-dsgvo-integration-05` / `4495925aef82fb5b58963db233ddcc8cc7194b5a` |
| AWS | profile `default`, account `262370457690`, region `eu-central-1` |
| Workspace / backend | `ris-dev2`; `ris-dev2-tf-state-dev`, `env:/ris-dev2/dev/terraform.tfstate`, lock table `ris-dev2-tf-lock` |
| State before/after plan | lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial **79** both times; **291** state addresses both times |
| Plan | `%TEMP%\opencode\ris-dev2-closure03-plan-workdirs\ris-dev2\dev\terraform\ris-dev2-destroy.tfplan` |
| SHA-256 | `8007c801c5ab5c66fab9371c088ead8e2ae0afe3c508d17d4a228d8cc55311ae` |
| Shape / scope | **0 add / 0 change / 274 delete / 0 replace**; all 274 destructive addresses were present in the verified state. This is the RIS workspace, including its generated `module.mays_orders[0]`; no separate Orders component state/teardown is implied. |
| Gate result | **BLOCKED — review-only, not valid for approval/apply** |

This single post-correction plan was checked against all installer gates. With
the exact DEV2 teardown scope enabled in focused guard verification,
`is_plan_safe` accepts the Cognito/Health deletes, and the shared-resource guard
accepts the exact Root Data delete plus explicit intent. The actual installer
run correctly did not activate those exceptions because required owner
disposition references were absent. It reported the outstanding blockers
together:

1. Missing `--dev2-data-disposition-ref` for current DEV2 records, identity,
   DLQ and Health Public versions.
2. Missing explicit CloudTrail owner choice/reference and source-empty evidence
   for the 11,853 existing versions. Archive-and-preserve or explicit deletion
   is still a CloudTrail-owner decision.
3. Accordingly, the Root Data DEV2-only path and protected-resource exception
   were not activated in the installer run. No guard was bypassed.

The saved plan hash is diagnostic evidence only. Any change to state, source,
dispositions or references requires a new plan and review. A later plan is
valid only when the owner decisions exist and all checks pass; stop before
actual Destroy.

## Single package of remaining data decisions

Read-only observations used with the historical reports are metadata-only; no
personal identifiers, row bodies, queue bodies, object keys/bodies, or log event
contents were emitted.

| Data group | Current evidence | One decision required |
|---|---|---|
| RIS DynamoDB | 29 rows total: APIProfiles 5, entitlements 2, partner applications 2, offer 1, agent catalog 4, WorkItems 15; all other scanned RIS tables empty. DEV2/test metadata appears on the scoped identity/application records and most WorkItems. One WorkItem has no tenant; offer and catalog seeds have no tenant. | Data owner confirms which rows are synthetic/disposable and authorizes cleanup, explicitly covering the tenantless WorkItem, non-tenant-scoped offer and Terraform-seeded catalog. Otherwise specify preservation. |
| Mays-Orders DynamoDB | 13 rows: 11 `PENDING`, 2 `CONFIRMED`; 10 dated Nov 18 and one each Nov 25, 26, 28, 2026. Historical synthetic-only evidence covers the older 10, not the later three. | Data owner disposition for all 13, with specific classification/approval for the three later rows. |
| Cognito | One enabled, confirmed DEV2 user; no identifier/attributes emitted. Historical synthetic-user creation/cleanup does not prove that the currently present account is that test user. | Owner confirms current user is DEV2 synthetic/test identity and approves deletion; otherwise preserve/transfer. |
| DEV2 DLQ | One visible message; 0 in-flight and delayed. Historical redrive/test evidence does not bind this current message to the historical synthetic one. | Queue/data owner disposition of the current message without body disclosure. |
| Health Public | Two versions, 0 delete markers, 1,004 bytes, dated Nov 16 and Dec 5. Historical reports describe Terraform-generated projections but do not bind these exact versions. | Confirm disposable/reproducible or approve preservation/deletion. |
| CloudTrail | 11,853 versions, 0 delete markers, 23,675,123 bytes, Nov 16–Dec 5; no expiry lifecycle. Both DEV2 and agent trails actively deliver management events, but neither logs data events and overlap does not establish historical duplication. | CloudTrail owner/security approver chooses a retention period and approved archive destination, then verifies archive and empties source (`archive-and-source-emptied`), **or** explicitly approves permanent deletion and source emptying (`delete-approved-and-source-emptied`). Provide one decision/reference. No stop-logging, archive, expiry, or deletion occurred. |
| Root Data | 0 object versions/delete markers; no runtime caller found; DEV2 Lambda/IAM still contains bucket permissions. Exact bucket is in this DEV2 workspace; no external/shared S3 attachment was found in the checked configuration. | Covered by the exact DEV2 lifecycle gate only; not a new general purpose review. Preserve the existing shared guard everywhere else. |

Submit the data-owner disposition reference and CloudTrail decision/reference
together with the overall explicit teardown authorization. Then create a fresh
plan through the existing installer, inspect its hash/state/scope, and stop
before Destroy approval or Apply.

## Tests

Focused regression command:

```text
python -m pytest tests/test_ris_installer.py tests/test_ris_plan_guard.py tests/test_shared_infra_guard.py -q
88 passed
```

Positive and negative coverage includes exact Root Data bucket handling,
generated Mays-Orders Cognito pure deletes, disallowed create/update/replace,
foreign projects/workspaces, DNS/ACM, non-allowlisted CloudFront, missing
workspaces, state serial changes, and no-apply behavior.
