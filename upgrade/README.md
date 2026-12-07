# RIS upgrade handoff (B01)

`config.json` is the versioned handoff contract for later stages. Source is
`ris-dev`; target is `ris-dev-old`. Both use the managed Cognito identity mode
recorded by the existing installation. Every Git source is pinned to a full
commit SHA; branch names are not version selectors.

The Mays-Orders target SHA is the exact candidate recorded in
`UPGRADE_GATE-upgrade_candidate.json`. That evidence says
`CANDIDATE_TESTS_ONLY_NOT_UPGRADE_AUTHORIZATION` and records failing XRepo and
generated-artifact groups. It is intentionally marked not authorized. B01
preflight verifies source selection and provenance only; it does not approve,
build, back up, restore, switch, plan, or apply an installation.

## Handoff contract

Downstream stages consume the same JSON object and must retain
`schema_version`, `upgrade_id`, `source`, `target`, and `guardrails`. A stage
must fail closed on unknown schema versions, unpinned revisions, dirty source,
identity-mode drift, or `candidate_status` other than an explicitly approved
value. Emit a JSON handoff containing the SHA-256 of this file, selected source
SHAs, preflight result, and stage name; never pass credentials or AWS state in
the handoff.

## Local checks

```powershell
python scripts/upgrade/preflight.py --config upgrade/config.json
python -m pytest tests/test_upgrade_preflight.py -q
terraform -chdir=upgrade/pipeline init -backend=false
terraform -chdir=upgrade/pipeline validate
terraform -chdir=upgrade/pipeline fmt -check -recursive
```

The pipeline uses CodePipeline's GitHub connection source and CodeBuild.
Terraform only defines infrastructure; B01 does not deploy it. Configure
`github_owner`, `github_repo`, and an existing CodeConnections connection ARN
when a separately authorized deployment is planned.
