# RIS-DSGVO-DEV2-RUNTIME-READINESS-01

## Subsequent read-only live preflight (2026-12-01)

The requested baseline follow-up is documented in
[`RIS-DSGVO-DEV2-LIVE-PREFLIGHT-01.md`](RIS-DSGVO-DEV2-LIVE-PREFLIGHT-01.md).
It supersedes the earlier *no live AWS call* statement for work performed
after this offline checkpoint: current read-only verification found DEV2 state
serial 79/288 resources, active runtime tables and the existing synthetic
canary binding. The AWS runtime flags remain false and no write/activation was
performed. **Live acceptance is NO-GO:** the existing `analysis-agent` catalog
row and Analysis Lambda are ACTIVE, with `ANALYSIS_SYNTHETIC_MODE=true` and an
expired configured expiry, contrary to the required inactive boundary. The
current AWS deployment package hash cannot be mapped to a Git commit from the
available deployment evidence. See the follow-up report for the exact minimal
runtime gap and the bundled, ungranted approval template.

**Baseline:** `b49c69f48675fd906e1da14a976a2ae2badaf71a`  
**Scope:** offline AWS API-contract verification and DEV2 live-acceptance plan  
**Status:** **OFFLINE PASS / LIVE ACCEPTANCE NOT AUTHORIZED**

## Adapter and lifecycle assessment

- `FencedS3VersionedAdapter` already consumes S3 `ListObjectVersions`
  continuation markers, inventories both versions and delete markers, sends an
  explicit `VersionId` for deletion, rejects keys outside its configured prefix,
  and invokes its attempt-fence callback before each S3 API action.
- `DocumentErasureIntegration` scopes the adapter to document keys discovered
  through the identity-scoped profile repository. It requires fencing and
  keeps S3 version erasure ahead of CV/document metadata deletion. Its optional
  quiescence checks remain mandatory when configured.
- `S3ErasurePhaseRepository` persists phase state with operation/freeze/attempt
  guards and conditional versions. Existing operation checkpoints persist C1A
  progress and the synthetic public lifecycle test proves reconstruction and
  resume after process interruption.
- No production S3 adapter or approved production quiescence/fencing binding
  exists. `FencedS3VersionedAdapter.local_only` is true and the public lifecycle
  builder remains fail-closed. No adapter promotion, AWS call, activation, or
  feature-flag change was made.

## Offline Botocore Stubber evidence

Added `tests/test_r08_c0f_s3_botocore_stubber.py` using an S3 client with
synthetic credentials and a non-routable endpoint. Stubber validates the exact
AWS request/response contract for:

1. paginated `list_object_versions`, including `KeyMarker` plus
   `VersionIdMarker` continuation;
2. enumeration of object versions and delete markers;
3. explicit `VersionId` deletion of a delete marker;
4. foreign-prefix rejection and stale-fence rejection before AWS calls; and
5. propagation of a synthetic S3 `InternalError` rather than false success.

Verification: Stubber file **5 passed**. Combined runtime/privacy selection:
**103 passed, 326 subtests passed, 0 skipped**. This selection includes the
existing phase repository/orchestrator partial/unknown-result tests, C1A/C1B
integration, synthetic process-restart resume, CRUD receipt rollback and API
contract checks. The expanded preserved selection rerun after adding Stubber:
**261 passed, 326 subtests passed, 0 skipped**. `git diff --check` passes. The
previously recorded **256 passed / 326 subtests / 0 skipped** checkpoint
remains reproducible; the new Stubber file adds five passing tests.

## DEV2 live-acceptance plan (synthetic data only; gated)

This is a runbook, not approval to execute it. Before any live step, obtain
written approval naming the AWS account, region, DEV2 workspace, exact bucket
and DynamoDB tables, operation window, operator, rollback/stop authority, and
permitted synthetic-data mutations. Verify caller identity, deployment SHA,
workspace/backend state identity, and protected-resource baseline. Stop if any
value is missing or differs from approval. Do not infer account, profile,
region, state key, or resource IDs from local defaults.

1. **Preflight only:** verify account/region/workspace and deployed code/config;
   confirm all operation, freeze, S3 execution, quiescence, upload-ticket,
   receipt, and public lifecycle gates are still disabled. Confirm the
   approved synthetic tenant/user is isolated and has no real subject data.
2. **Prepare fixture (only after approval):** create uniquely named synthetic
   profile/document records and a versioned S3 object with at least two
   versions plus a delete marker under the approved synthetic prefix. Record
   only fixture IDs in the secured run log; never use real PII.
3. **Read-only preview:** call the authenticated preview route. Verify the
   subject/tenant/partner scope, category counts, unsupported/unknown lists,
   and `inventoryComplete=false`; verify no mutation by comparing the fixture
   state and S3 version inventory.
4. **Controlled execute:** only after separate runtime-activation approval,
   execute with one unique idempotency key. Verify operation ownership, durable
   phase/checkpoint versions, explicit version IDs, and deletion-marker
   handling. Inject a process interruption at the approved checkpoint boundary
   only if the deployment has an approved fault-injection method.
5. **Resume and inspect:** resume the same operation ID, then inspect as the
   owner. Verify no duplicate operation on replay; foreign identity must get a
   not-found/denied result. Confirm operation stays PARTIAL if any supported
   category remains or any category is unsupported; never treat an unknown
   S3 result as deletion success.
6. **Failure checks:** in a separately approved synthetic run, exercise a
   throttling/5xx response, stale operation/freeze attempt, and an upload or
   quiescence blocker. Confirm fail-closed retry/partial behavior and no
   metadata release before all required S3 versions are verified absent.
7. **Cleanup and evidence:** after owner approval, remove only the named
   synthetic fixtures, verify exact version IDs are absent, retain redacted
   request/response IDs and CloudWatch evidence, and record final table/bucket
   state. Stop and escalate on foreign keys, unexpected versions, drift,
   ownership mismatch, or any production namespace.

Until steps are explicitly approved, the only authorized work is this offline
test suite and runbook preparation. Mays-Orders provider ownership and
Gitleaks credential-owner decisions remain separate.
