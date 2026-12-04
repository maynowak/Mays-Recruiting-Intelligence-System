# RIS Privacy Data Inventory v1 (R08-G0)

Status: **SPECIFIED / REVIEW REQUIRED** for legal bases and retention.
This inventory supersedes the shallow lists in `GDPR_DATA_INVENTORY.md` and
`DATA_RETENTION_MATRIX.md` for the R07/R08 scope; those files remain as history.

**R08 Gate-B reconciliation (2026-11-04):** R08-A1 is implemented locally
with production writes disabled; R08-B1/B2A and R08-C synthetic flows are
locally verified. Legal bases, approved retention, backup/PITR, restore
reconciliation, full S3 version purge and live deployment remain open. The
deletion-ledger seven-year statement in the backup contract is not a receipt
retention approval and no implemented deletion ledger was found.

| Category | Owner | Purpose | Legal basis | Storage | Retention | Export | Delete | Evidence | Gap |
|---|---|---|---|---|---|---|---|---|---|
| Cognito identity (sub, email, tenant claim, groups) | RIS | auth, tenant isolation | REVIEW REQUIRED | Cognito | account lifetime | admin/user export | Cognito admin delete + revoke tokens | server_verified | not in G5 erasure |
| UserProfile (name, email, tenant) | RIS | app profile | REVIEW REQUIRED | DynamoDB `user-profile` | TTL `expiresAt` (docs: 2y; REVIEW REQUIRED) | user export | delete row | server_verified | no export/receipt |
| CVDocument metadata (name, size, status, documentId) | RIS | CV management | REVIEW REQUIRED | DynamoDB `partner-profiles` | until delete + legal retention | user export | R08-C; G5 does not cover | server_verified | P1-1 naming/status |
| CVSearchProfile (search config, target roles, location) | RIS | job matching | REVIEW REQUIRED | DynamoDB `partner-profiles` | until delete | user export | R08-C | server_verified | not in G5 |
| ManualSearchProfile | RIS | manual search | REVIEW REQUIRED | DynamoDB `partner-profiles` | until delete | user export | R08-C | server_verified | not in G5 |
| ATSSearchProfile (skills, roles, criteria) | RIS | ATS matching | REVIEW REQUIRED | DynamoDB `partner-profiles` | until delete | user export | R08-C | server_verified | not in G5 |
| S3 CV objects (all versions + delete markers) | RIS | document storage | REVIEW REQUIRED | S3 `${p}-${e}-documents` | object lifecycle / legal | presigned user download | R08-C purge all versions | server_verified after verify | G5 deletes current only |
| Cursor records (`CursorToken`) | RIS | pagination | service operation | DynamoDB `partner-profiles` | 15 min TTL + explicit check | not user content | R08-C delete | server_verified | not in G5 |
| Idempotency records | RIS | safe retry | service operation | DynamoDB `partner-profiles` | 24 h | no | R08-C/TTL | server_verified | not in G5 |
| Capacity counters | RIS | 10/2/5 limits | service operation | DynamoDB `partner-profiles` | until resource/parent gone | no | R08-C derive keys | server_verified | no direct user index |
| Lifecycle guards | RIS | delete safety | service operation | DynamoDB `partner-profiles` | until operation ends | no | R08-C | server_verified | no direct user index |
| Privacy receipts (journal) | RIS | operation/decision evidence | REVIEW REQUIRED | DynamoDB `privacy-receipts` | **no TTL; REVIEW REQUIRED** | read model R08-B | R08-C policy extension | server_verified | production writes disabled in R08-A1 |
| Credentials / APIProfiles | RIS | machine auth | REVIEW REQUIRED | DynamoDB `credentials`, `api_profiles` | expiry/revocation | metadata export | G5 revokes; physical delete later | server_verified | registry remains |
| Entitlements | RIS | agent access | REVIEW REQUIRED | DynamoDB `entitlements` | TTL `validUntil` | user export | TTL/erasure policy | server_verified | G5 retains |
| Work items (non-terminal/terminal) | RIS | execution tracking | REVIEW REQUIRED | DynamoDB `work-items` | TTL 90 days (docs) | references only | G5 cancels non-terminal; terminal retained | server_verified | terminal payload retention |
| Jobsearches | RIS | job search history | REVIEW REQUIRED | DynamoDB `jobsearches` | TTL `expiresAt` | user export | R08-C | server_verified | not in G5 |
| Partner registry / applications | RIS | partner auth | REVIEW REQUIRED | DynamoDB `partner-applications` | partner lifetime | admin metadata | partner offboarding | server_verified | not user erasure |
| CloudTrail | RIS | audit | legal/legitimate interest REVIEW REQUIRED | S3 trail bucket | 90 days (docs) | admin | retention only | server_verified | no immediate erasure |
| CloudWatch Logs | RIS | observability | legitimate interest REVIEW REQUIRED | CloudWatch | 30 days (docs) | admin | retention only | server_verified | PII minimization needs review |
| Terraform state/backups | RIS | operations | operations | S3 + lock | operational | no | destroy/version purge | server_verified | may contain resource IDs |
| Backups/PITR | AWS/RIS | recovery | REVIEW REQUIRED | AWS backups | provider/config | no | not erased by G5 | not_provable/third_party | restore ledger needed |
| Browser session/local storage | Jobsearch/browser | UI session | REVIEW REQUIRED | browser | session | browser export | client sign-out | client_reported | outside RIS |
| Jobsearch cache | Jobsearch | UI performance | REVIEW REQUIRED | browser/unknown | unknown | unknown | unknown | not_provable | separate boundary |
| AI provider data | external provider | matching assistance | REVIEW REQUIRED | provider | provider contract | provider evidence | provider deletion | third_party_confirmed only | no RIS server AI call found |
| Mays-Orders orders | Mays-Orders-AWS | order service | REVIEW REQUIRED | Orders DynamoDB | Orders policy | Orders internal | Orders internal | server/third-party | no running instance assumed |

