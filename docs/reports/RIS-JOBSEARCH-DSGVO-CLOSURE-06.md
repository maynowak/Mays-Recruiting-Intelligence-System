# RIS-JOBSEARCH-DSGVO-CLOSURE-06 — Final Blockers

**Baseline:** `d1cdfe7`  
**Provider pin:** `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` (unchanged)  
**Status:** Reader preservation PASS; Jobsearch erasure remains BLOCKED pending an explicit auth/owner-binding decision; full `RIS_NATIVE` run pending once after this checkpoint.

## 1. Concrete Jobsearch token/owner resolution

This is a decision, not a discovery request. The current contract is:

| Surface | Accepted identity | Route / owner semantics |
|---|---|---|
| Jobsearch BFF → RIS partner edge | Jobsearch Cognito issuer `eu-central-1_ZURSMpD2O`, client `5hb3f6dj5ialg77jf4blur9g6g`; token forwarded unchanged | Partner ApplicationV1 routes; no erasure route |
| RIS kernel `POST /me/erasure` | RIS Cognito issuer `eu-central-1_ojbmoiYGM`, kernel client audience | `sub` becomes `userId`; `PrivacyErasure.erase(user_id, tenant_id)` revokes credentials/profiles by raw owner ID |

Those JWTs are not interchangeable. No RIS Cognito OIDC provider/account-link for the Jobsearch pool is configured in the existing Terraform; the production Jobsearch pool must not be re-pointed. The current `PrivacyErasure` credential/profile owner queries do not include issuer or partner in the owner key. Thus simply forwarding the Jobsearch token, adding the same path to the partner API, or trusting email/tenant/body values is unsafe and is not an acceptable fix.

**Only viable reuse path identified:** retain the existing kernel `POST /me/erasure` and RIS JWT authorizer, but establish an approved account-linking contract that produces a RIS-pool JWT for the same human and binds the federated Jobsearch `(iss, sub)` to the canonical owner IDs already used by RIS data. The RIS lifecycle must only erase the owner records proven by that binding; historical Jobsearch-owned rows need an explicit, verified mapping. The BFF must forward the RIS-issued token, never the Jobsearch token, to the existing endpoint. Before activation, a contract test must prove wrong issuer/audience denial, linked-owner preview, exact-confirmation execution, idempotency, and foreign/unlinked-owner denial.

**Decision gate:** this federation/account-link and owner-binding capability does not exist today and requires an explicit design/security approval; changing the Jobsearch pool, adding/configuring an IdP in RIS Cognito, changing owner storage/query semantics, and any deployment are outside current authorization. No new route or auth weakening is proposed. Until the responsible auth and data owners approve that exact scope and a safe historical mapping, Jobsearch erasure remains STOP. No code change can safely bridge this gap with the existing configuration alone.

## 2. Reader artifact drift resolved

The preserved RIS-DEV2 ZIP (`610004f6…`) is not a corrupted or unexpectedly stale build: normalized `orders_reader.py` bytes match exactly the recorded historical source snapshot `f08dfff36b8d4727ebdbbe92b641fb60a4da88fd` (SHA-256 `fdc82e68…`). The three other members also match that snapshot. Current `lambda/orders_reader.py` differs (40,039 bytes vs historical 37,755), while the preserved member matches the snapshot byte-for-byte. The root cause is intentional post-snapshot source evolution, not archive damage.

The preserved-member test now verifies the archived members against committed per-member snapshot hashes. The preservation builder now reads the recorded historical Git blobs instead of current source. Reproduction returned the original ZIP SHA-256 `610004f6…`; before/after ZIP hashes were equal. Focused preservation tests: **2 passed**. Do not use this frozen artifact as the current canonical build and do not replace it without deployment approval.

## 3. Native test run

After the preservation correction, run exactly once with the existing Unified runner:

```powershell
python scripts/unified_tests.py RIS_NATIVE
```

Final corrected-source run at RIS `70eb15cb649cee7026d91fed37561aea5354b1ae` completed with existing Mays provenance **VERIFIED**: **3,350 passed / 1 failed / 144 skipped / 455 passing subtests**, zero collection errors; result `BLOCKED`. The sole failure was `tests/test_credential_verification.py::TestGenerationDigest::test_secret_opaque_random`. That test searches a crypto-random base64url secret for very short strings (`u1`, `t1`), which can occur by chance; its isolated rerun passed (1/1). No further full `RIS_NATIVE` run was made. The preceding diagnostic run (before isolating three stale Reference-evidence assertions) was 3,348 passed / 3 failed / 144 skipped; those three assertions were corrected and their focused tests passed 3/3.

Artifact SHA-256 was `f78745f8a27701ed6f5747498e12743a718ba255f4b9f07f023c237394101862`; the recorded expected baseline remains `507bc17db9f2ee0932e42de039a508ab3f01e3bb2b5510ea79f2e54f95b3a58d` (mismatch retained, not rewritten). The runner's machine-readable result is `docs/reports/RIS-MAYS-ORDERS-UNIFIED-TESTSUITE-19F2.results.json`. No `LIVE`, AWS, provider, or installer workflow was part of this test step; counts are not combined with earlier runs.

## 4. Privacy evidence and controlled live-acceptance approval packet

The nine active synthetic evidence packages remain current from Closure-05; no package evidence is regenerated in this checkpoint. The focused privacy suites from Closure-05 remain the evidence baseline: **146 passed** across consent, CV storage, ApplicationV1, inspect/export, and erasure. ATS and Analysis remain INACTIVE.

Request a separate written authorization containing all of these fields before any live acceptance: (1) named AWS account/environment/region and API base URL; (2) named operator and time window; (3) dedicated test-account ID and proof it is synthetic/non-production; (4) exact consent state and bounded records to create; (5) explicit approval for account-link/federation and owner mapping, or confirmation that erasure is excluded; (6) whether a preview only or destructive confirmation is authorized; (7) stop conditions, rollback/cleanup owner, and evidence retention location. No AWS mutation, account creation, token issuance, or live API request is authorized by this report.

If the auth/owner decision is not approved, live acceptance is limited to non-destructive consent/CV/ApplicationV1/inspect/export checks, and must not claim Jobsearch erasure acceptance.

## Guardrails retained

Nine active evidence packages preserved; ATS/Analysis INACTIVE; provider pin `db4f9e7` unchanged. No AWS mutation, activation, auth/route change, Jobsearch source change, provider adoption, installer development, or Main merge. Full local QA remains BLOCKED by the single probabilistic credential-test assertion; the erasure auth/owner gate remains STOP pending explicit approval.
