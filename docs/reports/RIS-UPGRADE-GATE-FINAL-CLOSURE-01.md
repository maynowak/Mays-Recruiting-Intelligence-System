# RIS-UPGRADE-GATE-FINAL-CLOSURE-01

## Disposition

**UPGRADE CANDIDATE VERIFIED — READY FOR OWNER REVIEW. DEV2 execution remains
NOT AUTHORIZED.** The exact candidate passed the full isolated Ubuntu gate.
No AWS operation, CodePipeline execution, target install, pin promotion,
cleanup, or Main merge was performed.

The tested Mays-Orders candidate is exact commit
`6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`, registered only as
`upgrade_candidate_remediated_v5` with status
`QA_ONLY_DERIVED_FROM_452993A_NOT_PROMOTED`. The active integrated pin remains
`db4f9e79980443de1cd3d5b688a33c0cf0eb771f`; original candidate
`452993aed2f9a1ad313194182de6c79f501dd79c` is unchanged.

## Exact local evidence

- RIS QA workflow source: `integration/ris-upgrade-candidate-01` at tested SHA `82cfee9987293fe33aa596ddc31cae26f2b6d095`; report/evidence update is a subsequent documentation-only checkpoint.
- Mays source: exact pushed commit above; clean branch `feature/mo-upgrade-candidate-remediation-02`.
- Ubuntu GitHub Actions run: [48026582627](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/48026582627), job `147340664434`, conclusion **success**.
- Uploaded evidence artifact ID `16152356413`, SHA-256 `c5d143955e3c1546af2198ba32f981d895d0ba5a90d9db2270eda9bd1e3e25de`.
- Committed machine-readable evidence: `docs/reports/evidence/RIS-UPGRADE-LINUX-FINAL-ACCEPTANCE-01/` (`source-selection.json`, `runner.json`, `module-hashes.json`, `bundle-reproducibility.json`, `UPGRADE_GATE-results.json`).
- Ubuntu: Python `3.14.10`; Linux `7.0.0-1018-aws-x86_64`, glibc `2.43`; Terraform `1.17.0`, `linux_amd64`; zlib build/runtime `1.3.1`.
- Source-selection evidence binds RIS workflow SHA `82cfee9987293fe33aa596ddc31cae26f2b6d095` to Mays source SHA `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`; clean checkout verified.
- Fresh Ubuntu candidate module: 47 files; manifest SHA-256 `443ed5f5d6c3b2bdde03420e3487dd9bac90ceb23d30feaba71b57f5a841af99`; module tree SHA-256 `e349412c272c8250bc6780706cb0f3ae8bd39156f0f52eb57f36cff11615600a`; `lambda/dist/lambda.zip` SHA-256 `1df44a8d110e3b60604bdc55c9311a027d7a53f18177dac1b58810466bf3f656`.
- Independent Ubuntu RIS bundle builds matched: `terraform/lambda.zip` `5b47bf0a80e6e528461de47204f69175e5e9001110dc1d8241462dfa2ac9e208`; `terraform/analysis-lambda.zip` `464af292bb7e56038ad1faae2b626929b0d3eb29f5c8f6cf91631b0e9f818bc4`; `lambda/dist/orders-reader.zip` `3b11abfb8087bb7681a2bf667fc2f8b2dfa17a034516e69b6eea53608f2ff20a`.

| Gate group (Ubuntu run 48026582627) | Result |
|---|---:|
| RIS Native | 3410 passed, 0 failed, 134 skipped, 455 subtests passed |
| Mays Lambda | 577 passed, 0 failed |
| Mays Module Builder (Linux) | 152 passed, 0 failed |
| Mays Installer | 98 passed, 0 failed |
| Mays Seed Tools | 28 passed, 0 failed |
| Mays Cognito Backup | 2 passed, 0 failed |
| XRepo Contract | 133 passed, 0 failed, 4 subtests passed |
| XRepo E2E | 40 passed, 0 failed |
| RIS Builder Contract | 57 passed, 0 failed |
| Generated Module Artifact | 9 passed, 0 failed |

All 10 groups passed; candidate provenance is **VERIFIED**. Ubuntu-generated
module Terraform `fmt -check`, backend-disabled `init`, and `validate` passed.
The earlier Windows full gate remains separately recorded in the historical
local result; Linux acceptance is now evidenced by the run and committed files
above.

The earlier RIS Native failure was an unrelated probabilistic test asserting
that uniformly random secrets could not contain two-character fragments `u1`
or `t1`. In 1,000 samples these incidental fragments appeared 21 times. The
test now checks long opaque identifier sentinels instead; its security intent
is retained and the final full gate passes.

Linux complete Module Builder acceptance is **PASS (152/152)**, including
junction/symlink path protection, portable interpreter invocation, dynamic
temporary paths, and line-ending-independent artifact rebuilding. This is the
Ubuntu runner result, not a local Windows emulation.

## Local CodePipeline artifact chain and B03–B07 acceptance

Local-only checks completed:

- Existing CodePipeline/buildspec artifact-edge and B03–B07 contract plus
  acceptance/preflight/backup/delta/restore/reconcile/cleanup/release tests:
  **84 passed**.
- `terraform fmt -check -recursive upgrade/pipeline`: PASS.
- In `upgrade/pipeline`, `terraform init -backend=false -input=false
  -lockfile=readonly` and `terraform validate`: PASS.

