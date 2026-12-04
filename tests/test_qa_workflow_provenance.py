from pathlib import Path

import yaml


def test_native_only_workflow_verifies_registered_candidate_without_importing_it():
    workflow = yaml.safe_load(
        Path(".github/workflows/mays-compatibility-qa.yml").read_text())
    native = workflow["jobs"]["native-only-qa"]
    steps = native["steps"]
    fetch = next(step for step in steps
                 if step["name"] == "Fetch exact registered Candidate 922 for provenance only")
    run = next(step["run"] for step in steps
               if step["name"] == "Run exact-source RIS_NATIVE only")

    assert '["upgrade_candidate"]["commit"]' in fetch["run"]
    assert 'rev-parse HEAD' in fetch["run"]
    assert 'status --porcelain' in fetch["run"]
    assert "--mays-version upgrade_candidate" in run
    assert '--mays-source "$RUNNER_TEMP/mays-candidate"' in run
    assert native["env"]["MO_ORDERS_SRC"] == ""
    assert "UPGRADE_GATE" not in "\n".join(step.get("run", "") for step in steps)
