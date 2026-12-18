# RIS-DSGVO-02B — Mays-Orders Provider Integration Review

> **Reconciled current status (2026-11-30):** This report's reviewed provider
> baselines and drafts below are historical. The active pin is
> `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`, not current Main or the
> consolidated Mays candidate `dc4d4a3`. The temporary `RIS-MO-OWNER/1`
> route/contract was reverted and is **WITHDRAWN / NOT CURRENT**. See section
> 7 and `../reports/RIS-MO-DSGVO-EVIDENCE-RECONCILIATION-09.md` for the
> source-bound capability reconciliation and separate provider change-request
> handoff. No real-data or production approval is implied.

**Status:** `RIS PRIVACY PROVIDER INTEGRATION READY FOR REVIEW` — STOP before implementation.
**RIS baseline:** `d8a7fffb112fc39ad839aef4a87e5722b521db1f`.
**Integrated Orders pin:** `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`.
**Current provider Main reviewed read-only:** `716a16590673cdb649df414c08fc0bf7814caac7`.
**Scope:** RIS documentation only. No tests, provider edits, runtime changes, pin change, deployment or legal/productive approval.

## 1. Provider capability and evidence

Mays-Orders is an independent provider. RIS must consume its supported contract; it must not reimplement Orders data discovery, export, or erasure.

| Capability | Provider contract/source | RIS implication |
|---|---|---|
| `inspect_subject` | `lambda/src/order_service.py::inspect_subject`; GSI2 `gsi2pk = SUBJECT#<subjectId>`, paginated query and (current Main) full item loads for consumer-scope and category summary. Internal dispatcher in `lambda/src/index.py`. | RIS must provide the provider-resolved subject reference, authenticate to the internal invocation boundary, and preserve `BLOCKED` rather than interpret an unavailable query as zero records. |
| `export_subject` | Provider-owned paginated GSI2 lookup and minimized export projection; returns schema version, operation ID, record count, orders, limitations, and `COMPLETED` / `PARTIALLY_COMPLETED` / `BLOCKED`. | RIS should store/return provider export through the authorized DSAR flow without logging payloads or claiming global export completeness from this provider response alone. |
| `erase_subject` | Provider-owned PREVIEW/EXECUTE and `ERASE` / `ANONYMIZE` / `RETAIN` policies, conditional subject/version writes, `skippedRecords`, `failedRecords`, and partial/blocking outcomes. | RIS must default to PREVIEW, require separately authorized explicit EXECUTE+policy, capture provider result as per-domain evidence, and map provider partial/blocking/failure to non-global completion. Do not execute on a retry or timeout without reconciliation. |
| Internal authorization | `index.py::_handle_internal` accepts only `privacy/inspect`, `privacy/export`, `privacy/erase` via direct Lambda invoke; no API Gateway privacy routes. `OrderService._require_privacy_auth` checks configured project, authorized flag, per-action permission and a constant-time token comparison against provider secret. Current Main resolves secret via `lambda/src/secret_provider.py` (provider configured; default ENV path remains). | RIS adapter needs a provider-approved IAM invoke principal and tightly scoped `authContext`, plus secret provisioning/delivery consistent with provider configuration. Do not place the secret in public API, order body, SQS message, logs, reports or durable operation record. Never assume HTTP API can call these internal actions. |

### Source distinction and outcome semantics

- The **integrated pin** contains the internal dispatch and core inspect/export/erase operations, but the reviewed RIS-created `AgentOrder` compatibility path has no subject index linkage. Pin anonymization clears customer fields and subject/index/description but does not clear all nested processing/agent data. It is not safe to attribute current-Main behavior or later reports to this pin.
- **Current Main** adds provider-side consumer/owner/actor identity separation and consumer-scoped privacy filtering, complete GSI2 pagination/full-item fetch, processing-result reporting/export controls, and anonymization removal of result/error/attempt and GSI3 attributes. It still does not remove embedded `agentOrder` in the reviewed anonymization update. The provider source itself, not historical report wording, controls this finding.
- Provider functions are synchronous direct-Lambda operations, not a durable operation API: response `operationId` is not evidence of a persisted/pollable operation ledger. `PREVIEW` is non-mutating; `EXECUTE` requires explicit policy. `BLOCKED`/`PARTIALLY_COMPLETED`, nonzero failed/skipped/retained counts or limitations are not `COMPLETED` for RIS global purposes. An HTTP/Lambda transport success is not a successful domain outcome.
- Provider reports are **historical evidence**, not present deployment proof. `MAYS-ORDERS-PRIVACY-SECRET-E2E-01.md` records a synthetic direct-invoke test with an ephemeral secret that was removed. `MAYS-ORDERS-PRIVACY-FINAL-E2E-ACCEPTANCE-01.md` records P-01–P-03 blocked by missing secret/invoke setup at that point; `MAYS-ORDERS-PRIVACY-FINAL-EVIDENCE-AND-DESTROY-01.md` later records historical synthetic acceptance and cleanup. None establishes today's RIS target deployment, durable secret wiring, IAM invoke grant or current data state.

