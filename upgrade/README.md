# RIS upgrade handoff — B02 backup

## Direction and identity

`config.json` now selects **`ris-dev-old` → `ris-dev2`**. The source installation
uses managed identity; the target contract reuses the existing identity by
reference (`external`). No user migration or Cognito create/update/delete is
part of B02. Exact target identity IDs/ARNs remain owner-verification inputs for
B03 and must fail closed if unavailable. `ris-dev2` is not assumed to be a
currently installed/live target.

Mays-Orders target pin remains candidate-only, not an integration authorization.
The saved candidate evidence is blocked, and the QA version map names a different
candidate SHA (`80a84ca…` vs. evidence `5bc154e…`). B03 must obtain fresh,
matching original tests, generated-module/contract checks, and RIS XRepo
integration evidence for the exact selected SHA. No candidate pin is promoted
here.

## Backup routine

The codebase has local DSGVO export/recovery contracts but no reusable general
backup executor. This stage reuses the deletion-ledger/restore-reconciliation
boundary and implements only a local snapshot packer/verifier:

```powershell
python -m scripts.upgrade.backup create --input-dir <snapshot-dir> `
  --output <encrypted-volume>\ris-backup.zip --ack-sensitive-output
python -m scripts.upgrade.backup verify --archive <encrypted-volume>\ris-backup.zip
```

Input must be an **already exported**, local `ris-dev-old` snapshot, with a
`snapshot.json` declaring schema/source version and complete/count/SHA-256
evidence for each required dataset. Required paths:

```text
snapshot.json
partner_data/partner_applications.jsonl
partner_data/api_profiles.jsonl
partner_data/partner_profiles.jsonl
partner_data/applications.jsonl
consents/consents.jsonl
results/work_items.jsonl
deletion_ledger.jsonl
documents/                         # may be empty
```

`snapshot.json` has exactly `schema_version`, `source_installation`,
`source_versions` (full RIS, Mays-Orders and Jobsearch SHAs), and `datasets`.
All three component pins must exactly match `upgrade/config.json`. Each of the seven JSONL dataset entries must
declare `{complete: true, path, record_count, sha256}` against the raw file.
`datasets.documents` must declare `{complete: true, files: [...]}`; each file
entry has a relative `path`, `size_bytes`, and `sha256`. A source-side exporter
must only set `complete: true` after pagination/export completion. The packer
checks all declarations against local bytes before producing anything.

The archive includes partner tables, document bytes, consent rows, the
deletion ledger (for future restore reconciliation), and only work items whose
status is exactly `COMPLETED`. Queue contents are never read. `RUNNING`,
`QUEUED`, failed, cancelled and unknown statuses are counted as excluded.
Identity, credentials/secrets, privacy-receipt journal, and separate
Mays-Orders data are excluded. Receipts and backup retention/legal basis remain
open under the R08 decisions; this technical backup is not legal approval and
does not make the user-privacy export complete.

The versioned in-archive manifest hashes every payload; a sidecar manifest
hashes the ZIP and embedded manifest. Verification rechecks all hashes. The
routine has no AWS client, does not discover or fetch live data, does not restore,
and does not switch traffic. Run only on an encrypted, access-controlled local
volume. It prints only status/checksum metadata, never record content.

## CodeBuild stage

`upgrade/pipeline/` now contains a `Backup` CodeBuild stage. It consumes an
explicitly configured **pre-exported ZIP object** from a private S3 input
bucket. Configure its exact object key, input-bucket KMS key ARN and approved
SHA-256; the input bucket
must be versioned and use `snapshots/<sha256>.zip` (the key digest must equal
the required SHA-256 variable). The CodeBuild step verifies the bytes before unpacking.
It creates and verifies the archive, and writes the
archive and sidecar to a dedicated versioned, public-access-blocked,
KMS-encrypted backup bucket. Pipeline artifacts also use KMS. IAM grants are
resource-scoped. The stage is disabled by default (`enable_backup_stage =
false`); exposing it requires separate explicit authorization. B02 does not
apply Terraform, upload a snapshot, start CodePipeline/CodeBuild, or perform a
live backup. Build logs contain no data rows or document names.

## Local checks

```powershell
python -m scripts.upgrade.preflight --config upgrade/config.json
python -m pytest tests/test_upgrade_preflight.py tests/test_upgrade_backup.py -q
terraform -chdir=upgrade/pipeline init -backend=false
terraform -chdir=upgrade/pipeline validate
terraform -chdir=upgrade/pipeline fmt -check -recursive
```