These are source/configuration checks only. The existing AWS CodePipeline was
not started, and no plan/apply or AWS-backed preflight was run.

## DEV2 execution approval package — owner action required

This document prepares a specific approval review; it is **not** an approval or
authorization. Before any live DEV2 plan or execution, the approving resource
owner and operator must attach current, independently verified values/evidence
to the change record for every item below:

1. **Target identity:** explicit AWS account ID, region, named profile/role,
   target name and intended operation. Confirm DEV2 is the target and that OLD
   is not being relabeled or reused.
2. **State/backend:** exact workspace, backend bucket, state key, lock table,
   current state lineage/serial and a fresh protected-resource/state baseline.
   Historical values are not current authorization evidence.
3. **Source/artifacts:** approved RIS commit, Mays commit
   `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`, generated manifest and ZIP digest
   above, reviewed saved-plan digest, and independent plan approval. A new plan
   must be generated and reviewed in the verified target context.
4. **Identity boundary:** independently verified external Cognito pool ARN,
   issuer, human client and M2M client references; confirm no user creation,
   pool/client/domain replacement, or identity re-pointing is included.
5. **Operational/legal evidence:** owner disposition of the historical
   Dec-6 DEV2 delete events; legal/privacy basis, retention and transfer
   decisions; backup/PITR/restore evidence; deletion/erasure and consent gates;
   source fence/drain; rollback window, live test window, responsible operator,
   and separate cleanup approval/evidence.
6. **Pipeline operation:** explicit authorization for the exact B03–B07 stages
   and execution mode, with stage-specific approvals retained. B05 write
   release and B07 cleanup remain independently gated; local PASS does not
   enable them.

The existing reconciliation report records DEV2 as historically uninstalled
(lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial 88, zero resources) and
`ris-dev-old` as a separate populated installation (lineage
`f8d2714f-ff09-433d-1f87-0074d2c735d4`, serial 12, 261 managed instances), based
on a read-only inventory dated 2026-12-07. It also records unresolved owner
disposition for historical delete events and no live-test window. These are
historical facts to reverify, not values to feed to a live command. The source
report is `docs/reports/RIS-UPGRADE-ORCHESTRA-C-01-RELEASE-MATRIX.md`.

**Live boundary:** stop before AWS identity/state reads, `start-pipeline`,
Terraform plan/apply, restore, activation, B05 write release, or B07 cleanup
until the named owner/operator supplies the above current evidence and explicit
operation-specific approval. No such approval is inferred here.

## CodePipeline Terraform deployment preflight (local only)

The reviewed configuration is `upgrade/pipeline/` (pipeline name default
`ris-upgrade-b01`, region default `eu-central-1`). It defines a CodePipeline,
CodeBuild projects/build roles, CloudWatch log groups, an artifact S3 bucket,
an optional backup S3 bucket, and a KMS key. Both buckets are versioned and
public-access-blocked; artifact and backup transport policies deny insecure
HTTP. CodeBuild uses Linux `aws/codebuild/standard:7.0`, medium compute for
the upgrade routines and small compute for preflight/backup. Log retention is
14 days for preflight/backup and 30 days for upgrade projects. Conditional
resources/stages include backup (off by default), restore (off), B05 delta and
V2 write release (off), and B07 OLD cleanup (off). The Terraform-created
artifact/backup buckets and KMS key are persistent billable resources; no
monthly estimate is supportable until account/region, run frequency and data
retention/volume are owner-specified. Owner must attach a pricing estimate for
S3 storage/requests, KMS requests/key, CodePipeline executions, CodeBuild
minutes by compute type, and CloudWatch ingestion/storage before deployment.

Source/provider review: the source action uses an existing CodeConnections
ARN and `CodeStarSourceConnection`, configured repository and branch, with
`DetectChanges=false`; it does not pin the action to a commit itself. The
default branch is `integration/ris-upgrade-candidate-01`, so the plan package
must prove the resolved source is exactly RIS
`82cfee9987293fe33aa596ddc31cae26f2b6d095`, and the candidate build must
independently enforce Mays
`6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4` from the checked-in config/pin.
No pin was changed. Do not start an execution from a moving branch until the
owner approves the exact source revision and the run's source-resolution
evidence. The code defines manual approvals at saved plan, restore, delta,
final reconciliation, partner switch/acceptance, V2 write release and OLD
cleanup boundaries; these do not substitute for external owner/legal gates.

Exact next-plan approval package: before a deployment Terraform plan, attach
the approving owner/operator and change ID; verified deployment account and
region/profile; repository/connection ARN and connection status; approved
source revision; all non-secret Terraform input values and enabled-stage
booleans; deployment state backend/workspace and protected-resource baseline;
Terraform version/provider lock selections; and the planned resource/change
summary. Require a saved plan plus SHA-256, plan JSON/resource actions, state
lineage/serial, independent reviewer and explicit approval for that exact
digest. Include the cost estimate above, a bounded test window with start/end
and named operator, rollback/stop criteria, and named cleanup owner with
retention/deletion dates for pipeline, buckets, KMS key and logs. Until these
inputs and approvals are recorded, deployment resources, costs, test window
and cleanup date remain **TBD by owner**; no plan or AWS lookup is authorized.
