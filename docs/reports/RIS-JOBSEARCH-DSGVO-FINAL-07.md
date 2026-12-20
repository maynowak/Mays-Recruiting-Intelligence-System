# RIS-JOBSEARCH-DSGVO-FINAL-07

**Date:** 2026-12-01  
**Baseline:** `c3b1b9d`  
**Scope:** deterministic token regression, existing `RIS_NATIVE` skip evidence review, auth/data-owner approval request, existing live-acceptance workflow reuse.  
**Status:** targeted test PASS; all 144 Native skips individually inventoried and assessed; `RIS_NATIVE` remains BLOCKED by skips and outstanding required evidence; Jobsearch erasure STOP until named owners approve the binding contract. No live or AWS operation.

## 1. Deterministic opaque-token regression

`tests/test_credential_verification.py::TestGenerationDigest::test_secret_opaque_random` now patches only the CSPRNG return values to two fixed, distinct 32-byte values. It retains checks for valid format, `ris_` prefix, different consecutive secrets, and absence of `u1`, `prof-1`, and `t1`; it additionally asserts that production code calls `secrets.token_bytes(SECRET_RANDOM_BYTES)` twice. Fixed test vectors remove accidental short-substring collisions without reducing the 256-bit production entropy requirement or weakening the non-disclosure assertions.

Targeted command: `python -m pytest tests/test_credential_verification.py::TestGenerationDigest::test_secret_opaque_random -q --tb=long` — **1 passed**. The full profile was not rerun as official evidence; a diagnostic verbose replay was used only to capture every skip node and reason (see §5).

## 2. Existing `RIS_NATIVE` skip evidence review

Source of official evidence: `docs/reports/RIS-MAYS-ORDERS-UNIFIED-TESTSUITE-19F2.results.json`, Closure-06 source `70eb15c`: **3,350 passed / 1 failed / 144 skipped**, no collection errors. That JSON retains only the last 5,000 characters of stdout. To close the evidence gap, the exact isolated `RIS_NATIVE` test selection was diagnostically replayed in verbose mode, retaining complete output outside the repository. Pytest reported **3,351 passed / 0 failed / 144 skipped / 455 passing subtests**. This replay is diagnostic—not a regenerated official report. It identifies and accounts for all 144 nodes, categorized below and listed individually in §5:

| Skip category | Count | Assessment |
|---|---:|---|
| Local DynamoDB endpoint absent | 39 | Required persistence/ownership/idempotency/privacy integration evidence not exercised. Configure local DynamoDB and rerun; not accepted as a pass. |
| Mays/XRepo source absent or isolated profile required | 55 | Profile-scope exclusions; run separate pinned Mays/XRepo profiles before cross-repo acceptance. |
| Parser CLI/runtime absent | 11 | ATS/Analysis capability-scope while INACTIVE; run before activation/release. |
| Generated Mays module absent | 9 | Artifact-profile scope; validate exact pinned generated artifact before packaging/release. |
| AWS credentials absent | 8 | Intentionally excluded; only separately approved isolated/credentialed evidence can close. |
| Windows POSIX filesystem constraints | 13 | Host limitation; execute on supported POSIX CI before asserting hardening. |
| Planned privacy capability tests | 6 | Genuine privacy/coverage gaps, not accepted skips. |
| Captured real-plan fixture absent | 2 | Evidence fixture gap, not product pass. |
| CloudFront OAC absent | 1 | Explicit security finding, must remediate before exposing health presentation. |
| **Total** | **144** | 39 required integration tests unexecuted; 96 context/host-scoped omissions; 9 privacy/fixture/security gaps. |

The verbose replay resolved the prior 81-unitemized-skips issue. By runner policy every skip remains unexpected; therefore the profile cannot be reported fully green, even where individual tests are profile-scoped. See §5 for the exact node inventory and resolution by category.

## 3. Concrete auth/data-owner approval request

**Proposed contract: `RIS-JOBSEARCH-OWNER-BINDING/1` (approval requested, not implemented).** Keep the existing kernel `POST /me/erasure`, its RIS Cognito JWT authorizer, and the production Jobsearch pool. The BFF must call the existing route only with a RIS-pool-issued token; a Jobsearch-pool access token is never forwarded to kernel erasure. Obtain that RIS token through an explicitly approved OIDC federation/account-link from the Jobsearch pool into the RIS pool, without re-pointing or replacing the Jobsearch pool.

