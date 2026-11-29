# Mays-Orders Delta Consolidation 01

**Status:** Delta artifact accepted; targeted bundle/wiring test PASS.
**Base:** Main `073fb5f5384736b6b6d8f0d1a0b987e4e9ceb070`
**Delta code commit:** `a2d170fcbed6d0deabd9b23907cb8aed800b0a25`
**Mays provider pin:** `db4f9e79980443de1cd3d5b688a33c0cf0eb771f` (unchanged)

## Scope

Main's existing Mays-Orders integration and its historical E2E/XRepo evidence
are the baseline and are not repeated here. The only post-baseline Orders delta
selected is HTTP(S)-only URL/transport hardening in `agents/orders/real.py`,
with negative tests in `tests/test_real_orders_adapter.py`. No provider source,
generated module, privacy/eligibility contract, or unrelated agent work is
included. No provider upgrade, reinstall, module rebuild, or live E2E was done.

## Delta verification

- `tests/test_real_orders_adapter.py`: **33 passed, 5 subtests passed**.
- `git diff --check`: **PASS**.
- Hosted workflow `46302504048` on the exact delta HEAD: MAYS_MODULE,
  MODULE_BUILD, XREPO_CONTRACT (133 passed + 4 subtests), and XREPO_E2E
  (40 passed) passed. Its broad RIS_NATIVE profile had one failure in
  `tests/test_analysis_ecosystem_wiring.py::ManifestPinTest::test_plan_and_bundle_manifest`
  (bundle hash expected `507bc17…`, actual `518c407…`). The mismatch is caused
  by this delta: `lambda/build_zip.py` packages the `agents/` tree, including
  the modified `agents/orders/real.py`; the hosted workflow built that bundle
  twice with the same full SHA-256:
  `518c407af70fb833dd92e57a3ecb9cd91052e9ea915acf10240bcdb36ffceefa`.
  Provenance is hosted run `46302504048`, RIS code commit
  `a2d170fcbed6d0deabd9b23907cb8aed800b0a25`, Python 3.14.10/Linux; its
  `bundle-reproducibility.json` records both identical build hashes. Historical
  baseline reports/manifests record `507bc17…`. The original historical ZIP is
  unavailable locally, so no bytewise archive comparison is claimed; source
  input comparison shows the only packaged-file change is the approved
  `agents/orders/real.py` delta. Following explicit user acceptance of the new
  hash, only `REVIEW_CANDIDATE_BUNDLE_SHA256["worker"]` in
  `tests/test_analysis_ecosystem_wiring.py` is updated. No new Main-baseline
  build or full suite is run. The targeted test
  `tests/test_analysis_ecosystem_wiring.py::ManifestPinTest::test_plan_and_bundle_manifest`
  passed (1 test) against a worker bundle built locally with
  `python lambda/build_zip.py --bundle agent`; its 115-file artifact had the
  same full SHA-256 above. The generated ZIP is ignored and is not committed.

Historical live and XRepo evidence remains in its original reports and is not
claimed as current test execution. This report makes no Main-merge approval.
