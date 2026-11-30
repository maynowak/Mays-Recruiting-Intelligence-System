# Cross-repository privacy contract (proposed acceptance contract)

**Status:** PARTIAL — requirements are documented; end-to-end conformance is not established. Applies to RIS, Mays-Orders pin `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`, and Jobsearch Main reviewed at `c298d223e38407781b4f63426be9f9228ccb4467`.

## Identity and subject linkage

- Each service derives identity from its authenticated server-side context; never trust browser-supplied subject, tenant, owner or timestamps.
- Use a documented opaque cross-service correlation key; do not send raw email/CV data as a key.
- Every persisted personal-data-bearing object, including RIS-originated AgentOrders, must be discoverable by the authorized subject-rights workflow or an explicitly documented exception.
- Historical blocker: RIS AgentOrder rows lacked Orders `gsi2pk`. Package A now adds `MOPrivacyOwnerV1` to the two authenticated direct RIS `POST /orders` writes only; other write paths and historical rows are not covered. See [`MO-PRIVACY-OWNER-V1.md`](MO-PRIVACY-OWNER-V1.md). The integrated Orders pin remains unchanged.

## Inspect/export

- Return inventory/category, purpose, owning controller/service, status and evidence level; separate systems and identify unavailable domains.
- Export only subject-owned data, redact other persons and secrets, include machine-readable format/version and an auditable manifest.
- Never include raw tokens, credentials, internal keys, presigned URLs, or unneeded CV/prompt content in receipts. CV content export requires a separate explicit policy and secure delivery decision.
- Each service returns `complete`, `partial`, or `unsupported` with reason; no aggregator may translate missing evidence into complete.

## Erasure/anonymization

- Request is idempotent, authenticated, tenant-bound, scope-bound and resumable; protect concurrent writes and report partial failures.
- Enumerate primary rows, embedded snapshots, indexes, child records, object versions/delete markers, queues/results, logs, backups, caches and provider copies.
- Where physical deletion is not immediate or lawful, isolate/restrict, minimize or irreversibly anonymize under an approved policy and state the retention basis/expiry. “Delete current object” is not “purge all versions.”
- Before `completed`, require per-domain verification, queue/worker safety, restore/replay control and explicit legal exception accounting. Backups/provider copies are not claimed erased without independent evidence.

## Security, evidence and change control

- Service credentials are server-only, least-privilege, rotatable/revocable and never logged; secret retrieval and rotation status are separately evidenced.
- Receipts contain opaque IDs, categories, timestamps and evidence level only. They do not themselves prove physical erasure.
- Conformance is evaluated at exact source and deployment pins; tests use synthetic identities/data. Live state, legal approval and user-facing notice require separate gates.

## Proposed interface outcomes

`inspect(subject)`, `export(subject, requestId)`, and `erase(subject, requestId, scope)` return `operationId`, per-domain status, evidence level, blockers, and retention caveats. This is a design proposal, not a claim that a shared public API exists. Existing RIS and Orders internal API contracts remain authoritative within their boundaries.

## Package A implementation evidence (2026-11-30)

Synthetic local contract `tests/test_mo_privacy_owner_contract.py` creates a row
through the RIS handler and exercises the separate exact Mays comparison source
`80f340b61d6f3e3f8efa3c6acdc82840c6c08f77` actual `OrderService` inspect,
export, erase PREVIEW and EXECUTE ERASE. It passes subject and consumer
isolation. This is not live-state, provider-pin, legacy-migration, legal, or
full DSAR completion evidence. The contract's existing broader gaps remain.

Final Acceptance 04 resolved a separate test-source attribution issue: two
AgentOrder E2E tests that had failed importing `result_envelope` and `dispatch`
were rerun against the actual integrated provider pin
`db4f9e79980443de1cd3d5b688a33c0cf0eb771f`; both passed (2/2). Those modules
are absent from comparison source `80f340b`, which had been used in the earlier
7-pass/2-fail run. This is exact-pin local import/E2E evidence, not live provider
acceptance and does not exercise Package B's persistent ledger.

Joint Packages A/B/C remain conditionally compatible only. Package A's
cross-repository test uses synthetic fake persistence; Package B's ledger is
not in the integrated provider pin or current installer-built module; Package C
is a non-authorizing deadline calculator. See the single decision/migration/
live-readiness matrix in the Mays Final Acceptance 04 report.
