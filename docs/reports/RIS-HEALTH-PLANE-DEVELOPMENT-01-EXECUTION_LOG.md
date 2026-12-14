# RIS-HEALTH-PLANE-DEVELOPMENT-01-EXECUTION_LOG.md

## Checkpoint
RIS-HEALTH-PLANE-DEVELOPMENT-01

## Status
LOCAL CONTRACT TESTS PASS; LIVE DEV2 HEALTH ACCEPTANCE FAILS — see 2026-12-14 checkpoint

## Gate H1 — SECURITY
Status: PASS
Changes:
- Updated API Gateway route GET /health from authorization_type NONE to JWT
- All RIS HTTP routes now require Cognito JWT
- Anonymous access blocked
Verification:
- curl without token returns 401
- Terraform apply successful

## Gate H2 — HEALTH CONTRACT
Status: PASS
Implementation:
- HealthState dataclass with componentId, componentType, status, observedAt, validUntil, source
- HealthStatus enum ALIVE, DEGRADED, DOWN, UNKNOWN, STALE
- Validation, expiration handling, fail-closed evaluation
Tests:
- 8 passed

## Gate H3 — CLOUDWATCH / EVENTBRIDGE
Status: PASS
Implementation:
- Terraform module health_plane with S3 bucket, EventBridge rule, Lambda writer
- Reuses existing CloudWatch alarms
- Event filtering for CloudWatch Alarm State Change
Tests:
- Design documented

## Gate H4 — HEALTH STATE WRITER
Status: PASS
Implementation:
- Event validation, component identity resolution, status derivation
- Timestamp validation, stale event rejection, duplicate safe
- Writes to private S3 with Block Public Access
Tests:
- 3 passed

## Integration
Status: PASS
- Module integrated into root Terraform
- terraform fmt: PASS
- terraform validate: PASS
- Lambda packaging: PASS
- Terraform plan: 13 to add, 1 to change, 0 to destroy
- Health Plane public/private split integrated
- Status Publisher implemented
- CloudFront OAC public presentation implemented

## Architecture Decision Update
RIS-HEALTH-PLANE-PUBLIC-PRIVATE-SPLIT-01
- Private Health State bucket remains private
- Public Health Presentation requires separate publication mechanism
- Status Publisher Lambda reads private state, publishes sanitized public-status.json
- Public static health.html served via CloudFront with private S3 origin
- No direct public access to private state bucket
- H1 Cognito protection preserved for GET /health API

## 2026-12-14 — DEV2 live health-contract acceptance

Read-only inspection was performed on
`integration/ris-upgrade-candidate-01` at `10813da4`, account `262370457690`,
region `eu-central-1`, workspace `ris-dev2`; state lineage
`a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial 133, zero tainted instances.
No AWS resource, identity, object, or schedule was changed.

### Results by path

| Contract step | Live result |
|---|---|
| CloudWatch alarms | Seven DEV2 alarms currently report `OK`. |
| Alarm state event → writer | EventBridge alarm-state rule is ENABLED and targets the Active health writer. Five writer invocations were observed, with zero Lambda errors in the queried metric window. |
| Writer → private S3 | `ris-dev2-dev-health-state` is versioned and has all four S3 Public Access Block controls enabled. Five alarm snapshots exist under `components/cloudwatch_alarm/`; each contains only health metadata. |
| Freshness / validity | At `2026-12-14T13:15:21Z`, all five snapshots were `ALIVE` but expired: observations were about 24.8–25.4 minutes old, with `validUntil` around 12:55Z. Two current `OK` alarms (`ris-dev2-dlq-messages`, `ris-dev2-dynamodb-throttled`) had no snapshot. None is valid `ALIVE` now. |
| Scheduled publisher | EventBridge publisher schedule is ENABLED at `rate(5 minutes)`. The publisher Lambda is Active, but its last 12 measured invocations in the inspected two-hour window had 12 errors. Recent logs report `Runtime.ImportModuleError: Unable to import module 'publisher': No module named 'publisher'`. |
| Publisher → projection | The deployed publisher package SHA-256 is `60c5f7a6f4486fa47fd68aca9c600701f8ad8a4becdc8362374c23423b5f7e59`; its ZIP contains `agents/health/publisher.py` but no root `publisher.py`, while the configured handler is `publisher.lambda_handler`. The public bucket has `health.html` but no `public-status.json`. |
| Public boundary / CDN | SSM target v2 has `health_public_cdn_enabled=false`; no CloudFront distribution references the DEV2 health-public bucket. Both health buckets have all four Public Access Block controls enabled; no public bucket policy or website endpoint is configured. No public infrastructure was added. |
| Projection data minimization | Existing publisher code emits only `overall`, component type/status, and freshness timestamps; it does not read or publish business tables. No projection object currently exists to inspect live. |
| JWT API acceptance | Separate result: remains BLOCKED from the prior checkpoint because no authorized synthetic JWT was available. This is not inferred from the Health Plane result. |

### Contract assessment

**HEALTH PLANE: FAIL.** The private bucket is isolated, but its `ALIVE`
snapshots are stale and incomplete. The publisher cannot import its configured
handler and has not produced the public projection. The static page's existing
missing/fetch-error path renders `NOT_OK`, not `OK`; however no live page is
served while CDN and public bucket access are disabled.

There is also a source-level fail-closed gap to review within the existing
contract: `agents/health/publisher.py` drops malformed, non-ALIVE, and expired
states, then sets overall `OK` if at least one valid component remains. It
does not define/require a complete expected component set, so a partially
missing/stale set could still yield `OK`. Its parser reads `observedAt` but
does not reject a future observation time. Existing single-component
fresh/expired tests do not cover these partial-set/future-time cases. No code
or architecture was changed during this acceptance task.

The five-minute schedule remains active and currently invokes the failing
publisher. Do not begin any later cleanup/teardown until this recurring writer
is first controlled and stabilized, as required by the operations contract.
No schedule stop, deployment, retry, or cleanup was performed here.

### Existing evidence reused

The previously recorded health contract/security/publisher tests and local
writer→publisher mock integration remain local evidence only. They do not
override this failed live check. No redundant suite was run.