### Provider evidence index (reuse; do not duplicate)

At the pin and current Main, source/tests to rely on are `lambda/src/index.py`, `lambda/src/order_service.py`, `lambda/src/order_types.py`, `lambda/tests/test_order_service.py` (privacy inspect/export/erase, auth, preview and consistency), `lambda/tests/test_index.py` (internal dispatch), `lambda/tests/test_ownership.py` (privacy scope/owner boundary), and current Main's processing privacy tests in `test_order_service.py`.

Existing provider reports: `MAYS-ORDERS-DSGVO-PRIVACY-CAPABILITY-01.md` (design contract, historical); `MAYS-ORDERS-DSGVO-PRIVACY-CORE-01.md`; `MAYS-ORDERS-DSGVO-PRIVACY-ERASURE-01.md`; `MAYS-ORDERS-DSGVO-PRIVACY-EXPORT-01.md`; `MAYS-ORDERS-DSGVO-PRIVACY-INTEGRATION-01.md`; `MAYS-ORDERS-PRIVACY-SECRET-E2E-01.md`; `MAYS-ORDERS-PRIVACY-FINAL-E2E-ACCEPTANCE-01.md`; `MAYS-ORDERS-PRIVACY-FINAL-EVIDENCE-AND-DESTROY-01.md`; `MO-ORDER-ERASURE-LEDGER-P3E-01.md`; and `MO-ORDER-DATA-MIGRATION-P3-PLANNING-01.md`. The older capability/integration reports contain superseded design or branch-era findings; use their exact baseline/HEAD and do not present them as current Main facts.

## 2. RIS integration gaps (not provider feature gaps)

1. **Create-time subject binding:** RIS `agents/orders/real.py::RealMaysOrdersAdapter._create_body()` sends its allowlisted OrderV1 body over the existing HTTP `/orders` contract; it does not send a trusted subject reference. The current provider derives `subjectId` from its own verified JWT subject and rejects body-provided identity. If RIS calls with its own service identity, the indexed subject is that provider token's principal, not automatically the RIS data subject. The integrated pin's AgentOrder route also lacks demonstrated GSI2 linkage. RIS currently has no supported contract to bind the independently resolved RIS/Jobsearch subjectRef to the Orders row. Do not pass a client-supplied subjectId or reinterpret actor/owner identity.
2. **Privacy adapter absent:** RIS has no demonstrated caller for the provider's direct-Lambda internal actions, no provider IAM invoke integration, and no configured/verified secret-delivery path. The provider feature exists; RIS consumption is missing.
3. **Lifecycle semantics absent:** RIS operation orchestration does not yet translate provider PREVIEW/EXECUTE, per-domain results, limitations, counts, retry/timeout ambiguity and partial status into durable resumable outcomes. Do not retry EXECUTE blindly: the provider `operationId` is not shown as a durable reconciliation handle.
4. **Coverage and proof:** no RIS synthetic XRepo test proves a RIS-created order is discoverable/exportable/erasable through the provider at an exact provider SHA. Historical provider acceptance is not that evidence and does not prove deployment configuration.
5. **Policy choices remain open:** whether provider `ANONYMIZE` is sufficient when `agentOrder` persists, and required treatment of legacy unindexed Orders, must remain explicit. RIS must surface unresolved/excluded records, not recreate provider logic.

## 3. Proposed RIS adapter contract (design only)

Implement later in RIS's existing resumable privacy operation path; keep the provider operation in Mays-Orders and use the pin unless a separately approved version change occurs.

