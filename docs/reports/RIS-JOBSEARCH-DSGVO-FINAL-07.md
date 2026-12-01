# RIS-JOBSEARCH-DSGVO-FINAL-07

**Date:** 2026-12-01  
**Baseline:** `c3b1b9d`  
**Scope:** deterministic token regression, existing `RIS_NATIVE` skip evidence review, auth/data-owner approval request, existing live-acceptance workflow reuse.  
**Status:** targeted test PASS; Native skip review PARTIAL (runner output truncated); Jobsearch erasure STOP until named owners approve the binding contract. No live or AWS operation.

## 1. Deterministic opaque-token regression

`tests/test_credential_verification.py::TestGenerationDigest::test_secret_opaque_random` now patches only the CSPRNG return values to two fixed, distinct 32-byte values. It retains checks for valid format, `ris_` prefix, different consecutive secrets, and absence of `u1`, `prof-1`, and `t1`; it additionally asserts that production code calls `secrets.token_bytes(SECRET_RANDOM_BYTES)` twice. Fixed test vectors remove accidental short-substring collisions without reducing the 256-bit production entropy requirement or weakening the non-disclosure assertions.

Targeted command: `python -m pytest tests/test_credential_verification.py::TestGenerationDigest::test_secret_opaque_random -q --tb=long` — **1 passed**. No full `RIS_NATIVE` rerun was requested or performed.

## 2. Existing `RIS_NATIVE` skip evidence review

Source of evidence: `docs/reports/RIS-MAYS-ORDERS-UNIFIED-TESTSUITE-19F2.results.json`, final Closure-06 result at source `70eb15c`: **3,350 passed / 1 failed / 144 skipped**, no collection errors. The runner sets `unexpected_skipped=144` and persists only `stdout_tail` (last 5,000 characters), not the full pytest skip report. Therefore the stored report does **not** establish the reason for every one of the 144 skipped cases. The final visible tail accounts for 63 skip instances:

| Visible skip category | Count | Assessment |
|---|---:|---|
| `MO_ORDERS_SRC` absent in MO contract/dispatch/partner E2E tests, plus explicit isolated XRepo tests | 37 | Scope-bound to separate Mays/XRepo profiles; not exercised by RIS_NATIVE. Those separate profile results remain independently necessary for cross-repo acceptance. |
| AWS/mayaws credentials unavailable | 7 | Deliberately excluded from this credential-free local run; live/credentialed verification remains a separate approval gate. |
| Explicit `test_privacy_capability_planned.py` placeholders | 6 | Not a green result. Receipt emission/read-model, selected CRUD, and partner-profile/S3 erasure capabilities are explicitly not covered/implemented in those tests; retain as privacy/QA gaps where in scope. |
| Windows ACL, file-mode and symlink semantics | 13 | Platform-limited on Windows; use a supported POSIX runner if those filesystem properties are release requirements. |
| **Visible subtotal** | **63** |  |

The remaining **81** skip instances are not itemized in the persisted tail. No claim is made that they are all scope-only or non-required. Also, by runner policy every skip is marked unexpected; the profile cannot be called fully green while skips remain, regardless of an individual reason being scope-bound. Resolving this evidence gap would require a separately authorized runner-evidence change or a new approved run; neither was made here.

## 3. Concrete auth/data-owner approval request

**Proposed contract: `RIS-JOBSEARCH-OWNER-BINDING/1` (approval requested, not implemented).** Keep the existing kernel `POST /me/erasure`, its RIS Cognito JWT authorizer, and the production Jobsearch pool. The BFF must call the existing route only with a RIS-pool-issued token; a Jobsearch-pool access token is never forwarded to kernel erasure. Obtain that RIS token through an explicitly approved OIDC federation/account-link from the Jobsearch pool into the RIS pool, without re-pointing or replacing the Jobsearch pool.

Canonical owner and fail-closed rules:

1. `canonicalOwnerId` is the immutable RIS user-pool `sub` from the verified RIS JWT; never email, username, request body, or tenant alone.
2. Link exactly `(Jobsearch issuer, Jobsearch sub, tenantId, partnerApplicationId)` to that canonical RIS `sub` only after a trusted account-link proof binds both identities. No email-only auto-link. Record the link state/version and audit provenance in a server-owned mapping; clients cannot create or edit it.
3. Before erasure can execute, inventory every affected category (credentials, API profiles, work/items, documents, ApplicationV1 and partner data) and bind rows to the same canonical owner. Queries must be scoped by canonical owner and applicable tenant/partner/issuer. Existing owner-only rows without enough issuer/partner evidence require an individually verified backfill; collisions or ambiguous rows fail closed and yield partial/unavailable status, never broad deletion.
4. Preserve current preview/confirmation, idempotency, foreign-owner denial and partial-completion behavior. A verified RIS token with no active Jobsearch link, wrong tenant/partner, wrong issuer/audience, or ambiguous legacy data must not execute destructive deletion.

This contract retains the existing route and does not authorize implementation. Account federation, linking, owner-index/backfill changes and any deployment require approvals below. No new route, token acceptance exception, or weaker authorizer is requested.

| Required decision owner | Explicit decision requested | Status |
|---|---|---|
| RIS Cognito / identity owner | Approve or reject Jobsearch OIDC federation into the RIS pool, exact issuer/client/callback/claim mapping, and account-link proof mechanism. | **UNASSIGNED — approval not received** |
| Jobsearch identity owner | Confirm issuer/client ownership, OIDC metadata/keys and authorize federation of the dedicated Jobsearch pool without repointing it. | **UNASSIGNED — approval not received** |
| RIS data owners (credentials, API profiles, work, documents, applications/partner data) | Approve canonical `sub` mapping, category inventory, migration/backfill evidence and fail-closed handling for ambiguous legacy records. | **UNASSIGNED — approval not received** |
| Privacy/DSAR owner | Approve exact deletion scope, preview/execute semantics, partial-completion standard, audit and retention of evidence. | **UNASSIGNED — approval not received** |
| Live operator / environment owner | Separately approve named account/environment, API base URL, test identity/data, time window, exact preview vs destructive confirmation, stop/cleanup owner. | **UNASSIGNED — approval not received** |

**Gate decision:** do not implement or execute Jobsearch erasure until all four technical/privacy owner decisions are recorded and the live operator separately authorizes a specific test. Without the verified identity link and complete owner inventory, no safe canonical mapping exists today.

## 4. Existing live-acceptance template reused

Use the existing project workflow in `docs/integration/RIS-MAYS-ORDERS-INTEGRATION-DOSSIER.md` §8 (evidence table) and §11 (nine-step operating/release runbook). This report adds no second live-acceptance template. For this Jobsearch gate, fill those existing evidence fields with the approved environment/API, operator/time window, synthetic account, identity-link proof, exact operation/request hash, preview/confirmation decision, observed category results, stop/retry handling, cleanup and evidence commit. Until the owner table above is signed, all execution fields remain **NOT AUTHORIZED / NOT RUN**. The older Addition live record in §8 is historical evidence only and is not authorization for this Jobsearch test.

**Safety:** nine active evidence packages and provider pin `db4f9e7` unchanged; ATS/Analysis INACTIVE. No AWS mutation, activation, auth configuration change, live call, provider adoption, installer work, or Main merge.
