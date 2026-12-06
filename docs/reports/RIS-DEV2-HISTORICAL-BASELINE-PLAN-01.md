# RIS-DEV2 Historical Baseline Installation Plan — 01

**Status: BLOCKED — provisional source identified; no Terraform plan produced.**  
**Check date:** 2026-12-06  
**Scope:** prepare the first RIS-DEV2 installation from the last documented
RIS-DEV release, without applying changes or altering RIS-DEV.

## Decision

The last documented applied baseline is a useful candidate, but it is not
verified as the version currently running in RIS-DEV. The documented `mayaws`
profile for account `240571105849` is unavailable; the only configured profile
is `default` for DEV2 account `262370457690`. Consequently this report does not
claim that the identified historical commit is the actual current RIS-DEV
deployment and does not authorize an install plan or apply.

Do not proceed to a DEV2 Terraform plan until (1) read-only RIS-DEV access
confirms the deployed source/configuration and Mays-Orders artifact contract,
and (2) the DEV2 live-test window, test owner, cleanup owner, and cleanup
deadline are documented. Do not copy production data or change production
partner pages.

## Provisional provenance

| Item | Evidence |
|---|---|
| RIS source candidate | `00363977ede1417c4992933b2639ac442a70a4b0`, isolated detached worktree at `C:\Users\DCI-Student\.ris-workdirs\ris-dev2-baseline-ris-dev-20261117` |
| Matching Builder pin | `maynowak/mays-order-aws` commit `122ec65ac7ab5a044d2b2576ae6b7e4c325246b8` |
| Historical applied evidence | `docs/reports/RIS-CONSENT-RELEASE-05.md`: merge `003639…`, RIS state serial 78 before apply and 80 after, eight Lambda updates; `orders-module` SHA-256 `fa5b75a5960a8180e513ae90f6aaed34d6b07f379b6256df95ce07595c72025d` |
| Local generated module | Builder completed and `--check` passed; manifest records the same Builder pin and `lambda/dist/lambda.zip` SHA-256 `1801e9fbe0d8d7dd70f8cc46699ff2eae6d44c2c590c5472804e022854ead222` |
| Local RIS bundles | Historical `lambda/build_zip.py --bundle all` completed: agent bundle SHA-256 `90619888e2a9d9c9a79a9e1fc63c3093813df59833485253d154f90181787a25`; Orders reader bundle SHA-256 `a26c19025eeafa6f08b499d55ba51a1538d298b4356e2d8efe9b334ecc291a56` |

The historical release's `orders-module` hash has no artifact path/algorithm
specified in that report, so it cannot yet be compared byte-for-byte with the
generated module's Lambda ZIP hash. Fresh RIS-DEV state, Lambda code hashes,
configuration, and live Mays-Orders resources are unverified. These are
provenance gaps, not permission to substitute the current development
candidate or its Erasure-Ledger contract.

## Read-only DEV2 and lifecycle status

| Check | Result at 2026-12-06 |
|---|---|
| AWS identity | `default`, account `262370457690`, region `eu-central-1` |
| Terraform backend/workspace | `ris-dev2-tf-state-dev`, `env:/ris-dev2/dev/terraform.tfstate`, workspace `ris-dev2` |
| State metadata | lineage `a0bd361d-5cd1-a207-a8c0-e6888f0be082`, serial `88`, 0 Terraform resources; no Orders component state discovered |
| Service inventory | No `ris-dev2` Lambda functions or CloudFormation stacks; DynamoDB still contains shared `ris-agent-dev-*` tables and Terraform lock tables |
| Buckets | `ris-dev2-tf-state-dev`, `ris-dev2-cloudtrail-archive-262370457690`, and shared `ris-agent-*` data/documents/health/state/CloudTrail buckets remain; no content was read |
| Temporary-environment governance | No named, approved live-test window, test owner, cleanup owner, or cleanup deadline recorded |
| Cost | Cost Explorer query for 2026-12-01 through 2026-12-06 is estimated and account/service-level only; it does not attribute costs to DEV2. S3 and CloudTrail are visible cost categories. Do not treat the account total as a DEV2 estimate. |

The empty Terraform state does not establish that the account has no remaining
temporary/shared resources or data. No cleanup is authorized by this report.
The latest ephemeral-lifecycle record also documents unresolved data
dispositions and protected Root Data/CloudTrail concerns; any future cleanup
requires its own fresh scoped plan and exact-plan approval.

## DEV2-only target shape (not yet planned)

After the blockers are resolved, use the historical RIS source and its matching
Mays-Orders Builder pin in the isolated worktree. Use only DEV2-owned names,
managed test Cognito, no production OAuth/CORS/partner origins or credentials,
and no production datasets. Preserve the historical source/module contract;
do not mix in Erasure-Ledger interfaces. Orders lifecycle remains disabled
unless the owner explicitly approves recreating the historical Mays-Orders
component in DEV2. Any proposed Mays resources must be shown as DEV2-only in a
reviewed plan.

The historical generated module and RIS-DEV2 overlay must be reviewed together
before planning. The generated module's `log_group_name` output indexes
`aws_cloudwatch_log_group.handler[0]`; monitoring must not be disabled unless
the pinned historical contract proves that this output is safe. Do not hand
edit the generated module to bypass this issue.

## Verification and boundaries

- Builder: pinned source build, generated-module `--check`, Terraform format,
  backend-free init and validation passed.
- RIS Lambda packaging: `python lambda/build_zip.py --bundle all` completed in
  the isolated historical worktree.
- No DEV2 Terraform plan was run: current RIS-DEV deployment is unverified and
  ephemeral test-window/ownership gates are absent.
- No AWS resource, state, data, identity, partner configuration, or production
  resource was mutated. No Main merge or Mays pin activation occurred.
- The development-candidate failures remain unchanged and must be resolved
  before that candidate's later live upgrade; this baseline task does not
  suppress, waive, or rerun those tests.

## Required next inputs

1. Restore read-only `mayaws` access and capture RIS-DEV account, workspace,
   state lineage/serial, deployed Lambda hashes/config, Orders module hash and
   relevant runtime settings.
2. Record the approved DEV2 test window, named test owner, cleanup owner and
   deadline, plus a purpose and cost review.
3. Reconcile the historical Orders artifact hash to the exact generated
   artifact; confirm Orders lifecycle scope and resolve the optional log-group
   output question without hand-editing generated code.
4. Only then produce and review a fresh DEV2-only plan. Apply remains a
   separate approval gate.
