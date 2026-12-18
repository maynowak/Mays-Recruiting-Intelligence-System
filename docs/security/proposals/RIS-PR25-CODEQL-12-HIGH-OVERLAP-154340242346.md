# Exact CodeQL HIGH-alert extraction — check run 154340242346

**Local evidence and correction record only. No alert disposition, suppression,
approval, or rescan is claimed.**

- Check run: `154340242346`, head
  `2f5a695a9796dc35b33054c577e56dde1c9b214a`, failure.
- Exact run artifact: `security-codeql`, artifact `17120173306` from Actions run
  `50063119328`, candidate `caf7d6c6d0318ae3d2ec812607ed67664c35f4b7`.
- The artifact SARIF contains exactly 12 results with `security-severity >= 7`:
  seven Actions cache-poisoning alerts (7.5) and five Python overly-permissive
  file alerts (7.8). The adjacent JSON contains each SARIF fingerprint, exact
  source location, GitHub alert number, and matching baseline finding ID.

| GitHub alert | Location | Existing finding | Existing disposition | Local action |
|---:|---|---|---|---|
| 428 | candidate-922 workflow:61 | `b37f6aee4123e1bd362b-1` | OPEN | Default-branch source guard added |
| 429 | candidate-922 workflow:74 | `93a088b5a233ea39bd77-1` | OPEN | Same guard |
| 430 | candidate-922 workflow:87 | `dd0b86e068f3ec051be9-1` | OPEN | Same guard |
| 417 | mays compatibility workflow:470 | `bb6cd45b6f15d16d4cde-1` | OPEN | Default-branch source guard added to exact-node job |
| 418 | mays compatibility workflow:490 | `9dbf7953d38c9d18f94b-1` | OPEN | Same guard |
| 419 | mays compatibility workflow:495 | `f8606bd6cbe415646405-1` | OPEN | Same guard |
| 420 | mays compatibility workflow:510 | `5b6ec3f79b18451ff6f6-1` | OPEN | Same guard |
| 7 | `tests/test_ris_admin_credentials.py:159` | `1b341bc14ec563a0bc3c-1` | EXPECTED_TEST_BEHAVIOR | Preserve negative test |
| 422 | `tests/test_ris_admin_credentials.py:176` | `28b46efd9c79d102d2d9-1` | EXPECTED_TEST_BEHAVIOR | Preserve negative test |
| 8 | `tests/test_ris_admin_credentials.py:273` | `42980553c9b17525907f-1` | EXPECTED_TEST_BEHAVIOR | Preserve negative test |
| 9 | `tests/test_ris_admin_credentials.py:317` | `176e9348663226065951-1` | EXPECTED_TEST_BEHAVIOR | Preserve negative test |
| 10 | `tests/test_ris_admin_credentials.py:330` | `750ab75fbfd24c10831f-1` | EXPECTED_TEST_BEHAVIOR | Preserve negative test |

All 12 match existing baseline findings; none overlaps the 690 baseline-new
LOW/WARNING packet. Four of the five Python test alerts also coincide with
existing Bandit B103 test findings. The five test alerts are intentional
negative tests and their baseline disposition is retained. The seven workflow
alerts remain unclosed until a fresh exact-head rescan verifies the local guard.

The two affected workflows have no explicit `actions/cache` action or cache
configuration. The demonstrated risky path was dispatching an arbitrary
`ris_source_sha` while the workflow ran on `main`, allowing untrusted source to
execute in the default-branch context. The local job-level guards allow an
arbitrary exact source on non-default branches, but on `main` require the source
SHA to equal the immutable workflow commit (`github.sha`). Existing least-
privilege permissions and credential isolation remain unchanged. No pipeline
architecture or workflow trigger was added.

Targeted local regressions: **38 passed** across the workflow contract,
provider-matrix, and buildspec tests. Both workflow YAML files parse locally.
`actionlint` is not installed. No hosted workflow was triggered; findings remain
open pending scan.
