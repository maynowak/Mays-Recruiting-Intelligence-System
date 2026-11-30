# RIS–Mays DSGVO Identity Closure 07

> **CURRENT STATUS CORRECTION (2026-11-30; see Evidence Reconciliation 09):**
> The follow-on owner-assertion implementation described below was withdrawn.
> Mays commits `9adb2fe`, `5a55a05`, and `83e6c00` reverted the temporary
> `RIS-MO-OWNER/1` route and its evidence refreshes; the contract is **NOT
> CURRENT** and is not an accepted provider contract. The approval and test
> statements in the historical follow-on section record that temporary
> checkpoint only. The active Mays pin remains `db4f9e7`; the consolidated
> candidate is `dc4d4a3`. The synthetic-only integration boundary remains
> applicable; no real-person-data approval is implied. Provider-side future
> needs are separately handed off in Evidence Reconciliation 09.

**Status (original closure checkpoint):** Paket A BLOCKED pending cross-repository owner approval. Paket B
TESTED in the isolated, manifest-bound synthetic evidence workflow. Paket C
reviewed; no provider pin or version changed.
**Baselines:** RIS `a75f719`; Mays-Orders `c0b39d4`.

## Historical follow-on: temporary owner approval and implementation (2026-11-30; WITHDRAWN)

At that temporary checkpoint, both RIS and Mays technical-owner approvals
were reported for local implementation and synthetic validation only. The
preferred contract was implemented on isolated feature branches, then the
Mays owner-assertion commits were reverted. These statements are historical;
they do not establish current approval or implementation. The original Paket A
BLOCKED status is current for provider subject linkage; all production gates
remain open.

- Mays adds a disabled-by-default IAM route and RS256 verifier; order creation,
  unique `jti` replay consumption, and idempotency record use one conditional
  transaction. Existing Cognito routes remain unchanged.
- RIS adds an exact synthetic resolver (`RIS-MO-RESOLVER/1`), admission-binding
  validator, RS256 assertion builder, assertion header adapter, and AWS SigV4
  service authenticator. No configured provider means `orders.create` fails
  closed. The synthetic key is test fixture material only.
- Assertion binds resolver version, owner, consumer, tenant, service actor,
  operation, order/work/idempotency identifiers, canonical complete request
  digest, timestamps, and `jti`. Exact duplicate requests return the existing
  order only when the complete binding and request digest match.
- Mays `22b94c7` Lambda full suite: 593 passed; bundle build succeeded. RIS
  focused adapter/XRepo tests: 59 passed; explicit XRepo run with
  `MO_ORDERS_SRC`: 5 passed. No AWS operation, live route test, deployment,
  or active pin change.
- Rebuilt the RIS agent bundle after the Orders adapter changes and renewed
  existing Addition synthetic evidence via its approved isolated bootstrap:
  **102 passed**, zero failed/skipped/deselected; bundle SHA
  `8cbfcf881f540d30191f1f50736b8463cbcb38c23f086cfe395dc820d3fd1842`.
  This reuses the existing DSGVO contract/tests and does not activate the route.
- The deployed route flag remains unset; no production resolver, caller-role
  policy, private key, or key rotation was provisioned. Replay/idempotency rows
  have no TTL; retention and erasure interaction are unresolved, so production
  activation remains blocked.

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

### Withdrawn historical provider-contract proposal — not current / not approved

`RIS-MO-OWNER/1` was a proposed technical architecture for owner review, not
an implementation authorization, and was subsequently withdrawn. Resolver,
assertion, replay/idempotency,
key-management and retention decisions must be presented together in one final
approval package. The design is a **new versioned RIS→Mays Orders delegation
assertion**, separate from both service authentication and user JWTs.

1. **Identity resolution:** At request acceptance, reuse existing Cognito and
   identity infrastructure. The resolver must bind the verified source
   principal to a Mays-recognized owner plus target `consumerId`; it must not
   introduce a second independent user-management system. Raw body IDs, email,
   matching `sub` strings, or an unlinked Jobsearch principal are not mapping
   evidence. Store only the resolver's opaque/versioned owner reference and
   tenant binding on WorkItem; never store the user JWT.
2. **Service + assertion:** Immediately before each Mays HTTP attempt, RIS
   authenticates as the registered RIS service using the separately approved
   service credential and attaches a short-lived detached assertion. Use an
   asymmetric signature with `kid`; Mays verifies against an allowlisted public
   key set. Bind `iss`, exact `aud`, resolved `ownerRef`, `consumerId`,
   `tenantId`, service `actorId`, HTTP operation, `orderId`, RIS `workId`, stable
   `idempotencyKey`, `iat`, `nbf`, `exp` (maximum 120 seconds), and `jti`.
   Additionally bind a versioned canonical request-content digest covering the
   operation and all owner-/authorization-/business-relevant request fields.
   Define canonicalization, excluded volatile fields, and hash algorithm in the
   approved wire contract. No user JWT or signing key is included.
3. **Atomic replay/idempotency:** Mays verifies signature, issuer, audience,
   time bounds, consumer/tenant scope, operation and request digest. Replay/jti
   consumption and the corresponding order operation must be committed
   atomically (for example, one conditional transactional write); a separate
   replay check followed by a non-atomic order write is insufficient. Exact
   retries with the same operation/order/work/idempotency/request digest return
   the prior idempotent outcome. Reuse with a changed owner, consumer, tenant,
   operation, order, work, or request digest is rejected. RIS creates a fresh
   short-lived assertion per attempt and stores no assertion in SQS/WorkItem.
4. **Compatibility and operations:** Existing direct Mays Orders Cognito-JWT
   authentication remains unchanged. The new worker path is additive, versioned,
   and fail-closed. Approve key custody, rotation overlap, revocation and
   compromise recovery, assertion/replay retention, error semantics, and
   provider-owned tests together. Until approval and provider implementation,
   Mays continues rejecting delegation and RIS worker Orders creation remains
   blocked for end-user-owned orders.

**Single final approval package must decide:** resolver/account-linking using
existing Cognito identity; owner/consumer mapping; `RIS-MO-OWNER/1` claims,
canonical request digest and signing algorithm; service authentication and
asymmetric key custody/rotation/revocation; atomic replay/idempotency transaction
and retry outcomes; assertion, mapping, replay and audit retention; named
RIS/Mays/Privacy/Security owners; provider API versioning, migration and original
test plan. Keep direct Orders JWT auth untouched. These choices are not inferred
from the existing `verified_internal_signed` placeholder.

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
