# RIS-DEV2-CANDIDATE-CONTRACT-RECONCILIATION-01

**Base:** `e90ace9`  
**Code commit / source ZIP revision:** `daf2a4b24ff81792753c0923d8e2863506585a76`  
**Branch:** `integration/ris-upgrade-candidate-01`  
**AWS mutations / pipeline executions:** none

## FIXED

### Worker bundle pin

The previous expected worker SHA `5b47bf0a…ac9e208` belongs to the earlier
Linux candidate source. The runtime remediation commit `3fb0041` changed files
included in the shared agent bundle:

- `jobsearch/repository.py` now uses paginated `Query` on `gsi-user`, filtering
  by tenant and optional status, and propagates query errors rather than
  returning an empty success.
- `agents/health/writer.py` and `agents/health/publisher.py` contain the
  intended health-path fixes. Both are included under the builder's `agents/`
  input.

The source ZIP used by the failed run is commit `ec2990c`; it is a descendant
of `3fb0041` and has no subsequent diff to the packaged `lambda/`, `agents/`,
or `jobsearch/` inputs. The failed Linux CandidateEvidence build itself
reported worker SHA `b6776fa2…c028952a`. That same SHA is recorded by the
runtime-remediation report. The test and unified-report pins now use that
verified current-source value; historical evidence/manifests were not
rewritten.

Two independent local builds produced the same 117-file worker ZIP:

`b6776fa20bcf035be5a4a764f939d09edf5de0c1360130411e4ea381c028952a`

### Dormant IAM contracts

Upload cutover and deletion ledger remain hard-disabled in the Lambda
environment. Their removed inline policies were not restored. Updated tests
now require:

- no effective table-specific or wildcard DynamoDB inline grant while the
  feature is disabled;
- any future policy declaration to be opt-in (`count` controlled by a boolean
  variable defaulting to `false`), with exact allowed actions and only the
  corresponding table ARN as its resource.

Existing document-erasure scoping tests and public lifecycle activation tests
remain in the suite. No runtime, Terraform, IAM, or privacy implementation was
changed; no tests were deleted, skipped, or marked less strict.

## TESTS

Focused regression set, including the three prior failures, JobSearch,
health-writer/publisher integration, cutover, public erasure lifecycle, and
plan-input contracts: **49 passed** on local Python 3.15 / Windows.

This is not the required Linux CandidateEvidence rerun. The environment has no
WSL or Docker; the AWS CodePipeline/CodeBuild path was not started because AWS
mutation/execution is prohibited by this task.

## ZIP

Package script validation (CRC, source manifest, embedded Mays-bundle hashes,
and shell line endings) passed. The archive is bound to source commit
`daf2a4b24ff81792753c0923d8e2863506585a76`. Runtime and QA candidate pins are
unchanged:

- runtime: `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`
- candidate: `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`

Package path:
`C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-dev2-candidate-contract-daf2a4b.zip`

Package SHA-256:
`7940d77e17f0a1163dadcb7eff50f8e1f50d7ec223c32abe764b2abcb8366900`

This hash is for upload review only. No upload is authorized or performed.

## NEXT

Run CandidateEvidence in the supported Linux environment against this exact
source revision and pinned Mays commits. If it passes, present this ZIP SHA for
the separate source-upload approval. Do not start another pipeline execution
or AWS operation as part of this reconciliation.
