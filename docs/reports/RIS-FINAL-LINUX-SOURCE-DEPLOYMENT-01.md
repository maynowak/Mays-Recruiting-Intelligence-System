# RIS-FINAL-LINUX-SOURCE-DEPLOYMENT-01

**Approval:** `RIS-FINAL-LINUX-SOURCE-DEPLOYMENT-01`
**Base:** `96c9597`
**Source:** `daf2a4b24ff81792753c0923d8e2863506585a76`
**QA run:** [49127744208](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/49127744208)

## Completed — authorized source upload

Confirmed the exact file inside artifact `16682285693`:
`release-source/release/ris-upgrade-source.zip`.

- Size: `67,511,512` bytes
- SHA-256: `92c3ab3912a9acf3a146d0df5c0e1352cd97d6ab3b1d77ee88ef80fdbcea5102`
- ZIP CRC check: passed; 2,232 members.
- Embedded manifest and artifact sidecar name the approved RIS source
  `daf2a4b24ff81792753c0923d8e2863506585a76`.
- Runtime Mays pin is unchanged:
  `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`,
  bundle SHA-256
  `eddda39265302f902b44e2cc81d98483d0f25d3c1103c3cfcd5c488298e4d3fd`.
- Candidate Mays pin is unchanged and remains QA-only/unpromoted:
  `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`,
  bundle SHA-256
  `8ba7f996bf2c236f8c993431c85dc202f78ebb9fe343b94828be4f3d43a4369a`.

One versioned SSE-S3 PUT was made to
`s3://ris-upgrade-b01-source-262370457690-eu-central-1/pipeline-source/ris-upgrade-source.zip`.
Bucket versioning was enabled and default encryption was AES256. Returned
VersionId: `i.jFmnNVR1ZEDGS5E95hNQ7gh1LMRztW`.

`head-object` and an exact-VersionId `get-object` read-back confirmed the
VersionId, SSE-S3, size `67,511,512`, and SHA-256
`92c3ab3912a9acf3a146d0df5c0e1352cd97d6ab3b1d77ee88ef80fdbcea5102`.
No Windows repackaging was performed.

## Saved provenance plan — awaiting exact Apply approval

The existing Terraform workspace was confirmed as `default`, with the existing
remote backend and DEV2 target configuration preserved. The saved plan updates
only source provenance pins in the existing CodeBuild projects and the exact
source commit in the existing `ExecutionAuthorization` manual-approval
description. The approved S3 VersionId and artifact SHA are also pinned in
those build projects.

- Saved plan (local, not applied):
  `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-dev2-provenance-daf2a4b.tfplan`
- Size: `67,051` bytes
- SHA-256: `ba2099a1d927ae6f84a06f7fb9a4f81793bf123ea947ca9ab653a9fb9530d816`
- Resource actions: 8 CodeBuild project updates and 1 CodePipeline update;
  remaining 22 resource changes are `no-op`.
- The existing DEV2 SSM parameter, IAM roles/policies, buckets, and
  CloudWatch groups are `no-op`; no replacement or destroy is present.
- Runtime and candidate Mays commits are unchanged.

No Terraform Apply or pipeline execution was started. The plan hash above is
the exact approval gate. After separately approved Apply, the owner-authorized
one-time V1 execution and its initial ExecutionAuthorization may proceed only
against the exact approved source. The later exact-plan approval remains
mandatory; it is not included in this authorization.

## Not done

No candidate promotion, DEV2 deployment, migration, target apply, merge, or
release was performed. Cost incurred by this work was not independently
measured; the $5 ceiling remains in force.
