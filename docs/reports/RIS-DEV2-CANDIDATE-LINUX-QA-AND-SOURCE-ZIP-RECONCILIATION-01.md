# RIS-DEV2 Candidate Linux QA and Source ZIP Reconciliation

**Status:** Candidate QA passed; reviewed Windows source ZIP not approved for upload because it differs from the Linux-built package.
**Source commit:** `daf2a4b24ff81792753c0923d8e2863506585a76`
**Branch:** `integration/ris-upgrade-candidate-01` (HEAD at execution start: `e1d97548dde139e3523c4a91398096860c42bd5a`)
**QA run:** [49127744208](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/49127744208)
**QA artifact:** `ris-mays-compatibility-qa-daf2a4b24ff81792753c0923d8e2863506585a76` (ID `16682285693`; artifact archive SHA-256 `8395975acc73f481d348ea8b07470443cd38aee0f684e8e87bb2ab625a64cf99`)

## DID

- Verified workflow success on Ubuntu / Python `3.12.16`, exact RIS source
  commit, QA-only Mays version key, and exact candidate commit.
- `UPGRADE_GATE` passed with zero failed groups: RIS native 3,467 passed / 134
  skipped / 455 subtests; Mays Lambda 577; Mays module builder 152; Mays
  installer 98; seed tools 28; Cognito backup 2; XRepo contract 133 (4
  subtests); XRepo E2E 40; RIS builder contract 58; generated module artifact 9.
- Mays provenance was `VERIFIED`; candidate artifact matched the locked
  evidence: source commit `6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4`,
  47 files, Lambda ZIP SHA-256
  `1df44a8d110e3b60604bdc55c9311a027d7a53f18177dac1b58810466bf3f656`,
  module tree SHA-256
  `1703871686fc028a9fb463c249e6ae15a9ab813fec81a404e743c1e4b81f4e0f`,
  canonical module-manifest SHA-256
  `88874bcc0068623a7d53015c6b65de595490faa7a0d0299a161da1383290fe04`.
- Runtime pin `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` remained unchanged;
  candidate pin remained QA-only and unpromoted.
- Existing local buildspec simulation passed preflight, CandidateEvidence,
  build-package and validate; the disabled-plan guard failed closed as expected.
  It explicitly reports `PASS_LOCAL_SIMULATION_NOT_S3_EVIDENCE`.

## FAILED — source ZIP comparison

Reviewed local ZIP:
`C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-dev2-candidate-contract-daf2a4b.zip`,
60,180,162 bytes, SHA-256
`7940d77e17f0a1163dadcb7eff50f8e1f50d7ec223c32abe764b2abcb8366900`.

Successful Linux workflow ZIP:
`release-source/release/ris-upgrade-source.zip`, 67,511,512 bytes, SHA-256
`92c3ab3912a9acf3a146d0df5c0e1352cd97d6ab3b1d77ee88ef80fdbcea5102`.

Both contain the same 2,232 member names, but 1,839 member contents differ.
Of those, 1,836 are line-ending-only differences (local ZIP has CRLF where
Linux has LF); the remaining differences include the two embedded Mays Git
bundles and their manifest. Local embedded bundle hashes are
`b1fb0d59d9f6acf005f2f0295b30ab7f58314ad4d3acdccc42621f082240aed9` and
`4f76ac271a8df4823fb3dceda583faf54e678a81e0afa6b9ac6eadd2d6f5702e`; Linux
package hashes are
`eddda39265302f902b44e2cc81d98483d0f25d3c1103c3cfcd5c488298e4d3fd` and
`8ba7f996bf2c236f8c993431c85dc202f78ebb9fe343b94828be4f3d43a4369a`.

Both manifests name the exact same RIS and Mays commits, and both packages pass
their internal CRC / embedded-bundle checks. The reviewed Windows ZIP is
nevertheless not byte- or content-equivalent to the Linux-built package.

## AWS / RELEASE GATES

- No S3 upload was performed. The prior conditional approval named the local
  ZIP and SHA-256 and required complete agreement with successful Linux
  evidence; that condition is unmet. No `VersionId` exists for this artifact.
- No provenance Terraform plan was generated; its exact source VersionId and
  approved artifact SHA are unavailable.
- No CodePipeline/CodeBuild execution, AWS Apply, DEV2 deployment, merge, or
  release was performed.

## NEXT

The Linux-built ZIP hash is evidence only, not upload authorization. Obtain
owner approval naming either that exact Linux-built ZIP path/hash or a newly
rebuilt artifact and exact hash. Then perform only the approved versioned
SSE-S3 upload, exact-version read-back, and provenance-plan preparation.
Subsequent G02–G04 actions remain behind their applicable execution, Apply,
merge, and release approvals.
