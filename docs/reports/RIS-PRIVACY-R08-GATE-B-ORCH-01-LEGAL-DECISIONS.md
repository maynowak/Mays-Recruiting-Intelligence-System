# RIS-PRIVACY-R08-GATE-B-ORCH-01 — Legal Decision Package

This is a technical decision package for Privacy/Legal review. It contains no
legal approval and does not determine a GDPR legal basis.

| Entscheidung | Verarbeitung | Rechtsgrundlagen-Kandidat | Alternative | Risiko | Rechtliche Freigabe | Status |
|---|---|---|---|---|---|---|
| P-01 | Konto/Profilverwaltung | Art. 6(1)(b) or (f), factual assessment required | Minimize account fields | Over-retention/incorrect basis | None | REVIEW REQUIRED |
| P-02 | CV storage and metadata | Art. 6(1)(b) candidate or separate Art. 6(1)(a); Art. 9 assessment | No durable storage / session-only | Special-category data and purpose drift | None | BLOCKED |
| P-03 | Application/status/follow-up | Art. 6(1)(b) candidate; (f) only where justified | Minimize timeline/metrics | Indirect profiling and retention | None | REVIEW REQUIRED |
| P-04 | Privacy receipts | Art. 6(1)(c), (f) or (b) candidate depending on duty | Minimize/delete evidence | Unapproved indefinite retention | None | BLOCKED |
| P-05 | Access/export | Art. 15/20 obligation where applicable; service/security basis | Scoped metadata export | Incomplete categories/third-party data | None | OPEN |
| P-06 | Erasure | Art. 17 obligation where applicable | Legal hold/retention exception | False physical-purge claim | None | BLOCKED |
| P-07 | Consent events | Art. 7 only if valid consent flow exists | Contract/legal obligation where applicable | Receipt proves action, not validity | None | REVIEW REQUIRED |
| P-08 | Processing information | Art. 13/14 duties | Publish versioned notice | Missing purpose/recipient/retention disclosure | None | REVIEW REQUIRED |
| P-09 | Processor boundary | Art. 28/DPA for AWS, Jobsearch, AI providers and Orders where applicable | Reduce providers | Role/transfer ambiguity | None | REVIEW REQUIRED |
| P-10 | Records and security | Art. 30, 32 | Formal registers and controls | Accountability gap | None | REVIEW REQUIRED |
| P-11 | DPIA screening | Art. 35 | Restrict profiling/CV processing | Special-category/profiling risk | None | REVIEW REQUIRED |
| P-12 | Backup/PITR | Recovery necessity versus erasure | Restore only after ledger reconciliation | Resurrection of deleted subjects | None | BLOCKED |

The repository's processing-purpose, transparency, retention and inventory
documents remain the source package. Candidate bases and durations must not be
converted into implementation or release approval without Privacy/Legal signoff.

## Decision-preparation reconciliation (2026-12-07; no legal approval)

This addendum preserves P-01–P-12 and uses the existing Jobsearch consent
contract as evidence, not as a new consent design. Jobsearch source reviewed:
`feature/ris-analysis-parser-cli-04` at
`e77ee94405a2f914157e0c3bb9fc430f7496dbcd` (local checkout; consent
deployment/provenance is not established by this SHA alone). RIS source at
review was `e9643229c37f4646f44ec1718d8aeb08fb767d66`; active Orders pin remains
separate. The current public Jobsearch privacy notice files are
`public/legal/datenschutz.md` and `public/legal/datenschutz.html`; the consent
texts identify policy versions 1.1 (application/CV) and 1.2 (search profile).
Review the served notice bytes and actual deployed version before release; a
URL/version label is not evidence that all Article 13 information is complete.

### Existing Jobsearch → RIS consent contract (verified in source)

Jobsearch is the user-facing source of the declarations. Its existing controls
are purpose-separated: `application-storage` (text
`application-storage-consent-2026-11-07-v4`, SHA-256
`8722aed9fa78e5ee49c2b5e5a031bfd53a7109bf625dfb0e0c99743fd82443c7`, marked
`DRAFT` in the Jobsearch client declaration); `cv-storage` (`cv-storage-consent-2026-11-08-v1`,
`2fe65fd158a3a2953cf3869ff864aae626971012d68cfb8849db84e04579d036`, marked
`APPROVED`); and `search-profile-storage`
(`search-profile-storage-consent-2026-11-08-v2`,
`75919c8bc219c938bdd2452a8bf02955997d1336ba2ca716bc691dd54eaa7ef6`, marked
`APPROVED`). The RIS server catalog independently labels the corresponding
`1.0` notice records as APPROVED for limited pilots, with operator approval
references; `analysis-processing/1.0` is DRAFT. Do not equate these technical
states or approval references with a general legal validation or deployed
activation. The known older Jobsearch draft is not silently mapped.

