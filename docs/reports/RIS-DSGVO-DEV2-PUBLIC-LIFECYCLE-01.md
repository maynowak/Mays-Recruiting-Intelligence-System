# RIS-DSGVO-DEV2-PUBLIC-LIFECYCLE-01

**Baseline:** `d43b5d622c90d958caaddc47cc24c32a7298db29`  
**Code checkpoint:** `fc0dea4`  
**Branch:** `feature/ris-mo-dsgvo-integration-05`  
**Status:** **LOCAL SYNTHETIC PASS / PRODUCTION BLOCKED**

## Scope and safety

This checkpoint reuses the existing C1A `ProfileOnlyErasureExecutor`, C1B
`DocumentErasureIntegration`, operation/checkpoint repository, write-freeze
repository, and fenced S3 interfaces. It does not change AWS, Terraform,
feature-flag values, provider pins, Jobsearch federation, or RIS-DEV. The
existing 228-test privacy/profile evidence was rerun and retained; the hosted
DynamoDB Local evidence was neither modified nor replaced.

## Results

- `POST /me/erasure?mode=preview` now performs identity-scoped read-only
  inventory for supported partner-profile categories, user profile, and
  applications. Read failures are `UNKNOWN`; unsupported categories are
  enumerated. Unknown/unsupported categories never become a count of zero and
  keep `inventoryComplete=false`.
- The route accepts `mode=execute`, `mode=resume`, and `mode=inspect`. Request
  bodies permit only an idempotency key or operation ID; subject identity is
  derived exclusively from the verified RIS JWT and active partner/tenant
  binding. The durable coordinator uses the existing operation and freeze
  repositories and existing C1A/C1B components.
- Synthetic route test performs Preview → Execute → simulated process exit
  after C1A checkpoint persistence → service/repository reconstruction →
  Resume → Inspect. It confirms versioned S3 objects and delete markers are
  removed before CV metadata, the same operation ID is retained, and remaining
  unsupported G5 categories keep the result `PARTIAL` rather than claiming
  full erasure.
- Adversarial checks cover foreign operation inspect (404), body identity
  override (400), idempotent replay, parallel same-subject execute requests
  (freeze allows one active operation), and explicit incomplete categories.
- R08-A2 synthetic transaction tests cover create/update/delete receipt puts
  in the same mutation transaction and receipt-condition failure rollback for
  all three operations. Production receipt emission remains disabled pending
  retention/legal decisions.

Focused selection: **256 passed, 326 subtests passed, 0 failed, 0 skipped**.
It includes the prior 228 privacy/profile cases plus route, CRUD atomicity,
API-contract, and related regressions. `git diff --check` passes.

## Explicit production boundary

`_build_public_erasure_lifecycle()` remains fail-closed and returns unavailable:
the existing `FencedS3VersionedAdapter` is explicitly local/test-only, and no
approved production fencing/quiescence adapter is present. Thus these tests
prove the route and persisted synthetic C1A/C1B lifecycle composition, not a
deployed public execution path. Existing operation repository, freeze, S3
phase, S3 execution, quiescence, upload-ticket, and receipt flags remain
disabled. No AWS credentials, real S3 data, or DEV2 resources were used.

Preview also remains inventory-incomplete by design: current supported counts
cover partner profiles/CV metadata, UserProfile, and ApplicationV1. Credentials,
API profiles, work items, S3 versions, system records, and privacy receipts
are explicitly unsupported pending complete identity-scoped read-only
inventories. No category is represented as empty without evidence.

## Separate handoffs retained

The Mays-Orders provider request and the 17-row Gitleaks credential-owner
decision sheet remain separate and unchanged. No provider-owner delivery,
credential disposition, scanner suppression, or secret-value disclosure is
claimed.
