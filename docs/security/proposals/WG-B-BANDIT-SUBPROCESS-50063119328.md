# WG-B Bandit subprocess review proposal ? run 50063119328

- Scope: 61 exact packet IDs ({'B404': 12, 'B603': 26, 'B607': 23}).
- Summary SHA-256: `b3e43d69d0751122e8c821eb350805a27e27dca85377bf458ddf25b93b5fa221`.
- Sorted-ID SHA-256: `f019dd754007adfab053de4737d091009867b531a7184dea7cd2db59ccf24a98`.
- Disposition: all 61 remain OPEN; no suppression, rebaseline, or source correction was justified.
- Focused tests: 74 passed in two runs; no tests edited.
- Per-ID source context, callsite characterization, trust boundary, and source-file hashes: [JSON](WG-B-BANDIT-SUBPROCESS-50063119328.json).

## `installer/build_mays_orders_module.py` (7 IDs)
- Execution: Builder subprocess calls: module_builder uses sys.executable and list argv; git checks use fixed git argv plus user-selected source directory; terraform is resolved with explicit TERRAFORM_EXE only if file, else shutil.which/PATH. No shell=True.
- Input/trust: Inputs are local CLI paths/source checkout; candidate path is checked against registered candidate ID/version, GitHub origin, exact registered commit, artifact SHA and clean status. Builder checkout must match pinned commit and clean status. Project name is validated before builder argv.
- IDs: cbd841732f5e9edf6ac5-7, cbd841732f5e9edf6ac5-8, fbca4b3475f34591169a-2, fbca4b3475f34591169a-3, fbca4b3475f34591169a-4, fbca4b3475f34591169a-5, fbca4b3475f34591169a-6

## `scripts/unified_tests.py` (2 IDs)
- Execution: Test orchestrator uses list argv, shell=False default. Git and pytest/unittest worker process invocations use executable names git / supplied Python interpreter (the parent CLI --ris-python/--mays-python defaults to sys.executable); child worker command runs with job cwd and constructed child env. No shell=True.
- Input/trust: Mays source must match a registered commit and clean Git checkout; module manifest SHA/commit validated. Job args originate from repository-defined profiles/allowlists. Environment strips ambient AWS credentials and cross-repository paths; only deliberate local loopback DynamoDB endpoint survives.
- IDs: 38fc4d91db056f2ed634-4, b5502ff0e509c8087cf7-6

## `scripts/upgrade/acceptance_suite.py` (1 IDs)
- Execution: B404 is the import; actual callsite _run_group builds [sys.executable, -m scripts.unified_test_process, --pytest, fixed test paths] and passes to injected runner, shell=False. Executable is the active Python interpreter, not PATH lookup.
- Input/trust: Test path tuple is the repository-owned GROUPS allowlist; each path is checked as an existing file. Child env removes AWS_*, MO_ORDERS_*, PYTHONPATH and installs empty AWS config/credential files.
- IDs: 878c1552063668a21e04-1