All three storage texts distinguish storage from AI/provider processing and
link to the privacy notice. Application text describes application fields and
express Art. 9 categories, excludes CV bytes/prompts/provider payloads, and
says no general retention period is approved. CV text is a separate durable
PDF/metadata purpose, includes an express Art. 9 statement, and excludes AI
transfer on storage. Search-profile text covers manual/CV/ATS profile fields,
says profile CRUD itself invokes no AI, and reserves subsequent ATS/AI use for
separate processing terms. These descriptions are the implemented product
claims to reconcile against actual payloads and notice; they do not prove the
legal basis, necessity, fairness, accuracy, or provider contracts.

The BFF owns the RIS notice version (browser cannot select it), checks the
configured text version/hash/state against canonical server mappings,
re-reads the RIS notice catalog before grant, and fails closed on mismatch,
missing approval/configuration, disallowed user, or invalid notice state. It
derives identity from a verified Jobsearch access token and keeps the partner
credential server-side. Application and CV grants require the separate
special-category checkbox; search-profile storage does not assert Art. 9
consent. RIS stores purpose, notice version, grant/withdraw timestamps and
version; the consent repository keeps append-only grant/withdraw/regrant
history and recorded external text version/hash and special-category proof.
Jobsearch exposes status, history, grant and withdraw through existing BFF
routes. RIS tests prove synthetic no-grant/withdrawn writes fail closed for
their gated endpoints; flags default off and tests do not prove deployment or
coverage of every downstream processing path. Withdrawal blocks new writes
within the relevant gate; it does not itself erase existing data. The separate
G5/erasure gaps in the master remain.

**Upgrade preservation rule:** B03–B07 must preserve, per subject and purpose,
current status (including NOT_GRANTED/WITHDRAWN), immutable grant and withdrawal
events/timestamps, purpose, RIS notice version, exact Jobsearch text version
and SHA-256, special-category assertion/category evidence where present,
schema/version and identity/owner binding. Reconcile source and target counts
and hashes before writes resume; restore must reapply erasure/withdrawal state
before user data is served. Never convert missing data to GRANTED, infer
consent from a checkbox/UI/session flag, rewrite historical versions, or
request re-consent solely because of a technical upgrade if purpose, text and
legal conditions are unchanged. If purpose/text/recipient/basis materially
changes, the controller must decide notice and any fresh consent before that
new processing; STOP on absent/mismatched evidence. This is a gate requirement,
not an authorization to alter runtime or retention configuration.

### P-01–P-12 reasoned proposals and status classes

Proposals are for the controller/operator to accept, amend or reject. The
status class identifies the next evidence/decision owner; none is legal
clearance.

