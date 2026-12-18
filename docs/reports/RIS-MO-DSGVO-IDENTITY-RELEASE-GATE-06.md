# RIS–Mays DSGVO Identity / Release Gate 06

**Status:** BLOCKED — no trusted worker-to-end-user binding is established.
**Reviewed baselines:** RIS `7df829a`; Mays-Orders `c0b39d4`.
**Scope:** source review and synthetic local negatives only. No provider pin,
AWS resource, activation, release, or main branch was changed.

## Identity path and findings

| Identity dimension | Evidence / conclusion |
|---|---|
| Jobsearch caller | RIS `jobsearch/` contains no Orders execution/auth-token caller path. It does not produce `idToken`, `accessToken`, or a Bearer header for this integration. |
| Human RIS API | API Gateway-verified claims are extracted in `lambda/handler.py::_extract_user_context`; `sub` becomes RIS `userId`, `iss` is retained separately, and tenant/client claims are server-derived. `_enqueue_agent_work` passes that context into the canonical WorkItem. |
| RIS M2M API | Requires both API Gateway JWT authentication and the existing opaque RIS API credential check. The resulting APIProfile/credential context is not itself an Orders JWT and is not evidence of a human principal. |
| Mays dispatch | `lambda/dispatch_ingress.py` resolves `contextRef` against an active RIS APIProfile. `agents/transport/order_transport.py::dispatch_to_work_item` maps verified context fields to a WorkItem; the envelope cannot supply an auth token and credential-shaped payload values are rejected. |
| WorkItem / worker | `agents/runtime/work_item.py::build_work_item` carries RIS `userId`, tenant, issuer, API profile, and requester context; it has no auth/JWT field. The pipeline routes `agent_orders` to `agents/orders/function.py`. |
| Orders HTTP token | `_token()` can use `work_item.auth.idToken`, caller-controlled `payload.auth.idToken`, or `ORDERS_ID_TOKEN`; `agents/orders/real.py` forwards the selected value as Bearer. No actual producer/configuration establishing trusted provenance for those inputs was found. |
| Mays-Orders | At `c0b39d4`, Mays verifies the JWT and derives order owner `subjectId` from verified JWT `sub`; consumer is derived from verified issuer/client claims. It rejects delegated identity absent an accepted contract. Its `subjectId` is therefore not RIS `userId`, and a service token's `sub` does not become a human subject by assertion. |

**Decision:** Do not copy RIS WorkItem `userId` into a Mays subject, trust payload
identity, or treat a service token as end-user delegation. No provider-compatible
trusted end-user binding is currently demonstrated. The path remains blocked
until RIS and Mays owners approve and implement a verifiable contract, including
token issuer, audience, subject, consumer, actor/delegation semantics, and
authorization scope. Existing Mays verified-JWT ownership behavior remains
unchanged.

## Focused negative regression coverage

Added tests exercise canonical WorkItem production and Mays-dispatch conversion
to assert no Bearer token is bound, and a synthetic mismatch case to show a
selected service-token `sub` can differ from RIS `userId`. These tests document
the boundary; synthetic signature verification is not production provenance or
authorization evidence. Existing 587/14/17 baseline records are retained and
are not replaced by this evidence.

**Focused run:** `python -m pytest tests/test_orders_jwt_identity_synthetic.py
tests/test_order_transport_contract.py -q` → 62 passed, 1 failed. The failure
is the existing `TestEndToEndThroughAgentBody::test_dispatch_reaches_the_addition_agent_and_returns_42`
assertion (`KeyError: data` on a second `body.execute(item)`); isolated rerun
reproduces it. It is outside the new identity assertions and remains unresolved,
so the combined transport regression is not reported as passing. The identity
test file passes 4/4; the newly added dispatch-producer negative passes 1/1.

## Candidate and release versions

- Mays candidate source `c0b39d4` is 39 commits beyond tag `v0.6.0-rc.1`
  (`5bc154e`); that tag is the RC4 release label. This source-distance does not
  make candidate code an RC4 release or establish compatibility.
- Module Builder and Installer package versions remain `0.1.0`.
- `deployment_version` accepts `major.minor.patch` only. `0.1.0-alpha.1` is a
  SemVer prerelease label but is rejected by that deployment-version validator;
  it is also not a successor in the `0.6.0-rc.1` release sequence. Keep package,
  deployment, and provider release labels distinct; do not relabel or pin from
  this gate.

## Approval decisions still required

The existing decision register in
[`../privacy/DSGVO-02-DECISIONS-AND-CONTRACT.md`](../privacy/DSGVO-02-DECISIONS-AND-CONTRACT.md)
remains authoritative. Bundle for accountable owner review:

1. Controller/processor roles, lawful basis, special-category safeguards,
   consent/purpose, and DPIA determination (D02-01/02/03/09).
2. Cross-pool identity resolver/account linking and the versioned subject
   reference design; assign key custody, rotation, recovery, tenant scope, and
   lifecycle (D02-04/05). Persistent opaque reference versus keyed HMAC remains
   undecided; raw `sub`, email, and existing owner hashes are not substitutes.
3. Per-category retention/erasure, legal holds, receipt/ledger duration,
   backups, and DSAR process/contact (D02-06/07).
4. Processor/subprocessor, data locations/transfers, and deployment/live-test
   authorization (D02-08/10).

No owner approval, release authorization, or deployment is implied. No new
provider, identity, retention, or key decision is made here.
