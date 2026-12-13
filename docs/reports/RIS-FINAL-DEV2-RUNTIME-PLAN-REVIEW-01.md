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

## G02 IAM review

Reviewed all 21 planned IAM resource creates:

- Analysis base: `ris-dev2-dev-analysis` role and inline policy. Trust is
  `lambda.amazonaws.com` only. No `iam:PassRole` grant exists in the Terraform
  source or plan. The planned Lambdas are only the agent, health writer, and
  health publisher; no analysis or parser Lambda is planned. The disabled
  analysis function output is empty, so the agent has no analysis function
  environment reference or permission to invoke it.
- Health publisher: one Lambda-trusted role, one managed policy, and one
  attachment. S3 access is limited to this installation's health-state
  `components/*` and this installation's public-status object; logs are
  restricted to its publisher log group.
- Health writer: one Lambda-trusted role and inline policy. S3 write is limited
  to this installation's `components/cloudwatch_alarm/*`; logs name its
  specific log group.
- Agent execution: one Lambda-trusted role and 13 inline policies. DynamoDB
  grants refer to this DEV2 installation's tables/indexes; SQS refers to its
  configured queue; document S3 access is scoped to this installation's
  `tenant/*` prefix; optional secret/order-result grants are absent.

For the analysis policy, `s3:GetObject` is limited to the DEV2 documents
bucket's `tenant/*`; temporary job-object read/write/delete is limited to the
new DEV2 analysis jobs bucket. It grants no DynamoDB or cross-install
application-data access. Its three CloudWatch Logs actions are write/create
only, but the resource is `arn:aws:logs:*:*:*` (wildcard region/account).
This is not a data-read grant or `PassRole`; it is broader than an
installation-scoped log ARN and is explicitly disclosed for approval.

The analysis and parser Lambdas are disabled: plan variables
`enable_analysis_runtime=false`, `enable_agent_transport=false`,
`analysis_synthetic_mode=false`, with no synthetic tenant/user/application
identifiers. The plan creates no analysis/parser Lambda and no analysis invoke
permission. No application data operation is part of this infrastructure plan.
Any post-install test traffic must use synthetic DEV2 data only.

No Cognito, CloudFront, CloudTrail, WAF, KMS, Route 53 or custom-domain
resources are created. OAuth/custom domain/CDN/CloudTrail are disabled.
The only new ingress is the DEV2-specific HTTP API Gateway default endpoint;
its routes use JWT authorizers referencing the existing owner-approved
external identity. No production-domain access path is created.

Conclusion: the stated conditions for the seven `analysis_runtime` base
resources are met for this plan: compute is disabled, there is no consumer or
PassRole grant, data resources are DEV2-local, and no data-plane use occurs
before deployment. The wildcard log-write resource is operational logging,
not application-data access, and is disclosed for least-privilege review.
The unused analysis basis (role/policy, job bucket/lifecycle/security, and log
group) is recorded solely as a later optimization point; it is not a new
roadmap phase. No code change, re-plan, or Apply is authorized here.

## Apply policy — target permission blocker

Pipeline `ris-upgrade-b01`, V1 execution
`c1240ba8-4e5d-4a53-8af9-5d3f0412610d`, is currently `InProgress` at manual
action `Approval/ApproveExactSavedPlan`; the exact action token is
`6d985b8d-d75e-497f-a3c7-ec0556a73150`. No approval result has been submitted.

Read-only inspection of target role
`arn:aws:iam::262370457690:role/ris-dev2-upgrade-execution` found that it
trusts only `arn:aws:iam::262370457690:role/ris-upgrade-b01-upgrade-deploy`,
has no attached managed policies, and has only inline policy
`ris-dev2-upgrade-plan-backend`. That policy allows state-object reads, narrow
state-bucket listing/metadata reads, and exact lock-table operations. It does
not allow state `s3:PutObject` or application-resource creation. It is
insufficient to apply the 169-create plan.

The required Terraform-plan IAM generator was attempted twice with the
protected exact `terraform show -json` output, account, and region. Autopilot
0.4.0 failed to recognize Terraform 1.17.0 plan JSON as an input; no policy
document was generated or uploaded. No target IAM permissions were changed.
Therefore an exact-plan approval at this point would automatically advance
the pipeline to an Apply that lacks permissions. Do not submit the pending
approval until a separate, owner-approved, resource-scoped target Apply policy
is installed and verified.

The approval packet's minimum execution boundary remains: approve only execution
`c1240ba8-4e5d-4a53-8af9-5d3f0412610d` and saved-plan SHA-256
`51050ad9d664b86358375a1ee7ab4771f6cf14492b8ce7437f90a14c2ce7f151` for
account `262370457690`, region `eu-central-1`, workspace `ris-dev2`, lineage
`a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial `88`, and shape
`169/0/0/0`. Approval is one-time and applies only that saved plan; no replan,
second execution, or different source/version/hash is authorized. The 21 IAM
resources and the seven unused analysis-base resources are included in this
review and the plan's exact scope.

The existing CodePipeline manual `ApproveExactSavedPlan` action is the
one-time Apply gate. Once separately approved and once the target policy is
installed, `buildspec-apply.yml` validates saved-plan SHA, account/workspace,
RIS source revision, S3 VersionId, package SHA, runtime identity/backend
preflight and owner-approval IDs, then applies the saved plan with expected
state serial/lineage and shape. This boundary authorizes no different plan or
resource action. No approval result has been submitted and no DEV2 Apply has
occurred. The $5 run limit remains; actual charge was not independently
measured.
