# RIS-MO-DSGVO-EVIDENCE-RECONCILIATION-09

**Status:** Evidence reconciled; provider change request prepared for the
independent Mays-Orders development stream. No provider functionality was
implemented in this RIS task.  
**RIS source:** `feature/ris-mo-dsgvo-integration-05` @ `7e0ec39`.  
**Mays consolidated code baseline:** `dc4d4a3` on
`feature/mo-dsgvo-integration-05-candidate`; later documentation-only
reconciliation commit `8af486e` (candidate is not an active provider pin).  
**Active RIS Mays-Orders pin:** `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`.

## 1. Evidence hierarchy and version separation

| Source | What it proves | What it does not prove |
|---|---|---|
| Active provider pin `db4f9e7…` in `installer/mays-orders-builder.pinned.json` and the `integrated` test-version map | Exact pinned source; native provider tests and current XRepo contract run below | Does not inherit later Mays-candidate changes, deployment state, or real-data approval |
| Consolidated Mays candidate `dc4d4a3` | Existing candidate extensions and their local source/test evidence; branch remains separate from the active pin | Not a release, not the configured RIS pin, and not a live/deployed feature set |
| Original RIS/Mays integration proof | Cognito-authenticated, synthetic Addition round-trip through the RIS Orders Reader and pinned Mays module | No approval for real personal data; no direct Mays API or general privacy-adapter acceptance |
| Temporary RIS-MO-OWNER/1 run | Historical code/test result only | Not a supported contract: Mays route/implementation was reverted and is absent from both `dc4d4a3` and `db4f9e7` |

The test-version map and builder pin both select `db4f9e7`. The existing
generated-module manifest in the RIS workspace instead records Mays source
`c0b39d4`; the Unified runner correctly reports that module artifact as
**BLOCKED** when the selected provider version is `db4f9e7`. Do not treat that
generated candidate artifact as the active pinned module. The Mays runtime,
tests and Terraform source at `dc4d4a3` match the pre-assertion candidate source
`c0b39d4` (apart from a terminal newline in `terraform/modules/api/main.tf`);
the candidate remains distinct from the active pin.

## 2. Existing Mays-Orders functions and original tests

### Active pin `db4f9e7`

The pin already contains provider-owned `privacy/inspect`, `privacy/export`,
and `privacy/erase` actions in the Lambda's **direct-invoke** dispatcher,
subject-index lookup through GSI2, authorization checks, PREVIEW/EXECUTE
semantics, export projection, and conditional mutation behavior. These are not
public HTTP routes. The public order routes remain Cognito-JWT authenticated.

Original Mays tests to reuse:

- `lambda/tests/test_order_service.py`: `TestPrivacyInspect`,
  `TestPrivacyExport`, `TestPrivacyErase` (including authorization, preview,
  pagination and anonymization cases).
- `lambda/tests/test_index.py`: internal privacy-action dispatch and
  authorization context.
- `lambda/tests/test_ownership.py`: ownership/privacy boundary and public
  projection behavior.
- The existing pinned Unified result records **240/240 Mays Lambda tests**
  passing at the exact `db4f9e7` source. It is source/test evidence, not live
  deployment evidence.

The exact Mays pin does **not** contain the later persistent erasure-ledger
extension. Its `ANONYMIZE` mutation removes customer name/email, subject/GSI2
linkage and `orderDescription`, but does not establish removal of every nested
AgentOrder/processing/result field. The provider's own original tests do not
close that residual-data gap.

### Consolidated candidate `dc4d4a3`

The consolidated Mays source already contains, and locally tests:

- An opt-in persistent erasure ledger. Order mutation and pseudonymized HMAC
  event recording are transactional; missing ledger/key/configuration fails
  closed. The feature remains disabled by default, with no TTL or approved
  retention period.
- Expanded `ANONYMIZE` removal of subject/consumer/owner/actor links, GSI2/GSI3,
  AgentOrder/dispatch/work bindings, processing/result fields and description,
  in the same atomic ledger mutation.
- Native privacy inspect/export/erase and consumer-scope coverage retained and
  extended.

