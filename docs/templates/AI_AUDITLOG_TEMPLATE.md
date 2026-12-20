# RIS AI Auditlog Entry Template v1.0

Use for every task, including `READ_ONLY`, `FAILED`, `BLOCKED`, `PARTIAL`, and
`CANCELLED`. Record verified facts only. Append entries; do not rewrite history.

## Task identity and provenance
- Task ID / title:
- Date and timezone:
- Repository / branch:
- Baseline commit and source commit:
- Commander / model provenance:
- Reviewer / model provenance (or unavailable):
- Scope and exclusions:
- Owner authorization and boundaries:
- Status: `DID` / `DONE` / `OPEN` / `BLOCKED`:

## Execution record
- Work performed:
- Findings (verified only):
- Evidence and repository-relative paths:
- Tests/checks actually run and exact results:
- Terraform checks (or `NOT RUN` with reason):
- Files changed:
- Explicit confirmation of unchanged areas:

## Impact and follow-up
- Git impact (commit, push, PR, merge):
- Release classification and impact:
- Runtime / deployment / AWS impact:
- Risks and open questions:
- Next action / resume point:
- Execution report: `docs/reports/<task-id>-EXECUTION_REPORT.md`
