# RIS CodePipeline Candidate Recovery 01

Date: 2026-12-15  
Branch: `integration/ris-upgrade-candidate-01`  
Base before fix: `107bb8b6d24215287b30891f730b249371f24156`  
Test-fix commit: `83d5536b6b7181186103f6f5d5c56bd2a90c12e5`

## Scope and test fix

Only the three failing test contracts from the previous mandatory
`UPGRADE_GATE` were corrected. No product, Terraform, runtime, architecture,
Mays pin, or pipeline buildspec behavior changed.

* The two RIS-DEV2 identity overlay tests now assert the approved
  `orders_lifecycle=disabled` value. They retain the existing checks for
  managed identity mode, the expected non-secret test identity, OAuth/domain
  disabled, and secret absence.
* The preserved-artifact test now parses the Terraform argument value and
  compares its whitespace-normalized expression, rather than pinning alignment
  spaces. Preserved artifact SHA-256 checks, path normalization checks,
  `filebase64sha256` checks, ZIP integrity/member checks, and the additive
  B05 fence checks are unchanged.

Exactly the three affected tests were run:

```text
python -m pytest \
  tests/test_preserved_ris_dev2_artifacts.py::test_19g2_override_paths_are_terraform_inputs_and_match_preserved_hashes \
  tests/test_ris_dev2_test_identity_config.py::test_ris_dev2_identity_overlay_preserves_approved_lifecycle_and_is_non_secret \
  tests/test_ris_dev2_test_identity_config.py::test_installer_loads_only_the_dedicated_ris_dev2_overlay \
  -q
3 passed in 0.28s
```

No broader or redundant QA was run locally. The required full `UPGRADE_GATE`
remains in CandidateEvidence for the next authorized pipeline execution.

## New source artifact — uploaded after explicit approval

Built by `scripts/upgrade/package_pipeline_source.py` from a clean checkout of
the committed source and the pinned Mays bundles. The packager passed its ZIP
CRC, shell line-ending, and embedded bundle-hash checks.

| Field | Value |
|---|---|
| RIS source commit | `83d5536b6b7181186103f6f5d5c56bd2a90c12e5` |
| Local artifact | `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-upgrade-source.zip` |
| Size | `60,271,286` bytes |
| SHA-256 | `62c4aaaac782d55452212c05d3ff94abd6d250a660b45d527e381c2cbfe699dd` |
| Archive members | `2,256` |
| Shell scripts | `4`, all without CRLF |
| Runtime Mays pin | `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` |
| Runtime bundle SHA-256 | `1a2b39b6bd9650a133dc14e4eb1a939d9307b0a0ee8d1eaaa8f1bf788bf2d7c3` |
| Candidate Mays pin | `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4` |
| Candidate bundle SHA-256 | `31eba536a42b62634ca944b4e79e86d20bb824905fbd12d2cba4766ce2b2a5cd` |
| Candidate status | QA-only, not promoted or deploy authorization |

Expected destination, preserving the existing CodePipeline V1 source contract:

```text
s3://ris-upgrade-b01-source-262370457690-eu-central-1/pipeline-source/ris-upgrade-source.zip
```

The owner approved one upload of the exact artifact. It was uploaded once with
SSE-S3 and a full-object SHA-256 checksum. The exact S3 version was downloaded
and independently hashed:

| Field | Verified value |
|---|---|
| S3 VersionId | `JtojVJVw4doXl8LhW69H7ZtZ6IDAP8kK` |
| Read-back size | `60,271,286` bytes |
| Read-back SHA-256 | `62c4aaaac782d55452212c05d3ff94abd6d250a660b45d527e381c2cbfe699dd` |
| S3 checksum (base64 SHA-256) | `YsSqqseC1VRSISwF0/+Uq9bSUKZgtF1SfjgcLL/mmd0=` |
| Server-side encryption | `AES256` |

No pipeline execution was started by the upload.

## Provenance approval sequence

The live Plan, Apply, Candidate, Preflight, Build, Validate, and Verify
CodeBuild projects are currently pinned to source commit
`59e851efe18a361fa56e6ebb0865d708d38e9f9a`, VersionId
`7ZXInacXBoni1bt0WEJgCbMlBSyUUZN0`, and artifact SHA-256
`2b2d5a99eb083eeceb2e6493dc1fbdde1962ed076f48b31ca8afbd7b50206860`.

1. **Completed:** owner approved one versioned SSE-S3 upload of the exact
   artifact; the object and exact-version read-back are recorded above.
2. Generate a fresh Terraform provenance plan that updates the seven existing
   CodeBuild project source pins and the existing V1 pipeline's
   `ExecutionAuthorization` provenance text to the exact new source commit,
   returned VersionId, and artifact SHA-256. Keep pipeline version/architecture,
   source polling, runtime/candidate Mays pins, and optional stages unchanged.
   The plan was generated from current remote state, lineage
   `0393159f-3998-0906-6757-dbbde4549931`, serial `15`, with no lock present
   before planning.