Canonical owner and fail-closed rules:

1. `canonicalOwnerId` is the immutable RIS user-pool `sub` from the verified RIS JWT; never email, username, request body, or tenant alone.
2. Link exactly `(Jobsearch issuer, Jobsearch sub, tenantId, partnerApplicationId)` to that canonical RIS `sub` only after a trusted account-link proof binds both identities. No email-only auto-link. Record the link state/version and audit provenance in a server-owned mapping; clients cannot create or edit it.
3. Before erasure can execute, inventory every affected category (credentials, API profiles, work/items, documents, ApplicationV1 and partner data) and bind rows to the same canonical owner. Queries must be scoped by canonical owner and applicable tenant/partner/issuer. Existing owner-only rows without enough issuer/partner evidence require an individually verified backfill; collisions or ambiguous rows fail closed and yield partial/unavailable status, never broad deletion.
4. Preserve current preview/confirmation, idempotency, foreign-owner denial and partial-completion behavior. A verified RIS token with no active Jobsearch link, wrong tenant/partner, wrong issuer/audience, or ambiguous legacy data must not execute destructive deletion.

This contract retains the existing route and does not authorize implementation. Account federation, linking, owner-index/backfill changes and any deployment require approvals below. No new route, token acceptance exception, or weaker authorizer is requested.

| Required decision owner | Explicit decision requested | Status |
|---|---|---|
| RIS Cognito / identity owner | Approve or reject Jobsearch OIDC federation into the RIS pool, exact issuer/client/callback/claim mapping, and account-link proof mechanism. | **UNASSIGNED — approval not received** |
| Jobsearch identity owner | Confirm issuer/client ownership, OIDC metadata/keys and authorize federation of the dedicated Jobsearch pool without repointing it. | **UNASSIGNED — approval not received** |
| RIS data owners (credentials, API profiles, work, documents, applications/partner data) | Approve canonical `sub` mapping, category inventory, migration/backfill evidence and fail-closed handling for ambiguous legacy records. | **UNASSIGNED — approval not received** |
| Privacy/DSAR owner | Approve exact deletion scope, preview/execute semantics, partial-completion standard, audit and retention of evidence. | **UNASSIGNED — approval not received** |
| Live operator / environment owner | Separately approve named account/environment, API base URL, test identity/data, time window, exact preview vs destructive confirmation, stop/cleanup owner. | **UNASSIGNED — approval not received** |

**Gate decision:** do not implement or execute Jobsearch erasure until all four technical/privacy owner decisions are recorded and the live operator separately authorizes a specific test. Without the verified identity link and complete owner inventory, no safe canonical mapping exists today.

## 4. Existing live-acceptance template reused

Use the existing project workflow in `docs/integration/RIS-MAYS-ORDERS-INTEGRATION-DOSSIER.md` §8 (evidence table) and §11 (nine-step operating/release runbook). This report adds no second live-acceptance template. For this Jobsearch gate, fill those existing evidence fields with the approved environment/API, operator/time window, synthetic account, identity-link proof, exact operation/request hash, preview/confirmation decision, observed category results, stop/retry handling, cleanup and evidence commit. Until the owner table above is signed, all execution fields remain **NOT AUTHORIZED / NOT RUN**. The older Addition live record in §8 is historical evidence only and is not authorization for this Jobsearch test.

**Safety:** nine active evidence packages and provider pin `db4f9e7` unchanged; ATS/Analysis INACTIVE. No AWS mutation, activation, auth configuration change, live call, provider adoption, installer work, or Main merge.


## 5. Individuelle Bewertung der 144 `RIS_NATIVE`-Skips

### Evidence and totals