- **Create path:** use a provider-approved authenticated service contract to bind the already-resolved canonical RIS subjectRef to the Order. Current public `/orders` contract does not expose trusted subject delegation. Until provider contract supports and tests that binding, RIS must mark Orders subject linkage `BLOCKED/UNAVAILABLE`; never post a client identity or claim coverage. See separate provider CR draft below.
- **Invoke:** invoke provider Lambda only through an approved service role/IAM resource scope. Send action + minimal payload + server-created auth context; secret material comes from an approved runtime secret source, is not persisted with the DSAR operation, and is excluded from logs/errors. The exact provider project/environment and per-action permissions must be bound server-side. No new RIS route that exposes internal provider actions.
- **Inspect/export:** call provider `privacy/inspect` or `privacy/export` with the resolved subjectRef and action-specific authorization. Preserve response status, counts, categories/limitations and operation ID; export payload is sensitive and delivered only through the existing authorized DSAR response path.
- **Erase:** request PREVIEW first and persist only minimized preview evidence; EXECUTE requires explicit human/approved policy gate and approved `ERASE`/`ANONYMIZE`/`RETAIN`. A PREVIEW response does not authorize EXECUTE by itself. Until an explicit decision and provider capability, RIS must not select policy.
- **Map results:** `COMPLETED` is provider-domain success only if no failed/skipped/retained records or limitations conflict with the requested outcome. `PARTIALLY_COMPLETED` remains partial; `BLOCKED` remains blocked; transport errors/timeouts become `UNKNOWN/RECONCILIATION_REQUIRED`, not failure-safe retry or success. `RETAIN` is retained, never erased. Do not auto-retry EXECUTE absent durable idempotency/status lookup.
- **Evidence:** record provider name, exact immutable source pin, action, opaque local operation reference, provider operationId, outcome/counts, timestamps and evidence level. No subjectId, secret, exported payload, raw order body or customer data in logs/receipt. Provider response alone does not prove deployment SHA/configuration.

## 4. Separate Mays-Orders provider change request — DRAFT / NOT SUBMITTED

**CR-MO-PRIVACY-RIS-SUBJECT-DELEGATION-01** asks Mays-Orders owners to define a versioned trusted service-to-service contract that lets an authorized RIS service bind an approved opaque subjectRef on create and invoke `inspect_subject`, `export_subject`, and `erase_subject` without pretending the RIS service JWT is the data subject. Proposed provider-owned touchpoints for assessment (not an instruction to edit): `lambda/src/index.py`, `lambda/src/identity.py`, `lambda/src/order_service.py`, `lambda/src/order_types.py`, relevant IAM/Terraform inputs and provider API/integration docs. Reuse/extend `lambda/tests/test_index.py`, `test_order_service.py`, `test_ownership.py`, and provider integration tests. Acceptance should cover service identity distinct from data subject, subject binding rejected from untrusted public body, tenant/consumer scope, least-privilege direct invoke, secret lifecycle, all create/privacy operations, backward compatibility, and explicit timeout/idempotency/reconciliation semantics. Do not add a public body field or weaken JWT owner checks.

Related **CR-MO-PRIVACY-ANONYMIZE-COVERAGE-02** asks provider owners to decide and, if accepted, implement/test whether `ANONYMIZE` must remove or sanitize embedded `agentOrder` fields. Proposed provider-owned touchpoint is `lambda/src/order_service.py::erase_subject` and original coverage in `lambda/tests/test_order_service.py` (including processing privacy tests); update provider data/API documentation only if the provider owner changes the contract. Current Main removes processing result/error/attempt data but leaves `agentOrder`; RIS must not edit or work around this provider behavior. Existing owner fields/authorization and retention semantics require provider-owned review. Required test evidence should inspect the complete residual item and preserve approved ownership/retention behavior.

The provider reports describe operation IDs but no durable operation ledger/status endpoint is established in the reviewed source. If RIS requires safe retry/status reconciliation, include this as a provider-contract question in CR-01 or a separately scoped provider CR after provider-owner review; do not assume it exists. These are drafts only, not filed or approved.

## 5. DSGVO-03…07 orchestration correction

| Package | Corrected scope / status | Gate |
|---|---|---|
| **03 Provider Contract Compliance** | Reuse provider inspect/export/erase and original tests; confirm exact provider SHA/contract, subject linkage, auth/invoke/secret, response semantics, legacy limits. No duplicate Orders engine. | Provider owner response to CR-01/02; approved identity and policy; no pin upgrade in this package. |
| **04 RIS Privacy Adapter** | Add only RIS-side adapter/orchestration, secret reference handling, scope binding, preview/execute gate, status mapping, timeout reconciliation and minimized evidence. | Provider-supported interface and separately authorized RIS implementation. |
| **05 XRepo Integration Tests** | Use provider original suites plus RIS synthetic adapter/contract tests at exact pins; verify create→inspect→export→preview→authorized execute, negative auth, tenant isolation, partial/blocking and no blind retry. | Isolated runner and exact source SHAs; synthetic only; no live provider state. |
| **06 Unified Privacy QA** | Reuse RIS Unified QA and existing native provider tests; pin provenance matrix; process isolation; fail closed on missing/skipped provider/RIS boundary. Historical acceptance reports are reference evidence only. | CI owners authorize workflow updates; tests do not imply deployment/legal approval. |
| **07 Review/Acceptance** | Review integrated evidence and unresolved statuses across RIS + provider; no real data, deployment, or production acceptance in this documentation task. | Named service/security/privacy/release reviewers; separate implementation and operational authorizations. |

