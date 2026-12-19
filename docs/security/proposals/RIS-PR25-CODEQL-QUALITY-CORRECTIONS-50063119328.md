# PR #25 CodeQL quality corrections — run 50063119328

**Corrections are local; all 14 findings remain pending exact-head rescan.**
This proposal is not an approval, suppression, or baseline change.

- Exact run: `50063119328`; original candidate:
  `caf7d6c6d0318ae3d2ec812607ed67664c35f4b7`.
- Fourteen exact IDs have narrow source/test-quality corrections. Per-ID path,
  line, and change are in the adjacent JSON.
- Changed behavior contracts were preserved: the erasure handler remains
  lazily imported and retains its exception handling; protocol method signatures
  are unchanged; runtime-preflight success/error exit behavior is unchanged.
- Focused validation:
  - Seven test modules: **61 passed, 2 skipped**. Both skips are
    credential-gated cases in `tests/test_lambda_packaging.py`; no `mayaws`
    credentials were configured and no AWS call was made.
  - Dispatch, platform-handler, restore, reconcile, and runtime-preflight tests:
    **93 passed**.
- Do not mark any finding `RESOLVED` until a fresh exact-head CodeQL scan
  confirms absence.

## Separate red `CodeQL` check

The exact-head GitHub check run `154340242346` on
`2f5a695a9796dc35b33054c577e56dde1c9b214a` failed with title **“147 new alerts
including 12 high severity security vulnerabilities.”** Its output lists 12
high, 2 medium, 7 warnings, and 126 notes. Available annotations include
workflow cache-poisoning alerts in
`.github/workflows/candidate-922-mays-module-ubuntu.yml:61` and
`.github/workflows/mays-compatibility-qa.yml:470`.

Therefore the check's failure is evidenced as alert-based, not a scanner-job
execution failure. The exact contribution of all branch alerts versus alerts
introduced by this PR is not established by the check summary, and the 147
alerts are not explained by these 14 scoped quality findings. No alert was
suppressed or dispositioned.