3. **Awaiting separate approval:** apply only the exact saved Terraform plan
   below once. No other plan or re-planning is authorized by review of this
   bundle.
4. After the approved provenance plan is applied once and live readback matches,
   request separate approval to start exactly one new V1 execution from that
   source VersionId. ExecutionAuthorization remains its own manual gate.
5. CandidateEvidence must run the full `UPGRADE_GATE`. Plan must produce a
   valid saved plan without provider 403s. Derive and submit a separate
   plan-specific Apply/Verify permission bundle and obtain its exact approval
   before any DEV2 write. Apply only that exact plan once, then Verify.

No new execution, Terraform apply, IAM change, or DEV2 resource mutation has
occurred in this recovery preparation.

### Exact provenance plan awaiting approval

| Field | Value |
|---|---|
| Saved plan | `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-provenance-83d5536.tfplan` |
| Plan SHA-256 | `c0cf256694536eccc767e021bf7f2873c47a15dbe0c93f55b19d4539bd689b48` |
| Terraform | `1.17.0`, AWS provider `6.75.0` |
| Plan summary | `0 to add, 8 to change, 0 to destroy` |
| In-place changes | Seven existing CodeBuild projects (`preflight`, `apply`, `build`, `candidate`, `plan`, `validate`, `verify`) and existing pipeline `ris-upgrade-b01` |
| Changes | Source commit, exact S3 VersionId, and ZIP SHA-256 on those projects; `ExecutionAuthorization` CustomData source-commit text |
| Explicitly unchanged | DEV2 SSM parameter, target role, IAM policies, pipeline version/architecture, source polling, runtime/candidate Mays pins, optional stages, and all DEV2 resources |

The plan was produced using the uploaded version's independently verified
provenance and applied once after approval. Its approval did not authorize a
pipeline execution, manual action approval, IAM permission expansion, or
target Apply.

## Recovery execution status

After the provenance plan was approved and applied, one new execution was
started:

* Pipeline execution: `9fa5f17f-562a-4a72-8d45-d75f5bfdf04b`
* Exact Source revision: `JtojVJVw4doXl8LhW69H7ZtZ6IDAP8kK`
* ExecutionAuthorization: approved for this execution only, explicitly
  limited to Preflight, CandidateEvidence, BuildPackage, Validate, and Plan.
* Preflight: `Succeeded`.
* CandidateEvidence: `Succeeded`; the full `UPGRADE_GATE` passed in the
  94-second CodeBuild BUILD phase.
* BuildPackage and Validate: `Succeeded`.
* Plan: `Failed` before producing a saved plan; execution is terminal
  `Failed`.

No Apply approval is included in the execution authorization. The saved-plan
approval and DEV2 Apply/Verify approval remain separate.

### Plan-stage stop and minimum permission review

The Plan CodeBuild reached Terraform refresh and failed read-only with four
`AccessDenied` calls while refreshing existing DEV2 resources:

* `logs:ListTagsForResource` on `/aws/lambda/ris-dev2-dev-agent` and
  `/aws/lambda/ris-dev2-dev-analysis`. Policy v3 already has this action, but
  its resource patterns end in `:*`; the denied requests used the base
  log-group ARNs without the suffix, so the existing statement did not match.
* `lambda:ListVersionsByFunction` on the existing
  `ris-dev2-dev-health-writer` and `ris-dev2-dev-health-publisher` functions.
  This read-only action is absent from policy v3.

The approved policy `ris-dev2-plan-refresh-read` remains default version `v3`,
attached once, unchanged. No IAM changes were made to bypass these denials.
The prior execution is terminal Failed; there is no saved Plan and no Apply.

The owner approved this exact separate supplemental policy in
`docs/reports/evidence/RIS-CODEPIPELINE-CANDIDATE-RECOVERY-01/plan-refresh-gap-policy.json`.
It grants only those two read-only actions on the four exact resource ARNs
above. It grants no create, update, delete, invoke, IAM, or target Apply
permissions and does not modify policy v3. It was created as managed policy
`arn:aws:iam::262370457690:policy/ris-dev2-plan-refresh-read-terraform-gap-01`,
version `v1`, and attached only to `ris-dev2-upgrade-execution`. The existing
`ris-dev2-plan-refresh-read` remains v3 unchanged and attached once.
The exact policy JSON SHA-256 is
`5053f116c8f4eed4f5df262f0b0d32fa1b7e548f0d9bb866bbadffb9a179cfbf`
(738 bytes).
One approved retry, execution `3b898780-256f-4b65-8e50-57da9903e301`, is
using the same pinned source VersionId. Its exact-execution authorization is
limited to Preflight, CandidateEvidence, BuildPackage, Validate, and Plan;
Apply is explicitly excluded. Any resulting DEV2 saved plan still requires
its own separate, exact plan-specific review before Apply.

