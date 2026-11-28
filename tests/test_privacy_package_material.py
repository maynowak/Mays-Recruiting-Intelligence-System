"""Cross-package synthetic declaration and build/test evidence integrity."""

from agents.ecosystem.local_privacy import load_local_privacy_material


def test_all_agent_package_material_is_current_and_synthetic_only():
    packages = {
        "addition-agent": "math.add",
        "reference-agent": "reference.echo",
        "dummy-a-agent": "dummy-a",
        "dummy-b-agent": "dummy-b",
        "ats-agent": "analyze.job",
        "cv-parser-agent": "parse.cv",
        "job-parser-agent": "parse.job",
        "analysis-agent": "analysis.run",
        "orders-create-agent": "orders.create",
        "orders-status-agent": "orders.status",
        "orders-cancel-agent": "orders.cancel",
    }
    for package, capability in packages.items():
        declaration, evidence, source_sha, artifact_sha = (
            load_local_privacy_material(package, capability))
        assert declaration is not None, package
        assert evidence is not None, package
        assert declaration.synthetic_scope_only is True, package
        assert evidence.tests_passed and not evidence.required_tests_skipped, package
        assert evidence.source_sha == source_sha, package
        assert evidence.artifact_sha256 == artifact_sha, package
