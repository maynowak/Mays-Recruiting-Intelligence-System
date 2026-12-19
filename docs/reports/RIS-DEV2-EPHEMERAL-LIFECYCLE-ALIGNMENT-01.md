# RIS-DEV2-EPHEMERAL-LIFECYCLE-ALIGNMENT-01

## Finding

No separate, named Ephemeral-Lifecycle-Policy exists in the checked-in
installer, project configuration, tests, or lifecycle reports. The related
`RIS-AGENT-LIFECYCLE-12` contract covers agent/shared-transport teardown, not
whole-environment destruction.

The installer had two concrete integration gaps:

1. `destroy` always applied the RIS destroy plan immediately after its guards;
   there was no review-only destroy-plan path.
2. `--shared-teardown-intent` reached the shared-resource guard, but the earlier
   general plan guard still categorically refused Cognito and CloudFront
   deletes. Thus the documented teardown intent could never authorize those
   DEV2 destroy actions.

The composite option was also incorrectly registered as one literal
`--composite/--no-composite` option, rather than the two Boolean forms; the
supported `--no-composite` spelling was unrecognized.

## Implemented narrowly

- Added `destroy --plan-only --no-composite`. It is limited to
  `project_name=ris-dev2`, `environment=dev`, `workspace=ris-dev2`, validates
  the AWS context, produces a normal Terraform `-destroy` saved plan, applies
  every existing safety gate and prints its path/SHA-256 only on success. It
  returns before `terraform apply` and does not imply a separate Mays-Orders
  stack destroy.
- Corrected composite CLI parsing to use `--composite` / `--no-composite`.
- A scoped DEV2 destroy exception is used only by `_cmd_destroy`, and only for
  the exact DEV2 account/region/workspace, with an explicit teardown reference.
  It permits only delete actions on the managed Cognito module and the two
  existing allowlisted Health CloudFront addresses. It does not permit
  replacements, creates, updates, DNS/ACM, arbitrary CloudFront, other workspaces,
  saved-plan apply, or normal upgrade/apply operations. The existing shared
  guard still validates and binds the teardown reference to the plan hash.
- Existing root `aws_s3_bucket.data` block remains unconditional. Shared
  infrastructure and unresolved data still prevent a plan from becoming
  applicable. This is intentional fail-closed behavior, not an exception to
  the lifecycle alignment.

## Verification

Focused tests cover: exact DEV2-only protected deletes; refusals for RIS-DEV,
wrong environment, no authorization, non-allowlisted CloudFront, DNS, and
non-delete Cognito actions; plan-only refusal for a wrong workspace; an
authorized workspace-bound review plan which does not apply; and existing
shared-resource and unresolved Root Data refusals.

```text
python -m pytest tests/test_ris_installer.py tests/test_ris_plan_guard.py tests/test_shared_infra_guard.py -q
81 passed
```

## Data disposition preparation (metadata only)

The prior read-only inventory remains the source for exact live observations;
no new record contents or personal identifiers were read in this alignment.

| Data/resource | Observed metadata | Required disposition before destroy |
|---|---|---|
| CloudTrail bucket | 11,825 versions; trail actively logging | Security/data owner must select an already-approved archive destination or explicitly authorize permanent deletion. Any stop-logging/emptying operation requires its own approved scope. |
| RIS DynamoDB | Approx. 29 items across 19 DEV2 tables | Owner must classify by table/tenant as disposable synthetic data; counts alone do not prove this. Preserve or export anything not confirmed synthetic. |
| Mays-Orders DynamoDB | Approx. 13 items | Separate Orders owner must classify/dispose; do not infer test-only from DEV2 naming. |
| Cognito | DEV2 pool estimate: 1 user | Confirm it is the authorized test identity without exposing username/profile; otherwise preserve. Orders pool estimate: 0. |
| DEV2 DLQ | One visible message | Owner must authorize targeted discard/replay/archive. Message body was not read. |
| Health Public | Two object versions | Confirm both are disposable generated projections; preserve/export otherwise. |
| Root Data | Zero versions; bucket is referenced by Terraform IAM/Lambda permissions | Supply purpose and deployed-consumer evidence plus disposition. The existing guard blocks deletion until then. |

Counts and estimates are not data-owner approvals. No data was changed or
deleted. Until dispositions and Root Data evidence exist, the plan-only
operation is expected to stop at the guard; no valid complete destroy plan is
available for approval yet.

## Scope outcome

No AWS resource/state/data mutation, plan apply, Main merge, or pin activation.
RIS-DEV and production Jobsearch were not targeted. Candidate 922 remains
QA-only. The previous blocked saved plan was not applied.
