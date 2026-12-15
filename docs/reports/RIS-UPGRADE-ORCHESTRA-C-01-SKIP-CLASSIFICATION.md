# RIS-UPGRADE-ORCHESTRA-C-01 — Baseline Skip Classification

**Baseline:** `0903cbe`  
**Command:** `python -m pytest tests/ -q -ra`  
**Result:** 3376 passed, **145 skipped**, 455 subtests passed; one existing
`datetime.utcnow()` deprecation warning. The categories below sum to 145.

| Count | Category and representative files | Classification / consequence |
|---:|---|---|
| 63 | Mays-Orders external-source/module tests: `test_agent_order_dispatch_e2e.py` (9), `test_cross_repo_mo_contract.py` (5), `test_generated_module_artifact.py` (9), `test_lambda_bridge_e2e.py` (5), `test_mo_contract_compat.py` (9), `test_mo_dispatch_handoff.py` (10), `test_partner_e2e_real.py` (16) | `MO_ORDERS_SRC` / `MO_ORDERS_MODULE` is deliberately absent in this RIS process. These are not passes. B06 CandidateTests separately requires exact Mays originals, generated-module, XRepo-contract and XRepo-E2E PASS artifacts before release. |
| 39 | `tests/integration/test_partner_profile_dynamodb_local.py` | No `RIS_TEST_DYNAMODB_ENDPOINT`; the suite correctly refuses to guess or use AWS. Local DynamoDB integration evidence is not present in this run. |
| 13 | `tests/test_ris_admin_credentials.py` | Windows cannot represent POSIX ACL/mode semantics or guarantee symlink privileges. Platform-specific cases require a POSIX runner; Windows skips are not equivalent behavioral passes. |
| 11 | `test_analysis_canary_matrix.py` | Optional `RIS_PARSER_CLI` / `RIS_PARSER_NODE` is not configured. This is outside the RIS upgrade runtime and remains a separate parser-canary gap. |
| 8 | `test_lambda_packaging.py` (2) and installed pytest/unittest contract tests (6) | Live AWS credentials intentionally unavailable. These must not be enabled to make local acceptance green; any live checks require a separate authorized operation. |
| 6 | `tests/test_privacy_capability_planned.py` | Explicit roadmap skips: R08-A2 receipt emission/public read model, R08-B inspect/export and R08-C full erasure capabilities are not all implemented. These are material DSGVO scope limitations, not flaky tests. |
| 4 | `test_analysis_apply_preflight.py`, `test_analysis_full_canary_preflight.py`, `test_dryrun_handoff.py` | Host-specific saved/captured plans are absent. Tests do not invent, fetch or apply live plans. |
| 1 | `tests/test_health_security.py` | CloudFront OAC capability is not implemented; this is a known security finding, deliberately visible as a skip—not a security PASS. |
| **145** | **Total** | **No skip has been reclassified as PASS or live evidence.** |

Dependency counts were read from pytest's per-test skip reasons at this baseline.
The Mays and AWS isolation is intentional per `AGENTS.md`; do not combine
`MO_ORDERS_SRC` with the RIS `PYTHONPATH` or export ambient AWS credentials.
The skips do not change the full-suite PASS count, but they do constrain what
that PASS establishes. The six planned privacy skips and the privacy master
remain blocking for any claim of complete erasure/legal/retention acceptance.
