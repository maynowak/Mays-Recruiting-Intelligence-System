# RIS_NATIVE: exact map of the 89 skipped nodes

**Disposition: NOT PASS.** This is the exact inventory from hosted run `47381458342` at RIS `adac2c583615b388ee382c46c76bb39937da1ba5` (Python 3.14.10/Linux): 3,472 passed, 0 failed, 89 skipped; profile BLOCKED. It does not rerun tests, waive skips, or establish that contextual tests passed in Native.

## Existing profile evidence

- **MAYS_MODULE:** Candidate 922 Ubuntu run `47402108902` (RIS source `5a893f3252cc29af54eef655bbe93ae5a6b6d75e`, Candidate `922e7e9873550b4e2a08e847230a57d94c03f4e7`): provenance VERIFIED; module builder 149/149, Lambda 600/600, installer 81/81, seed tools 28/28, Cognito backup 2/2. Evidence is source/profile scoped, not Native execution.
- **XREPO_CONTRACT:** exact Candidate 922 evidence is 140 passed + 4 subtests, 0 failed/skipped; provenance VERIFIED. **XREPO_E2E:** 39/39 passed, 0 failed/skipped; provenance VERIFIED. These prove only node coverage in their own reports, not every similar Native skip.
- Existing evidence is recorded in `docs/AI_AUDITLOG.md` and `docs/privacy/DSGVO-MASTER-ORCHESTRATION-STATUS.md`. Historical artifacts are source-bound; no exact-`adac2c5` rerun is implied.
- Exact node-ID cross-check against the retained Candidate 922 profile reports:
  **39/39** Native-skipped node IDs are PASS in
  `docs/reports/dsgvo-xrepo-e2e-922-final-remediation.json`, and **16/16** are
  PASS in `docs/reports/dsgvo-xrepo-contract-922-final-remediation.json`
  (55 distinct contextual nodes total; reports bind to RIS source
  `41a2ae484c3c8b76f4fc6059f5d96087c12efc09`, not Native source `adac2c5`).
  This is evidence for those exact nodes only in the XRepo profiles; they remain
  skips in Native, and neither aggregate profile is substituted for another.
- The nine `tests.test_generated_module_artifact` IDs have **0 exact node-ID
  overlap** with the retained MAYS_MODULE report. MAYS_MODULE PASS is not proof
  for those RIS-specific nodes. Their evidence remains unproven pending exact
  node execution in the intended profile.
- **LIVE:** eight credential-gated checks were not run. Parser CLI/node and saved-plan fixture absence remain unproven prerequisites, not passes.

## Exact skipped node IDs

Every node and reason below is copied from the JSON `skipped_tests`; profile labels route evidence only. There are 89 unique nodes.

### XREPO_CONTRACT / XREPO_E2E — 48 nodes

