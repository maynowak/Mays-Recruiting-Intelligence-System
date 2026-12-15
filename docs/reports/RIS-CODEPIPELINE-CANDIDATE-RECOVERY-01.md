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

## New source artifact — prepared, not uploaded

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

The local sidecar's S3 VersionId remains the placeholder
`OWNER_RECORDS_AFTER_VERSIONED_UPLOAD`. No upload was made; no new VersionId
exists.

## Provenance approval sequence

The live Plan, Apply, Candidate, Preflight, Build, Validate, and Verify
CodeBuild projects are currently pinned to source commit
`59e851efe18a361fa56e6ebb0865d708d38e9f9a`, VersionId
`7ZXInacXBoni1bt0WEJgCbMlBSyUUZN0`, and artifact SHA-256
`2b2d5a99eb083eeceb2e6493dc1fbdde1962ed076f48b31ca8afbd7b50206860`.

1. Owner approves one versioned SSE-S3 upload of the exact artifact above to
   the exact destination. Do not upload until this approval is recorded.
2. Upload once, then read back the exact S3 VersionId, size, AES256 encryption,
   and SHA-256. Record that VersionId in the external artifact sidecar.
3. Generate a fresh Terraform provenance plan that updates the seven existing
   CodeBuild project source pins and the existing V1 pipeline's
   `ExecutionAuthorization` provenance text to the exact new source commit,
   returned VersionId, and artifact SHA-256. Keep pipeline version/architecture,
   source polling, target access, runtime/candidate Mays pins, and optional
   stages unchanged. Do not apply this plan before separate approval of its
   exact plan hash and scope.
4. After the approved provenance plan is applied once and live readback matches,
   request separate approval to start exactly one new V1 execution from that
   source VersionId. ExecutionAuthorization remains its own manual gate.
5. CandidateEvidence must run the full `UPGRADE_GATE`. Plan must produce a
   valid saved plan without provider 403s. Derive and submit a separate
   plan-specific Apply/Verify permission bundle and obtain its exact approval
   before any DEV2 write. Apply only that exact plan once, then Verify.

No new execution, S3 upload, Terraform plan/apply, IAM change, or DEV2 resource
mutation has occurred in this recovery preparation.

## Policy and prior execution

The existing execution `bf5913e5-a31b-46ab-80a9-10ce2b613815` is terminal
`Failed` at CandidateEvidence; it cannot be used for this recovery. The newly
prepared source is for one future execution only after source upload,
provenance-plan, and execution approvals.

IAM policy `ris-dev2-plan-refresh-read` remains default version `v3`, attached
once to `ris-dev2-upgrade-execution`. It was not changed during this task.
The prior execution's full test failure and artifact evidence remain in
`RIS-CODEPIPELINE-IAM-APPROVAL-BUNDLE-02.md`.
