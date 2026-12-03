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

## Exact run 47110572690: source provenance and owner action (IDs 1–17)

The exact scanned source is `502ba42b7d6ce0e09f8886333fb94f1e719fb81a` (short `502ba42`). The artifact is `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-47110572690-artifacts\gitleaks-results.sarif\work\Mays-Recruiting-Intelligence-System\Mays-Recruiting-Intelligence-System\results.sarif`. The result number below is the SARIF array index for that exact run; it is deliberately mapped separately from the stable worksheet ID. Introducing revisions are `git blame` line results at the scan source, not the scan source SHA. No matched line contents or values are recorded.

All 19 SARIF results have rule `generic-api-key`. **For IDs 1–17 the credential subtype is not inferable from safely redacted scan evidence.** The rule name does not prove a credential type, validity, authenticity, expiration, or revocation. Owners must answer the specific question using the issuing system or original fixture contract, not infer from scanner output. “Synthetic/non-auth” requires evidence that it is rejected as authentication; “expired/revoked” requires owner-side issuer evidence; if usable/valid, the owner—not this task—must revoke/rotate and record completion evidence. Do not copy candidate values, test them, or rotate without owner authorization.

| ID | Current scan path:line | SARIF result | Introducing revision at scan source | Accountable owner role | Precise manual question and acceptable evidence |
|---:|---|---:|---|---|---|
| 1 | `docs/reports/RIS-B3-MACHINE-CREDENTIAL-ENTRYPOINT-IMPLEMENTATION-08-EXECUTION_LOG.md:112` | 19 | `3551a92f3a45644db6d5edd8665c9e27521fc530` | Machine-credential/security owner | Did the machine-credential system accept this material, or does the entrypoint reject it as a synthetic/non-auth fixture? Provide issuer-side status or fixture/rejection evidence; if it was usable, owner-controlled revocation/rotation and completion reference. |
| 2 | `docs/reports/RIS-P17-CREDENTIAL-LIFECYCLE-E2E-06.md:58` | 18 | `e9e5ba56d36ce8211e1ea378fb833a51bdc0af81` | Credential lifecycle/security owner | Was this ever accepted as lifecycle authentication material? Provide issuer/environment status or fixture rejection evidence; if usable, revoke/rotate and record owner completion evidence. |
| 3 | `docs/reports/RIS-R08-DEV2-PARTNER-COLLISION-23.md:89` | 8 | `cc14ba90736f1e5dda3799b50d1d847530075224` | R08 privacy + credential owner | Could this material authenticate, or was it rejected fixture material? Confirm with the issuer and run provenance without reproducing the value; if usable, revoke/rotate and record evidence. |
| 4 | `docs/reports/evidence/RIS-MO-RC-01-2026/07-roundtrip-pipeline.txt:7819` | 16 | `4b11f43ef0788380946a70e8acbcdcd0a085dab2` | Mays-Orders evidence owner | Did any Mays-Orders environment accept this round-trip material as authentication? Provide run provenance plus issuer-side status or fixture/rejection proof; if usable, have the credential owner revoke/rotate and record completion. |
| 5 | `docs/reports/RIS-DEV2-LIVE-CANARY-PREFLIGHT-20A.md:174` | 5 | `bfb9a666b623dbb7a8aae55035dac67d8e77c665` | DEV2 operator / canary owner | Did this canary material authenticate in DEV2 or elsewhere? Provide the applicable issuer/environment status or non-auth fixture proof; if usable, owner-controlled revoke/rotate and record evidence. |
| 6 | `docs/reports/evidence/20A/canary-contract.json:10` | 4 | `bfb9a666b623dbb7a8aae55035dac67d8e77c665` | DEV2 canary contract owner | Is this contract fixture rejected as authentication, or did an issuer accept it? Provide contract and rejection evidence or issuer-side status; if usable, revoke/rotate through its owner. |
| 7 | `docs/reports/RIS-ATS-RESULT-TRANSPORT-GATE-01.md:38` | 6 | `5eafc88e5e1287059a9fa6ea87e65bc815aa6809` | ATS transport / security owner | Can this transport material authorize or replay a request, or is it non-authentication metadata? Provide contract/issuer evidence; if accepted as usable authentication, owner-controlled revoke/rotate and completion reference. |
| 8 | `docs/reports/RIS-R08-DEV2-PARTNER-COLLISION-23.md:73` | 7 | `cc14ba90736f1e5dda3799b50d1d847530075224` | R08 privacy + credential owner | Is this an authentication/replay bearer or a non-authentication identifier? Confirm with the owning service without copying it; provide contract/rejection or issuer status evidence, and revoke/rotate if usable. |
| 9 | `docs/reports/RIS-R08-DEV2-PARTNER-COLLISION-23.md:113` | 9 | `cc14ba90736f1e5dda3799b50d1d847530075224` | R08 privacy + credential owner | Was this emitted only by a synthetic run, or accepted by an authentication service? Provide run provenance and issuer status; if usable, revoke/rotate and record completion. |
| 10 | `docs/reports/RIS-R08-DEV2-PARTNER-COLLISION-23.md:117` | 10 | `cc14ba90736f1e5dda3799b50d1d847530075224` | R08 privacy + credential owner | Was this fixture-only and rejected as authentication, or could it authorize/replay an operation? Provide fixture/rejection or issuer-side expiry/revocation evidence; rotate if usable. |
| 11 | `docs/reports/RIS-DEV2-TEST-IDENTITY-02-APPLY-READINESS-EXECUTION_LOG.md:9` | 11 | `a96bbe99b8dba38f1c3d7f8d9f318f19b48c9d05` | DEV2 test identity owner | Was this ever a valid test-identity credential outside an isolated fixture? Provide issuer scope/status and fixture evidence; if valid, revoke/rotate and record completion. |
| 12 | `docs/reports/RIS-JOBSEARCH-API-KEY-CONSOLIDATION.md:12` | 12 | `aea7dbda58d10d0bc089f82248440b8037fda2e0` | Jobsearch API credential owner | Did the credential service accept this material, and is it valid, expired, or revoked? Provide owner-side issuer status without the value; revoke/rotate if valid, or provide fixture/rejection proof if non-auth. |
| 13 | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:194` | 13 | `df7c0e9ea67380e70a7b895288948e11fa2cf947` | Jobsearch API-profile owner | Could this API-profile output authorize a request, or is it metadata? Provide output-contract and issuer acceptance evidence; if usable, revoke/rotate and record completion. |
| 14 | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:211` | 14 | `df7c0e9ea67380e70a7b895288948e11fa2cf947` | Jobsearch API-profile owner | Did this flow disclose live/once-only authentication material? Confirm via profile owner and issuer, without reproducing it; provide rejection or revocation evidence and rotate if usable. |
| 15 | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:224` | 15 | `df7c0e9ea67380e70a7b895288948e11fa2cf947` | Jobsearch API-profile owner | Could this profile-related value authenticate, or was it non-secret metadata? Provide producer-contract and issuer status evidence; revoke/rotate if usable. |
| 16 | `docs/reports/RIS-P22-USER-AGENT-CAPABILITY-AND-PRODUCT-ADMIN-01-EXECUTION_LOG.md:72` | 17 | `4595e4b739bd5beee80522db64f37f0fdb17647f` | Product-admin/security owner | Could this material grant product-admin access, or is it a rejected synthetic fixture? Provide authorization-boundary and issuer/rejection evidence; if usable, revoke/rotate and record completion. |
| 17 | `docs/reports/RIS-MAYS-ORDERS-INTEGRATION-STATUS.md:23` | 3 | `2d4ec78c8dc1ebe0e7516d9b85f1395a9b8db372` | Security scan/evidence provenance owner | Does exact-run SARIF result 3 at this path/line map to this source revision? Provide source/path provenance mapping first, then identify the credential owner and obtain issuer-side or fixture/rejection evidence; revoke/rotate if usable. |

## Data-class encryption evidence and owner actions

Evidence below is from tracked source at scan SHA `502ba42b7d6ce0e09f8886333fb94f1e719fb81a`; it is not live AWS-state evidence. Binding direction is **no CMKs, no WAF, no new paid AWS resources**. Retain the configured encryption and existing controls; the eight Trivy findings remain open. No alternate architecture is proposed.

| Data class | Existing runtime/source encryption evidence | Historical report evidence | Missing proof / accountable owner action |
|---|---|---|---|
| Documents / CV bytes | `lambda/documents.py:47–53,95–99,128–132` constructs regional HTTPS S3 client and presigned URLs. `terraform/modules/documents/main.tf` configures SSE-S3 (`AES256`), versioning and public-access blocks. Transport + server-side at-rest encryption only; **no application-side PII/document encryption or decrypt routine found**. Tenant/user keys and presigned authorization are access controls, not encryption. | `docs/reports/GATE-14-SECURE-CV-STORAGE-01.md` (historical synthetic HTTPS upload/read, tenant isolation, private S3/SSE); `docs/privacy/RIS_PRIVACY_DATA_INVENTORY_V1.md` (CV objects/versions and retention gaps). | Document/data owner: confirm TLS + SSE-S3 + authorization as the accepted CV-byte protection basis; resolve version retention/deletion evidence. Any claim of application encryption must cite existing routine/revision, algorithm, custody owner and ordinary write/read/decrypt path. |
| Root Data | `terraform/main.tf:445–450` configures SSE-S3 (`AES256`). This is bucket-level encryption; **application-side PII payload encryption is not evidenced**. Repository hashes/HMACs are integrity, cursor, or verification mechanisms, not payload encryption. | `docs/security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md` §Current exact-SHA resource evidence; `docs/reports/MAYS-XREPO-DSGVO-CANDIDATE-ACCEPTANCE-11-OWNER-APPROVALS.md` §3 and §Encryption evidence; `docs/privacy/RIS_PRIVACY_DATA_INVENTORY_V1.md`. | Data owner: classify actual payloads, consumers and retention/deletion; confirm whether personal data is present and TLS + SSE-S3 + authorization is acceptable. Cite existing app routine/custody/read path if claimed; otherwise record no such routine is evidenced. |
| Analysis payloads / jobs | `agents/analysis/job_store.py` writes with `ServerSideEncryption="AES256"`; `terraform/modules/analysis_runtime/main.tf:76–82` configures SSE-S3 and module access/lifecycle controls. This is server-side storage encryption, not payload encryption; **no application-side PII encryption found**. | `docs/security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md` §resource evidence; `docs/reports/MAYS-XREPO-DSGVO-CANDIDATE-ACCEPTANCE-11-OWNER-APPROVALS.md` §3; analysis lifecycle/owner decisions cited there. | Analysis/data owner: establish whether CV/PII is copied into jobs; verify version cleanup on success/error/retry paths; confirm accepted controls for any personal payload. If claiming app encryption, cite existing implementation, key custody and write/read evidence. No Analysis activation implied. |
| CloudTrail | `terraform/modules/cloudtrail/main.tf:19–56,63–130,134–149` configures SSE-S3 destination, restricted CloudTrail delivery and log-file validation. Service/storage encryption and integrity validation are not application-side PII encryption. | `docs/security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md` §resource evidence; `docs/reports/MAYS-XREPO-DSGVO-CANDIDATE-ACCEPTANCE-11-OWNER-APPROVALS.md` §3. | Audit owner: classify identity/personal fields in retained events and state retention/deletion basis; live delivery/integrity remains unverified. |
| Health State / Health Public | `terraform/modules/health_plane/main.tf` configures private SSE-S3; `agents/health/publisher.py:60–94` emits allowlisted component type/status and aggregate timestamps. `terraform/modules/health_public/main.tf` configures SSE-S3, OAC SigV4, distribution-scoped reads, HTTPS redirect, GET/HEAD and static content. These are storage, access and transport controls—not application encryption. | `docs/security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md` §Trivy decision matrix; `docs/reports/MAYS-XREPO-DSGVO-CANDIDATE-ACCEPTANCE-11-OWNER-APPROVALS.md` §§3–4. | Health/data owner: attest private component IDs/source contain no personal or tenant-linked values and confirm version retention. Public-content owner: verify actual published projection stays aggregate/static/non-sensitive. Accountable public-resource owner: record explicit no-WAF residual-risk acceptance; `AWS-0011` remains open. |

**Layer distinction:** TLS is transport protection; SSE-S3/SSE-SQS are service-managed at-rest encryption; hashes/HMACs or opaque-token digests support integrity, lookup, or verification, not reversible payload encryption. Credential/secret storage and result-signing keys do not encrypt arbitrary CV/PII. The tracked source/report review found no application-side encryption/decryption routine for the listed payload classes. The owner claim that “ecosystem protection routines” protect personal data is not substantiated for those classes. Do not claim it without exact source, revision, algorithm, custody and normal write/read/decrypt path. No-CMK/no-WAF is a binding risk decision, not a scanner pass or live-state proof.

## Closure gate

- [ ] Each of the 17 original credential candidates has a named accountable owner and an evidence-backed disposition above. Rows 18–19 have the contextual classifications documented above; raw scanner findings are retained.
- [ ] Any valid credential is revoked/rotated by its owner; evidence reference contains no secret value.
- [ ] The stale SARIF location (#17) is mapped to the exact scanned source revision.
- [ ] Required security workflow is rerun against the reviewed source; no allowlist or suppression substitutes for owner disposition.

This is a handoff worksheet, not evidence that any credential is active, revoked, harmless, or accepted. No decision has been made by the author.

## G04 issuer/system grouping and retained-evidence reconciliation

Reviewed the retained exact-run SARIF for run `47110572690` at source
`502ba42b7d6ce0e09f8886333fb94f1e719fb81a`. Its 19 results are all
`generic-api-key`; the SARIF establishes locations, not matched values, issuer,
credential subtype, validity, or revocation. The table below assigns an
accountable system from the cited report context only. A system association is
not proof that the finding is an accepted credential or that a lifecycle event
applies to it. No retained issuer-side record maps a finding's redacted match
to a particular issued/revoked credential. Accordingly, **none of IDs 1–17 is
closed as valid, synthetic/non-auth, expired, or revoked by this review**.

| IDs | Evidence-supported responsible system / issuer boundary | Existing evidence that bears on the row | What it establishes / does not establish | Required owner action |
|---|---|---|---|---|
| 1 | RIS machine-credential entrypoint and credential/security owner | B3 implementation execution log | Machine-credential issuance/entrypoint behavior and terminally revoked test records are discussed, but no record ties this finding to one of them. The log also records a missing positive live entitlement proof. | RIS machine-credential owner: map the finding to its issuing system or fixture, then provide issuer status or fixture rejection evidence. If accepted/usable, owner-controlled revoke/rotate and record completion reference. |
| 2 | RIS APIProfile / credential lifecycle service (P17) | P17 E2E-06; P17 lifecycle and credential-management reports | P17 records issue, rotation, revocation and cleanup for that run's controlled test records; the finding is at an APIProfile result line, and no evidence binds its redacted match to a credential that was revoked. Its bearer checks were intercepted by the Cognito JWT authorizer, so they do not prove credential rejection. | RIS P17 credential owner: identify whether this exact finding is a credential or ordinary profile metadata using source/run provenance; then provide matched issuer-side status or fixture rejection evidence. If usable, revoke/rotate and record evidence. |
| 3, 8–10 | RIS R08 partner-collision workflow; issuer not established by retained row-level evidence | R08 partner-collision report | The report describes temporary synthetic profiles/credentials and terminal revocation/cleanup. It does not bind those actions to these four redacted SARIF matches; no live bearer rejection is relied on here. | RIS R08 evidence owner and the identified issuer owner: map each finding to its run artifact and issuer/fixture. Supply issuer-side status or fixture rejection proof; revoke/rotate if usable. |
| 4 | Mays-Orders round-trip evidence boundary; issuing system not identified | Retained `RIS-MO-RC-01-2026` round-trip pipeline text | Run evidence exists, but no corresponding issuer record, fixture contract, or revocation proof is retained for this finding. | Mays-Orders evidence owner: map the exact run material to its issuer/fixture and obtain status/rejection evidence from that owner; if usable, owner-controlled revoke/rotate. |
| 5–6 | RIS DEV2 canary/preflight and canary-contract boundary; issuer not established | DEV2 live canary preflight and retained canary contract | The preflight says no live subject/profile/entitlement or credential was supplied/verified; this is absence of proof, not proof the finding is non-auth or revoked. The contract alone does not establish issuer acceptance. | DEV2 canary/contract owner: identify the producer and issuer for each item and provide fixture rejection or issuer-side status; if usable, revoke/rotate through the issuer owner. |
| 7 | RIS/Mays-Orders result-transport integration; secret provisioning is an out-of-band owner boundary | ATS result-transport gate | Source/report evidence describes a result queue and secret reference, container-only secret creation, and an out-of-band value prerequisite. It does not identify this redacted match as the configured value or prove its presence, acceptance, or revocation. | Transport security owner plus the actual secret-provisioning owner: confirm provenance and issuer status without disclosing the value; if usable, revoke/rotate and record completion. |
| 11 | RIS DEV2 test-identity readiness; identity/credential issuer not established | DEV2 test-identity apply-readiness execution log | A secret-free design and resource readiness are documented; no issuer-side status or finding-to-test-identity mapping is recorded. | DEV2 test-identity owner: identify the issuer and exact fixture/run mapping; provide rejection or issuer status, and revoke/rotate if usable. |
| 12–15 | Mays Jobsearch APIProfile / API credential management system (separate from RIS kernel credentials) | Jobsearch API-key consolidation and APIProfile-create report | These reports describe Jobsearch APIProfile issuance and a stored, active credential for their documented profile. They do not prove any of the four findings is that credential or establish its present issuer status. | Jobsearch API credential owner: map each finding to the Jobsearch profile/issuer without copying its value; verify issuer-side current status. If the finding maps to usable material, owner-controlled revoke/rotate and completion evidence are required. |
| 16 | RIS product-admin capability and security boundary; issuer not established | P22 user-agent/product-admin execution log | Product-admin authorization behavior is documented, but no issuer mapping or revocation/fixture record for the exact finding is present. | RIS product-admin/security owner: identify whether this match belongs to an issuer-backed credential or test fixture; provide status/rejection evidence, and revoke/rotate if usable. |
| 17 | Mays-Orders integration-status provenance; issuer and exact source mapping unresolved | Mays-Orders integration-status report; exact-run SARIF location | Historical integration and identity context do not map the stale worksheet location to an issuing system or prove this match was revoked. The exact SARIF does locate the finding at the recorded path and line in the scanned source. | Security evidence-provenance owner: resolve the scanned-source-to-line mapping, then identify the responsible issuer owner and obtain issuer/fixture evidence. Revoke/rotate if usable. |

**Evidence disposition:** existing lifecycle reports establish that some
controlled test credentials were revoked and that some local fixtures were
synthetic. Because no safe retained evidence correlates those individual
records with the redacted matches, they close **zero** of IDs 1–17. The
Jobsearch report's documented `ACTIVE` status is historical report evidence,
not confirmation that any finding is that item or that it remains active now.
No finding was tested, no credential was accessed or rotated, and no new
issuer-side evidence was created. Concrete follow-up is restricted to the
owners above; Gitleaks suppression or credential testing is not an action.

**Exact-base disposition (RIS `d0f6b7b0cccf66bcd899f32a91bbb6ac7a63b938`):**
IDs 1–17 remain **UNRESOLVED**; none is proven synthetic/fixture or an issuer
credential from retained correlation. Closure count: **0/17**. Because a
usable-credential risk cannot be excluded from redacted scanner evidence, the
owner mitigation is **BLOCKED / NOT PERFORMED**: each accountable credential
owner must identify the issuer and exact finding mapping, check issuer-side
status without exposing or testing the value, and, if accepted or usable,
revoke/rotate it under that owner's authority and retain a secret-free
completion reference. If the owner establishes a rejected synthetic fixture
or issuer-confirmed expiry/revocation instead, retain direct evidence of that
fact. No owner decision, issuer check, rotation, or completion is implied here.

### Encryption evidence mapped to data classes

The retained source/report review supports only the following layer claims;
historical synthetic demonstrations are not live-deployment proof.

| Data class | Supported encryption evidence | Limits / remaining owner proof |
|---|---|---|
| Documents / CV bytes | HTTPS transport in the document/S3-presign path; configured S3 SSE-S3 (`AES256`). Historical GATE-14 synthetic upload/read evidence corroborates that path. | No application-side CV/PII encrypt/decrypt routine is evidenced. Owner must attest data classification and version retention/deletion; access controls and presigned URLs are not encryption. |
| Root data | Configured root S3 SSE-S3 (`AES256`). | No app-side personal-payload encryption/decryption routine evidenced. Data owner must map actual payloads, consumers and retention. |
| Analysis jobs | Analysis writer uses SSE-S3 and module configures SSE-S3. | Does not establish app-side encryption or which jobs contain PII; owner must establish payload classes and cleanup on retry/error/version paths. |
| CloudTrail | Configured SSE-S3 storage, restricted delivery and log-file integrity validation. | Service/storage encryption and integrity validation are not app-side PII encryption; audit owner must classify retained identifiers and confirm retention/deletion. |
| Health State | Configured private SSE-S3; publisher source emits an allowlisted status projection. | No app-side encryption evidence. Owner must attest component/source values are not personal or tenant-linked and resolve version retention. |
| Health Public | Configured SSE-S3 and CloudFront OAC/SigV4, HTTPS redirect, distribution-scoped GET/HEAD. | These are storage, access and transport controls, not app-side encryption. Owner must verify actual published projection remains aggregate/non-sensitive. |

The binding no-CMK/no-WAF/no-new-paid-resource direction remains final;
Trivy's eight findings remain open pending the already-requested data-class
proof or owner risk record. This worksheet does not assert live AWS state or
application-layer PII encryption.

## C1A/C1B scope boundary and efficient owner follow-up

The recorded C1A/C1B acceptance scope does not include a new security
certification, application-layer encryption implementation, CMK/WAF adoption,
or paid-resource work. Those activities are not prerequisites within that
scope unless the accountable release/security owner explicitly approves a
scope change. This boundary does **not** close, waive, suppress, or downgrade
any finding: all 17 uncorrelated Gitleaks candidates remain owner evidence
issues, all eight Trivy HIGH findings remain open, and the existing owner
decision remains no-CMK/no-WAF/no-new-paid-resources.

Keep Gitleaks follow-up limited to per-row issuer/fixture correlation and owner
disposition above. For Trivy, retain existing configured-control evidence and
seek only the data-class attestations already identified above (including
retention/deletion where material). Do not request speculative proof of
application-side encryption or blanket security certification as a substitute
for those actions. Any out-of-scope proposal requires explicit owner approval;
no approval is inferred here. The concrete G06 owner-prefix version-list
fail-closed behavior and missing `owner_assertion` contract remain separate
integrity/privacy blockers, not grounds to expand this worksheet into
speculative controls.

## Exact-head G04 continuation — RIS `665bf8a3`

Reconciled only retained exact-run evidence identified above, the security
closure report, and Acceptance-11 owner-approval evidence; no scanner was run.
Exact-run SARIF `47110572690` at source
`502ba42b7d6ce0e09f8886333fb94f1e719fb81a` proves locations for IDs 1–17,
not matched-value identity, issuer, validity, fixture rejection, expiry, or
revocation. Acceptance-11 §2 says contextual classes are not attestations; its
Gitleaks addendum documents only ID 18 as ordinary prose and ID 19 as a
synthetic fake-backed marker. Existing P17, R08, machine-credential and
Jobsearch lifecycle/revocation records do not directly correlate any original
match to those controlled records. ID 17's recorded SARIF location does not
resolve source/issuer provenance. **Closures: 0/17; all IDs 1–17 remain
UNRESOLVED.** No credential was tested, contacted, rotated, or revoked.

Minimum manual credential decisions still required, grouped by system:

- RIS machine credential/P17 lifecycle: IDs 1–2 — exact fixture-or-issuer
  mapping, followed by direct fixture rejection or issuer status evidence.
- RIS R08 partner collision: IDs 3, 8–10 — per-match run/issuer mapping and
  fixture-rejection or issuer-status evidence.
- Mays-Orders evidence/transport: IDs 4, 7 — identify each producer/issuer and
  obtain direct fixture or issuer evidence.
- DEV2 canary/test identity: IDs 5–6, 11 — identify producer/issuer per match
  and obtain rejection or issuer-status evidence.
- Jobsearch API credential/APIProfile: IDs 12–15 — map each match to its
  profile/issuer and obtain current issuer status or fixture rejection.
- RIS product-admin: ID 16 — map to its issuer or fixture and obtain direct
  status/rejection evidence.
- Security evidence provenance plus responsible issuer owner: ID 17 — resolve
  source-revision/path mapping first, then obtain that issuer's status or
  fixture-rejection evidence.

For any item confirmed usable, only its responsible owner can authorize and
perform rotation/revocation; this worksheet records no such action. Minimum
data-class decisions remain attestations, not inferences from code:

- Documents/CV and Root Data owners: classify actual payloads and consumers,
  confirm TLS + SSE-S3 + authorization acceptability and retention/version
  deletion basis; do not claim app-side encryption absent an existing routine
  and ordinary write/read/decrypt proof.
- Analysis/data owner: establish whether jobs contain CV/PII, confirm the same
  control basis, and attest cleanup across success/error/retry/version paths.
- Audit owner: classify personal/identity fields in CloudTrail and confirm
  retention/deletion basis.
- Health/data owner: attest Health State component/source values are not
  personal or tenant-linked and resolve version retention; public-content owner
  verifies the published projection remains aggregate/non-sensitive.

These are the proof gaps explicitly listed in Acceptance-11 §3 and its
“Encryption evidence” subsection. Source-backed HTTPS/SSE-S3/OAC/integrity
references establish configured controls only, not owner classification or
deployed state. No application-side PII encryption is evidenced. The existing
no-CMK/no-WAF/no-new-paid decision is unchanged; all eight Trivy findings
remain open. Criteria v2 and acceptance scope are unchanged.

## Operational containment and rotation approval queue — 2026-12-03

**Handling decision:** preserve all current source/evidence bytes and provenance
in place. Do not redact, copy, export, or reproduce matched values. Redaction,
if later approved, is documentation hygiene only and does not establish
expiration, revocation, or non-authenticating status.

**Risk handling:** because issuer validity has not been established, each
unresolved match is treated as *potentially valid for triage*. This is not a
finding that it is live. If an owner confirms that a match is credential
material or cannot promptly rule that out, raise an immediate containment
decision to that credential-system owner and Security. Do not test the value,
attempt login, revoke, rotate, or contact the issuer from this task. Credential
action requires explicit owner approval and must be performed by the system
owner. Preserve secret-free evidence of issuer decision and action.

| Priority / system owner | IDs | First evidence to obtain (secret-free) | If authentic or validity cannot promptly be ruled out | Required closure evidence |
|---|---:|---|---|---|
| P1 — RIS machine credential / P17 lifecycle owner | 1–2 | Map finding to exact source revision and credential issuer; classify as fixture, expired, revoked, or active | Escalate immediate containment/revocation decision to system/Security owner; no action without approval | Issuer status or direct fixture-rejection record, source/run correlation, and approved revocation/rotation record if applicable |
| P1 — R08 partner collision owner | 3, 8–10 | Map each row to run, partner integration, and issuer; establish whether synthetic marker or bearer material | If uncertain/usable, request owner containment decision for the affected partner credential | Per-ID issuer status or fixture provenance and any approved action evidence |
| P1 — Mays-Orders evidence/transport owners | 4, 7 | Identify producing run, transport credential class, and responsible Mays issuer | Escalate to that credential owner for immediate validity determination and containment decision | Per-ID Mays issuer status or fixture rejection; secret-free action ticket if rotated/revoked |
| P1 — DEV2 canary/test identity owner | 5–6, 11 | Correlate each row to canary/test identity and issuing pool/client without using the value | If active auth material cannot be ruled out, request owner containment decision | Issuer status/revocation evidence or retained synthetic-fixture provenance and cleanup record |
| **P1 immediate issuer check — Jobsearch API credential/APIProfile owners** | 12–15 | Correlate each row to APIProfile, system, and issuer; distinguish identifier/digest from authentication secret using owner records. Existing historical APIProfile evidence describes a credential as `ACTIVE` for its documented profile, but does **not** link that credential to any Gitleaks match or establish current status. | Treat the historical active-profile reference as an immediate owner verification item, not proof that IDs 12–15 are that credential. Jobsearch owner must check current issuer status. If a match maps to accepted/usable material, request explicit owner approval for immediate containment/revocation or rotation; do not test or change it here. | Per-ID issuer status or direct fixture rejection; if a match is usable, explicit approval reference and owner-recorded revocation/rotation plus secret-free verification. |
| P1 — RIS product-admin/Security owner | 16 | Identify the source operation, credential type, and issuer | If validity is uncertain, request immediate owner containment decision | Issuer status or non-authenticating fixture record; action evidence if applicable |
| P1 — Security evidence provenance owner, then identified issuer owner | 17 | Resolve SARIF source revision/path mapping first; then identify the responsible issuer | Escalate to the identified issuer owner if authenticity cannot be ruled out | Provenance mapping followed by issuer status or direct fixture-rejection evidence |

**Approval packet for any necessary rotation/revocation:** one request per
credential system (group the IDs above), containing affected IDs only, owner and
issuer, non-secret source/run correlation, why immediate containment is needed,
proposed revoke/rotate/expire action, service-impact/rollback owner, and
secret-free verification evidence to retain. The approver must be the
credential/system owner; Security records the decision. No credential values
belong in this packet. No request is marked approved by this worksheet.

**Status:** 0/17 closed; no issuer status, revocation, expiry, fixture rejection,
or owner approval has been added by this checkpoint. IDs 12–15 are flagged for
the first immediate owner-side issuer check because retained Jobsearch material
records an `ACTIVE` credential for a profile without row-level correlation;
this is not a claim that the Gitleaks values are that credential or that it is
currently usable. The eight Trivy HIGH
findings remain open. Existing transport TLS, S3 SSE-S3, IAM/access controls,
and CloudTrail integrity are the evidenced encryption/security basis; they do
not prove application-side PII encryption or resolve owner data-class and
retention attestations. No-CMK/no-WAF/no-new-paid remains binding. Do not
expand this into a new certification or scanner exercise.

## Jobsearch-Commander targeted issuer-status request — IDs 12–15

**Request status: PREPARED ONLY; not sent.** This is a bounded, secret-free,
read-only owner request. It does not authorize or perform a live issuer query.
No credentials were printed, read, tested, issued, changed, revoked, or rotated;
no issuer/owner was contacted. Preserve the existing raw scan evidence exactly
in its current location; do not copy, export, or reproduce candidate material.

### Repository metadata to use for correlation (non-secret identifiers only)

| Finding ID | Exact scan location | At exact scan source `502ba42b7d6ce0e09f8886333fb94f1e719fb81a`: introducing revision | Retained issuer/profile metadata reference |
|---:|---|---|---|
| 12 | `docs/reports/RIS-JOBSEARCH-API-KEY-CONSOLIDATION.md:12` | `aea7dbda58d10d0bc089f82248440b8037fda2e0` | `docs/reports/RIS-JOBSEARCH-API-KEY-CONSOLIDATION.md:5,10–14`; reports `mays-jobsearch`, APIProfile `aprof_6dcfd2a3097b460d`, credential record `cred_a3bfb5c470ec416f`, historical `ACTIVE`, expiry `2027-12-31`. |
| 13 | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:194` | `df7c0e9ea67380e70a7b895288948e11fa2cf947` | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:190–200,219–229`; APIProfile `aprof_6dcfd2a3097b460d`; metadata record `cred_a3bfb5c470ec416f`, `ACTIVE`, expiry `2027-12-31T23:59:59Z`. |
| 14 | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:211` | `df7c0e9ea67380e70a7b895288948e11fa2cf947` | Same profile/issuer metadata references as ID 13: `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:203–229`; partner application `mays-jobsearch`, APIProfile `aprof_6dcfd2a3097b460d`, cognito client ID `7ldhihlpdgsgcl3puvu4oi7ksv`. |
| 15 | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:224` | `df7c0e9ea67380e70a7b895288948e11fa2cf947` | Credential metadata reference `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:219–229`; correlate only by non-secret record/profile IDs above. |

These are contextual metadata candidates, **not an established match** to any
redacted scan result. The historical `ACTIVE` report and recorded expiry are
not proof of present validity, current expiry/revocation state, or identity of
any finding. No rotation/revocation approval is granted or implied.

### Exact bounded request to Jobsearch-Commander / credential-system owner

Using only the non-secret finding IDs, source locations/revisions, APIProfile
ID, credential-record ID, and issuer metadata cited above, please correlate
each of IDs 12, 13, 14, and 15 independently to an APIProfile/issuer record.
For each ID report one of: **matched to issuer record**, **not matched**, or
**unable to determine from retained metadata**; then report the issuer's
current validity state and current expiry/revocation state, with an
owner-controlled, secret-free evidence reference and as-of timestamp. Do not
include credential values, hashes/fingerprints derived from the values,
secret-bearing output, or screenshots. Do not infer a match from shared report
context or historical `ACTIVE` status.

If the correlation or current status cannot be established from repository
metadata, the minimal further live request is **not authorized by this task**:
the credential-system owner must first obtain explicit approval from the
credential/system owner and Security for one read-only issuer metadata lookup,
scoped only to the non-secret `credentialId=cred_a3bfb5c470ec416f` and
`apiProfileId=aprof_6dcfd2a3097b460d`, and the four finding IDs/source
references above. The request to the issuer is limited to returned
`credentialId`, bound `apiProfileId`/issuer, current status, `expiresAt`,
revocation state/time (if recorded), and lookup as-of time. No secret/material
retrieval, authentication attempt, issuance, update, revocation, rotation, or
other account/resource query is in scope. Record the approval reference and
secret-free response reference in this worksheet only after the owner executes
that separately approved query. If usable material is established, stop and
seek a separate explicit owner approval for any containment/rotation action.

**Disposition remains unresolved:** IDs 12–15 are still open pending that
per-ID correlation and current issuer evidence. The no-CMK/no-WAF decision and
all existing scope boundaries are unchanged.

### Jobsearch-Commander read-only status attempt — 2026-12-03

At `2026-12-03T19:29:34.7882428Z`, the authorized task scope was checked for
available issuer-admin access. The documented RIS admin trust-anchor file was
absent and no AWS profile or ambient AWS credential environment was configured.
No issuer query was made. This is an access blocker, not evidence about the
issuer's status.

| Finding ID | Correlation outcome | Current issuer status / expiry / revocation | Evidence and blocker |
|---:|---|---|---|
| 12 | Unable to determine from retained metadata | Not queried; current valid/expired/revoked state and expiry/revocation time unknown | Historical candidate metadata only: `docs/reports/RIS-JOBSEARCH-API-KEY-CONSOLIDATION.md:10–14`; no row-level match proof. Read-only issuer-admin access unavailable at `2026-12-03T19:29:34.7882428Z`. |
| 13 | Unable to determine from retained metadata | Not queried; current valid/expired/revoked state and expiry/revocation time unknown | Historical candidate metadata only: `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:190–200,219–229`; no row-level match proof. Read-only issuer-admin access unavailable at `2026-12-03T19:29:34.7882428Z`. |
| 14 | Unable to determine from retained metadata | Not queried; current valid/expired/revoked state and expiry/revocation time unknown | Historical candidate metadata only: `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:203–229`; no row-level match proof. Read-only issuer-admin access unavailable at `2026-12-03T19:29:34.7882428Z`. |
| 15 | Unable to determine from retained metadata | Not queried; current valid/expired/revoked state and expiry/revocation time unknown | Historical candidate metadata only: `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:219–229`; no row-level match proof. Read-only issuer-admin access unavailable at `2026-12-03T19:29:34.7882428Z`. |

To resume, the credential/system owner and Security must provide/record the
explicit approval for the already-scoped read-only issuer metadata lookup, and
authorized issuer-admin access must be made available. Per-ID row-to-record
correlation is also still required; shared historical report context is not a
match. No AWS/Cognito call was made because the identified credential is the
RIS API credential and no Cognito-only issuer query was justified. No secret
material was retrieved, emitted, tested, or changed. IDs 12–15 remain open.
