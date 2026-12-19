# RIS-JOBSEARCH-DSGVO-CLOSURE-03 — Closure Checkpoint

> **Superseded status — Closure-04 (2026-11-30):** The current execution
> decision and evidence are recorded in
> [`RIS-JOBSEARCH-DSGVO-CLOSURE-04.md`](RIS-JOBSEARCH-DSGVO-CLOSURE-04.md).
> It supersedes the partner-route proposal below: Jobsearch is approved only
> to locally validate the existing kernel-auth `POST /me/erasure` route. Its
> dedicated Cognito issuer does not match that route's configured RIS issuer,
> so the Jobsearch integration is STOPPED pending a demonstrated compatible
> verified-token/owner-binding contract. Do not treat the earlier proposed
> `/v1/partner/me/erasure` as approved.

**RIS baseline:** `411801b8c97fd5f6b0f38dc7b3d69c609e914a25`  
**Jobsearch baseline:** `9c5b3b8ae47220d1b3aa340492b8c850044361c5` (separate checkout; unchanged)  
**Mays-Orders active pin:** `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` (unchanged)  
**Outcome:** local RIS privacy changes implemented and focused tests PASS; deployment, activation, partner erasure endpoint, complete account export, and generated-module validation remain PARTIAL/BLOCKED.

## RIS-owned privacy closure

- The existing `/v1/partner/me/privacy/inspect` and `/export` handlers now include per-purpose current consent state; export also includes paginated consent event history using the existing `ConsentRepository` and verified partner/user scope. Consent-store failures are `UNAVAILABLE`, not an empty history, and make the aggregate export `PARTIAL`.
- Aggregate account export remains `PARTIAL` whenever ready CV file bytes are available only through separate short-lived downloads. Metadata completeness is reported independently; the endpoint does not claim that CV bytes are embedded.
- Existing `POST /me/erasure` lifecycle remains the sole erasure implementation. A regression test verifies a registry tenant conflict is rejected before constructing or invoking erasure. No parallel erasure path was added.

## Approval decision required — partner account erasure

**Do not implement `/v1/partner/me/erasure` yet.** The current RIS API route is `POST /me/erasure`; Jobsearch calls the absent `POST /v1/partner/me/erasure`. Approval must explicitly choose the public route and bind this exact security contract:

1. API Gateway-verified Cognito JWT only; derive subject from verified `sub`, issuer from verified `iss`, and client identity from verified `client_id`/audience. Never accept owner or tenant identifiers from the body or browser headers.
2. Resolve the partner application server-side from the verified client identity; require the registry entry to be `ACTIVE`, and require the registry tenant to agree with any verified tenant claim. Resolve the active API profile and credential using the existing dual-auth boundary and verify their ownership against this same partner/tenant/issuer/subject scope.
3. Require an explicit erasure capability/permission attached to the active partner credential/profile; do not infer permission from login or general API access.
4. On authorization success, invoke the existing `PrivacyErasure` lifecycle and its ordering, idempotency, ledger, and partial-result semantics. No second deletion engine and no silent route alias.
5. Deny missing/invalid identity or permission and all foreign partner/tenant/profile/credential bindings before mutation. Keep the route and UI feature disabled until approval and synthetic contract tests pass.

## Jobsearch change orders (no Jobsearch code changed)

1. **P0 Erasure UX/contract:** keep the existing action opt-in and disabled. Before any destructive request, fetch and display a current data-derived preview from an approved RIS contract (categories/counts and exclusions); require exact `LÖSCHEN`; invalidate the preview after relevant account changes; deny foreign-owner context; show partial completion and retry/resume/error states honestly. Replace the success-only mocked E2E with preview, wrong confirmation, foreign-owner, denial, partial failure, and retry cases. Do not call `/v1/partner/me/erasure` until the route/auth decision above is approved.
2. **P1 CV pagination:** update `api/_lib/ris/cvsHandler.mjs` to cap each upstream request at the RIS maximum of 50; implement cursor pagination or explicit next-page handling without silently truncating lists. Test requested limits below/at/above 50, cursor forwarding, and final-page behavior.
3. **P1 Account access/export:** provide an account-level inventory/export flow for profile, CV metadata and separately downloadable CV bytes, applications, current consent and history, and relevant derived data. Include Jobsearch-local/session-held account data (or disclose its exact omission and a separate export mechanism). Surface source failures/omissions as partial/unavailable, never as empty or complete. Do not label per-application export as full account export.

## Builder and test evidence

- Pin file still selects `db4f9e7`; ignored generated-module manifest still records source `c0b39d4…`. Existing `python -m installer.build_mays_orders_module --project-name ris-dev2 --force` cloned/checked out the exact pin but failed contract validation for missing required inputs `erasure_ledger_enabled` and `erasure_ledger_hmac_secret_arn`. Existing generated target was preserved. No hand-edit, provider change, installer change, or bypass was used.
- Backend-free Terraform validation remains blocked because the generated module schema does not accept those two configured inputs. No AWS-backed Terraform operation was attempted.
- Focused privacy/erasure set: **53 passed**. Expanded partner binding, consent, CV storage, ApplicationV1 and privacy set: **149 passed**.
- Existing Unified Testsuite `RIS_NATIVE`: **BLOCKED**; group `ris_native` reports 3,333 passed, 17 failed, 144 skipped, 455 passing subtests. Report: `RIS-MAYS-ORDERS-UNIFIED-TESTSUITE-19F2.results.json`. Module provenance is also BLOCKED because generated source `c0b39d4…` differs from selected pin `db4f9e7…`; worker bundle hash differs from the runner's recorded expected hash. The full-suite failures/skips are not represented as a privacy-profile pass.
- Live synthetic acceptance was prepared only as a plan; it was not run. Separate approval is required for live partner binding and any live account operation.

## Stop conditions retained

ATS and Analysis remain `INACTIVE`. All consent, erasure, freeze, upload-cutover and other enforcement switches remain OFF. No AWS mutation, production activation, pin change, provider adoption, Jobsearch edit, or Main merge occurred.
