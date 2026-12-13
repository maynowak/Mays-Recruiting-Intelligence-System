# RIS-FINAL-DEV2-RUNTIME-PLAN-REVIEW-01

**Status:** Pipeline execution is held at Exact-Plan-Approval. No application
Apply has occurred.
**Execution:** `c1240ba8-4e5d-4a53-8af9-5d3f0412610d`
**Source:** RIS `daf2a4b24ff81792753c0923d8e2863506585a76`; S3 VersionId
`i.jFmnNVR1ZEDGS5E95hNQ7gh1LMRztW`; ZIP SHA-256
`92c3ab3912a9acf3a146d0df5c0e1352cd97d6ab3b1d77ee88ef80fdbcea5102`.

## Completed

- Applied the separately approved pipeline-provenance plan once:
  `0 added, 8 changed, 0 destroyed`. Live provenance was read back from all
  seven CodeBuild projects and the CodePipeline. Runtime/candidate Mays pins
  remain respectively `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` and
  `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`.
- Terraform refresh plan using the same inputs reported no changes. State
  lineage remains `0393159f-3998-0906-6757-dbbde4549931`, serial advanced from
  13 to 14. DEV2 SSM parameter remained version 2.
- Started exactly one V1 execution after confirming the approved source
  VersionId was the latest object. The attempted source-revision override was
  rejected by AWS because source-revision overrides require V2; the V1 run
  itself resolved the correct S3 VersionId.
- Initial `ExecutionAuthorization` was approved once for this exact execution.
  Source, Preflight, CandidateEvidence, BuildPackage, Validate, and Plan
  succeeded. No QA was rerun.

## Exact runtime plan

Plan artifact: `s3://ris-upgrade-b01-262370457690-eu-central-1/ris-upgrade-b01/saved_plan/ChFSxsL`
(artifact VersionId `iFNQEfiOKuALafSQ0A4OmBRz79JfGW3i`, SSE-KMS). Artifact
archive SHA-256:
`7e22489725b5c0ecd5fc38dc5fc6257452f57d67c02308e9d55d2afc128cc924`.

- Saved Terraform plan, 122,806 bytes, SHA-256
  `51050ad9d664b86358375a1ee7ab4771f6cf14492b8ce7437f90a14c2ce7f151`.
- Manifest SHA-256
  `8c7fada81f39aeeefb42211b47359e766eda5a6d40e43672f99c3ba5835f6b17`.
- Resource summary SHA-256
  `c41343689ed9726b8386fad2445eab4ab017e6a7009ad93973df1952a7f28e6f`.
- Local evidence copies (outside the repository):
  `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-dev2-c1240ba8-runtime-plan.tfplan`,
  `...\ris-dev2-c1240ba8-plan-manifest.json`, and
  `...\ris-dev2-c1240ba8-plan-summary.json`.
- Manifest target: account `262370457690`, region `eu-central-1`, workspace
  `ris-dev2`; backend `ris-dev2-tf-state-dev` / `eu-central-1` /
  `ris-dev2-tf-lock`, key `dev/terraform.tfstate`; state lineage
  `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial `88`.
- Plan shape: **169 create / 0 update / 0 delete / 0 replace**. All changes
  are creates. There are 21 IAM resource creates. No CloudFront, CloudTrail,
  Cognito, WAF, or KMS resource actions appear in the resource summary.

## Review finding — hold before Apply

Target configuration records `enable_analysis_runtime=false` and
`enable_agent_transport=false`. Nevertheless, the plan includes seven creates
under `module.analysis_runtime`, including:

- `module.analysis_runtime.aws_iam_role.analysis`
- `module.analysis_runtime.aws_iam_role_policy.analysis`
- `module.analysis_runtime.aws_s3_bucket.jobs` and its lifecycle/security
  configuration
- `module.analysis_runtime.aws_cloudwatch_log_group.analysis`

In `terraform/main.tf`, module `analysis_runtime` is instantiated without a
module-level `count`; its base IAM role, policy, bucket, lifecycle, and log
resources in `terraform/modules/analysis_runtime/main.tf` are not gated by
`enable_analysis_runtime`. The runtime Plan guard permits create-only changes
and checks protected service types but does not check this disabled-feature /
IAM scope. This differs from the frozen DEV2 configuration and the module
comment that describes the flag as gating the runtime. Approval must not be
given blindly; the owner must explicitly resolve whether those seven creates
are in scope. This report does not change code, regenerate a plan, or authorize
an Apply.

## Apply policy and current gate

Pipeline `ris-upgrade-b01`, V1 execution
`c1240ba8-4e5d-4a53-8af9-5d3f0412610d`, is currently `InProgress` at manual
action `Approval/ApproveExactSavedPlan`; the exact action token is
`6d985b8d-d75e-497f-a3c7-ec0556a73150`. No approval result has been submitted.

The existing CodePipeline manual approval is the Apply gate. If separately
approved, `buildspec-apply.yml` checks the saved-plan SHA, account/workspace,
RIS source revision, S3 VersionId, package SHA, runtime identity/backend
preflight and owner-approval IDs, then invokes the installer with
`--apply-saved-plan`, expected state serial/lineage, and plan shape. The
current manifest's shape is `169/0/0/0`. These controls do not replace review
of the 21 IAM resources or override the disabled analysis-runtime finding.

The required decision is explicit approval or rejection of this exact plan
hash and shape, including the seven `analysis_runtime` creates despite the
false feature flag. Until that is resolved, do not approve Exact-Plan-Approval
or start any target Apply. The $5 run limit remains; actual charge was not
independently measured.
