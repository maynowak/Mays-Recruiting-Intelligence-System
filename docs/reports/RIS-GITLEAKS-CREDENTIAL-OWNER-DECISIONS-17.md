# Gitleaks Credential-Owner Decision Sheet — 17 Findings

**Status:** Pending owner decisions; this sheet contains finding locations only, never matched values.  
**Source:** retained Security QA artifact from run `46604216263`; 17 `generic-api-key` matches.  
**Use:** each accountable owner records a disposition out-of-band or in the decision column. Do not paste candidate values, tokens, or secret-bearing screenshots here.

**Fresh scan addendum:** Security QA run `47104599201` scanned source
`13ac7ebc343ff241efce2e34e86bdc9b8fcc1302` and reported 19 Gitleaks
`generic-api-key` findings: the original 17 locations remain plus the two
additional locations below. The base IDs 1–17 are preserved; IDs 18–19 are
addendum-only and still require owner review. No matched values are recorded.

## Required decision for every row

Choose exactly one: **SYNTHETIC/NON-AUTH** (identify fixture and confirm it is rejected as a credential), **EXPIRED/REVOKED** (record owner-confirmed expiry/revocation evidence reference), or **VALID/ROTATE** (perform owner-controlled revocation/rotation and record completion evidence reference). If ownership or artifact provenance is unknown, record **UNRESOLVED** and the next responsible owner. Do not suppress findings before the decisions and a fresh required scan.

| # | Finding location (path:line) | Initial owner | Decision / evidence reference |
|---:|---|---|---|
| 1 | `docs/reports/RIS-B3-MACHINE-CREDENTIAL-ENTRYPOINT-IMPLEMENTATION-08-EXECUTION_LOG.md:112` | Machine-credential/security owner | Pending |
| 2 | `docs/reports/RIS-P17-CREDENTIAL-LIFECYCLE-E2E-06.md:58` | Credential lifecycle/security owner | Pending |
| 3 | `docs/reports/RIS-R08-DEV2-PARTNER-COLLISION-23.md:89` | R08 privacy + credential owner | Pending |
| 4 | `docs/reports/evidence/RIS-MO-RC-01-2026/07-roundtrip-pipeline.txt:7819` | Mays-Orders evidence owner | Pending |
| 5 | `docs/reports/RIS-DEV2-LIVE-CANARY-PREFLIGHT-20A.md:174` | DEV2 operator / canary owner | Pending |
| 6 | `docs/reports/evidence/20A/canary-contract.json:10` | DEV2 canary contract owner | Pending |
| 7 | `docs/reports/RIS-ATS-RESULT-TRANSPORT-GATE-01.md:38` | ATS transport / security owner | Pending |
| 8 | `docs/reports/RIS-R08-DEV2-PARTNER-COLLISION-23.md:73` | R08 privacy + credential owner | Pending |
| 9 | `docs/reports/RIS-R08-DEV2-PARTNER-COLLISION-23.md:113` | R08 privacy + credential owner | Pending |
| 10 | `docs/reports/RIS-R08-DEV2-PARTNER-COLLISION-23.md:117` | R08 privacy + credential owner | Pending |
| 11 | `docs/reports/RIS-DEV2-TEST-IDENTITY-02-APPLY-READINESS-EXECUTION_LOG.md:9` | DEV2 test identity owner | Pending |
| 12 | `docs/reports/RIS-JOBSEARCH-API-KEY-CONSOLIDATION.md:12` | Jobsearch API credential owner | Pending |
| 13 | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:194` | Jobsearch API-profile owner | Pending |
| 14 | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:211` | Jobsearch API-profile owner | Pending |
| 15 | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:224` | Jobsearch API-profile owner | Pending |
| 16 | `docs/reports/RIS-P22-USER-AGENT-CAPABILITY-AND-PRODUCT-ADMIN-01-EXECUTION_LOG.md:72` | Product-admin/security owner | Pending |
| 17 | `docs/reports/RIS-MAYS-ORDERS-INTEGRATION-STATUS.md:23` | Security scan/evidence provenance owner | Pending; stale-location/source-revision mapping required |
| 18 | `docs/reports/MAYS-XREPO-DSGVO-CANDIDATE-ACCEPTANCE-11-RIS-EXECUTION_LOG.md:8` at scan sources `13ac7eb` and `72b73ab` | RIS execution-log / security evidence owner | **Documentation false-positive verified:** both SARIF ranges resolve to ordinary execution-summary prose, not a credential/fixture. The first wording was rephrased; a later run-summary sentence on the same line was also flagged. Reworded that sentence without dropping either run's raw evidence. Preserve both old scan results and verify the new revision with Gitleaks. No owner credential action applies to this row. |
| 19 | `tests/test_public_erasure_lifecycle.py:182`, introduced by `fc0dea4` | Public erasure test owner + security reviewer | **Synthetic fixture verified:** the match is the `execute` request's `idempotencyKey` property and fixed local test marker in `test_public_preview_execute_interrupt_resume_and_inspect`; it is replayed against fake tables/S3 adapter and patched handler services. Targeted test passed (1/1). This is not an authentication credential; retain the raw Gitleaks finding and classify test-only under existing policy, without suppression. |

## Closure gate

- [ ] Each of the 17 original credential candidates has a named accountable owner and an evidence-backed disposition above. Rows 18–19 have the contextual classifications documented above; raw scanner findings are retained.
- [ ] Any valid credential is revoked/rotated by its owner; evidence reference contains no secret value.
- [ ] The stale SARIF location (#17) is mapped to the exact scanned source revision.
- [ ] Required security workflow is rerun against the reviewed source; no allowlist or suppression substitutes for owner disposition.

This is a handoff worksheet, not evidence that any credential is active, revoked, harmless, or accepted. No decision has been made by the author.
