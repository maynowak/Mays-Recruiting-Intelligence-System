# RIS-CODEPIPELINE-BUILD-ACCEPTANCE-03

**Date:** 2026-12-09
**Requested base:** `522a437d96fc5f545eca15245aea1ea75277f724`
**AWS:** `default` / `devnemo` / `262370457690` / `eu-central-1`

## DID / DONE

At the clean requested base, confirmed no active execution, the V1 pipeline,
the existing S3 source bucket/key, current exact source version and checksum,
deployed Bash buildspecs, runtime/optional gates disabled, and the manual
ExecutionAuthorization action. Started `ris-upgrade-b01` exactly once using
`StartPipelineExecution` with **no revision override**:

- Execution: `06b3ebb5-325c-4a07-892f-8997d8088966`
- Source revision reported by the successful Source action:
  `s7mDUbZGyL_QX_3bPdtcs2nj2BdlaCUe`
- Source archive SHA-256: `6979048f88eb27c765f49f3c5b4f4195a4b6fd883c17bbe8a0f43313748a67ea`
- RIS source commit in the verified Preflight handoff:
  `06e58d8da4dc54883f5698ee39c7221e3f089f40`

After the Source action succeeded, checked the exact revision and S3 checksum
again, then issued the one approved `ExecutionAuthorization` approval. Preflight
succeeded. The run then **failed at CandidateEvidence**; in accordance with the
stop/no-retry instruction, no subsequent stage was started and no retry was
attempted. The pipeline execution is terminal `Failed`; no execution is active.

## DONE — stage outcomes

| Stage/action | Result | Evidence |
|---|---|---|
| Source / `RISSource` | Succeeded | Actual revision exactly `s7mDUbZGyL_QX_3bPdtcs2nj2BdlaCUe` |
| ExecutionAuthorization / `AuthorizeThisExactSourceExecution` | Approved once | Approval time `2026-12-09T20:46:07.322+01:00`; tied to the pending action token for this execution |
| Preflight / `ValidatePinnedSource` | Succeeded | Build `ris-upgrade-b01-preflight:06baf41c-039d-48f7-a9fe-b36656b7c29f`; 37.836 s wall duration |
| CandidateEvidence / `VerifyExactMaysCandidate` | **Failed — STOP** | Build `ris-upgrade-b01-candidate:011fdeac-ee51-4ebd-9542-5d75b42f9df3`; 19.677 s wall duration |
| BuildPackage | Not reached | — |
| Validate | Not reached | — |
| Plan (expected fail-closed attempt) | Not reached | — |
| later Approval / Apply / Verify | Not reached; no approval issued | — |

### Failure diagnosis (read-only logs)

CandidateEvidence passed source handoff checks and reached dependency
installation. `python -m pip install --disable-pip-version-check -r
requirements.txt` failed because the configured package index offered only
`types-all==1.0.0`, which does not satisfy `types-all>=2024.1.0`:

```text
ERROR: Could not find a version that satisfies the requirement types-all>=2024.1.0 (from versions: 1.0.0)
ERROR: No matching distribution found for types-all>=2024.1.0
```

No candidate clone/module generation, UPGRADE_GATE profile, candidate evidence,
BuildPackage, Validate, or Plan result is claimed. CodeBuild subsequently also
reported that artifact base directory `output` was absent; the candidate build
had no output artifact. The primary failure is the dependency-resolution error.
No code/config fix or retry was made.

## TESTS / ARTIFACTS

- Preflight artifact was read from the pipeline artifact bucket and verified:
  `ris-upgrade-b01/preflight/GNZE88J`, 1,772 bytes, SHA-256
  `8a2496595ec088dae207c1919ffec40b91bf3a545f29a2c498cf76d317a5dafd`; ZIP
  CRC passed and contained `handoff.json`.
- Handoff reports `source_verification.status=PASS`, exact RIS commit,
  VersionId and source archive SHA-256; `aws_mutations_allowed=false`, candidate
  status `QA_CANDIDATE_TESTED_NOT_PROMOTED`, and runtime/target work is not
  authorized by this pipeline run.
- Candidate artifact prefix `ris-upgrade-b01/candidate_/` has no S3 objects.
- CloudWatch logs: `/aws/codebuild/ris-upgrade-b01-preflight` stream
  `06baf41c-039d-48f7-a9fe-b36656b7c29f`; candidate stream
  `011fdeac-ee51-4ebd-9542-5d75b42f9df3`.
- After failure, the execution history showed no active run and no later-stage
  action. No further gate approval, Runtime Plan, Terraform Apply, target
  activation, pin promotion, or main merge occurred.

Local evidence (outside the repository):

- Start record: `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-codepipeline-build-acceptance-03-start.json`
- Stage watch log: `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-codepipeline-build-acceptance-03-watch.jsonl`
- Preflight artifact: `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-codepipeline-build-acceptance-03-preflight-artifact.zip`

## COSTS

Before start, budgeted one invocation per configured build timeout: Preflight
15 min at assumed `$0.006/min` small plus Candidate 90, Build 60, Validate 60,
and Plan 60 min at assumed `$0.012/min` medium = `$3.33` maximum CodeBuild
compute. Added `$1.00` for S3/artifact/log overhead: `$4.33`, below the approved
`$5` envelope. The calculation uses on-demand Linux x86 estimates and AWS
CodeBuild's minute-rounded build duration; see
https://aws.amazon.com/codebuild/pricing/ .

Observed CodeBuild usage was one billable minute for each of the two started
builds (preflight small and candidate medium): estimated compute `$0.018`
(`$0.006 + $0.012`). This is an estimate, not finalized billing data; billing
records may lag. No other CodeBuild project ran. The run stopped far below the
approved cap.

## COMMITS / NEXT

Report and audit entry are pushed on `integration/ris-upgrade-candidate-01`.
The failure requires separate owner direction before any fix or new run. This
report authorizes no retry or further pipeline/gate action.