- `tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E::test_addition_order_round_trip_and_authorized_read_back` — MO_ORDERS_SRC is required for the consumer
- `tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E::test_agent_order_rejects_identity_spoof_fields` — MO_ORDERS_SRC is required for the consumer
- `tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E::test_agent_order_write_derives_mo_privacy_owner_from_verified_identity` — MO_ORDERS_SRC is required for the consumer
- `tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E::test_ats_order_never_executes_or_emits_order_result` — MO_ORDERS_SRC is required for the consumer
- `tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E::test_foreign_profile_is_rejected_before_persistence` — MO_ORDERS_SRC is required for the consumer
- `tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E::test_internal_agent_order_is_mo_compatible` — MO_ORDERS_SRC is required for the consumer
- `tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E::test_retail_order_is_never_dispatched` — MO_ORDERS_SRC is required for the consumer
- `tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E::test_verified_client_mismatch_fails_closed_before_write` — MO_ORDERS_SRC is required for the consumer
- `tests.test_lambda_bridge_e2e.LambdaBridgeE2E::test_duplicate_result_is_idempotent` — MO_ORDERS_SRC not set
- `tests.test_lambda_bridge_e2e.LambdaBridgeE2E::test_foreign_partner_gets_404` — MO_ORDERS_SRC not set
- `tests.test_lambda_bridge_e2e.LambdaBridgeE2E::test_full_bridge_returns_42_to_the_owner` — MO_ORDERS_SRC not set
- `tests.test_lambda_bridge_e2e.LambdaBridgeE2E::test_no_secret_material_anywhere` — MO_ORDERS_SRC not set
- `tests.test_lambda_bridge_e2e.LambdaBridgeE2E::test_tampered_result_is_rejected_by_the_consumer` — MO_ORDERS_SRC not set
- `tests.test_mo_contract_compat.TransportContractCompatibility::test_orders_dispatch_is_accepted_by_ris` — MO_ORDERS_SRC not set
- `tests.test_mo_contract_compat.TransportContractCompatibility::test_orders_rejects_an_unsupported_ris_version` — MO_ORDERS_SRC not set
- `tests.test_mo_contract_compat.TransportContractCompatibility::test_orders_rejects_unknown_result_field` — MO_ORDERS_SRC not set
- `tests.test_mo_contract_compat.TransportContractCompatibility::test_required_dispatch_fields_are_pinned` — MO_ORDERS_SRC not set
- `tests.test_mo_contract_compat.TransportContractCompatibility::test_required_result_fields_are_pinned` — MO_ORDERS_SRC not set
- `tests.test_mo_contract_compat.TransportContractCompatibility::test_result_direction_is_ris_to_orders` — MO_ORDERS_SRC not set
- `tests.test_mo_contract_compat.TransportContractCompatibility::test_result_message_types_match` — MO_ORDERS_SRC not set
- `tests.test_mo_contract_compat.TransportContractCompatibility::test_ris_result_is_accepted_by_orders` — MO_ORDERS_SRC not set
- `tests.test_mo_contract_compat.TransportContractCompatibility::test_ris_schema_version_is_accepted_by_orders` — MO_ORDERS_SRC not set
- `tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_cancelled_order_is_not_dispatched` — MO_ORDERS_SRC not set
- `tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_consumer_rejects_unsigned_result` — MO_ORDERS_SRC not set
- `tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_duplicate_result_is_idempotent` — MO_ORDERS_SRC not set
- `tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_foreign_owner_cannot_dispatch` — MO_ORDERS_SRC not set
- `tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_full_round_trip_returns_42_to_the_same_order` — MO_ORDERS_SRC not set
- `tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_send_state_is_recorded_and_repeatable` — MO_ORDERS_SRC not set
- `tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_stale_attempt_is_rejected` — MO_ORDERS_SRC not set
- `tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_tampered_fingerprint_blocks_dispatch` — MO_ORDERS_SRC not set
- `tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_work_id_is_stable_across_repeated_dispatch_attempts` — MO_ORDERS_SRC not set
- `tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_wrong_work_id_result_is_rejected` — MO_ORDERS_SRC not set
- `tests.test_partner_e2e_real.PartnerE2E::test_cancelled_order_accepts_no_result` — MO_ORDERS_SRC not set
- `tests.test_partner_e2e_real.PartnerE2E::test_dispatch_envelope_uses_the_bound_work_id` — MO_ORDERS_SRC not set
- `tests.test_partner_e2e_real.PartnerE2E::test_duplicate_result_is_idempotent` — MO_ORDERS_SRC not set
- `tests.test_partner_e2e_real.PartnerE2E::test_foreign_tenant_is_denied` — MO_ORDERS_SRC not set
- `tests.test_partner_e2e_real.PartnerE2E::test_html_contains_no_credentials` — MO_ORDERS_SRC not set
- `tests.test_partner_e2e_real.PartnerE2E::test_missing_dispatch_message_never_reports_success` — MO_ORDERS_SRC not set
- `tests.test_partner_e2e_real.PartnerE2E::test_missing_identity_reference_blocks_dispatch` — MO_ORDERS_SRC not set
- `tests.test_partner_e2e_real.PartnerE2E::test_no_secret_in_transport_or_response` — MO_ORDERS_SRC not set
- `tests.test_partner_e2e_real.PartnerE2E::test_partner_a_gets_42_through_the_real_stack` — MO_ORDERS_SRC not set
- `tests.test_partner_e2e_real.PartnerE2E::test_partner_b_cannot_read_a_foreign_order` — MO_ORDERS_SRC not set
- `tests.test_partner_e2e_real.PartnerE2E::test_repeated_dispatch_does_not_duplicate_the_execution` — MO_ORDERS_SRC not set
- `tests.test_partner_e2e_real.PartnerE2E::test_stale_attempt_is_rejected` — MO_ORDERS_SRC not set
- `tests.test_partner_e2e_real.PartnerE2E::test_tampered_result_signature_is_rejected` — MO_ORDERS_SRC not set
- `tests.test_partner_e2e_real.PartnerE2E::test_unsupported_capability_is_denied` — MO_ORDERS_SRC not set
- `tests.test_partner_e2e_real.PartnerE2E::test_work_item_reaches_the_addition_agent_unchanged` — MO_ORDERS_SRC not set
- `tests.test_partner_e2e_real.PartnerE2E::test_wrong_work_id_is_rejected` — MO_ORDERS_SRC not set

