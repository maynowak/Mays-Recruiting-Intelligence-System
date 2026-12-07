"""Static check that each B03 CodePipeline routine has a buildspec/artifact edge."""

from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PIPELINE = ROOT / "upgrade" / "pipeline"


def test_each_codebuild_routine_has_a_terraform_project_and_buildspec():
    main = (PIPELINE / "main.tf").read_text(encoding="utf-8")
    routine_map = {
        "candidate": "candidate",
        "build": "build",
        "validate": "validate",
        "plan": "plan",
        "apply": "apply",
        "verify": "verify",
        "restore_plan": "restore",
        "restore_apply": "restore-apply",
    }
    for key, buildspec in routine_map.items():
        assert re.search(
            rf'^\s*{key}\s+=\s+"upgrade/pipeline/buildspec-{buildspec}\.yml"$',
            main, re.MULTILINE,
        )
        assert f'aws_codebuild_project.upgrade["{key}"]' in main
        assert (PIPELINE / f"buildspec-{buildspec}.yml").is_file()


def test_pipeline_artifacts_form_a_contiguous_build_to_restore_chain():
    main = (PIPELINE / "main.tf").read_text(encoding="utf-8")
    edges = (
        ('output_artifacts = ["candidate_evidence"]', 'input_artifacts  = ["source", "candidate_evidence"]'),
        ('output_artifacts = ["deployment_package"]', 'input_artifacts  = ["deployment_package"]'),
        ('output_artifacts = ["validated_package"]', 'input_artifacts  = ["validated_package"]'),
        ('output_artifacts = ["saved_plan"]', 'input_artifacts  = ["saved_plan"]'),
        ('output_artifacts = ["apply_evidence"]', 'input_artifacts  = ["apply_evidence"]'),
        ('output_artifacts = ["restore_handoff"]', None),
    )
    for output, next_input in edges:
        assert output in main
        if next_input:
            assert next_input in main

    expected_artifact_files = {
        "candidate": ("candidate-evidence.json", "mays-originals.json", "module-build.json", "xrepo-contract.json", "xrepo-e2e.json"),
        "build": ("deployment-package.zip", "build-handoff.json"),
        "validate": ("validated-package.zip", "build-handoff.json"),
        "plan": ("deployment-package.zip", "ris-dev2-plan.tfplan", "plan-manifest.json", "plan-summary.json"),
        "apply": ("deployment-package.zip", "ris-dev2-plan.tfplan", "plan-manifest.json", "apply-metadata.json"),
        "verify": ("restore-handoff.json", "apply-metadata.json"),
        "restore_plan": ("restore-plan.json",),
        "restore_apply": ("restore-handoff.json", "restore-result.json"),
    }
    buildspec_files = {"restore_plan": "restore", "restore_apply": "restore-apply"}
    for buildspec, expected_files in expected_artifact_files.items():
        filename = buildspec_files.get(buildspec, buildspec)
        text = (PIPELINE / f"buildspec-{filename}.yml").read_text(encoding="utf-8")
        assert "artifacts:" in text
        assert "files:" in text
        for name in expected_files:
            assert f"- {name}" in text

    plan = (PIPELINE / "buildspec-plan.yml").read_text(encoding="utf-8")
    assert "mapfile -t target_vars" in plan
    assert '"${target_vars[@]}" plan' in plan
    assert "runtime_preflight.py" in plan

    main = (PIPELINE / "main.tf").read_text(encoding="utf-8")
    restore = (PIPELINE / "buildspec-restore.yml").read_text(encoding="utf-8")
    restore_script = (ROOT / "scripts" / "upgrade" / "restore.py").read_text(encoding="utf-8")
    assert 'for_each = var.enable_restore_stage ? [1] : []' in main
    assert 'name = "RestoreApproval"' in main
    assert 'name = "RestorePreflight"' in main
    assert 'name = "RestoreIdentity"' in main
    assert 'input_artifacts  = ["source", "restore_handoff", "restore_plan"]' in main
    assert 'output_artifacts = ["restore_result"]' in main
    assert '"restore_owner_approval_id"' in restore_script
    assert 'cognito-idp", "describe-user-pool"' in restore
    restore_apply = (PIPELINE / "buildspec-restore-apply.yml").read_text(encoding="utf-8")
    assert "--apply --approval-ref" in restore_apply
    assert "restore plan changed after approval" in restore_apply