| Existing ID | Proposal for operator/controller | Status class | Required evidence / STOP condition |
|---|---|---|---|
| P-01 | Use Art. 6(1)(b) only for account fields objectively necessary to provide the requested applicant-assistance account; security/fraud controls may use narrowly documented Art. 6(1)(f) after necessity/balancing. Do not use consent for essential account processing by default. | OWNER_DECISION_REQUIRED | Field-purpose map, balancing record, account closure and retention decision. STOP on unspecified fields/purpose. |
| P-02 | Treat session-only CV parsing, durable CV storage, and later CV-derived matching as separate operations. Select Art. 6 basis per operation; where Art. 9 data is intentionally processed, identify a valid Art. 9(2) condition and safeguards. Do not assume Art. 9(2)(a) checkbox alone cures an invalid Art. 6 basis or makes broad/indefinite storage necessary. | OWNER_DECISION_REQUIRED + SPECIALIST_REVIEW_REQUIRED | Actual data/payload and recipient map, text-to-binary proof, Art. 6/9 analysis, notice review, retention. STOP on general/unspecified sensitive-data use. |
| P-03 | Applicant's personal application-management feature may be Art. 6(1)(b) only to the extent objectively necessary to provide that requested service; optional durable history should remain separately optional if not necessary. Employer recruitment is a distinct controller purpose and must not inherit the applicant's basis or consent. | OWNER_DECISION_REQUIRED | Distinguish application-assistance from an employer's selection/recruitment, record fields/recipients and periods; STOP on cross-purpose reuse. |
| P-04 | Retain only minimal proof needed for accountability, security or a specific legal claim; do not presume Art. 6(1)(c) without identifying the concrete legal duty. Choose a bounded period and access controls. | OWNER_DECISION_REQUIRED + TECHNICAL_EVIDENCE_REQUIRED | Receipt schema, fields, access, TTL/deletion, backup coverage and legal-hold rule. STOP while no approved period exists. |
| P-05 | Fulfil access/portability only where the statutory scope applies; export personal data without unrelated third-party data, secrets or internal security material. | TECHNICAL_EVIDENCE_REQUIRED | Data-class/store completeness and response workflow; distinguish Art. 15 access from Art. 20 portability conditions. STOP before claiming complete cross-domain export. |
| P-06 | Apply erasure where Art. 17 conditions hold; document specific exceptions, legal holds and per-store outcomes. Withdrawal is prospective cessation of consent-based processing, not automatically an erasure request. | OWNER_DECISION_REQUIRED + TECHNICAL_EVIDENCE_REQUIRED | Verified request, per-store deletion/retention evidence, S3 versions, provider acknowledgements, backup/PITR restore reconciliation. STOP on partial/unverified purge represented as complete. |
| P-07 | Keep the three existing storage purposes independent. Record grant/withdrawal evidence as proof of the event, not proof by itself of valid/free/informed consent. Keep a distinct Art. 9 explicit choice where genuinely relied upon. | OWNER_DECISION_REQUIRED + TECHNICAL_EVIDENCE_REQUIRED | Approve exact purpose/text/recipient/basis; test missing/withdrawn denial per affected write and preserve append-only history. STOP on draft/mismatched text or ungated dependent write. |
| P-08 | Use existing versioned privacy notice; provide information under Arts. 12–14 in concise, accessible form, including controller/contact, purposes/bases, recipients/transfers, periods/criteria, rights, complaint, mandatory/optional fields and automated decision-making where applicable. A consent notice is not a substitute. | OWNER_DECISION_REQUIRED + SPECIALIST_REVIEW_REQUIRED | Compare rendered live pages and actual flows against each activity/recipient; STOP on material undisclosed flow or stale version. |
| P-09 | Determine controller/processor/joint-controller role by actual purposes/means, not labels. Execute Art. 28 terms where processor relationship exists; verify current AWS, Vercel, Jobsearch, Orders and enabled AI/job/email/cache provider terms, sub-processors, region and transfer basis. | PROVIDER_EVIDENCE_REQUIRED + OWNER_DECISION_REQUIRED | Current signed terms, subprocessor list, locations, SCC/adequacy/transfer assessment where relevant and actual deployment map. STOP on unknown recipient or unprotected restricted transfer. |
| P-10 | Complete Article 30 records and Art. 32 risk-appropriate controls; maintain evidence and accountability. | TECHNICAL_EVIDENCE_REQUIRED + OWNER_DECISION_REQUIRED | Signed/maintained ROPA, TOM evidence, incident/access review, retention and provider attachments. Do not call working inventory a completed ROPA. |
| P-11 | Complete documented Art. 35 screening per processing operation; CV/special-category data, systematic evaluation/profiling, scale and employment-related effects are risk indicators, not an automatic conclusion from feature names alone. If high risk is likely, perform DPIA before processing; consult supervisory authority before residual high-risk processing where Art. 36 requires. | SPECIALIST_REVIEW_REQUIRED + OWNER_DECISION_REQUIRED | Nature/scope/context/purpose, necessity/proportionality, risk/mitigations and reasoned DPIA conclusion. STOP if required DPIA is incomplete. |
| P-12 | Define recovery window by necessity and lawful retention, separate from primary-store retention; restore must reconcile consent/withdrawal and erasure ledger before serving data, preventing deleted or withdrawn subjects from being reactivated. | OWNER_DECISION_REQUIRED + TECHNICAL_EVIDENCE_REQUIRED | Approved backup/PITR schedule, immutable event coverage, tested restore reconciliation, evidence of re-deletion; STOP on resurrection risk or unbounded recovery copies. |

### Sources checked (official; access date 2026-12-07)

- GDPR/DSGVO, Regulation (EU) 2016/679, especially Arts. 5–9, 12–22,
  24–25, 28, 30, 32, 35–37, 44–49:
  <https://eur-lex.europa.eu/eli/reg/2016/679/oj>. EUR-Lex HTML retrieval was
  challenged by its web firewall in this review; article references are to the
  official regulation identifier, and exact paragraph-level application must
  be checked by the responsible reviewer before decisions are signed.