Replayed the exact `RIS_NATIVE` pytest file selection and child environment using the existing runner (`scripts/unified_tests.py`), with verbose reporting only; AWS credentials and cross-repository source/module injection remained absent, and no AWS/live operation occurred. The verbose replay completed **3,351 passed / 0 failed / 144 skipped / 455 passing subtests**. The official prior result is **3,350 passed / 1 failed / 144 skipped** at source `70eb15c`; that earlier token-test failure is the reason for FINAL-07 and is not overwritten by this diagnostic replay. Full replay outputs are retained outside the repository at `%TEMP%\opencode\ris-native-verbose-skip-output.txt` and `ris-native-full-skip-output.txt`; the 144 node IDs below were extracted from the verbose output. The wrapper parser does not understand verbose output, so its zero counters are not evidence; pytest's terminal summary is authoritative.

| Code | Count | Exact reason / assessment | Classification and resolution |
|---|---:|---|---|
| DDB | 39 | `RIS_TEST_DYNAMODB_ENDPOINT` unset; tests deliberately refuse to guess endpoint. | **Required integration evidence missing** for partner-profile persistence, ownership, capacity, idempotency, privacy receipt journal and pagination. Start explicitly configured local DynamoDB and rerun these 39 before data/privacy release; no AWS endpoint. |
| XREPO | 55 | `MO_ORDERS_SRC`/real Mays source absent, or explicit isolated XRepo profile requirement. | **Profile-scope exclusions**, not evidence of failure. Run the separate pinned Mays/XRepo contract and E2E profiles before cross-repository acceptance; preserve exact pin `db4f9e7`. |
| PARSER | 11 | `RIS_PARSER_CLI` / `RIS_PARSER_NODE` not configured. | **Capability-scope exclusion only while ATS/Analysis are INACTIVE**. Configure the approved local parser runtime and run the 11 matrix cases before any ATS/Analysis activation or release. |
| MODULE | 9 | `MO_ORDERS_MODULE` not set. | **Generated-artifact profile scope**. Run module artifact validation with a verified generated module and exact source provenance before packaging/release; not a product pass. |
| AWS | 8 | Explicit AWS credential absence (6 observability contract checks; 2 live packaging hash checks). | **Credential/live scope exclusion**; must not supply live/AWS access for this review. Use approved isolated evidence / separately authorized environment when those checks are required. |
| WIN | 13 | Windows lacks POSIX ACL/mode semantics; symlink privilege unavailable for some cases. | **Host-platform limitation**. Run on supported POSIX CI before asserting filesystem hardening. |
| PRIV | 6 | Tests declare planned R08 privacy capability not implemented (receipt public/read model or CRUD, inspect/export, erasure lifecycle, partner-profile/S3 versions). | **Confirmed privacy capability gaps**, not scope skips. Keep erasure STOP; implement only after owner approval, then make tests executable and pass. |
| PLAN | 2 | Captured real plan fixture absent. | **Evidence fixture missing**, not a product failure. Supply reviewed, sanitized real-plan fixture or mark those assertions explicitly non-gating; never use live plan/AWS state without authorization. |
| OAC | 1 | Public health presentation lacks CloudFront OAC; test explicitly labels this a security finding. | **Confirmed security gap**. Remediate OAC before exposing that presentation; do not relabel as environment skip. |
| **Total** | **144** |  | **39 required local integration cases unexecuted; 96 context/host-scoped omissions; 9 privacy/fixture/security gaps.** |

Count reconciliation: DDB 39 + XREPO 55 + PARSER 11 + MODULE 9 + AWS 8 + WIN 13 + PRIV 6 + PLAN 2 + OAC 1 = **144**. Of these, 39 DDB cases are required local integration coverage currently unexecuted; 55 XREPO, 11 parser while ATS/Analysis inactive, 9 generated module, 8 credential-gated AWS and 13 Windows cases are context/host-scoped (96 total); the remaining 9 are privacy (6), plan fixture (2), and security (1) gaps. The official runner still treats every skip as unexpected, so `RIS_NATIVE` remains **BLOCKED**.

### Per-node inventory

Each listed pytest node was individually accounted for; the code links to the reason, assessment and remediation in the preceding table. Class/method names are retained exactly from pytest collection.

#### `AWS` — `tests/test_lambda_packaging.py` (2)

`TestLiveContract::test_e_noop_live_hash_matches`; `TestLiveContract::test_h_reader_hash_matches`