The retry passed Preflight, full CandidateEvidence/UPGRADE_GATE, BuildPackage,
and Validate, but Plan again failed during read-only Terraform refresh. The
new failures are:

* `lambda:GetFunctionCodeSigningConfig` on existing functions
  `ris-dev2-dev-health-writer` and `ris-dev2-dev-health-publisher`.
* `lambda:ListVersionsByFunction` on existing function
  `ris-dev2-dev-agent`.

The first supplemental policy remains v1 and unchanged. No Apply occurred and
the retry is terminal Failed without a saved plan. A second owner-review
candidate is in
`docs/reports/evidence/RIS-CODEPIPELINE-CANDIDATE-RECOVERY-01/plan-refresh-gap-policy-02.json`.
It grants only the two read-only actions above on the three exact Lambda
function ARNs; it has not been installed. The validated JSON is 664 bytes,
SHA-256
`27c0d4a4aed8fb514336edb4c5cacf2eba9f5f6987bf34dfcda8f3c7a2f11a77`.
If approved, one further retry of
the same pinned source through Plan is needed. No DEV2 Apply is authorized.

The owner approved this second supplemental policy and one further retry.
Managed policy
`arn:aws:iam::262370457690:policy/ris-dev2-plan-refresh-read-terraform-gap-02`
was created as v1 and attached only to `ris-dev2-upgrade-execution`. The
original refresh policy remains v3, and Gap-01 remains v1; both are unchanged.
Execution `35208c99-de03-4563-bd76-43d497059969` uses the same pinned source
VersionId. Its exact-execution authorization covers CandidateEvidence,
BuildPackage, Validate, and Plan only; no DEV2 Apply is authorized.

AWS authorization references confirm `lambda:ListVersionsByFunction` maps to
the ListVersionsByFunction API, is List-level access, and supports the Lambda
function resource type; `logs:ListTagsForResource` is List-level access for
CloudWatch Logs. References:

* <https://docs.aws.amazon.com/service-authorization/latest/reference/list_awslambda.html>
* <https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazoncloudwatchlogs.html>

## Final read-only refresh permissions and current retry

Per the separate owner-approved request, policy
`ris-dev2-plan-refresh-read-terraform-gap-03` was created as v1 and attached
only to `ris-dev2-upgrade-execution`. The exact policy JSON is
`docs/reports/evidence/RIS-CODEPIPELINE-CANDIDATE-RECOVERY-01/plan-refresh-gap-policy-03.json`
(662 bytes; SHA-256
`0debb647e65d1c451e998c7aca53cd1407e409852372b5e0ddddfcfba2ebe684`).
IAM Access Analyzer validation returned no findings. It grants only
`logs:ListTagsForResource` on the two exact health log-group ARNs and
`lambda:GetFunctionCodeSigningConfig` on the exact dev-agent function ARN.
The existing refresh policy v3 and supplemental policies 01/02 v1 were
preserved unchanged; no wildcard resource scope was introduced.

Started execution `441a6496-5c34-4974-a5ac-cc4b00bb44d1` from the exact pinned
S3 VersionId `JtojVJVw4doXl8LhW69H7ZtZ6IDAP8kK`. Its exact ExecutionAuthorization
was owner-approved through Plan only. Preflight succeeded and CandidateEvidence
was in progress at the time of this documentation update. A resulting plan
must be reviewed by its exact digest/state and receive separate Apply approval.

### Execution result

The execution subsequently passed CandidateEvidence/UPGRADE_GATE, BuildPackage,
and Validate. Plan reached provider refresh with the approved read permissions,
then failed at the existing safety gate: Terraform reported an `update` for
`module.health_plane.aws_lambda_function.health_publisher`, while this guarded
empty-state installation permits create-only actions. The run is terminal
Failed; the plan artifact and manifest were not produced. No Apply or Verify
occurred. This failure is not another missing IAM read permission. Preserve the
guard and exact DEV2 scope; any resolution requires owner review of state,
provenance, and the proposed update, then a newly authorized plan.

## Policy and prior execution

The existing execution `bf5913e5-a31b-46ab-80a9-10ce2b613815` is terminal
`Failed` at CandidateEvidence; it cannot be used for this recovery. The newly
prepared source is for one future execution only after source upload,
provenance-plan, and execution approvals.

IAM policy `ris-dev2-plan-refresh-read` remains default version `v3`, attached
once to `ris-dev2-upgrade-execution`. It was not changed during this task.
The prior execution's full test failure and artifact evidence remain in
`RIS-CODEPIPELINE-IAM-APPROVAL-BUNDLE-02.md`.