### Optional plan fixture (unproven) — 4 nodes

- `tests.test_analysis_apply_preflight.ApprovedPlanFileTest::test_saved_plan_matches_the_approved_sha_if_present` — saved plan is not present on this host
- `tests.test_analysis_full_canary_preflight.FullCanaryManifestTest::test_saved_plan_matches_if_present` — saved plan not present on this host
- `tests.test_dryrun_handoff.TestRealPlanFixture::test_real_plan_name_is_known_and_arn_is_not` — captured real plan not present in this environment
- `tests.test_dryrun_handoff.TestRealPlanFixture::test_real_plan_yields_a_usable_binding` — captured real plan not present in this environment

### Parser-tool integration (unproven) — 13 nodes

- `tests.test_analysis_canary_matrix.SyntheticCanaryMatrixTest::test_ats_only_uses_the_job_and_profile` — RIS_PARSER_CLI/RIS_PARSER_NODE not configured
- `tests.test_analysis_canary_matrix.SyntheticCanaryMatrixTest::test_bad_input_and_missing_job_ref` — RIS_PARSER_CLI/RIS_PARSER_NODE not configured
- `tests.test_analysis_canary_matrix.SyntheticCanaryMatrixTest::test_comparison_with_structured_cv` — RIS_PARSER_CLI/RIS_PARSER_NODE not configured
- `tests.test_analysis_canary_matrix.SyntheticCanaryMatrixTest::test_consent_and_notice_gates_are_not_bypassed` — RIS_PARSER_CLI/RIS_PARSER_NODE not configured
- `tests.test_analysis_canary_matrix.SyntheticCanaryMatrixTest::test_cross_tenant_cv_is_denied_before_parsing` — RIS_PARSER_CLI/RIS_PARSER_NODE not configured
- `tests.test_analysis_canary_matrix.SyntheticCanaryMatrixTest::test_cv_only_parses_the_synthetic_pdf` — RIS_PARSER_CLI/RIS_PARSER_NODE not configured
- `tests.test_analysis_canary_matrix.SyntheticCanaryMatrixTest::test_cv_pdf_full_pipeline_matches_structured_shape` — RIS_PARSER_CLI/RIS_PARSER_NODE not configured
- `tests.test_analysis_canary_matrix.SyntheticCanaryMatrixTest::test_foreign_partner_is_denied` — RIS_PARSER_CLI/RIS_PARSER_NODE not configured
- `tests.test_analysis_canary_matrix.SyntheticCanaryMatrixTest::test_full_pipeline_and_idempotent_replay` — RIS_PARSER_CLI/RIS_PARSER_NODE not configured
- `tests.test_analysis_canary_matrix.SyntheticCanaryMatrixTest::test_job_only_parses_the_synthetic_ad` — RIS_PARSER_CLI/RIS_PARSER_NODE not configured
- `tests.test_analysis_canary_matrix.SyntheticCanaryMatrixTest::test_missing_entitlement_is_denied` — RIS_PARSER_CLI/RIS_PARSER_NODE not configured
- `tests.test_parser_agents.TestParserCliIntegration::test_real_cli_parses_cv_pdf` — jobsearch parser CLI not available
- `tests.test_parser_agents.TestParserCliIntegration::test_real_cli_parses_job` — jobsearch parser CLI not available

### XREPO_CONTRACT — 7 nodes

