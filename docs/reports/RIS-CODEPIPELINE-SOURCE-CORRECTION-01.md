# RIS-CODEPIPELINE-SOURCE-CORRECTION-01

## Change

The V1 pipeline source action now reads a versioned S3 object; the GitHub
CodeConnection is no longer a Terraform input or pipeline permission. The
default source location reuses the already bootstrapped bucket
`ris-upgrade-b01-tfstate-262370457690-eu-central-1` at
`pipeline-source/ris-upgrade-source.zip`. `PollForSourceChanges=false`; Git
pushes and S3 uploads do not automatically start executions. The existing
`ExecutionAuthorization` remains immediately after Source, followed by the
existing B03–B07 stages and exact saved-plan approval. V1 / SUPERSEDED remains
unchanged.

`scripts/upgrade/package_pipeline_source.py` packages only a clean committed
RIS tree plus local Git bundles for the integrated Mays runtime pin
`db4f9e79980443de1cd3d5b688a33c0cf0eb771f` and QA-only candidate
`6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`. It emits a source ZIP and sidecar
with RIS/Mays SHAs and bundle/package SHA-256 values. Candidate and runtime
CodeBuild jobs consume those local Git bundles; they no longer clone Mays from
GitHub. The local Module Builder wrapper accepts `--source`, verifies the
exact clean integrated checkout, and does not fetch or clone in that mode.

The first CodeBuild preflight verifies S3 bucket versioning, downloads the
configured exact S3 object version read-only, checks its SHA-256, checks
`CODEBUILD_RESOLVED_SOURCE_VERSION` against the owner-approved VersionId, and
validates the manifest's RIS commit, both Mays commits, and bundle hashes.
Candidate/build stages bind their work to that verified manifest and preflight
handoff. Plan/apply evidence records and checks RIS SHA, S3 VersionId and source
artifact SHA. The old `82cfee9…` source SHA is retained only as a historical QA
reference; the executable source SHA is supplied externally and must equal the
packaged RIS commit.

## Local checks

- `terraform -chdir=upgrade/pipeline init -backend=false -input=false`: PASS
- `terraform -chdir=upgrade/pipeline validate`: PASS
- `terraform fmt -recursive upgrade/pipeline`: applied; no remaining format
  changes
- Focused pipeline contract/provenance/optional-input tests: **16 passed**
- Python compile for source packager, source verifier, provenance module and
  Module Builder wrapper: PASS
- Source correction dependency scan in `upgrade/pipeline/`: no GitHub,
  CodeStarSourceConnection, CodeConnections or connection-use permission refs
- `git diff --check`: PASS

## Infrastructure plan prepared, not executed

The separate Terraform state backend is intended to reuse the existing bucket
with key `pipeline/terraform.tfstate`, region `eu-central-1`, and S3 native
lockfile. The source object uses a different key in that same bucket. A
concrete live Terraform plan is **not available yet**: there is no uploaded
source object/VersionId, so the final RIS commit, source ZIP SHA and S3
VersionId are not yet available as reviewed inputs. In addition, the existing
Terraform inputs still require owner-provided target execution-role ARN,
target account, target state bucket/lock table, and SSM SecureString/KMS
references. These are not inferred or replaced with placeholders. No backend
initialization or remote plan was run; a remote plan may create/update the
backend lock and is outside this no-AWS-mutation authorization.

After the source artifact is separately approved and uploaded, record the
sidecar's package hash and returned S3 VersionId as protected Terraform inputs.
Then prepare the saved infrastructure plan using the owner-confirmed target
inputs and the existing pipeline backend. Review its complete resource and IAM
diff before a separate Apply authorization. The GitHub CodeConnection remains
untouched and is no longer a pipeline prerequisite.

No AWS mutation, S3 upload, CodeConnection authorization/deletion, Terraform
backend initialization, plan/apply, CodePipeline execution, target role or
SSM change, or Main merge was performed.