- EDPB Guidelines 05/2020 on consent under Regulation 2016/679:
  <https://www.edpb.europa.eu/our-work-tools/our-documents/guidelines/guidelines-052020-consent-under-regulation-2016679_en>.
- BDSG § 26 (applicant/employment context and special-category processing):
  <https://www.gesetze-im-internet.de/bdsg_2018/__26.html>.
- BDSG § 38 (DPO thresholds and independent triggers):
  <https://www.gesetze-im-internet.de/bdsg_2018/__38.html>.
- AGG § 15(4) (two-month written assertion period for specified claims):
  <https://www.gesetze-im-internet.de/agg/__15.html>. This is not a blanket
  retention period for all applicant records; assess claim type and other
  limitation periods separately.
- BGB § 195 (regular three-year limitation period):
  <https://www.gesetze-im-internet.de/bgb/__195.html>; commencement and
  applicable exceptions require separate review. Do not mechanically use three
  years as the retention period for all records.
- AI Act, Regulation (EU) 2024/1689, Art. 6, Art. 113 and Annex III point 4(a)
  (employment/recruitment AI classification/application dates):
  <https://eur-lex.europa.eu/eli/reg/2024/1689/oj>. The official EUR-Lex page
  was not readable in this fetch; verify exact classification, provider/deployer
  role and applicable dates against the official consolidated text. As of the
  review date, do not claim a system is high-risk solely because it uses AI;
  assess its intended purpose and Annex III scope. Where Annex III employment
  use applies, the Act's high-risk duties and applicable dates are separate
  from GDPR lawful basis and do not replace it.

No blanket external-lawyer sign-off is asserted as a statutory prerequisite.
Named controller/owner decisions are required; specialist review is proposed
only for the fact-sensitive Art. 9, DPIA, role/transfer and AI classification
questions. DPO appointment is a controller decision to assess under GDPR
Art. 37 and BDSG § 38: determine regular staff count and whether Art. 35 DPIA-
requiring processing or the separate commercial-transfer/market-research
trigger applies, independently of headcount. No employee-count or activity
evidence was available here, so no appointment conclusion is made.

## Targeted closure reconciliation (2026-12-07)

This supplements, and does not replace, P-01–P-12 above. Existing identity,
consent, encryption, C1A/C1B and security evidence is accepted within its
recorded test/source boundary; none is reopened without a concrete mismatch.
The current master `DSGVO-MASTER-ORCHESTRATION-STATUS.md` carries the proposed
retention clocks, shorter-window preservation, source/config discrepancy list,
legal-hold separation and compact blocker/DEV2 preparation table. No TTL,
lifecycle, PITR or feature-flag value is changed by this package.

Specific P-12 implementation status: Terraform declares a durable deletion
ledger table, GSI, scoped IAM/environment names; the repository uses conditional
writes and synthetic tests. Both `DELETION_LEDGER_ENABLED` and the R08 PITR
variable default false. On the reviewed source the durable ledger is not
instantiated from the C1A/C1B public erase path, nor is its restore reconciliation
consumed by a restore-promotion/serving gate. Reconciliation returns a blocked
or required-action result; it does not itself mutate restored data. Thus P-12
is **PARTIAL / TECHNICAL_EVIDENCE_REQUIRED**, not “ledger absent”: only this
existing-path integration and a synthetic no-resurrection test for erased data
and withdrawn consent remain. Do not duplicate the ledger or claim live restore
protection.

Official-source retrieval cross-check requested by
`RIS-DSGVO-REMAINING-DECISIONS-01` (2026-12-07):

- GDPR CELEX `32016R0679`, supplied bilingual EUR-Lex URL:
  <https://eur-lex.europa.eu/legal-content/DE-EN/TXT/?from=de&uri=CELEX%3A32016R0679>
- AI Act CELEX `32024R1689`, supplied German EUR-Lex URL:
  <https://eur-lex.europa.eu/legal-content/DE/ALL/?uri=CELEX%3A32024R1689>
- BDSG § 38, official text retrieved:
  <https://www.gesetze-im-internet.de/bdsg_2018/__38.html>

The EUR-Lex fetches returned no readable text in this session. This package
therefore records the official references but makes no new article-level
conclusion from those failed fetches. The previously retrieved official § 38
text states the 20-person regular automated-processing threshold and the
independent Art. 35-DPIA and commercial-transfer/market-or-opinion-research
triggers; actual headcount and activity facts remain unprovided. No DPO
appointment conclusion can be made from repository evidence alone.