Evidence: the exact post-revert Mays Lambda suite passed **587 tests**;
`compileall` passed; the deterministic Lambda bundle was rebuilt. The
consolidated candidate report also records focused ledger (8), OrderService
(75), runtime/restore contract (2), and combined synthetic privacy/ledger
(1) results. These are local candidate results, not evidence that the
extensions are in the active `db4f9e7` pin, deployed, enabled, or backed by an
approved retention policy.

## 3. Unified QA evidence reused / refreshed

- Existing `docs/reports/RIS-MAYS-ORDERS-UNIFIED-TESTSUITE-19F2.results.json`
  is a historical `FULL` run. Its Mays Lambda group passed 240 tests at the
  exact integrated source; the aggregate profile is **BLOCKED**, not a full
  suite PASS. Builder/installer failures and unrelated RIS failures remain as
  recorded in that report.
- After the Mays route revert, the existing `XREPO_CONTRACT` profile was run
  with the exact clean Mays `db4f9e7` checkout and the existing version map.
  Result: **134 passed, 0 failed/skipped, 4 subtests passed**; Mays source
  provenance `VERIFIED`; profile `PASS`. The detailed runner JSON is
  `docs/reports/RIS-MO-DSGVO-EVIDENCE-RECONCILIATION-09-XREPO.results.json`.
- The same runner records the generated module artifact as **BLOCKED** because
  its manifest source is `c0b39d4`, not selected pin `db4f9e7`; this does not
  invalidate the XRepo source-contract test group but prevents claiming that
  artifact as pin-valid.
- The earlier 59-test / 5-cross-repository-test owner-assertion result used
  the temporary Mays route and is **NOT CURRENT**. The 5 owner-assertion tests
  are not part of the current pin-based Unified profile and must not be cited
  as acceptance evidence.
- No new test suite was added. No live tests, AWS calls, Terraform plan/apply,
  deployment, provider-pin change, or main merge occurred.

## 4. Reconciled provider requirements / handoff

### Current synthetic-only integration

The original integration proof uses Cognito in front of the RIS Orders API and
the RIS-owned Orders Reader path. It is a synthetic Addition round-trip and
explicitly grants no approval for real personal data. There is no current need
to introduce a new public Mays route or cross-system human-subject assertion
for that tested scope. Keep all public Mays API routes Cognito-JWT protected;
the reverted `AWS_IAM`-only `/delegated/orders` route is not an accepted design.

### CR-MO-DSGVO-09A — candidate extension adoption review

For the independent Mays-Orders development owners: review the already
implemented `dc4d4a3` persistent ledger and complete anonymization behavior
against the active `db4f9e7` source, then provide a provider-owned disposition
on release/version adoption and original-test coverage. This is an adoption /
review request, **not a request to reimplement** code already present in the
consolidated candidate. Preserve default-off behavior; do not add TTLs or
retention periods without an approved policy. RIS will not change the active
pin in this task.

### CR-MO-DSGVO-09B — conditional subject linkage for any future personal-data scope

Only if the product scope changes from the existing synthetic/no-real-PII
boundary: define a provider-supported way to bind an approved opaque subject
reference to RIS-created orders and invoke provider privacy actions without
trusting body-supplied identity or equating a service principal with the human
subject. Keep public HTTP APIs Cognito-authenticated; do not add an IAM-only
public route. The provider owner must select the supported Cognito/internal
service boundary, authorization, versioning and original tests. Until approved
and available at a separately selected pin, end-user DSAR coverage for those
orders remains `BLOCKED/UNAVAILABLE`; no identity mapping is inferred.

CR-09A/09B are documentation handoffs to the standalone Mays-Orders owner
stream; owner acceptance/release is still pending. Existing RIS-side adapter,
secret/IAM wiring, and resumable lifecycle gaps remain RIS-owned integration
work, not Mays provider features.

## 5. Overall status

**PARTIAL / SYNTHETIC ONLY.** The provider's native privacy operations are
already implemented and tested at the active pin. The consolidated candidate
has additional ledger and anonymization code with local evidence, but those
extensions are not the active provider pin and remain disabled pending policy
and release decisions. No new public API route is required or accepted for the
current synthetic integration. Real personal-data processing and complete
cross-repository DSAR remain unapproved/unproven.
