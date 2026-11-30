# RIS–Mays DSGVO Identity Closure 07

**Status:** Paket A BLOCKED pending cross-repository owner approval. Paket B
TESTED in the isolated, manifest-bound synthetic evidence workflow. Paket C
reviewed; no provider pin or version changed.
**Baselines:** RIS `a75f719`; Mays-Orders `c0b39d4`.

## Paket A — identity binding: contract boundary

The existing contracts do not authorize end-user delegation across the
asynchronous RIS worker boundary:

- RIS API Gateway verifies Cognito JWT claims at acceptance. RIS `userId` is the
  verified RIS `sub`; issuer and tenant/client context are distinct values.
- The canonical WorkItem persists RIS user/tenant/requester context, not the
  user JWT. Jobsearch uses a separate identity boundary; no account-linking or
  canonical mapping to Mays-Orders `subjectId` is established by these baselines.
- Mays-Orders derives ordinary order ownership from its own verified JWT
  `sub` and its consumer from verified issuer/client claims. Its source rejects
  delegated creation without a verified contract. `verified_internal_signed`
  is named but is not in `VERIFIED_CONTEXTS`; internal signed owner/actor
  resolution is therefore not implemented. Order-body identity is not trusted.
- RIS Orders HTTP currently has service authentication/token selection, but that
  service credential proves the caller, not the affected user. No trusted user
  JWT source exists in the WorkItem producers. Forwarding a user JWT would also
  persist or convey a long-lived user credential through asynchronous work.

Accordingly, this gate adds no identity claim, user-JWT forwarding, Mays owner
write, or provider behavior. Negative identity evidence from Gate 06 remains
valid. Mays `lambda/tests/test_identity.py` passes 31/31 on candidate `c0b39d4`,
including delegated-resolution rejection, missing/unverified internal context,
manipulated values, owner/actor separation, and consumer namespace separation.

### Provider contract proposal — approval required before implementation

If the owners choose to support this flow, approve a **new versioned RIS→Mays
Orders signed delegation assertion**, separate from both service authentication
and user JWTs. Do not deploy or implement this proposal based on this report.

1. At request acceptance, RIS must resolve the verified source principal through
   the owner-approved cross-pool resolver (DSGVO-02 D02-04). The result must be
   a Mays-recognized owner identity plus target `consumerId`; raw body IDs,
   email, matching `sub` strings, or an unlinked Jobsearch principal are not
   mapping evidence. Store only the resolver's opaque/versioned owner reference
   and tenant binding on WorkItem; never store the user JWT.
2. Immediately before each Mays HTTP attempt, RIS authenticates as the registered
   RIS service using the separately approved service credential, and attaches a
   short-lived detached signed assertion (`RIS-MO-OWNER/1`). The assertion
   contains `iss` (registered RIS signer), exact `aud` (Mays Orders API),
   `ownerRef`/resolved provider owner, `consumerId`, `tenantId`, service
   `actorId`, `orderId`, RIS `workId`, stable `idempotencyKey`, `iat`, `nbf`,
   `exp` (maximum 120 seconds), unique `jti`, and `kid`. No user JWT or signing
   key is included. Mays pins allowed algorithms and trusted public keys; it
   verifies signature, issuer, audience, time bounds, exact consumer/tenant
   scope, and that assertion order/work/idempotency bindings match the request.
3. Define replay/retry semantics before coding: an exact duplicate operation
   with the same order/work/idempotency tuple is an idempotent retry; the same
   `jti` or idempotency key with a different owner, consumer, tenant, order, or
   work is rejected. Mays persists/reconciles replay/idempotency state for at
   least the assertion validity plus the existing operation-retention window.
   RIS refreshes the short-lived assertion per retry; it does not put assertions
   in SQS or WorkItem storage.
4. New Mays contract behavior is additive/versioned and fail-closed. Until the
   resolver, service signer, consumer mapping, key custody/rotation/revocation,
   replay store, error semantics, and provider-owned original tests are approved
   and implemented, Mays continues rejecting delegation and RIS worker Orders
   creation remains blocked for end-user-owned orders.

**Owner decisions requested:** (a) approve/reject the resolver and owner mapping
model; (b) approve/reject the `RIS-MO-OWNER/1` assertion and replay semantics;
(c) name RIS/Mays identity, service-auth, key-custody and privacy owners; (d)
decide retention for the mapping, assertion replay records, and audit metadata.
These choices have security, privacy, provider API, and operational impact and
are not inferred from the existing `verified_internal_signed` placeholder.

## Paket B — AgentBody regression

Root cause of the observed `KeyError: data`: the test read business result data
from a fail-closed `PRIVACY_EVIDENCE_INVALID` result. The current Addition
package evidence named artifact SHA `2f3a…`; the required deterministic local
build was `e14e…`, so ordinary Eligibility correctly denied execution. The
reported test was not actually calling `body.execute(item)` twice; it called it
once and then indexed `data` without first demonstrating that execution was
authorized. Runtime authorization was not weakened.

The existing regression now makes two executions through the same AgentBody,
checks successful/equal business result data, and verifies a deep-copied
WorkItem remains unchanged. The exact regression is included in the Addition
manifest selection and the existing one-run synthetic bootstrap activation
allowlist. The bootstrap remains pytest-only, time/process/manifest-bound, and
denies every node outside its explicit activation set. It creates no production
evidence or runtime exception.

**Validation:** `python -m installer.agent_install --agent addition-agent
--stage privacy-evidence` → PASSED; exact manifest selection **102 passed, 0
failed/skipped/deselected**. Normal loader accepted regenerated evidence bound
to source `3195816` and deterministic artifact SHA
`e14e3e31351b1c56820ce6427e5898eb5a5a3674b40bfcf132cb13d396db359d`. This is
local synthetic evidence only. Running the transport test file directly without
the required bootstrap still correctly fails synthetic-scope Eligibility; that
unsupported invocation is not reported as a product regression pass.

## Paket C — RC4 and candidate versioning

- Mays candidate `c0b39d4` remains `v0.6.0-rc.1` + 39 commits; RC4 tag resolves
  to `5bc154e`. No claim that the post-tag candidate is the released RC4.
- `provider-candidate.json` labels the integration candidate `0.1.0-alpha.1`
  and marks it isolated/not for deployment. Terraform `deployment_version`
  accepts only `major.minor.patch`; that prerelease string is not a valid
  deployment version. Builder/Installer package versions remain `0.1.0`.
- Do not force these independent labels into one sequence. A release decision
  must select a provider release/tag and a separate deployment version after
  the provider contract is implemented and validated. This task changes
  neither Mays source/version nor the active RIS pin.

## Scope and evidence

No RC4 reintegration, provider implementation, active pin change, AWS operation,
activation, deployment, or main merge occurred. Gate 06's report remains at
[`RIS-MO-DSGVO-IDENTITY-RELEASE-GATE-06.md`](RIS-MO-DSGVO-IDENTITY-RELEASE-GATE-06.md).
The DSGVO master remains PARTIAL; this work does not close identity mapping,
legal/retention/key decisions, or end-to-end release readiness.
