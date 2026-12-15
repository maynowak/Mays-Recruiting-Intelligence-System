# RIS-CODEPIPELINE-AWS-BOOTSTRAP-01

**Result:** LIMITED BOOTSTRAP COMPLETE; GitHub authorization pending.

**Authorization:** User-approved account `262370457690`, profile `default`,
region `eu-central-1`; state bucket
`ris-upgrade-b01-tfstate-262370457690-eu-central-1`; GitHub CodeConnection
`ris-upgrade-b01-github`.

**Preflight (read-only, 2026-12-08 13:36 CET):** AWS CLI
`aws-cli/2.38.5`; caller account `262370457690`, ARN
`arn:aws:iam::262370457690:user/devnemo`; configured region `eu-central-1`.
`HeadBucket` returned 404 (bucket absent). GitHub CodeConnections list was
empty. All matched the approved context; proceeding was within scope.

## Resources created/secured

1. S3 bucket `ris-upgrade-b01-tfstate-262370457690-eu-central-1` in
   `eu-central-1`.
2. Bucket Versioning: Enabled.
3. S3 Block Public Access: all four controls enabled.
4. Default encryption: SSE-S3 / AES256. The attempted explicit
   `put-bucket-encryption` CLI call failed locally during Windows CLI JSON
   parameter parsing and did not reach AWS. Read-only `get-bucket-encryption`
   showed AES256 was already enabled by S3 default, so the failed command was
   not retried.
5. Bucket policy denies all S3 actions over insecure transport.
6. GitHub CodeConnection `ris-upgrade-b01-github` created with provider GitHub:
   `arn:aws:codeconnections:eu-central-1:262370457690:connection/2abfcc62-d0bd-4102-8b9a-f6ed4aeaaf96`.
   AWS read-only verification returned status `PENDING`; GitHub authorization
   remains to be completed in the Console.

Read-only verification after bootstrap confirmed bucket region, versioning,
all Public Access Block settings, AES256 encryption, and exact TLS-deny policy.
`get-connection` and `list-connections` confirmed the named connection, ARN,
provider, owner account, and `PENDING` status.

## GitHub authorization

Console link: <https://eu-central-1.console.aws.amazon.com/codesuite/settings/connections?region=eu-central-1>

Select `ris-upgrade-b01-github` and complete the GitHub authorization/update
flow. Confirm status becomes `AVAILABLE` before using its ARN in protected
Terraform input. This bootstrap did not create or execute a CodePipeline.

## Cost and scope

The bucket currently contains no state objects. S3 pricing is usage-based (no
minimum charge); there may be small request charges for bootstrap API calls,
but no dollar amount was derived. No CodePipeline was created, so no pipeline
charge was incurred by this bootstrap. A separate CodeConnections fixed price
was not verified. No CMK was created or used for this bucket.

No target role, SSM parameter, target Identity, Terraform backend initialization,
Terraform plan/apply, pipeline execution, DEV2/OLD/RIS-DEV mutation, or Main
merge occurred. No resource was deleted. The failed local JSON parameter call
was not repeated. The next step is owner-authorized Console completion of
GitHub authorization; infrastructure backend initialization and plan remain
separately gated.
