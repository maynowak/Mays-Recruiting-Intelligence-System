# MI-03B4.2 local verification

## Preflight

* Exact Main base and current `origin/main`: `6c35f0ec05def37440b6511c9b1af271f70a3009`.
* Main-CI `51356246554`: SUCCESS at that exact merge commit; both
  `installer-plan-tests` and `terraform-static` passed.
* PR #25 remains OPEN at source head
  `ca77948c0dfc39cd596aa06f929575fa5cf2f088`.
* Staged workflow blob remains
  `22690901449632af3fbcc49defbcf9090b6e9076`.
* Isolated worktree: `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-mi-03-b4-2-trusted-context`,
  branch `feature/ris-mi-03-b4-2-trusted-context`, initial HEAD exactly Main.
* B4.1 files and post-Main evidence are present unchanged in the Main-based
  worktree. The staged Security workflow remains outside `.github/workflows/`.

## Exact local scope

* Added `scripts/trusted_context_provider.py`: actual checkout identity,
  runtime/run identity checks, fixed-host read-only Actions metadata adapter,
  attempt pagination, exact producer display-name mapping, stable fail-closed
  reason codes, and B2-shaped expected context with artifacts intentionally
  incomplete pending B4.3.
* Added `tests/test_mi03b4_2_trusted_context_provider.py`.
* Reworked B4.1 W01 to compare canonical Git blob bytes, source/target/index
  blob identities, and the actual working-tree view. Added seven isolated R01
  regression cases in `tests/test_mi03b4_2_r01_source_provenance.py` and
  helper `tests/workflow_source_provenance.py`.
* Updated B4.1 source-provenance documentation to distinguish canonical Git
  blob bytes from a platform EOL checkout representation.
* Added `docs/security/mi-03b4.2/TRUSTED-CONTEXT-PROVIDER.md`.
* No reporter implementation, schema, scanner policy, staged workflow,
  permissions, baseline, dispositions, credentials, or gate behavior changed.
* No actual API request, scanner, hosted workflow, AWS, or Terraform operation.

## Deterministic results

Focused command: `python -m pytest
tests/test_mi03b4_2_trusted_context_provider.py -q` — **35 passed**. TC01–TC30
all pass; TC02, TC14, TC19 and TC20 include multiple response cases. Test names
identify their TC number.

| Test | Result | Scope |
|---|---|---|
| TC01 | PASS | Canonical repo, platform-shaped runtime values and real synthetic Git checkout |
| TC02 | PASS (2 cases) | Missing/invalid candidate SHA rejected |
| TC03 | PASS | Candidate equals actual checkout HEAD |
| TC04 | PASS | Candidate/HEAD mismatch rejected |
| TC05 | PASS | Foreign origin repository rejected |
| TC06 | PASS | Run identity accepted when exact |
| TC07 | PASS | Run candidate mismatch rejected |
| TC08 | PASS | Wrong workflow path rejected |
| TC09 | PASS | Attempt mismatch rejected |
| TC10 | PASS | Job from another attempt rejected |
| TC11 | PASS | Exact run-scoped numeric producer mapping |
| TC12 | PASS | Missing producer rejected |
| TC13 | PASS | Duplicate exact producer name rejected |
| TC14 | PASS (3 cases) | Failure/cancelled/skipped are not promoted to success |
| TC15 | PASS | Running producer marked incomplete |
| TC16 | PASS | Bandit, pip-audit, Git Mode and npm inventory share one Python job |
| TC17 | PASS | Static display-name mapping explicitly not a static-ID authentication |
| TC18 | PASS | Pagination reads all 101 records over two pages |
| TC19 | PASS (2 cases) | 401 and 403 fail closed |
| TC20 | PASS (2 cases) | 429 and rate-limit 403 retries/status classification fail closed |
| TC21 | PASS | Malformed response rejected |
| TC22 | PASS | Sidecar cannot construct trusted artifact context |
| TC23 | PASS | Synthetic input cannot claim hosted authentication |
| TC24 | PASS | No separate CodeQL check inferred |
| TC25 | PASS | Gitleaks does not manufacture an artifact |
| TC26 | PASS | Run ownership alone leaves artifact binding incomplete |
| TC27 | PASS | Token absent from serialized context and diagnostics |
| TC28 | PASS | Staged workflow and permission source unchanged |
| TC29 | PASS | Actual B2 reporter call blocks provider context with artifacts omitted |
| TC30 | PASS | B4.3 artifact binding and B4.4 npm audit remain blocking |

These are synthetic local contract tests, not hosted authentication or
producer/artifact ownership evidence. `artifacts=[]` is deliberate: this
provider alone cannot produce a complete B2 expected context or B3 PASS.

Additional bounded regression execution:

* R01 source-provenance plus W01–W15 command: **22 passed**, including W01 on
  this Windows worktree. The Git-blob SHA remains exact; W01 classifies this
  worktree as an allowed CRLF view because `ls-files --eol` reports `i/lf
  w/crlf`, `core.autocrlf=true`, no explicit/custom filters, and Git's clean
  conversion hashes the actual working bytes back to the exact target blob.
* Combined provider+R01+B4.1+B2+B3 command: **100 passed**. This aggregate is
  reported separately from the overlapping focused counts and is not added to
  them.
* Reporter/B1-R03/Git Mode regression: 45 pass; the 3 baseline-dependent tests
  are explicitly deselected and remain **NOT PASS** because their exact
  historical baseline artifacts are absent. They were not changed or
  represented as regression passes.
* Both governance validators PASS; `py_compile` and `git diff --check` PASS.
* Independent R01 follow-up review: **PASS**, no remaining concrete blockers.

## Retained historical evidence and current regression runs

* Current B4.1 W01–W15: **15/15 PASS** with the revised canonical-blob W01
  contract; included in the 100-pass combined run.
* Historical B3 M01–M24 plus M08b: **25 PASS** and B2 P01–P18: **18 PASS**
  remain retained records; these tests were also rerun in the combined suite.
* Historical B1/R03 reporter regression: **86 passed, 3 artifact-dependent
  deselections remain NOT PASS**. Current reporter/B1-R03/Git Mode selection:
  **45 passed, 3 deselected**; same three remain NOT PASS.
* Current governance regression: **5/5 PASS**; both governance validators
  PASS.
* Historical B2 Evidence Closure 100/100 remains attached to its original
  exact-Main/blob provenance; not recomputed here.

Provider (35), R01 (7), W01–W15 (15), B2/B3 (43), and reporter regression
(45 passed plus 3 deselected) are independently reported executions. The
combined suite's 100 is not added to any component count. The three
baseline-dependent deselections remain NOT PASS.

## Maturity

`CODE_PRESENT=YES_LOCAL`<br>
`TECHNICALLY_VERIFIED=LOCAL_SYNTHETIC_CONTRACTS_ONLY`<br>
`SEMANTICALLY_ACCEPTED=NO`<br>
`HOSTED_PROVENANCE_VERIFIED=NO`<br>
`OPERATIONALLY_ENABLED=NO`<br>
`OPERATIONAL_ACCEPTANCE=BLOCKED`

Open dependencies: B4.3 job-to-artifact ownership and archive/report-file
digests; B4.4 v1 npm applicability and actual npm audit producer; B4.5 reporter
integration; B4.6 separately authorized hosted authentication/acceptance;
MI-03G separate CodeQL check; exact unique display-name-to-static-job contract
must be bound to the workflow source in B4.5. Release impact **NONE**. Cost
status: **UNKNOWN / no incremental API calls or Actions runs**; local pytest
cost was not separately measured.
