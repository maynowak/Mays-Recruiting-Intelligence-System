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
