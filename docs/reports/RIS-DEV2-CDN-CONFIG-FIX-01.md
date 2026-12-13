# RIS-DEV2-CDN-CONFIG-FIX-01

**Branch:** `integration/ris-upgrade-candidate-01`  
**Mode:** DEV2 configuration correction, verification, saved-plan preparation  
**Apply:** not performed; plan awaits separate approval.

## FIXED

- The existing SSM `String` target-configuration mechanism now requires
  `health_public_cdn_enabled=false` for DEV2. Runtime preflight fails closed if
  the value is missing or true.
- The pipeline Plan buildspec now blocks every `aws_cloudfront_*` resource
  action, including distribution and OAC mutations.
- Terraform's shared default remains unchanged (`true`); the opt-out is scoped
  to DEV2's target configuration. Health presentation bucket/output remain
  available to the publisher.
- Reused source artifact VersionId
  `PLAMNxyqIsA7i9Atox7ti_wqdrgVJSwR`; no new source upload.

## TESTS

- Focused runtime/configuration suite: **36 passed**.
- Health-public Terraform mock plan: **1 passed**. CDN disabled; mock plan
  contains no CloudFront/OAC resources and retains the S3 presentation bucket.
- Health-plane writer/publisher Terraform mock plan: **1 passed**.
- Terraform fmt checks and `upgrade/pipeline` validation passed.
- No AWS resource mutation or CodePipeline execution.

## PLAN

Saved pipeline Terraform plan:

`C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-dev2-cdn-provenance-ec2990c-default.tfplan`

| Property | Verified value |
|---|---|
| Workspace / account / region | `default` / `262370457690` / `eu-central-1` |
| State lineage / serial | `0393159f-3998-0906-6757-dbbde4549931` / `12` |
| Shape | **0 create / 9 in-place update / 0 delete / 0 replace** |
| CloudFront/OAC resource actions | **0** |
| SSM target parameter | Updated with `health_public_cdn_enabled=false` |
| Provenance | Updated across CodeBuild projects and ExecutionAuthorization to the exact source commit, VersionId, and ZIP hash below |
| Mays pins | Runtime `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`; candidate `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`; runtime pin not promoted |

An initial plan used an inherited `TF_WORKSPACE=ris-dev2` and showed 31 creates
against the wrong empty workspace. It was not used for this review. The
reviewed plan above was generated in the verified `default` workspace from the
existing pipeline state.

## SHA-256

**Saved plan:**  
`ff03c499235b9a4c789aa6ba7487d55d8e33a46a213174c076ab5a526c21e5f4`

**Source ZIP provenance:** commit `ec2990c199ac33e9ecee1e37797c61f5d024aa0d`,
VersionId `PLAMNxyqIsA7i9Atox7ti_wqdrgVJSwR`, SHA-256
`d58aa007be99d692bb33f2334dec9a23d4d9ec90def53c76cd07e3da01028a40`.

The plan and its machine-readable manifest are local review artifacts. No
Apply, IAM mutation, upload, or V1 execution was started.
