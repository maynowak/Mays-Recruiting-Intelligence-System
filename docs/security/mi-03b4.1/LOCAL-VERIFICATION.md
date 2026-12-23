# MI-03B4.1 — local workflow recovery verification

## Candidate and source

* Target branch: `feature/ris-mi-03-b4-1-workflow-recovery`.
* Exact Main base: `d4bf3698204d21aba42a816ef8a16f583aff63f4`.
* Main-CI `51129462093` completed SUCCESS at that exact Main commit, including
  both governance validation steps.
* PR #25 remains OPEN at exact source head
  `ca77948c0dfc39cd596aa06f929575fa5cf2f088`; it was not modified.
* Historical workflow source `.github/workflows/security.yml` is blob
  `22690901449632af3fbcc49defbcf9090b6e9076`, 12,089 canonical Git-blob bytes,
  SHA-256 `3d6a0782cb3c9279f9e0499da64b0fed321c8b0f07c2b855f4ed2034abf6e6f9`.
  W01 reads and hashes the actual source blob bytes, checks that the staged
  target blob and index resolve to the same blob, and then checks the
  working-tree representation. An LF-to-CRLF view is accepted only when the
  bytes are exactly that conversion and active Git EOL metadata/config explain
  it; scanner artifact bytes are never normalized.
* The active Main workflow inventory contains no staged Security workflow
  reference. The staged file is outside `.github/workflows/` and ends in
  `.disabled`; it is not registered as a GitHub Actions workflow.

## Bounded local evidence

* W01–W15 against the actual staged YAML: **15 passed**.
* Static workflow syntax/structure parsing uses the already-present PyYAML
  test dependency. No Action, scanner, workflow, baseline gate, or AWS
  operation was run.
* B3 M01–M24 plus M08b: **25 passed**, reused from the exact B3/Main tree.
* Reporter/B1-R03/B2 regression: **86 passed, 3 historical
  artifact-dependent tests deselected**. Deselected tests remain
  `NOT PASS`; no additional test count is claimed.
* Git Mode: **2/2**; governance regression: **5/5**; both governance
  validators PASS, retained from the exact B3/Main tree.
* Historical B2 Evidence Closure **100/100** is retained for its original
  exact-Main blob/digest reference and recorded 339-path provenance result;
  it was not recomputed by B4.1.
* `git diff --check` passes.

## What this proves — and does not prove

The W tests prove only source provenance, YAML structure, declared producer
and reporter mappings, pin/permission preservation, current declared-path
collision checks, and inactive staging properties. They do not prove a hosted
workflow run, authenticated producer identity, actual artifact extraction or
digests, real scanner behavior, or operational gate acceptance.

The stage copy retains the historical source triggers and baseline/gate code
byte-for-byte, but GitHub cannot register or invoke it from the staging path.
The source's `github.sha` and static `needs.*.result` values are declarations
and job outputs, not independently authenticated checkout/run/attempt/job
context. The B3 reporter call lacks `--trusted-provenance-context`; no active
report/gate path is claimed.

The historical `security-python` producer still writes the pre-B3
manifest-inventory-only npm record. It does not emit v1 applicability evidence
or run npm audit. Non-empty inventory remains `NOT_RUN` and blocking under the
existing B3 reporter. The Gitleaks source explicitly disables artifact upload;
the existing R03 success/no-report condition is preserved, not broadened.

## Maturity and ordered residuals

* `CODE_PRESENT=YES` — exact historical workflow is in inactive staging.
* `TECHNICALLY_VERIFIED=LOCAL_STATIC_RECOVERY_ONLY` — W01–W15 pass.
* `SEMANTICALLY_ACCEPTED=NO` — producer/runtime bindings are not established.
* `HOSTED_PROVENANCE_VERIFIED=NO`.
* `OPERATIONALLY_ENABLED=NO`.
* `OPERATIONAL_ACCEPTANCE=BLOCKED`.

Ordered follow-up, each requiring its own acceptance before the next:

1. B4.2 — Trusted Context Provider.
2. B4.3 — Artifact Transport and Digest Binding.
3. B4.4 — v1 Applicability and actual npm Audit Producer.
4. B4.5 — separately authorized End-to-End Workflow Integration.
5. B4.6 — separately authorized Controlled Hosted Acceptance.

MI-03G remains owner of any separate GitHub CodeQL check. No follow-up package
was started automatically. Release impact is **NONE**; GitHub Actions billing
is **UNKNOWN** and was not measured.