**Final stop:** `RIS PRIVACY PROVIDER INTEGRATION READY FOR REVIEW`. This means review-ready design and identified provider/RIS ownership boundaries; it is not implementation-ready, provider approval, legal approval, or evidence of a currently configured/live deployment.

## 6. DSGVO-02C source-based correction (2026-11-28)

The subsequent Order Data Boundary review supersedes broad assumptions in this draft where the actual producer path is more specific. RIS serializes AgentOrder into `orderDescription`; the integrated Orders reader validates it, stores that text and an internal `agentOrder` copy, and dispatches `input.data`. That payload is opaque domain data, not necessarily metadata. RIS persists WorkItem payloads/results and sends result bodies in `ORDER_RESULT` when configured. The Orders public projection permits `orderDescription` and `processing.result`. Therefore the immediate gap is payload minimization and end-to-end data lifecycle evidence, not automatically a new global subject map or generalized provider delegation feature.

Narrow **CR-MO-PRIVACY-RIS-SUBJECT-DELEGATION-01** to a conditional provider contract need: first establish which verified JWT principal the RIS Orders API uses and whether Orders subject linkage is required for the applicable DSAR. The integrated pin has no demonstrated GSI2 linkage for this AgentOrder route; current provider Main is a separate source and must not be substituted for the pin. Do not implement generalized delegation absent this demonstrated need.

Keep **CR-MO-PRIVACY-ANONYMIZE-COVERAGE-02** conditional and provider-owned: current Main leaves embedded AgentOrder/identity fields, which matters if payloads contain personal data and ANONYMIZE is the selected provider action. First minimize the payload and verify exact-pin behavior; then define/test provider residual fields. Existing RIS inspect/export/erasure endpoints remain the entry points; no privacy AgentOrder. See [`DSGVO-02C-ORDER-DATA-BOUNDARY-AND-LIFECYCLE.md`](DSGVO-02C-ORDER-DATA-BOUNDARY-AND-LIFECYCLE.md). Final boundary status: `PARTIAL`.

## 7. Evidence Reconciliation 09 — current pin and candidate correction

- The provider owns working `privacy/inspect`, `privacy/export`, and
  `privacy/erase` operations at active pin `db4f9e7`; they are internal direct
  Lambda actions, not public HTTP routes. Existing native tests are
  `lambda/tests/test_order_service.py` (`TestPrivacyInspect`,
  `TestPrivacyExport`, `TestPrivacyErase`), `test_index.py`, and
  `test_ownership.py`. The existing pinned Unified run records 240 Mays Lambda
  tests passing. The exact-pin XREPO rerun passed 134 tests and 4 subtests.
- `db4f9e7` lacks the later persistent erasure ledger and complete removal of
  nested AgentOrder/processing/result data on anonymization. These are actual
  provider-version gaps for any scope that requires those properties.
- Consolidated candidate `dc4d4a3` already implements the opt-in HMAC
  pseudonymized transactional ledger and expanded anonymization removal;
  Mays' post-revert Lambda suite passed 587 tests. It is not the active pin,
  the ledger is disabled by default, and no retention period is approved.
- Generated module evidence in the RIS workspace is source `c0b39d4`, so it is
  correctly BLOCKED against selected pin `db4f9e7`. Do not describe this
  artifact as generated from the active pin.
- Temporary owner-assertion findings and the `RIS-MO-OWNER/1` draft contract
  in prior sections are historical only; the Mays route and verifier were
  reverted. The temporary RIS/Mays 59-test / 5-XRepo result is NOT CURRENT.

### Separate provider handoff

**CR-MO-DSGVO-09A — candidate extension adoption review:** Mays-Orders owners
to assess/release the already implemented `dc4d4a3` ledger and complete
anonymization against `db4f9e7`, preserving default-off behavior and making no
TTL/retention claim absent policy approval. This requests owner review and
version disposition, not duplicate implementation.

**CR-MO-DSGVO-09B — conditional subject linkage:** only if scope changes to
real personal-data processing, define a provider-supported, versioned trusted
subject-binding and internal privacy-operation contract. Keep public routes
Cognito-JWT authenticated; do not trust body identity or use an IAM-only
public route. Until accepted at a separately selected pin, end-user DSAR
coverage for that scope remains blocked. The current synthetic RIS-owned
Orders Reader proof does not require this new public provider route.

These are documentation handoffs to the independent Mays-Orders stream; owner
acceptance and release are pending. RIS adapter, IAM/secret wiring, and durable
operation orchestration remain RIS-owned work. Full evidence and limits:
[`../reports/RIS-MO-DSGVO-EVIDENCE-RECONCILIATION-09.md`](../reports/RIS-MO-DSGVO-EVIDENCE-RECONCILIATION-09.md).