#### `AWS` — `tests/test_observability_foundation.py` (6)

`TestObservabilityFoundation::test_alarms_present`; `TestObservabilityFoundation::test_dashboard_exists_with_real_widgets`; `TestObservabilityFoundation::test_log_groups_exist`; `TestObservabilityFoundation::test_project_isolation_no_mo_overlap`; `TestObservabilityFoundation::test_trail_active`; `TestObservabilityFoundation::test_trail_bucket_protected_and_separate`

#### `DDB` — `tests/integration/test_partner_profile_dynamodb_local.py` (39)

`TestPersistence::test_delete_removes_item`; `TestPersistence::test_foreign_identity_cannot_read`; `TestPersistence::test_fresh_repository_reads_stored_items`; `TestPersistence::test_full_hierarchy_roundtrip`; `TestPersistence::test_stale_delete_is_rejected`; `TestPersistence::test_stale_update_is_rejected`; `TestPersistence::test_update_increments_version`; `TestCapacity::test_concurrent_last_slot_has_one_winner`; `TestCapacity::test_delete_frees_capacity`; `TestCapacity::test_delete_vs_create_leaves_no_orphan`; `TestCapacity::test_different_parents_do_not_share_counters`; `TestCapacity::test_five_ats_then_sixth_rejected`; `TestCapacity::test_parent_delete_with_children_is_refused`; `TestCapacity::test_ten_cvs_then_eleventh_rejected`; `TestCapacity::test_two_search_profiles_then_third_rejected`; `TestIdempotency::test_expired_record_does_not_block_forever`; `TestIdempotency::test_parallel_identical_retries_share_one_resource`; `TestIdempotency::test_same_key_other_payload_conflicts`; `TestIdempotency::test_same_key_same_payload_replays`; `TestIdempotency::test_timeout_retry_after_commit_replays`; `TestLegacyCounters::test_legacy_ats_without_counter_deletes`; `TestLegacyCounters::test_legacy_cv_with_child_is_refused`; `TestLegacyCounters::test_legacy_cv_without_children_recovery`; `TestLegacyCounters::test_legacy_cvsp_with_child_is_refused`; `TestLegacyCounters::test_legacy_cvsp_without_children_recovery`; `TestLegacyCounters::test_non_numeric_counter_fails_closed`; `TestSecureCursorPagination::test_other_users_cursor_does_not_expose_data`; `TestSecureCursorPagination::test_real_last_evaluated_key_roundtrip`; `TestSecureCursorPagination::test_tampered_legacy_and_expired_are_rejected`; `TestSecureCursorPagination::test_wrong_identity_parent_and_scope_are_rejected`; `TestPrivacyReceiptJournalLocal::test_append_and_get_real_table`; `TestPrivacyReceiptJournalLocal::test_cross_identity_and_wrong_scope_cursor`; `TestPrivacyReceiptJournalLocal::test_idempotent_replay_and_conflict`; `TestPrivacyReceiptJournalLocal::test_list_paginates_real_gsi`; `TestPrivacyReceiptJournalLocal::test_parallel_same_receipt_has_one_item`; `TestPrivacyReceiptJournalLocal::test_table_has_no_ttl`; `TestGsiPagination::test_parent_list_does_not_leak_other_users`; `TestGsiPagination::test_parent_list_is_eventually_consistent_and_paginates`; `TestGsiPagination::test_user_list_excludes_system_items`

#### `MODULE` — `tests/test_generated_module_artifact.py` (9)

`GeneratedModuleArtifactTest::test_agent_transport_is_wired_and_default_off`; `GeneratedModuleArtifactTest::test_cognito_modes_are_evaluation_safe`; `GeneratedModuleArtifactTest::test_dynamodb_module_carries_the_ownership_index`; `GeneratedModuleArtifactTest::test_every_handler_module_imports_from_the_zip_only`; `GeneratedModuleArtifactTest::test_lambda_handlers_expose_a_callable_handler`; `GeneratedModuleArtifactTest::test_manifest_records_the_exact_source_commit`; `GeneratedModuleArtifactTest::test_ris_transport_outputs_are_exposed_additively`; `GeneratedModuleArtifactTest::test_zip_is_intact_and_has_the_deployment_set`; `GeneratedModuleArtifactTest::test_zip_sha256_matches_the_recorded_artifact`

