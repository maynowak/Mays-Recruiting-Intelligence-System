# RIS / Mays-Orders upgrade candidate gate — `ac2eea1`

**Disposition: BLOCKED — QA only; not promoted.** The active integrated source
remains `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`; the original candidate
`452993aed2f9a1ad313194182de6c79f501dd79c` is unchanged.

## Exact inputs

- Mays-Orders commit: `ac2eea18ca61b52e85b2e1c7914d66f6b024cd68`
- Fresh generated-module manifest: `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-upgrade-candidate-01\mays-orders-remediated-ac2eea1-module\module-builder.manifest.json`
- Manifest source commit: `ac2eea18ca61b52e85b2e1c7914d66f6b024cd68`
- Lambda ZIP SHA-256: `c95c94e77929743a4ade0a9b15ebca37e79e0c187480a1489661aa096e983627`
- Full gate evidence: `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-upgrade-candidate-01\UPGRADE_GATE-ac2eea1.results.json`

## Gate results

| Group | Result |
|---|---:|
| RIS Native | 3399 passed, 0 failed |
| Mays Lambda | 575 passed, 0 failed |
| Mays Module Builder | 146 passed, 6 failed — Windows/tooling environment blockers below |
| Mays Installer | 98 passed, 0 failed |
| Mays Seed Tools | 28 passed, 0 failed |
| Mays Cognito Backup | 2 passed, 0 failed |
| XRepo Contract | 133 passed, 0 failed |
| XRepo E2E | 40 passed, 0 failed |
| RIS Builder Contract | 57 passed, 0 failed |
| Generated Module Artifact | 9 passed, 0 failed |

The six Builder failures are host limitations: one symlink test requires a
Windows privilege not available here, one test invokes the unavailable `python3`
command, and four policy-gate tests write to the absent hard-coded
`C:\tmp\opencode` directory. No test assertions were weakened. WSL is not
installed on this host.

Because the required Builder group did not pass, the upgrade gate remains
BLOCKED despite the cross-repository runtime/contract and generated-artifact
groups passing. No deployment, AWS call, live pipeline, or pin promotion was
performed.
