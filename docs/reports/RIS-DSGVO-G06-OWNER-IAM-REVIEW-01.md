# G06 owner-bound S3 version-list review

**Disposition: scoped source correction prepared; not deployed or live-verified.**
Review baseline: `3905052977f807871a65a7fe2d049519251c7cca`; review-only
comparison: `e0f57a1`. The current correction changes only Terraform IAM
source, tests, and existing documentation; runtime code, credentials, and AWS
state were not changed.

**Scope correction at RIS `e629de2`:** the earlier Identity Pool recommendation
is withdrawn and superseded by the existing RIS owner-bound C1A/C1B path below.
Terraform source now grants version inventory/deletion only for keys under
`tenant/*/users/*/documents/*`, using the existing durable erasure operation,
write freeze, CVDocument references, and per-action fencing. This is a local
source change only; there was no plan, apply, AWS mutation, or live authorization
verification. Do not implement an Identity Pool or broaden erasure to all agents.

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

## Historical IAM identity analysis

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

The following options were considered in the earlier IAM-only review and are
**withdrawn by the scope correction above**. They are preserved only to explain
why an Identity Pool was considered; they are not current proposals or an
implementation prerequisite.

## Earlier options (superseded)

These are decision options against the current RIS path, not approvals or
claims of implementation. Every option must preserve the durable erasure
operation/freeze as the source for the key prefix and prove same-owner version
deletion and cross-owner denial before enabling `ListBucketVersions`.

| Option | Trusted owner identity and anti-spoofing | Versioning / erasure | Code and IAM delta | Resources / cost | Existing integrations |
|---|---|---|---|---|---|
| **A. Keep fail-closed (current)** | No IAM owner identity; Lambda scope remains verified from Cognito JWT and durable WorkItem/erasure record. Caller-selected tags are not trusted. | No IAM version listing; runtime erasure remains unavailable/fail-closed. No false completion. | No change; keep `s3:ListBucketVersions` absent and legacy eraser disabled. | None; $0 incremental. | No auth/integration change; document erasure remains blocked. |
| **B. Cognito Identity Pool credentials with principal tags (preferred to evaluate)** | User Pool JWT is validated by an Identity Pool; map `sub` and the verified tenant claim to AWS-issued role-session principal tags. Trust must restrict the exact pool and authenticated role; S3 prefix policy must bind both tags. Never accept arbitrary client tags or shared-role self-assumption. Claim issuance, tenant immutability, mapping, and account separation require review. | May authorize version listing/deletion and multipart cleanup only when AWS-issued tags match the durable erasure owner. Tests must compare JWT owner, durable operation owner, and IAM-scoped prefix and reject mismatch. | Add Identity Pool, authenticated role/mapping, constrained bucket-list and object-version permissions, client credential exchange, and contract tests for changed claims, stale token, wrong role, delete markers, and cross-owner requests. | New Identity Pool and IAM role/policies. No separate monthly Identity Pools fee is expected; STS/API and S3 requests remain usage-billed. Confirm current pricing/quotas before approval. No resource created here. | Existing API Gateway JWT/Lambda routes need not be replaced. Erasure requires a separate credential exchange; current JWT-only clients remain unchanged unless opted in. |
| **C. Server-side owner credential broker** | Broker derives owner from existing verified Cognito context and issues constrained credentials; caller cannot choose owner/session tags. Trust binds the broker and limits tags to broker-authorized claims. | Supports version-aware erasure only if broker identity and role session match the durable operation owner. | Add broker request authorization, role lifecycle, revocation/audit, narrowly scoped S3 version actions, and policy/runtime tests. | Additional broker Lambda/API, IAM roles, logging and operations; may incur paid usage. Explicit approval required. | Existing JWT clients may remain unchanged with a server-side broker, but latency, failure modes, and an additional service dependency are introduced. |

**Historical recommendation withdrawn:** no Cognito Identity Pool, broker,
second identity path, or new role is part of the current solution. The prior
table is not approval to add those components.

## Current scope-aligned behavior

- **Data owner boundary:** Mays-Orders owns persisted Orders, Order lifecycle,
  and authorized result retrieval. RIS does not erase provider-owned Orders or
  create a privacy AgentOrder. RIS WorkItems store their own input and complete
  results with the existing `result_reference`; the current 30-day TTL and
  terminal duplicate-suppression behavior remain unchanged. That operational
  TTL is not legal retention approval. Agents do not own a parallel result
  store or result transport.
- **Affected object class:** the C1B S3 phase applies to RIS-owned document
  bytes referenced by owner-scoped `CVDocument` records. CV bytes are fetched
  from the existing tenant/user document key and are transient parser input;
  no general all-agent S3 sweep is authorized.
- **Existing owner/fence:** JWT-verified tenant/user/partner/issuer is bound to
  the durable erasure operation and active write freeze. `DocumentErasureIntegration`
  selects actual CVDocument references and limits the S3 adapter to their exact
  keys. The production adapter rechecks operation, freeze, phase, and attempt
  before inventory/deletion; it deletes concrete version IDs and re-inventories
  before the C1B phase can complete.
- **Source IAM correction:** allow `s3:ListBucketVersions` on the existing
  Documents bucket only when `s3:prefix` matches
  `tenant/*/users/*/documents/*`; allow `s3:DeleteObjectVersion` only on
  `.../tenant/*/users/*/documents/*`. This permission is not an IAM per-user
  identity assertion. The shared execution role relies on the existing verified
  application owner binding and durable fence. Other tenant data, agent results,
  and Orders remain out of the S3 deletion scope.
- **Verification boundary:** local policy/adapter tests establish source
  scoping only. A deployment plan and separately approved apply/live check would
  be needed to establish deployed permissions and actual object deletion. The
  current instruction authorizes neither.

**No identity-architecture decision is requested.** Preserve C1A/C1B-v2
criteria, the existing owner binding, result contracts, 30-day WorkItem TTL,
and all existing fail-closed behavior outside this narrowly scoped CVDocument
S3 version action.
