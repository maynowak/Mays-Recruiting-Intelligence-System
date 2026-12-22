# RIS-MI-03B1 — Owner-accepted limited recovery integration (R04)

**Scope:** owner-authorized integration of the recovered reporter, standalone
Git Mode Audit, R03 correction, tests, and evidence. This does **not** close
the original B1 aggregate acceptance.

## Binding acceptance states

| State | Accepted value |
|---|---|
| `CODE_PRESENT` | `YES` |
| `TECHNICALLY_VERIFIED` | `ONLY_MATRIX_LISTED_CASES` |
| `SEMANTICALLY_ACCEPTED` | `NO` |
| `OPERATIONALLY_ENABLED` | `NO` |
| `B1_ORIGINAL_AGGREGATE_ACCEPTANCE` | `INCOMPLETE` |
| `B1_LIMITED_RECOVERY_SCOPE` | `OWNER_ACCEPTED` |

No Security requirement is removed or weakened. T05 is technically confirmed
only for the cases and filename-recognition boundary recorded in the matrix.
The R03 independent review PASS and R01/R02 history are retained.

## Final preflight evidence

* Base Main `df7f50dc7ca0eddb0817b7f659297ed23c3541f3`; remote `main` resolved
  to the same SHA at preflight.
* PR #25 remains OPEN, base `main`, source head
  `ca77948c0dfc39cd596aa06f929575fa5cf2f088`; it was not modified.
* Reporter provenance: exact PR #25 source except the single R03 condition
  recorded in `REPORTER-RECOVERY-R03.md` and the source coverage CSV.
* Recovered reporter suite: **35 passed, 3 deselected**. Deselections remain
  non-passes and are individually mapped in the residual register.
* R03 characterizations: **8/8 passed**.
* Git Mode Audit: **2/2 passed**.
* Governance regressions: **5/5 passed**; both governance validators **PASS**.
* B2 Historical Evidence Closure: **100/100** (recorded preflight result).
* R03 independent review: **PASS**.
* `git diff --check`: **PASS**.
* No reporter/workflow/gate/baseline activation. Existing Main-CI evidence is
  separate from this branch's future exact-HEAD CI.

## Residuals and deselections

The expanded `DEPENDENCY-AND-RESIDUAL-REGISTER.csv` provides target package,
missing dependency, acceptance criterion, required test evidence, and
activation boundary for each residual. In particular:

* `MI-03B2-CODEQL-PROVENANCE`: bind SARIF and job outcome to exact run/source;
  determine whether a distinct GitHub CodeQL check is required.
* `MI-03B3-DX-NA-RATIONALE`: define structured N/A rationale and fail-closed
  validation.
* `MI-03B4-WORKFLOW-CONTRACTS`: define workflow producer identity, canonical
  artifact names, pins, artifact lifecycle, and report/gate orchestration.
* T01–T15 remain individually represented in the contract matrix. Other
  narrow test residuals retain their listed package/owner assignment.
* The three deselected tests each require the historical baseline and approval
  packet. They are `DESELECTED_NOT_PASS`; the dependency register names each
  test and maps its acceptance/test evidence to B2 provenance and the
  MI-03D/MI-03E baseline/disposition owners. No artifact is activated here.

The exact historical approval packet remains on Main and may be loaded by the
reporter's repository-relative default if a baseline is supplied. Synthetic
test findings do not reference its IDs, and no historical finding was
dispositioned. The historical baseline is absent from Main.

## Controlled integration and stop condition

The bounded files and this documentation are intended for a **signed
checkpoint** on `feature/ris-mi-03-b1-scanner-contracts`, followed by push and
a PR against `main`. Hosted GitHub verification must be reported separately
from local tests and must bind to the exact pushed HEAD. Required checks:
GitHub `VERIFIED`, exact-HEAD CI, both governance checks, and
`MERGEABLE`/`CLEAN`.

No Security CI activation is permitted to manufacture acceptance evidence.
No scanner, AWS/Terraform, ruleset, baseline, finding disposition, suppression,
risk acceptance, version change, publication, PR #25 modification, or merge is
in scope. Stop before merge. B2 starts only after successful Main integration
and a separate explicit task.

Release impact: **NONE**. Extra billing: **NONE**.