## `scripts/upgrade/local_buildspec_acceptance.py` (3 IDs)
- Execution: Executes ["bash", "-c", command], shell flag is not set (shell=False at subprocess API; Bash explicitly interprets command text). Bash found from PATH; buildspec text is read from repository upgrade/pipeline/*.yml.
- Input/trust: Buildspec commands are repository-controlled YAML, but run() extracts an archive supplied by CLI; env is copied then AWS_* removed and local fake AWS shim prepended. This is local fixture simulation; untrusted/modified buildspec contents would be executable code.
- IDs: 2b7af2da3735629faa11-1, 73569456370861169f75-1, 7f10f31f4c7e0de2d8a7-1

## `scripts/upgrade/package_pipeline_source.py` (7 IDs)
- Execution: Git subprocess calls are fixed list argv (git -C ...), shell=False; git resolved through PATH.
- Input/trust: Repo directories are CLI arguments; RIS HEAD is captured and verified clean, Mays runtime/candidate must equal source constants and clean checkout. Git archive uses captured validated RIS commit; bundles contain committed repo objects.
- IDs: 39930928d99355dc4f59-1, 39930928d99355dc4f59-2, 39930928d99355dc4f59-3, 422b5e7d1b387cabf28f-1, 60b29532bbc777129810-1, 60b29532bbc777129810-2, 60b29532bbc777129810-3

## `scripts/upgrade/preflight.py` (5 IDs)
- Execution: Git revision and status checks use fixed list argv, shell=False; git resolved through PATH.
- Input/trust: Config path and optional source directory are CLI arguments. Config schema, fixed installation identities, full SHA pins, candidate provenance, no-mutation guards and source expected revision are validated; source checkout status must be clean.
- IDs: 1ae87821267de716f5e8-1, 1ae87821267de716f5e8-2, 618db8ea1ea11d6c554c-1, 618db8ea1ea11d6c554c-2, adda67b81ab8186db23a-1

## `tests/test_build_mays_orders_transport_outputs.py` (3 IDs)
- Execution: B404 sites import subprocess; flagged test functions patch subprocess.run and provide CompletedProcess fixtures. The remaining wrapper test calls builder.run with fixed ["git", "status"] and patched subprocess.run; shell=False.
- Input/trust: Temporary source/manifest/artifact fixtures, fake SHA/origin, and patched subprocess. No external checkout/network process is launched.
- IDs: b54c7daacdf5d7d542c4-4, b54c7daacdf5d7d542c4-5, b54c7daacdf5d7d542c4-6

## `tests/test_plan_metadata_consolidation.py` (2 IDs)
- Execution: B404 is the import; one subprocess invocation is [sys.executable, -m installer, --help], shell=False; interpreter is exact active Python executable.
- Input/trust: cwd is repository root and args are fixed; asserts CLI help, no install/apply or AWS action. Plan path tests use temporary fixture files.
- IDs: 5ff229e8706d37a579d7-1, b700bdf44ea817f4ee00-1

## `tests/test_privacy_test_selection.py` (1 IDs)
- Execution: B404 is the import; no subprocess is launched. The subprocess.CompletedProcess is constructed as an in-memory fixture for parser behavior.
- Input/trust: All args are hard-coded pytest selector fixtures passed to validation; this is import-only instrumentation, not an execution sink.
- IDs: fbaeeae641613913f03d-1

## `tests/test_unified_test_orchestrator.py` (22 IDs)
- Execution: B404 is the import; all B603/B607 sites invoke git via list argv with subprocess.run default shell=False. Commands initialize/configure/add/commit temporary Git fixtures, resolve HEAD or use repository-controlled test fixtures; git is PATH-resolved.
- Input/trust: Only temporary directories and test-authored files/values are passed; no production checkout is modified. Calls validate provenance mismatch, short SHA resolution, or locked LIVE behavior; no untrusted user command.
- IDs: 8af12992256c974b60eb-1, 8af12992256c974b60eb-10, 8af12992256c974b60eb-11, 8af12992256c974b60eb-2, 8af12992256c974b60eb-3, 8af12992256c974b60eb-4, 8af12992256c974b60eb-5, 8af12992256c974b60eb-6, 8af12992256c974b60eb-7, 8af12992256c974b60eb-8, 8af12992256c974b60eb-9, a8ccb412225422942ebb-1, a8ccb412225422942ebb-10, a8ccb412225422942ebb-11, a8ccb412225422942ebb-2, a8ccb412225422942ebb-3, a8ccb412225422942ebb-4, a8ccb412225422942ebb-5, a8ccb412225422942ebb-6, a8ccb412225422942ebb-7, a8ccb412225422942ebb-8, a8ccb412225422942ebb-9

## `tests/test_upgrade_acceptance.py` (1 IDs)
- Execution: B404 is the import; run_acceptance receives an injected fake_runner in the test. It records argv and returns a synthetic CompletedProcess; no OS subprocess is executed by this test.
- Input/trust: Temporary JSON/ZIP fixtures and a test-owned runner. Test asserts grouped allowlisted test argv, AWS credential and MO_ORDERS_SRC removal, and evidence output.
- IDs: 0260c75d157ffa94981c-1

## `tests/test_upgrade_buildspec_shell.py` (3 IDs)
- Execution: B404 is import; B603 is explicit [bash, -n] syntax validation and [bash, -c, checked-in buildspec command] execution with API shell=False; bash path comes from shutil.which.
- Input/trust: Checked-in buildspec text is run against temporary source directories and mock AWS executable prepended to PATH; AWS commands are shimmed, test verifies failure/success local fixture behavior.
- IDs: 05ef7b5aadf525e35c24-1, 05ef7b5aadf525e35c24-2, be6ec190139cc470f4eb-1

## `tests/test_upgrade_pipeline_dependency_profile.py` (4 IDs)
- Execution: B404 import; subprocess callsites explicitly invoke bash -c with checked-in buildspec text (shell=False parameter; Bash parses script) and fixed test fixtures. bash is shutil.which; fake Python is placed first on PATH.
- Input/trust: Temporary directories, fixture env values and local fake Python; assertions validate failure status artifacts, disabled plan guard and pipeline buildspec contracts.
- IDs: 58b1e179500355eb8d75-1, 86a623025a3ef7e06163-1, 86a623025a3ef7e06163-2, 86a623025a3ef7e06163-3

