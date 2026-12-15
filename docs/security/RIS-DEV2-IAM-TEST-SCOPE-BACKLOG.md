# RIS-DEV2 IAM Test-Scope Security Backlog

**Disposition:** controlled DEV2 test acceptance only; not production approval.  
**Data/access boundary:** synthetic test data and authorized test principals.
Existing grants are retained without expansion for isolated DEV2 acceptance.

| Backlog item | Accepted DEV2 test boundary | Production disposition |
|---|---|---|
| Administrative DynamoDB `Scan` on existing offers/credentials tables and entitlement idempotency path | Retain only for evidenced active functions and exact existing table resources. | Not approved. Before production, replace with appropriately keyed access or obtain separate documented security approval. |
| Document objects under `tenant/*` | Retain existing grant only with effective application-side tenant and user ownership checks. Use synthetic documents and authorized tenant-scoped principals. | Not approved as IAM tenant isolation. Prove/enforce isolation independently before production; do not broaden grants. |

Existing authorization, security-boundary, privacy/DSGVO, and tenant-isolation
test evidence remains applicable; this disposition does not claim new DSGVO
research or supersede those tests. No production-risk acceptance is implied.

## Gate

This disposition does not approve the superseded saved plan, upload, pipeline
execution, or AWS mutation. CloudFront/OAC is a separate protected boundary:
no create/update/delete or bucket-policy source change is included without
explicit scope. The previous 178-create plan includes a new CloudFront
distribution and OAC and cannot be used as the target apply plan under this
frozen scope.
