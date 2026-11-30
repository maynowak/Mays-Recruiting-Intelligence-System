# RIS-JOBSEARCH-DSGVO-ACCEPTANCE-02 — Baseline and Contract Check

**RIS baseline:** `0d77dfa1a216aa2ccfa861a1386a9b23e33a5c0e`  
**Jobsearch source:** `maynowak/mays-jobsearch` `9c5b3b8ae47220d1b3aa340492b8c850044361c5` (`main`, equal to `origin/main` at checkout; clean working tree)  
**Outcome:** `LOCAL CONTRACT PARTIAL / INTEGRATION BLOCKED`; no Jobsearch or RIS runtime deployment was changed.

## Checkout and existing contract check

Jobsearch was cloned separately to `C:\Users\DCI-Student\AppData\Local\Temp\opencode\mays-jobsearch-acceptance-02`. The checkout is clean. The existing RIS command

```text
python installer/jobsearch_api_contract.py check --source <separate-jobsearch-checkout>
```

returned exit 1 with status `DRIFT`: manifest pin `8456910a9ae64f51ec4a33ea1e9e82068f82bfff` differs from checkout HEAD `9c5b3b8ae47220d1b3aa340492b8c850044361c5`. The three pinned ATS API files and required contract markers verified without mismatch. This is source-commit drift, not a marker/hash failure. No manifest refresh or installer pin update was made. The separate historical installer pin remains `29d8b730bb0660d48d1ba774c773e88d9aa7142e`; do not conflate these three records.

## Tests run against the exact checkout

- RIS BFF API consent/CV/ApplicationV1/erasure/routing tests: **103 passed**.
- Jobsearch storage-consent, CV storage, ApplicationV1 remote repository and migration client tests: **52 passed**.
- `node --check` over all `api/**/*.mjs`: **passed**.
- Local test setup needed the locked Windows Rolldown optional native binding; it was installed only in ignored `node_modules` (no package or lockfile edits).
- No real RIS request, user data, credentials, AWS, Vercel, or deployment was used.
- After refreshing the snapshot, the full Jobsearch frontend suite on the same clean SHA completed **2191 passed / 11 skipped** (203 files passed, 4 skipped); `npm run build` / TypeScript passed. Four API-focused suites remain separate because the normal Vitest config excludes `api/**`; the explicit API tests above passed.

## Confirmed integration defects / change requests

1. **P0 — erasure route contract mismatch (Jobsearch-side change request):** current `api/_lib/ris/config.mjs` targets `POST /v1/partner/me/erasure`; the published RIS API contract on the supplied baseline exposes `POST /me/erasure`, and the current RIS route table has no partner-prefixed erasure route. The mock test only asserts the Jobsearch-selected URL, so it does not prove that a real RIS route exists. Jobsearch must not enable account erasure until both owners approve and document one compatible, authenticated route. Do not silently retarget to a kernel/JWT route or invent a partner route.
2. **P1 — CV list page-size mismatch (Jobsearch-side change request):** `api/_lib/ris/cvsHandler.mjs` permits `limit=100`. The published RIS CV API maximum is 50. Clamp the BFF to 50 and add a regression test; otherwise callers can request an invalid limit and/or incorrectly assume a 100-item page.
3. **P1 — privacy access/export coverage (Jobsearch-side change request):** ApplicationV1 has per-application export, but this checkout has no BFF/UI route for the RIS self-service privacy inspection/export contract. An application export is not an account-wide GDPR access export. Add a separately scoped adapter/UI flow after endpoint and data-category mapping are agreed.
4. **P0 — RIS persistence enforcement wiring (RIS-owned correction in the next checkpoint):** Jobsearch BFF protects consent grants and binds server-owned notice text, but durable ApplicationV1/CV/search-profile writes ultimately depend on RIS-side enforcement. The RIS source had those CV/profile/notice enforcement environment flags read by runtime code but absent from the Terraform Lambda environment contract. The next checkpoint adds safe opt-in Terraform wiring with defaults OFF; this is not an activation or deployment.

## Functional evidence boundary

The passing suites prove local behavior only. They do not establish partner registry/profile/credential binding, current deployment variables, user-visible complete export, or real resumable deletion. Consent and writes must stay feature-disabled until the route mismatch, RIS enforcement configuration, authorized binding, approved notice/version, and authenticated synthetic E2E are resolved. No claim of a functioning live Jobsearch environment is made.

## AI / privacy / data-flow assessment

This checkpoint changed no product code, AI provider/model path, storage behavior, or user data. Tests used synthetic JWTs and mocked upstream RIS responses; the credential-shaped fixture is synthetic and not a secret. Follow-up Terraform wiring is designed to remain default-off and only exposes existing server-side enforcement switches.

## RIS-owned enforcement-wiring correction

The runtime already reads `CV_STORAGE_CONSENT_ENFORCED`, `SEARCH_PROFILE_STORAGE_CONSENT_ENFORCED`, and `CONSENT_NOTICE_STATE_ENFORCED`, but Terraform did not declare/pass these controls to the Lambda. Added end-to-end Terraform variables and Lambda environment mappings for all three. Each is explicitly default `false`; `application_consent_enforced` remains default `false`. This fixes the configuration path, **not** the current live enforcement state. No flag was activated, no plan/apply was run, and no AWS or main-branch change was made.

Verification: new Terraform wiring assertions plus consent gate, CV-storage gate, search-profile gate, and notice lifecycle/catalog suites: **60 passed**; `terraform fmt -check` passed for all four changed Terraform files; `git diff --check` passed. `terraform init -backend=false` is blocked before provider validation by the absent ignored generated Mays-Orders module: root `module "mays_orders"` arguments `erasure_ledger_enabled` and `erasure_ledger_hmac_secret_arn` are not in that local module's schema. This unrelated generated-module blocker was not bypassed or repaired, consistent with the no-provider-adoption scope.

The mismatch between Jobsearch's `/v1/partner/me/erasure` target and RIS's published `/me/erasure` route remains open for a contract/authorization decision; it is not safe to add an alias or retarget the BFF without approval of the intended token and partner authorization boundary.

## Contract snapshot refresh

After reviewing the current checkout and confirming that the three ATS marker files satisfy the existing contract, refreshed only `docs/contracts/mays-jobsearch-api.manifest.json` to the exact current source SHA `9c5b3b8ae47220d1b3aa340492b8c850044361c5`. The refreshed check returns **UP_TO_DATE**, 3 files checked. The initial `DRIFT` meant the prior snapshot pinned an older commit; it did not assert that current HEAD hashes matched that old pin. The exact new hashes and source SHA are in the manifest. This is an API snapshot update, **not** an installer clone-pin change; `installer/mays-jobsearch-clone.pinned.json` remains unchanged. No Jobsearch files were modified.
