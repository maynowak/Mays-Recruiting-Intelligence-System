# ATS Agent — Operations

## Current state

- ATS is intentionally disabled and incomplete. The registry descriptor is
  `INACTIVE`; the package manifest is `disabled`.
- No ATS work should be eligible for execution. Direct placeholder calls return
  `ATS_DISABLED`; no analysis result or `ORDER_RESULT` is produced.
- The ATS runtime has no HTTP client, endpoint configuration, credentials,
  headers, retry policy, or outbound transport. Do not reintroduce one without
  a separately reviewed implementation and approval.

## Operational handling

- Do not enable ATS, grant ATS entitlements for production use, execute an ATS
  order, or treat historical deployment reports as current activation proof.
- If an ATS work item is rejected as ineligible, that is expected while the
  descriptor remains inactive. Do not redrive it as a means of activation.
- Shared Orders/dispatch infrastructure may serve other capabilities; do not
  change its configuration as part of ATS handling.

## Re-enable gate

Requires a separately authorized scope, implemented and reviewed processing
design, privacy/recipient approval, updated tests and package contract, and
explicit deployment approval. This document grants none of those approvals.
