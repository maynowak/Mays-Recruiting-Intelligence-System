# G06 owner-bound S3 version-list review

**Disposition: BLOCKED — retain fail-closed denial of `s3:ListBucketVersions`.**
Review baseline: `3905052977f807871a65a7fe2d049519251c7cca`; review-only
comparison: `e0f57a1`. No runtime, IAM, Terraform, tests, credentials, or AWS
state were changed.

## Finding

The existing runtime does have an application-trusted owner source for choosing
the document prefix: API Gateway validates Cognito JWTs; the runtime persists
the verified `sub`/tenant context in WorkItems and the durable erasure
operation/freeze, and `lambda/handler.py` reloads the operation to construct
the owner scope. `ProductionFencedS3VersionedAdapter` receives that scope from
its durable fence callback and constructs
`tenant/{tenant_id}/users/{user_id}/documents/`. Its prefix checks can enforce
same-owner runtime behavior and reject a foreign-owner object.

That is not an IAM-independent owner identity. Lambda executes under one shared
execution role. IAM sees that role session, not the Cognito subject or the
owner stored in DynamoDB. In `e0f57a1`, the Lambda role could assume itself and
request `tenant_id`/`user_id` session tags. The caller holding that shared role
can select those tag values; the trust policy's self-assume and tag-key
restriction therefore do not prove that the tags match the durable operation.
The policy's `PrincipalTag` prefix conditions bind S3 requests to the supplied
tags, not to an independently verified owner. The new session does not close
that trust gap.

Consequently, app/runtime tests could demonstrate correct prefix construction,
same-owner success, and cross-owner rejection in the adapter, but could not
prove IAM denies a caller that supplies another owner's tags. Adding such tests
as an IAM-policy contract would encode a false guarantee. No trusted
per-owner/per-request IAM principal or AWS-verified owner session tag mechanism
exists in the reviewed architecture. Broad bucket grants are not an acceptable
substitute.

## Required owner decision / bounded options

The accountable identity/security owner must decide whether to retain
fail-closed denial (current safe option), or authorize a separately designed
owner-bound IAM mechanism. Any latter decision must identify an already
available trusted AWS principal/credential issuance path whose owner binding
IAM can independently verify, and approve its lifecycle, isolation, and
regression contract. If none exists, it requires explicit approval for new
architecture/resources; it cannot be inferred from Cognito claims, WorkItem
fields, a shared Lambda role, or caller-selected session tags. No mechanism is
implemented or proposed as if it already existed here.

Until that decision and mechanism exist, keep `s3:ListBucketVersions` absent
from the shared role and leave erasure execution fail-closed. No successful
same-owner IAM authorization claim is made; only application-level prefix
scoping is established. This review does not change the overall DSGVO
NO-GO status.

## Concrete minimum solution options (2026-12-04)

These are decision options against the current RIS path, not approvals or
claims of implementation. Every option must preserve the durable erasure
operation/freeze as the source for the key prefix and prove same-owner version
deletion and cross-owner denial before enabling `ListBucketVersions`.

| Option | Trusted owner identity and anti-spoofing | Versioning / erasure | Code and IAM delta | Resources / cost | Existing integrations |
|---|---|---|---|---|---|
| **A. Keep fail-closed (current)** | No IAM owner identity; Lambda scope remains verified from Cognito JWT and durable WorkItem/erasure record. Caller-selected tags are not trusted. | No IAM version listing; runtime erasure remains unavailable/fail-closed. No false completion. | No change; keep `s3:ListBucketVersions` absent and legacy eraser disabled. | None; $0 incremental. | No auth/integration change; document erasure remains blocked. |
| **B. Cognito Identity Pool credentials with principal tags (preferred to evaluate)** | User Pool JWT is validated by an Identity Pool; map `sub` and the verified tenant claim to AWS-issued role-session principal tags. Trust must restrict the exact pool and authenticated role; S3 prefix policy must bind both tags. Never accept arbitrary client tags or shared-role self-assumption. Claim issuance, tenant immutability, mapping, and account separation require review. | May authorize version listing/deletion and multipart cleanup only when AWS-issued tags match the durable erasure owner. Tests must compare JWT owner, durable operation owner, and IAM-scoped prefix and reject mismatch. | Add Identity Pool, authenticated role/mapping, constrained bucket-list and object-version permissions, client credential exchange, and contract tests for changed claims, stale token, wrong role, delete markers, and cross-owner requests. | New Identity Pool and IAM role/policies. No separate monthly Identity Pools fee is expected; STS/API and S3 requests remain usage-billed. Confirm current pricing/quotas before approval. No resource created here. | Existing API Gateway JWT/Lambda routes need not be replaced. Erasure requires a separate credential exchange; current JWT-only clients remain unchanged unless opted in. |
| **C. Server-side owner credential broker** | Broker derives owner from existing verified Cognito context and issues constrained credentials; caller cannot choose owner/session tags. Trust binds the broker and limits tags to broker-authorized claims. | Supports version-aware erasure only if broker identity and role session match the durable operation owner. | Add broker request authorization, role lifecycle, revocation/audit, narrowly scoped S3 version actions, and policy/runtime tests. | Additional broker Lambda/API, IAM roles, logging and operations; may incur paid usage. Explicit approval required. | Existing JWT clients may remain unchanged with a server-side broker, but latency, failure modes, and an additional service dependency are introduced. |

**Recommendation:** evaluate Option B first because Cognito is already the RIS
authentication authority and AWS-issued authenticated role credentials can
cross an independent credential boundary without trusting tags chosen by the
shared Lambda caller. This is a design recommendation, not an implemented
security guarantee: the repository currently has no Identity Pool, role
mapping, or identity-credential flow. Approval is required for the identity
architecture and resource; verify tenant-claim issuance/immutability and
pricing before implementation. Until then Option A is the only authorized
implementation.

**Decision requested from identity/security and product owners:** approve
Option B for detailed implementation planning or retain Option A; explicitly
decide whether user-initiated erasure may use an AWS-credential exchange. Do
not enable version-erasure permissions before that decision and end-to-end
authorization tests.

## Compact decision brief

**Preferred for approval to plan: Option B, Cognito Identity Pool credentials.**
This is not approval to implement and does not change the current fail-closed
state.

- **Trust boundary:** Cognito User Pool JWT is validated by the Identity Pool;
  AWS issues authenticated-role credentials and maps only verified `sub` and
  tenant claims to session principal tags. The authenticated role and S3
  resource policy bind listing/deletion to those AWS-issued tags. Never trust
  client-selected tags or the shared Lambda role. Before design sign-off, the
  owner must confirm tenant-claim issuance/immutability and account/role trust.
- **Erasure execution:** an asynchronous worker loads the durable erasure
  operation and freeze, checks that its owner matches the authenticated identity
  tags, then performs version-aware listing/deletion under that exact tenant
  and user prefix. Mismatch, stale credentials, or incomplete deletion remains
  blocked/retryable; it must never report successful erasure prematurely.
- **Resources:** Cognito Identity Pool, authenticated IAM role and constrained
  trust/permissions, claim-to-principal-tag mapping, credential exchange path,
  and authorization/erasure contract tests. No resource exists today.
- **Cost:** no separate monthly Identity Pool fee is expected; STS/API and S3
  requests remain usage-billed. Confirm current pricing and quotas before
  approval. No resource has been created and no pricing assumption is an
  owner-approved estimate.

**Decision needed:** approve Option B for detailed implementation planning,
including an explicit user-initiated AWS-credential exchange, or retain Option
A. Until approval, keep `s3:ListBucketVersions` denied and erasure fail-closed.