#### `OAC` — `tests/test_health_security.py` (1)

`test_public_presentation_via_cloudfront_oac`

#### `PARSER` — `tests/test_analysis_canary_matrix.py` (11)

`SyntheticCanaryMatrixTest::test_ats_only_uses_the_job_and_profile`; `SyntheticCanaryMatrixTest::test_bad_input_and_missing_job_ref`; `SyntheticCanaryMatrixTest::test_comparison_with_structured_cv`; `SyntheticCanaryMatrixTest::test_consent_and_notice_gates_are_not_bypassed`; `SyntheticCanaryMatrixTest::test_cross_tenant_cv_is_denied_before_parsing`; `SyntheticCanaryMatrixTest::test_cv_only_parses_the_synthetic_pdf`; `SyntheticCanaryMatrixTest::test_cv_pdf_full_pipeline_matches_structured_shape`; `SyntheticCanaryMatrixTest::test_foreign_partner_is_denied`; `SyntheticCanaryMatrixTest::test_full_pipeline_and_idempotent_replay`; `SyntheticCanaryMatrixTest::test_job_only_parses_the_synthetic_ad`; `SyntheticCanaryMatrixTest::test_missing_entitlement_is_denied`

#### `PLAN` — `tests/test_dryrun_handoff.py` (2)

`TestRealPlanFixture::test_real_plan_name_is_known_and_arn_is_not`; `TestRealPlanFixture::test_real_plan_yields_a_usable_binding`

#### `PRIV` — `tests/test_privacy_capability_planned.py` (6)

`TestPlannedPrivacyCapability::test_erasure_completeness_across_partner_profiles_and_versions`; `TestPlannedPrivacyCapability::test_erasure_execute_is_idempotent_and_resumable`; `TestPlannedPrivacyCapability::test_erasure_preview_does_not_mutate`; `TestPlannedPrivacyCapability::test_export_is_machine_readable_and_minimal`; `TestPlannedPrivacyCapability::test_receipt_journal_is_append_only`; `TestPlannedPrivacyCapability::test_receipts_are_identity_isolated`

#### `WIN` — `tests/test_ris_admin_credentials.py` (13)

`TestAuthorization::test_world_writable_authorization_file_is_rejected`; `TestOutputDestination::test_group_writable_directory_rejected`; `TestOutputDestination::test_nested_symlinked_directory_is_rejected`; `TestOutputDestination::test_open_refuses_symlink_even_after_precheck`; `TestOutputDestination::test_symlink_guard_survives_without_nofollow`; `TestOutputDestination::test_symlink_rejected`; `TestOutputDestination::test_symlinked_parent_directory_is_rejected`; `TestOutputDestination::test_world_writable_directory_rejected`; `TestIssue::test_cli_reports_credential_created_output_failed`; `TestIssue::test_idempotent_replay_does_not_rewrite_secret`; `TestIssue::test_issue_writes_owner_only_secret_file`; `TestCliSurface::test_cli_issue_output_never_contains_secret`; `TestCliSurface::test_concurrent_issuance_same_output`

#### `XREPO` — `tests/test_agent_order_dispatch_e2e.py` (8)

`TestAgentOrderDispatchE2E::test_addition_order_round_trip_and_authorized_read_back`; `TestAgentOrderDispatchE2E::test_agent_order_rejects_identity_spoof_fields`; `TestAgentOrderDispatchE2E::test_agent_order_write_derives_mo_privacy_owner_from_verified_identity`; `TestAgentOrderDispatchE2E::test_ats_order_never_executes_or_emits_order_result`; `TestAgentOrderDispatchE2E::test_foreign_profile_is_rejected_before_persistence`; `TestAgentOrderDispatchE2E::test_internal_agent_order_is_mo_compatible`; `TestAgentOrderDispatchE2E::test_retail_order_is_never_dispatched`; `TestAgentOrderDispatchE2E::test_verified_client_mismatch_fails_closed_before_write`

#### `XREPO` — `tests/test_cross_repo_mo_contract.py` (5)

