# PR25-PROVIDER-ACCEPTANCE-RECOVERY — Execution Report

- Status: `PARTIAL` / provider-specific checks `PASS`; release `BLOCKED`
- Date/time and timezone: 2026-12-19; exact time/timezone not verified
- Repository / branch: RIS, `integration/ris-dsgvo-main-consolidation-01`
- Baseline / source HEAD: `25b174d8f24f5859908ad616453b162e9850ef19`; runner and working tree have uncommitted changes
- Commander / model provenance: OpenCode, `openai/gpt-6-luna`
- Reviewer / model provenance: Independent read-only OpenCode review; `PARTIAL`
- Scope and exclusions: Restore existing provider-specific XREPO_CONTRACT test selection; execute integrated and DSGVO candidate contract profiles separately; record existing XREPO_E2E and RIS_PRIVACY evidence. No discovery, new provider implementation, pipeline redesign, AWS operation, provider promotion, or E2E code correction.
- Owner authorization and boundaries: Feature freeze; `ALLOW_EXTRA_BILLING=false`. No commit, push, merge, or release authorized/performed.

## DID / DONE / OPEN / BLOCKED
- DID:
  - Updated `scripts/unified_tests.py` so `integrated` selects the historical six-file contract set and `dsgvo_candidate` adds both owner-contract files.
  - Ran each provider-specific contract profile against RIS HEAD `25b174d8…` and its exact verified Mays checkout.
  - Preserved all historic PASS JSONs and version keys unchanged.
  - Reviewed the existing 2ca2235c privacy failures against the same-source final privacy run and evidence-refresh records.
- DONE:
  - `integrated` / Mays `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`: **134 passed + 4 subtests**, zero failures/skips/collection errors.
  - `dsgvo_candidate` / Mays `922e7e9873550b4e2a08e847230a57d94c03f4e7`: **140 passed + 4 subtests**, zero failures/skips/collection errors.
  - Existing `XREPO_E2E` evidence for RIS `25b174d8…`: **39/39 PASS**; no E2E source correction.
  - Existing final `RIS_PRIVACY` evidence for RIS `25b174d8…`: **672/0/0 PASS** after evidence regeneration.
- OPEN:
  - Independent review result is pending.
  - Current worker bundle still differs from the expected review baseline; this is reported separately from profile status.
- BLOCKED:
  - Release remains blocked pending the distinct worker-bundle provenance/baseline resolution and the previously incomplete exact-head security evidence. No approval or provider promotion was inferred.
  - The candidate Contract job passed, but its report's `module_artifact` is BLOCKED because the generated module resolves to integrated `db4f9e79…`, not candidate `922e7e98…`. This report is XRepo contract evidence only, not candidate generated-module acceptance.

## Summary and changes
- `XREPO_CONTRACT` selection is now version-keyed:
  - `integrated`: `test_mo_contract_compat.py`, `test_cross_repo_mo_contract.py`, `test_order_transport_contract.py`, `test_agent_order_body.py`, `test_agent_order_order_description.py`, `test_dispatch_ingress_env.py`.
  - `dsgvo_candidate`: those six plus `test_mo_privacy_owner_contract.py` and `test_ris_mo_owner_contract.py`.
- Fresh JSON reports include exact RIS SHA, Mays version key/SHA, environment, test-map SHA, exact selected arguments, selection-source SHA, and canonical test-manifest SHA.
- `RIS_PRIVACY` failure review: the old exact-2ca report shows two Addition registration/routing failures, an Analysis worker-bundle hash assertion failure, and stale Addition/Dummy-a package evidence. These are RIS-local failures, not provider-original tests. The final same-25b run with unchanged integrated Mays pin passed all privacy groups after official evidence regeneration for the then-current artifact. This supports artifact/evidence binding as the cause; no provider selection change is needed for those five failures.
- Actual current worker artifact remains `c2af07c5c0bdfcacda86dcc00624964134941f45c48440c6421e796e26918b93`; expected review baseline remains `b6776fa20bcf035be5a4a764f939d09edf5de0c1360130411e4ea381c028952a`. No hash was changed.

## Verification evidence
| Check | Result | Exact evidence |
|---|---|---|
| Integrated XREPO_CONTRACT | `PASS` | `XREPO_CONTRACT-integrated-25b.json`; RIS `25b174d8…`, Mays key `integrated` / `db4f9e79…`, 134 passed + 4 subtests |
| DSGVO candidate XREPO_CONTRACT | `PASS` (contract tests only) | `XREPO_CONTRACT-dsgvo-candidate-25b.json`; RIS `25b174d8…`, Mays key `dsgvo_candidate` / `922e7e98…`, 140 passed + 4 subtests; `module_artifact` BLOCKED because generated module source is integrated |
| XREPO_E2E | `PASS` | Existing `XREPO_E2E-final-25b.json`; RIS `25b174d8…`, integrated Mays `db4f9e79…`, map SHA `98448066…`, 39/39. Its JSON records the exact four test paths in the group command; it predates the new explicit `test_manifest` fingerprint field. |
| RIS_PRIVACY old failure attribution | `PARTIAL; artifact/evidence supported` | `RIS_PRIVACY-acceptance-2ca2235c.json`, both 25b regression JSONs, and `RIS_PRIVACY-final-25b.json`; final 672/0/0 after official evidence refresh. Bundle baseline mismatch remains. |
| Runner syntax | `PASS` | `python -m py_compile scripts/unified_tests.py` |
| AWS/live | `NOT RUN` | Explicitly out of scope; live profile stays locked |

## Release impact
- Release classification: `UNRELEASED / BLOCKED`
- Version/tag: None
- Commit/push/PR/merge: No commit or push; no merge.
- Deployment/AWS: None.
- Profile acceptance is provider-specific; candidate PASS does not promote or activate the candidate. Integrated PASS covers its six-file contract only and does not claim DSGVO owner-contract support on integrated.
- Independent review: `PARTIAL`; it confirmed the profile mappings/results, but flagged the candidate generated-module artifact mismatch and noted JSON inspection alone cannot prove historical evidence files were never overwritten.

## Risks and evidence gaps
- The current worker artifact does not satisfy the preserved review-baseline hash.
- Existing security consolidation still has incomplete Gitleaks evidence; this task did not rerun or alter security disposition.
- Historic shared-environment status, cost drivers, and cleanup ownership were not rechecked.

## Resume point and next actions
- Keep release blocked. Preserve the three separate profile results and original historic evidence. Resolve worker-bundle baseline provenance and obtain complete exact-head security evidence only under a separately authorized task. Do not promote the DSGVO candidate, alter its historical reports/version keys, or merge/release under this task.