## Retention gaps

- Partner-profile resource items have no TTL (`expiresAt` is absent); they
  persist until explicit deletion. Only cursor/idempotency items use TTL.
- UserProfile TTL and WorkItem TTL are documented but **not a legal decision**;
  REVIEW REQUIRED.
- S3 versioning retains old versions/delete markers beyond current-object
  deletion.
- Backups/PITR are not covered by application erasure.
- Logs/audit retention is time-based, not subject-erasure-based.
- The receipt journal table has no TTL. Its retention/lösch rule is
  **REVIEW REQUIRED** and production writes stay fail-closed
  (`PRIVACY_RECEIPT_JOURNAL_ENABLED=false`) until approved. R08-A1 provides the
  storage repository; no CRUD emission exists yet.

## Source-based retention and data-class reconciliation (2026-12-04)

This addendum records source configuration and code behavior only. It does not
approve a legal basis or retention period, attest deployed settings, or claim
that DynamoDB TTL has deleted records. The historical table above remains
visible; these source corrections take precedence for implementation facts.

| Data class / source | Implemented behavior verified in source | Retention and deletion disposition |
|---|---|---|
| UserProfile (`terraform/modules/dynamodb/main.tf` `user_profile`; `jobsearch/partner_profile_contract.py`; handler profile writers) | Table has TTL enabled on `expiresAt`; the canonical profile contract does not establish a universal 2-year policy. | Do not attest the historical “2y” as implemented or approved. Confirm actual writes/epoch format and select an owner/legal period; explicit erasure path exists but does not itself settle retention. |
| WorkItems (`agents/runtime/work_item.py`, `lambda/handler.py`, `terraform/modules/dynamodb/main.tf`) | New producers write numeric epoch-second `expiresAt` values 30 days after creation; reads normalize legacy ISO timestamps. Terminal rows retain existing duplicate-suppression data until TTL cleanup. | 30 days is an operational duration, not legal approval or proof of the asynchronous TTL deletion time. Owner/legal retention approval remains required. |
| Jobsearch history (`terraform/modules/dynamodb/main.tf` `jobsearches`; `jobsearch/`) | Table TTL is enabled on `expiresAt`; source configuration alone does not set the duration for every record or prove expiration processing. | Historical “TTL expiresAt” describes a mechanism, not a duration or legal rule. Owner must attest write format/period and erasure coverage. |
| User cursor and idempotency records (`jobsearch/` repositories; profile table) | Source implements short-lived cursor handling and time-bounded idempotency logic; TTL cleanup is asynchronous and must not be used as an authorization check. | The 15-minute/24-hour values are operational windows, not approved personal-data retention. Confirm stored payload class and deletion behavior. |
| S3 CV/document objects (`terraform/modules/documents/main.tf`, document and erasure adapters) | Bucket versioning is enabled. Existing C1B selects owner-scoped `CVDocument` references, inventories/deletes their concrete versions and delete markers, then re-inventories under the durable freeze. The legacy current-object helper remains fail-closed. Local Lambda IAM source is scoped to version listing/deletion under `tenant/*/users/*/documents/*`; it is not deployed or live-verified. | No finite lifecycle period is implemented for document versions. C1B remains subject to existing flags/fences and deployed verification; IAM source changes alone do not prove or trigger erasure. |
| Analysis job objects (`terraform/modules/analysis_runtime/main.tf`, `agents/analysis/job_store.py`) | Application access TTL is 2h by default / 4h maximum; S3 lifecycle backup expiration is configured to 1 day. These are separate controls. | Source values verified, but not a legal approval or deployed-state attestation. Validate content classification and cleanup/backup interaction with the owner. |
| Application/Lambda logs (`terraform/modules/*`, `terraform/variables.tf`) | Some log groups are configured at 14 days; other groups use `var.lambda_config.log_retention_days`. | Historical 30-day statement is not universally supported. Inventory each deployed log group and confirm whether events contain personal data; owner must approve period. |
| SQS messages (`terraform/modules/sqs/main.tf`, `terraform/variables.tf`) | Queue retention defaults to 1,209,600 seconds (14 days). | Operational queue expiry only; not a legal retention determination. Confirm payload minimization and DLQ configuration separately. |
| Privacy receipts, backups/PITR, CloudTrail and Terraform state | Receipt table has no TTL; backup/PITR and audit/state retention are controlled outside subject erasure and need separate source/deployed review. | Keep REVIEW REQUIRED; do not infer a seven-year receipt period, complete backup purge, or subject-erasure capability. |

Data classes remain owner-review items: identity/contact fields, CV/document
content and metadata, search criteria/history, work payloads, security/audit
events, and operational identifiers must be classified from actual payloads
and access paths. No source review here proves actual production records,
deployed lifecycle configuration, legal basis, or an approved schedule.

## Evidence levels by source

| Source | Maximum evidence |
|---|---|
| RIS server-side write/read/delete result | `server_verified` |
| Verified provider/API response | `third_party_confirmed` |
| Browser/client event | `client_reported` |
| Request queued but not executed | `requested` |
| Backup/provider deletion without independent proof | `not_provable` |