`TestMaysOrdersContract::test_adapter_body_is_accepted_by_real_mo_validator`; `TestMaysOrdersContract::test_documented_divergence_exactly_one_item`; `TestMaysOrdersContract::test_mo_normalised_description_round_trips_into_ris`; `TestMaysOrdersContract::test_payload_accepted_by_mo_is_accepted_by_reader`; `TestMaysOrdersContract::test_payload_rejected_by_mo_is_rejected_by_reader`

#### `XREPO` — `tests/test_lambda_bridge_e2e.py` (5)

`LambdaBridgeE2E::test_duplicate_result_is_idempotent`; `LambdaBridgeE2E::test_foreign_partner_gets_404`; `LambdaBridgeE2E::test_full_bridge_returns_42_to_the_owner`; `LambdaBridgeE2E::test_no_secret_material_anywhere`; `LambdaBridgeE2E::test_tampered_result_is_rejected_by_the_consumer`

#### `XREPO` — `tests/test_mo_contract_compat.py` (9)

`TransportContractCompatibility::test_orders_dispatch_is_accepted_by_ris`; `TransportContractCompatibility::test_orders_rejects_an_unsupported_ris_version`; `TransportContractCompatibility::test_orders_rejects_unknown_result_field`; `TransportContractCompatibility::test_required_dispatch_fields_are_pinned`; `TransportContractCompatibility::test_required_result_fields_are_pinned`; `TransportContractCompatibility::test_result_direction_is_ris_to_orders`; `TransportContractCompatibility::test_result_message_types_match`; `TransportContractCompatibility::test_ris_result_is_accepted_by_orders`; `TransportContractCompatibility::test_ris_schema_version_is_accepted_by_orders`

#### `XREPO` — `tests/test_mo_dispatch_handoff.py` (10)

`TestDispatchHandoff::test_cancelled_order_is_not_dispatched`; `TestDispatchHandoff::test_consumer_rejects_unsigned_result`; `TestDispatchHandoff::test_duplicate_result_is_idempotent`; `TestDispatchHandoff::test_foreign_owner_cannot_dispatch`; `TestDispatchHandoff::test_full_round_trip_returns_42_to_the_same_order`; `TestDispatchHandoff::test_send_state_is_recorded_and_repeatable`; `TestDispatchHandoff::test_stale_attempt_is_rejected`; `TestDispatchHandoff::test_tampered_fingerprint_blocks_dispatch`; `TestDispatchHandoff::test_work_id_is_stable_across_repeated_dispatch_attempts`; `TestDispatchHandoff::test_wrong_work_id_result_is_rejected`

#### `XREPO` — `tests/test_mo_privacy_owner_contract.py` (1)

`TestMaysPrivacyOwnerContract::test_ris_fixture_is_discoverable_and_scoped_by_pinned_mays_service`

#### `XREPO` — `tests/test_partner_e2e_real.py` (16)

`PartnerE2E::test_cancelled_order_accepts_no_result`; `PartnerE2E::test_dispatch_envelope_uses_the_bound_work_id`; `PartnerE2E::test_duplicate_result_is_idempotent`; `PartnerE2E::test_foreign_tenant_is_denied`; `PartnerE2E::test_html_contains_no_credentials`; `PartnerE2E::test_missing_dispatch_message_never_reports_success`; `PartnerE2E::test_missing_identity_reference_blocks_dispatch`; `PartnerE2E::test_no_secret_in_transport_or_response`; `PartnerE2E::test_partner_a_gets_42_through_the_real_stack`; `PartnerE2E::test_partner_b_cannot_read_a_foreign_order`; `PartnerE2E::test_repeated_dispatch_does_not_duplicate_the_execution`; `PartnerE2E::test_stale_attempt_is_rejected`; `PartnerE2E::test_tampered_result_signature_is_rejected`; `PartnerE2E::test_unsupported_capability_is_denied`; `PartnerE2E::test_work_item_reaches_the_addition_agent_unchanged`; `PartnerE2E::test_wrong_work_id_is_rejected`

#### `XREPO` — `tests/test_ris_mo_owner_contract.py` (1)

`test_ris_assertion_is_accepted_by_mays_verifier_and_request_bound`