- `tests.test_cross_repo_mo_contract.TestMaysOrdersContract::test_adapter_body_is_accepted_by_real_mo_validator` — MO_ORDERS_SRC is required for the real MO validator
- `tests.test_cross_repo_mo_contract.TestMaysOrdersContract::test_documented_divergence_exactly_one_item` — MO_ORDERS_SRC is required for the real MO validator
- `tests.test_cross_repo_mo_contract.TestMaysOrdersContract::test_mo_normalised_description_round_trips_into_ris` — MO_ORDERS_SRC is required for the real MO validator
- `tests.test_cross_repo_mo_contract.TestMaysOrdersContract::test_payload_accepted_by_mo_is_accepted_by_reader` — MO_ORDERS_SRC is required for the real MO validator
- `tests.test_cross_repo_mo_contract.TestMaysOrdersContract::test_payload_rejected_by_mo_is_rejected_by_reader` — MO_ORDERS_SRC is required for the real MO validator
- `tests.test_mo_privacy_owner_contract.TestMaysPrivacyOwnerContract::test_ris_fixture_is_discoverable_and_scoped_by_pinned_mays_service` — Cross-repository Mays source is not in RIS-native scope
- `tests.test_ris_mo_owner_contract::test_ris_assertion_is_accepted_by_mays_verifier_and_request_bound` — run in isolated XRepo contract profile

### MAYS_MODULE — 9 nodes

- `tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_agent_transport_is_wired_and_default_off` — MO_ORDERS_MODULE not set
- `tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_cognito_modes_are_evaluation_safe` — MO_ORDERS_MODULE not set
- `tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_dynamodb_module_carries_the_ownership_index` — MO_ORDERS_MODULE not set
- `tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_every_handler_module_imports_from_the_zip_only` — MO_ORDERS_MODULE not set
- `tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_lambda_handlers_expose_a_callable_handler` — MO_ORDERS_MODULE not set
- `tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_manifest_records_the_exact_source_commit` — MO_ORDERS_MODULE not set
- `tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_ris_transport_outputs_are_exposed_additively` — MO_ORDERS_MODULE not set
- `tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_zip_is_intact_and_has_the_deployment_set` — MO_ORDERS_MODULE not set
- `tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_zip_sha256_matches_the_recorded_artifact` — MO_ORDERS_MODULE not set

### LIVE only (NOT RUN) — 8 nodes

- `tests.test_lambda_packaging.TestLiveContract::test_e_noop_live_hash_matches` — keine mayaws-Credentials
- `tests.test_lambda_packaging.TestLiveContract::test_h_reader_hash_matches` — keine mayaws-Credentials
- `tests.test_observability_foundation.TestObservabilityFoundation::test_alarms_present` — keine AWS-Credentials (Contract-Tests brauchen Live)
- `tests.test_observability_foundation.TestObservabilityFoundation::test_dashboard_exists_with_real_widgets` — keine AWS-Credentials (Contract-Tests brauchen Live)
- `tests.test_observability_foundation.TestObservabilityFoundation::test_log_groups_exist` — keine AWS-Credentials (Contract-Tests brauchen Live)
- `tests.test_observability_foundation.TestObservabilityFoundation::test_project_isolation_no_mo_overlap` — keine AWS-Credentials (Contract-Tests brauchen Live)
- `tests.test_observability_foundation.TestObservabilityFoundation::test_trail_active` — keine AWS-Credentials (Contract-Tests brauchen Live)
- `tests.test_observability_foundation.TestObservabilityFoundation::test_trail_bucket_protected_and_separate` — keine AWS-Credentials (Contract-Tests brauchen Live)

## Unproven coverage and next evidence

- Consumer/dispatch/partner bridge nodes require isolated XRepo execution. Reuse E2E/contract reports only where their exact node IDs occur; do not infer node coverage from aggregate counts.
- Real-MO-validator and transport-compat nodes require `XREPO_CONTRACT` with exact Candidate 922. Never set `MO_ORDERS_SRC` in RIS_NATIVE.
- Generated-module-artifact nodes route to `MAYS_MODULE`; retained report has 0/9 exact node-ID overlap, so all nine are NOT PROVEN. Aggregate 149/149 alone is not per-node proof.
- Parser nodes require the declared parser CLI/node/artifact and exact node execution. Four plan-fixture nodes require the exact captured plans. Neither input was fabricated.
- Eight AWS checks remain LIVE-only / NOT RUN. They require a separately authorized task, verified account/profile/region/workspace/backend/resource baseline, and exact node results.
- Reproduction inventory source: `docs/reports/RIS-NATIVE-HOSTED-47381458342.json`. Intended focused commands: `python scripts/unified_tests.py XREPO_CONTRACT`, `python scripts/unified_tests.py XREPO_E2E`, and `python scripts/unified_tests.py MAYS_MODULE`, with the exact source/provenance and isolated processes required by `AGENTS.md`.
- No broad or shared final QA was run; commander coordinates the exact combined candidate run. No AWS credentials or live operations were used.
