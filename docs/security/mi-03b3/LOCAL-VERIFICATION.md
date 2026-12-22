# MI-03B3 local verification

## Candidate and evidence mode

* Base Main: `ef8995d962035f366ada0ef25355789e36906fc8`.
* Main-CI: `51106719157`, SUCCESS on that exact merge tree. Both governance
  validation steps passed.
* PR #25 remains OPEN at source head
  `ca77948c0dfc39cd596aa06f929575fa5cf2f088`; it was not changed.
* All B3 tests use synthetic artifacts and a synthetic expected context. No
  scanner or Security workflow was run.
* The three historical artifact-dependent tests remain
  `DESELECTED_NOT_PASS`.

## Results

* M01–M24 plus supplemental M08b (`APPLICABLE` but no npm audit executed):
  **25 passed**.
* Reporter regression, B1/R03 characterizations and B2 P01–P18:
  **61 passed, 3 deselected**. B1/R03 characterization count remains 8/8.
* Git Mode: **2/2**.
* Governance regression tests: **5/5**; both validators PASS.
* `git diff --check`: PASS.
* The report summary, embedded JSON manifest and standalone
  `execution-manifest.json` are produced from the same reporter evaluation.

## Applicability boundary

T07 is `TECHNICALLY_VERIFIED=LOCAL_CONTRACT_ONLY`: the one authorized
manifest-inventory rule for empty npm inventory requires a structured exact
rule/reason/count/path rationale, successful producer result and valid B2
provenance binding. Missing, invalid, unknown, contradictory and failed-job
cases block completeness.

When manifests are present the reporter accurately marks inventory as
`APPLICABLE`, explicitly records npm audit execution as `NOT_RUN`, and blocks
completeness because no npm audit producer exists. This does not invent an
additional scanner exception or report the inventory as a clean audit.

## Residuals and maturity

* B4: authenticated hosted producer context, actual checkout/run/attempt/job
  binding, workflow artifact naming/lifecycle, report-file/archive digest
  verification and operative provenance acceptance. See `B4-HANDOVER.md`.
* MI-03G: separate GitHub CodeQL check producer/API/permissions.
* Hosted provenance is **NO**; operational enablement is **NO**.
* B1 original aggregate acceptance remains **INCOMPLETE**.
* Historical B2 Evidence Closure **100/100** is retained as historical
  evidence for its recorded reference revision; it is not newly recomputed by
  B3 and is not a hosted-provenance result.
