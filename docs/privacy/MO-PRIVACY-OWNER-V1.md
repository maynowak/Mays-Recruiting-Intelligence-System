# MOPrivacyOwnerV1

**Version:** 1.0. **Scope:** additive persisted fields on RIS-owned direct
`POST /orders` writes to the Mays-Orders table. This is a technical storage
contract, not a legal basis, deployment assertion, historical backfill, or
authorization for real-data processing.

## Trusted source and derivation

The only identity input is the `_identity(event)` result from API Gateway's
verified JWT claims (`requestContext.authorizer.jwt.claims`). The verified
`sub` is copied exactly to `subjectId`; no request body, serialized AgentOrder,
profile, agent result, or caller-controlled metadata may supply or override
either subject or consumer identity.

`consumerId` follows the Mays-Orders `derive_consumer_id` contract:
`cognito:<normalized issuer>#<verified client_id>`. Issuer normalization strips
one leading `https://` or `http://` and trailing slash(es); client identity is
the verified `client_id` claim, or a single string `aud` only when
`client_id` is absent. Both must be present and the verified client must match
the configured API client. Missing/ambiguous/mismatched identity fails closed.

## Persisted fields

For an order `ord_<id>` with server-generated `createdAt`:

| Field | Value |
|---|---|
| `subjectId` | verified JWT `sub` |
| `consumerId` | `cognito:<normalized issuer>#<verified client_id>` |
| `gsi2pk` | `SUBJECT#<sub>` |
| `gsi2sk` | `ord_<id>#<createdAt>` |

Applies to both direct retail and AgentOrder writes only when the common
verified `_identity` is available. RIS `ownerIssuer`, `ownerSubject`,
`ownerKey`, actor fields, and GSI3 are unchanged. Other write paths are not
covered by this package. Existing legacy rows are not backfilled; existing
RIS owner authorization remains fail-closed for unbound rows (404).

## Verification boundary

`tests/test_mo_privacy_owner_contract.py` creates a synthetic fixture through
the RIS handler and, in an isolated child process with AWS environment removed,
uses actual Mays `OrderService.inspect_subject`, `export_subject`, PREVIEW
erase, and EXECUTE ERASE. It checks consumer and subject isolation. The Mays
source must be exact commit `80f340b61d6f3e3f8efa3c6acdc82840c6c08f77`; this
comparison checkout is separate from RIS's immutable integrated-provider pin
`db4f9e79980443de1cd3d5b688a33c0cf0eb771f`.
