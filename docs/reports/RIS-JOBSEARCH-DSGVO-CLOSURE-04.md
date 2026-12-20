# RIS-JOBSEARCH-DSGVO-CLOSURE-04 — checkpoint

**RIS base:** `0595e5117491d6e7a7e0938598dca4738100bb77`  
**Checkpoint:** `7b4260f` (code) plus this evidence/documentation checkpoint  
**Mays-Orders active pin:** `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` (unchanged)  
**Outcome:** Builder compatibility PASS; Jobsearch erasure integration STOP; RIS_NATIVE BLOCKED.

## A — erasure decision and STOP

Decision approved: use only the existing kernel-auth `POST /me/erasure` for
local RIS validation and reuse the existing `PrivacyErasure` lifecycle. The
caller identity must come from verified JWT `sub`/`iss`; tenant/partner owner
binding remains server-side; request owner IDs are never trusted; existing
authentication and authorization boundaries remain intact. Preview,
confirmation, idempotency, and foreign-owner denial remain required tests.

Jobsearch uses a dedicated Cognito user pool, whereas `/me/erasure` is
protected by the RIS kernel JWT authorizer's configured issuer/audience. A
compatible verified token and owner-binding path has not been demonstrated.
Therefore STOP the Jobsearch erasure integration; do not change auth, add a
route, or claim end-to-end acceptance. Handoff remains separate and Jobsearch
source is unchanged.

## B — versioned builder compatibility

The two ledger inputs originated in provider-candidate commit `7df829a`; active
pin `db4f9e7` does not export them. The builder now validates the active
Orders/transport contract (23 outputs) separately from the candidate ledger
contract (27 outputs), with no placeholder values. Root Terraform no longer
passes candidate-only ledger inputs to the active module. Candidate gate is
unchanged/default-off; no candidate activation or pin movement occurred.

Active module regenerated from exact `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`;
its ignored manifest records that source. Active and candidate builds passed
format/init-backend-free/validate; `terraform/modules/mays_orders --check`
passed. RIS root `terraform init -backend=false -lockfile=readonly` and
`terraform validate` passed. No AWS-backed operation was run.

## C — regression triage and evidence

The previous 17-failure report was stale. After refreshing Addition evidence
and correcting focused fail-closed tests, `RIS_NATIVE` is **BLOCKED**:
3,326 passed, 26 failed, 144 skipped, 455 passing subtests. Remaining groups
include worker entitlement-recheck tests, ATS negative-routing, health-plane
pipeline tests, multi-agent execution relying on stale/unapproved package
evidence, and the preserved RIS-DEV2 reader artifact/source drift. No
Reference evidence was generated.
The preserved reader ZIP was not rewritten. Current machine-readable results
are in `RIS-MAYS-ORDERS-UNIFIED-TESTSUITE-19F2.results.json`.

Addition privacy evidence was regenerated through the existing installer
workflow and passed for source `7b4260fd34b49d7c333ad717d7ed684988649232`,
artifact SHA `f78745f8a27701ed6f5747498e12743a718ba255f4b9f07f023c237394101862`.
Worker lifecycle unit tests using process-local synthetic descriptors pass;
these fixtures do not authorize a Reference package. Current package-material
tests explicitly distinguish Addition's verified evidence from stale/missing
synthetic packages that must remain fail-closed.

## D — Jobsearch handoff (no Jobsearch code changed)

1. **P0 Erasure:** preview/confirmation first; use only the approved existing
   route if and when Jobsearch can satisfy its verified RIS issuer/audience and
   server-side owner-binding contract. Test preview, exact confirmation,
   idempotency, foreign-owner denial, and partial completion. Current state is
   STOP, not permission to build a new route.
2. **P1 CV pagination:** cap each upstream request at 50; implement cursor or
   explicit next-page handling and test below/at/above 50 and final-page cases.
3. **P1 Account export:** provide complete account-level export including
   profile, CV metadata and separately downloadable bytes, applications,
   current consent/history, and relevant derived/local data. Report omissions
   and source failures as partial/unavailable, never complete/empty.

ATS and Analysis remain INACTIVE; enforcement remains OFF. No AWS mutation,
activation, pin change, provider development in RIS, Jobsearch edit, or Main
merge occurred.
