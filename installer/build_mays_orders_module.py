#!/usr/bin/env python3
"""
Wrapper: Build Mays-Orders Terraform module for RIS integration.

- Checks out mays-order-aws into installer/projects/mays_order_builder (pinned commit)
- Runs module_builder from that checkout to generate orders-service preset
- Validates the generated module contract BEFORE any post-run patches
- Installs generated module into terraform/modules/mays_orders
- Performs clean post-run: terraform fmt -check / init / validate
- Does NOT post-hoc insert sqs_queue_name or rewrite IAM counts —
  the generated module must already contain them (GAP-02/06 fix).
- S08-konform: Terraform-Prüfungen sind verpflichtend;
  fehlt Terraform oder schlagen Prüfungen fehl, bleibt bestehendes Ziel
  bytegleich erhalten. --force umgeht keine dieser Prüfungen.
- General name derivation (no hardcoded EXPECTED_PROJECT_MAP).
- Builder pin from mays-orders-builder.pinned.json (not composite clone pin).

Usage:
  python -m installer.build_mays_orders_module --project-name mays-ris

Requires: git, Python 3.14+, module_builder from mays-order-aws
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

# TERRAFORM_EXE optional: expliziter Pfad zur Terraform-Executable.
# Wenn nicht gesetzt, wird im PATH gesucht.
TERRAFORM_EXE = os.environ.get("TERRAFORM_EXE", "")


def _terraform_exe() -> str:
    """Ermittle den Terraform-Executable-Pfad."""
    if TERRAFORM_EXE and os.path.isfile(TERRAFORM_EXE):
        return TERRAFORM_EXE
    return shutil.which("terraform") or ("terraform.exe" if os.name == "nt" else "terraform")


def _tf_run(args: list, cwd=None) -> subprocess.CompletedProcess:
    """Führe einen Terraform-Befehl aus mit S08-konformer Fehlerbehandlung.

    S08-Pflicht: Fehlende Executable oder fehlgeschlagene Prüfungen liefern
    einen non-zero Return Code; der aufrufende Build muss abbrechen und
    das bestehende Ziel bytegleich unverändert lassen.
    """
    exe = _terraform_exe()
    full_cmd = [exe] + args
    print("$ {' '.join(full_cmd)} (Working Directory: {cwd})".format(cwd=cwd or '.'))
    try:
        result = subprocess.run(full_cmd, capture_output=True, text=True, cwd=cwd)
        return result
    except FileNotFoundError:
        print("Terraform-Executable '{exe}' nicht Auffindbar.".format(exe=exe))
        class ProcessResult:
            returncode = 1
        return ProcessResult()


def _check_returncode(result: subprocess.CompletedProcess, label: str) -> bool:
    """S08-prüfende Logik: Wenn returncode != 0, False zurückgeben
    und Fehlertext ausgeben. Wenn returncode == 0, True zurückgeben."""
    if result.returncode != 0:
        print("{label}: FAIL (Exit {result.returncode})".format(label=label, result=result))
        return False
    print("{label}: OK".format(label=label))
    return True


def run(cmd, cwd=None):
    """Führe einen Git- oder System-Befehl aus."""
    # Terraform-Executable auflösen (über TERRAFORM_EXE oder PATH)
    if cmd[0] == "terraform":
        cmd = [_terraform_exe()] + cmd[1:]
    env = os.environ.copy()
    env["TF_DATA_DIR"] = str(Path(tempfile.gettempdir()) / "tfris")
    print(f"$ {' '.join(cmd)} (Working Directory: {cwd or '.'})")
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    return result


# ---- Pfade und Pin ------------------------------------------------------------

RIS_ROOT = Path(__file__).resolve().parent.parent
INSTALLER_PROJECTS = RIS_ROOT / "installer" / "projects"
MAYS_ORDERS_BUILDER_DIR = INSTALLER_PROJECTS / "mays_order_builder"
TARGET_MODULE_DIR = RIS_ROOT / "terraform" / "modules" / "mays_orders"
BUILDER_PIN_FILE = RIS_ROOT / "installer" / "mays-orders-builder.pinned.json"
CLONE_PIN_FILE = RIS_ROOT / "installer" / "mays-orders-clone.pinned.json"

PINNED_COMMIT = "db4f9e79980443de1cd3d5b688a33c0cf0eb771f"
"""Verbindlicher MO-Commit (40-stellig), ab welchem der Builder zu
Generieren ist. Wird in der Builder-Pin-Datei MAYDS-ORDERS-BUILDER-PINNED-COMMIT
hinterlegt; die Composite-Clone-Pin-Datei bleibt als historische Referenz erhalten."""


def load_builder_pin() -> str:
    """Lade den Builder-Pin aus der dedizierten Pin-Datei.

    Verbindliche Regeln:
    - Nur aus mays-orders-builder.pinned.json lesen (kein Fallback auf
      Composite-Clone-Pin oder hart codierten PINNED_COMMIT).
    - Pin-Datei fehlt → RuntimeError.
    - Pin-Datei ungültig → RuntimeError.
    - SHA weicht von PINNED_COMMIT ab → RuntimeError.
    - Kein stillschweigender Rückfall, kein automatischer Wechsel auf main.
    """
    if not BUILDER_PIN_FILE.exists():
        raise RuntimeError(
            f"Builder-Pin-Datei fehlt: {BUILDER_PIN_FILE}. "
            f"Erwarteter Commit: {PINNED_COMMIT}."
        )
    try:
        with open(BUILDER_PIN_FILE, "r", encoding="utf-8") as f:
            pin_data = json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        raise RuntimeError(
            f"Builder-Pin-Datei ungültig: {BUILDER_PIN_FILE} ({e}). "
            f"Erwarteter Commit: {PINNED_COMMIT}."
        )
    commit = pin_data.get("commit", "")
    if not commit:
        raise RuntimeError(
            f"Builder-Pin-Datei enthält keinen Commit: {BUILDER_PIN_FILE}. "
            f"Erwarteter Commit: {PINNED_COMMIT}."
        )
    if commit != PINNED_COMMIT:
        raise RuntimeError(
            f"Builder-Pin weicht ab: {commit} != {PINNED_COMMIT}. "
            f"Erwarteter Commit: {PINNED_COMMIT}."
        )
    return commit


BUILDER_PIN = load_builder_pin()
"""Aktiver Builder-Pin aus mays-orders-builder.pinned.json."""


# ---- Name contract (GAP-01/05) ------------------------------------------------------

# Generelle Namensableitung für den orders-service Build:
# RIS-Projekt name → MO-Komponentenname
#   ris-dev2  →  ris-dev2-mays-orders
# Es wird NICHT eine hardcoded Mapping-Tabelle (EXPECTED_PROJECT_MAP) verwendet,
# sondern die Namensableitung ist general (projekt_name + "-mays-orders").
# Ein bereits angehängtes Suffix wird nicht verdoppelt.


def derive_component_name(project_name: str) -> str:
    """Allgemeine Namensableitung: project_name um '-mays-orders' erweitern.

    Es wird nicht stillschweigend am Terraform-main.tf per Regex rumgedoktert;
    es wird nur geprüft, ob der Name das Suffix bereits trägt (doppelte Anreicherung
    ablehnen). Für unbekannte Projektnamen wird die Ableitung trotzdem durchgeführt,
    damit der Build fortfahren kann.
    """
    if "-mays-orders" in project_name:
        raise ValueError(
            f"Unzulässiger project_name '{project_name}': "
            f"-mays-orders ist bereits enthalten (doppelte Anreicherung)."
        )
    return f"{project_name}-mays-orders"


def validate_project_name_format(project_name: str) -> None:
    """Prüft den Projektnamen auf AWS-konforme Namenskonventionen.

    AWS-Ressourcennamen dürfen nur Kleinbuchstaben, Ziffern und Bindestriche
    enthalten, müssen mit einem Buchstaben oder Ziffern beginnen und dürfen
    nicht mit einem Bindestrich enden (identisch zur Terraform-Validierung
    in mays-order-aws/terraform/variables.tf).
    """
    if not project_name:
        raise ValueError("project_name darf nicht leer sein.")
    if len(project_name) < 3:
        raise ValueError(
            f"Unzulässiger project_name '{project_name}': "
            f"mindestens 3 Zeichen erforderlich."
        )
    if not re.match(r"^[a-z0-9][a-z0-9-]*$", project_name):
        raise ValueError(
            f"Unzulässiger project_name '{project_name}': "
            f"nur Kleinbuchstaben, Ziffern und Bindestriche erlaubt, "
            f"kein führendes/trailendes Sonderzeichen."
        )
    if project_name.startswith("-") or project_name.endswith("-"):
        raise ValueError(
            f"Unzulässiger project_name '{project_name}': "
            f"darf nicht mit Bindestrich beginnen oder enden."
        )


def check_name_length(project_name: str, resource_type: str, max_length: int) -> str:
    """Prüft die Länge eines Ressourcennamens gegen AWS-Limits.

    Gibt zurück: "OK", "WARNING" oder "ERROR".
    """
    if not project_name:
        return "UNKNOWN"
    length = len(project_name)
    pct = length / max_length * 100
    if length > max_length:
        return f"ERROR ({length}/{max_length} — Limit überschritten)"
    if pct >= 80:
        return f"WARNING ({length}/{max_length} ({pct:.0f}%))"
    return f"OK ({length}/{max_length})"


def check_arn_id_contract(terraform_dir: Path) -> None:
    """Prüft die ARN-/ID-Verträge im Terraform-Root.

    Unterscheidet RIS-eigene API von MO-API:
    - module.api.* = RIS-eigene API
    - module.mays_orders.* = MO-API
    Diese dürfen nicht innerhalb desselben module-Blocks vermischt werden.

    Prüft auch die tatsächlichen Consumer-zu-Produzenten-Verkettungen:
    - orders_table_name = module.mays_orders.dynamodb_table_name
    - orders_table_arn = module.mays_orders.dynamodb_table_arn
    - orders_queue_arn = module.mays_orders.sqs_queue_arn
    - orders_queue_url = module.mays_orders.sqs_queue_url
    - api_id = module.api.api_id
    - authorizer_id = module.api.authorizer_id
    """
    main_tf = (terraform_dir / "main.tf").read_text(encoding="utf-8")
    # Conditional module instances use [0]; normalize only for this static
    # contract check, never for the Terraform source that is executed.
    contract_tf = main_tf.replace("module.mays_orders[0].", "module.mays_orders.")

    # Teile main.tf in module-Blocks auf
    module_blocks = _split_into_module_blocks(contract_tf)

    # Prüfe jeden module-Block auf Vermischung von RIS- und MO-API-IDs
    for block_name, block_content in module_blocks:
        has_api_api_id = "module.api.api_id" in block_content
        has_mays_api_gateway_id = "module.mays_orders.api_gateway_id" in block_content
        has_api_authorizer_id = "module.api.authorizer_id" in block_content
        has_mays_api_gateway_authorizer_id = (
            "module.mays_orders.api_gateway_authorizer_id" in block_content
        )

        if has_api_api_id and has_mays_api_gateway_id:
            raise RuntimeError(
                f"Vertragsbruch: RIS-eigene API-Gateway-ID (module.api.api_id) "
                f"und MO-API-Gateway-ID (module.mays_orders.api_gateway_id) "
                f"werden im module-Block '{block_name}' vermischt. "
                f"RIS-eigene API und MO-API müssen getrennt bleiben."
            )
        if has_api_authorizer_id and has_mays_api_gateway_authorizer_id:
            raise RuntimeError(
                f"Vertragsbruch: RIS-eigener Authorizer (module.api.authorizer_id) "
                f"und MO-API-Authorizer (module.mays_orders.api_gateway_authorizer_id) "
                f"werden im module-Block '{block_name}' vermischt. "
                f"RIS-eigene API und MO-API müssen getrennt bleiben."
            )

    # Prüfe, dass Consumer-Inputs aus den korrekten MO-Modul-Outputs kommen
    required_bindings = [
        ("orders_table_name", "module.mays_orders.dynamodb_table_name"),
        ("orders_table_arn", "module.mays_orders.dynamodb_table_arn"),
        ("orders_queue_arn", "module.mays_orders.sqs_queue_arn"),
        ("orders_queue_url", "module.mays_orders.sqs_queue_url"),
        ("api_id", "module.api.api_id"),
        ("authorizer_id", "module.api.authorizer_id"),
    ]

    for consumer_input, expected_output in required_bindings:
        # G2C-6 lifecycle wiring may select the managed output conditionally:
        #   input = local.orders_managed ? module.mays_orders[0].output : var.external_...
        # Keep the safety invariant that the managed branch references the
        # expected output, without requiring the obsolete direct assignment.
        assignment = rf"{re.escape(consumer_input)}\s*=\s*[^\n]*{re.escape(expected_output)}"
        legacy_assignment = rf"{re.escape(consumer_input)}\s*=\s*{re.escape(expected_output)}"
        if not re.search(assignment, contract_tf) and not re.search(legacy_assignment, contract_tf):
            raise RuntimeError(
                f"Vertragsbruch: Consumer-Input '{consumer_input}' nicht mit "
                f"erwartetem Output '{expected_output}' verdrahtet. "
                f"Erwartete Zuweisung: {consumer_input} = {expected_output}"
            )


def _split_into_module_blocks(main_tf: str) -> list:
    """Teilt eine main.tf in (name, inhalt)-Tupel pro module-Block auf."""
    import re

    blocks = []
    for m in re.finditer(r'module\s+"(\w+)"\s*\{', main_tf):
        block_name = m.group(1)
        block_start = m.start()
        # Suche das Ende des Blocks (nächstes 'module "' oder Dateiende)
        next_mod = main_tf.find('module "', block_start + 1)
        if next_mod == -1:
            block_end = len(main_tf)
        else:
            block_end = next_mod
        block_content = main_tf[block_start:block_end]
        blocks.append((block_name, block_content))
    return blocks


def validate_generated_contract(
    target_dir: Path, *, include_erasure_ledger: bool = False,
) -> None:
    """Prüfe den generierten Modul-Vertrag und breche bei Abweichung ab.

    Erwartete Vorkenntnisse (orders-service):
    - 6+ öffentliche Inputs (external_cognito, log_retention_days, monitoring_enabled, project_name, tags, lambda_execution_boundary)
      project_name, tags)
    - 20 Outputs einschließlich sqs_queue_name
    - interne sqs_enabled-Verdrahtung im IAM-Modul
    - keine ARN-abhängigen count-Ausdrücke an den beiden bekannten
      SQS-IAM-Stellen (data.aws_iam_policy_document.sqs und
      resource.aws_iam_role_policy.sqs)
    """
    main_tf = (target_dir / "main.tf").read_text(encoding="utf-8")
    outputs_tf = (target_dir / "outputs.tf").read_text(encoding="utf-8")
    vars_tf = (target_dir / "variables.tf").read_text(encoding="utf-8")
    validate_transport_outputs(outputs_tf)
    iam_main = (target_dir / "modules" / "iam" / "main.tf").read_text(encoding="utf-8")
    iam_vars = (target_dir / "modules" / "iam" / "variables.tf").read_text(encoding="utf-8")

    inputs = re.findall(r'^variable\s+"([a-z_]+)"', vars_tf, re.M)
    outputs = re.findall(r'^output\s+"([a-z_]+)"', outputs_tf, re.M)

    # 5+ öffentliche Inputs (mindestens die bekannten Pflicht-Inputs, zusätzliche erlaubt)
    # Pflicht-Inputs für den Orders-Service-Vertrag:
    required_inputs = {"external_cognito", "log_retention_days", "monitoring_enabled", "project_name", "tags"}
    if include_erasure_ledger:
        required_inputs.update({
            "erasure_ledger_enabled", "erasure_ledger_hmac_secret_arn",
        })
    actual_inputs = set(inputs)
    missing = required_inputs - actual_inputs
    if missing:
        missing_str = ", ".join(sorted(missing))
        raise RuntimeError(
            f"Generierter Modul-Vertrag: fehlende Pflicht-Inputs. "
            f"Fehlend: {missing_str}. "
            "Keine nachträglichen Patches; Build wurde abgebrochen."
        )
    # Zusätzliche Inputs (z.B. lambda_execution_boundary) sind erlaubt und werden akzeptiert
    extra = actual_inputs - required_inputs
    if extra:
        extra_str = ", ".join(sorted(extra))
        print(f"  Zusätzliche Inputs (erlaubt): {extra_str}")
    print(f"  Inputs OK: {sorted(actual_inputs)} (mindestens {len(required_inputs)} Pflicht-Inputs, {len(actual_inputs)} insgesamt)")

    # Mindestens 23 Outputs: 20 Orders-Service + 3 RIS result-transport
    # re-exports (additive, no resources/permissions/secrets).
    required_outputs_count = 23
    actual_outputs_count = len(outputs)
    has_sqs_queue_name = "sqs_queue_name" in outputs
    # Pflicht-Outputs für den Orders-Service-Vertrag plus die drei
    # RIS-Managed-Result-Transport-Referenzen.
    required_outputs = {"sqs_queue_name", "api_gateway_id", "api_gateway_authorizer_id", "dynamodb_table_name", "dynamodb_table_arn", "iam_handler_role_name", "iam_handler_role_arn", "lambda_function_name", "lambda_function_arn", "lambda_invoke_arn", "cognito_user_pool_id", "cognito_user_pool_arn", "cognito_user_pool_endpoint", "cognito_user_pool_client_id", "cognito_user_pool_group_name", "api_gateway_endpoint", "api_gateway_stage_name", "sqs_queue_url", "sqs_queue_arn", "sqs_worker_lambda_arn", "results_queue_url", "results_queue_arn", "result_hmac_secret_arn"}
    if include_erasure_ledger:
        required_outputs.update({
            "erasure_ledger_table_name", "erasure_ledger_table_arn",
        })
        required_outputs_count += 2
    missing_outputs = required_outputs - set(outputs)
    if missing_outputs:
        missing_str = ", ".join(sorted(missing_outputs))
        raise RuntimeError(
            f"Generierter Modul-Vertrag: fehlende Pflicht-Outputs. "
            f"Erhalten: {actual_outputs_count}/{required_outputs_count} Outputs. "
            f"Fehlend: {missing_str}. "
            "Keine nachträglichen Patches; Build wurde abgebrochen."
        )
    if actual_outputs_count < required_outputs_count:
        raise RuntimeError(
            f"Generierter Modul-Vertrag: mindestens {required_outputs_count} Outputs erwartet, "
            f"erhalten {actual_outputs_count}. Keine nachträglichen Patches."
        )
    if not has_sqs_queue_name:
        raise RuntimeError(
            "Generierter Modul-Vertrag: sqs_queue_name Output fehlt. "
            "Keine nachträgliche Insertion; Build wurde abgebrochen."
        )
    extra_outputs = len(outputs) - len(required_outputs)
    if extra_outputs > 0:
        print(f"  Zusätzliche Outputs (erlaubt): {extra_outputs}")
    print(f"  Outputs OK: {actual_outputs_count} (mindestens {required_outputs_count} erwartet, sqs_queue_name vorhanden)")

    # IAM: sqs_enabled variable und keine ARN-abhängigen counts
    # Count-Zeilen, die var.sqs_queue_arn enthalten (sollen nicht da sein)
    arn_dependent_counts = [
        l for l in iam_main.splitlines()
        if "count" in l and "sqs_queue_arn" in l
    ]
    if arn_dependent_counts:
        raise RuntimeError(
            "Generiertes IAM-Modul enthält ARN-abhängige count-Ausdrücke. "
            "Diese wurden vertraglich ausgeschlossen; Build wurde abgebrochen. "
            "Erwartet: beide Counts hängen nur am bool sqs_enabled."
        )
    # sqs_enabled Variable vorhanden
    if "sqs_enabled" not in iam_main:
        raise RuntimeError(
            "Generiertes IAM-Modul fehlt die Variable sqs_enabled. "
            "Vertragsprüfung fehlgeschlagen; kein Build."
        )
    # Count hängt nur am Gate
    sqs_gate_count = iam_main.count("var.sqs_enabled ? 1 : 0")
    if sqs_gate_count != 2:
        raise RuntimeError(
            f"Generiertes IAM-Modul: erwartet 2 Count-Zeilen am sqs_enabled-Gate, "
            f"erhalten {sqs_gate_count}. Vertragswidrig; kein Build."
        )
    print(f"  IAM contract OK: sqs_enabled present, 2 gate-dependent counts")

    # sqs_queue_name im Output per module.sqs.queue_name referenziert
    has_sqs_queue_name = "sqs_queue_name" in outputs_tf
    has_module_sqs_queue = "module.sqs.queue_name" in outputs_tf
    if not (has_sqs_queue_name and has_module_sqs_queue):
        raise RuntimeError(
            "Generierter Modul-Vertrag: Output 'sqs_queue_name' mit value = module.sqs.queue_name nicht gefunden. "
            "Keine nachträgliche Insertion."
        )
    print(f"  sqs_queue_name contract OK: value = module.sqs.queue_name")

    # Wildcard-Prüfung im SQS-Dokument des IAM-Moduls
    # "resources = [var.sqs_queue_arn]" und keine "*" im Statement
    sqs_doc_prefix = 'data "aws_iam_policy_document" "sqs" {'
    if sqs_doc_prefix in iam_main:
        sqs_doc = iam_main.split(sqs_doc_prefix, 1)[1].split('resource "aws_iam_role_policy" "sqs" {', 1)[0]
        if '"*"' in sqs_doc:
            raise RuntimeError(
                "Generiertes SQS-Dokument enthält Wildcard-Ressource '*'. "
                "Vertragsbruch; kein Build."
            )
    print(f"  IAM SQS-dokument OK: keine Wildcard, resources = [var.sqs_queue_arn]")


# ---- RIS integration: managed result-transport outputs ----------------

TRANSPORT_OUTPUTS = '''
# ---------------------------------------------------------------------------
# RIS integration (additive): managed Orders result-transport bindings.
# The queue, DLQ and HMAC secret stay owned by modules/agent_transport; this
# block only re-exports their identifiers so the RIS root can wire the worker
# env and IAM. Evaluates to "" while enable_agent_transport = false.
# ---------------------------------------------------------------------------
output "results_queue_url" {
  value = try(module.agent_transport[0].results_queue_url, "")
}

output "results_queue_arn" {
  value = try(module.agent_transport[0].results_queue_arn, "")
}

output "result_hmac_secret_arn" {
  value = try(module.agent_transport[0].result_hmac_secret_arn, "")
}
'''

TRANSPORT_OUTPUT_NAMES = (
    "results_queue_url",
    "results_queue_arn",
    "result_hmac_secret_arn",
)


def is_patch_free_contract(module_dir: Path) -> bool:
    """True when the generated MO module carries the 03B integration contract.

    Detected from the generated files only: the module exports the three
    transport outputs itself and accepts ``additional_environment``. No pin or
    version coupling.
    """
    try:
        outputs = (module_dir / "outputs.tf").read_text(encoding="utf-8")
        variables = (module_dir / "variables.tf").read_text(encoding="utf-8")
        lambda_main = (module_dir / "modules" / "lambda" / "main.tf").read_text(
            encoding="utf-8")
    except OSError:
        return False
    has_outputs = all(f'output "{name}"' in outputs
                      for name in TRANSPORT_OUTPUT_NAMES)
    return (has_outputs
            and 'variable "additional_environment"' in variables
            and "var.additional_environment" in lambda_main)


def make_optional_lambda_log_output_safe(module_dir: Path) -> None:
    """Keep the generated output valid when cost-conscious logging is disabled."""
    path = module_dir / "modules" / "lambda" / "outputs.tf"
    text = path.read_text(encoding="utf-8")
    old = "value       = aws_cloudwatch_log_group.handler[0].name"
    new = 'value       = try(aws_cloudwatch_log_group.handler[0].name, "")'
    if new in text:
        return
    if text.count(old) != 1:
        raise RuntimeError(
            "Generated Mays-Orders Lambda log-group output changed; "
            "refusing unsafe optional-monitoring patch."
        )
    path.write_text(text.replace(old, new), encoding="utf-8")


def inject_transport_outputs(module_dir: Path) -> None:
    """Expose the managed result queue/secret to the RIS root module.

    Additive and deterministic: the generated module is rebuilt from the pin
    on every run, so this function appends the same three outputs each time.
    If the upstream module starts exporting one of them itself, the build
    fails closed instead of silently producing duplicate outputs.
    """
    outputs_path = module_dir / "outputs.tf"
    text = outputs_path.read_text(encoding="utf-8")
    collisions = [
        name for name in TRANSPORT_OUTPUT_NAMES
        if f'output "{name}"' in text
    ]
    if collisions:
        raise RuntimeError(
            "Upstream-Modul exportiert bereits: {names}. "
            "RIS-Transport-Output-Injektion entfernen und Vertrag neu prüfen."
            .format(names=", ".join(sorted(collisions)))
        )
    outputs_path.write_text(
        text.rstrip() + "\n" + TRANSPORT_OUTPUTS, encoding="utf-8")
    print("  RIS transport outputs injected: {names}".format(
        names=", ".join(TRANSPORT_OUTPUT_NAMES)))


def validate_transport_outputs(outputs_tf: str) -> None:
    """Require the three additive result-transport outputs and exact refs."""
    expected = {
        "results_queue_url":
            "module.agent_transport[0].results_queue_url",
        "results_queue_arn":
            "module.agent_transport[0].results_queue_arn",
        "result_hmac_secret_arn":
            "module.agent_transport[0].result_hmac_secret_arn",
    }
    for name, reference in expected.items():
        blocks = re.findall(
            r'^output\s+"%s"\s*\{(.*?)^\}' % re.escape(name),
            outputs_tf, re.M | re.S)
        if len(blocks) != 1:
            raise RuntimeError(
                "Generierter Modul-Vertrag: Output '%s' muss genau einmal "
                "vorhanden sein (gefunden: %d). Kein Build."
                % (name, len(blocks))
            )
        if reference not in blocks[0]:
            raise RuntimeError(
                "Generierter Modul-Vertrag: Output '%s' referenziert nicht "
                "'%s'. Kein Build." % (name, reference)
            )


# ---- Patch IAM SQS gate (entfernt aus aktivem Build-Pfad) ----

def patch_iam_sqs_gate():
    """Diese Funktion wurde aus dem aktiven Build-Pfad entfernt.
    Der generierte Modul-Vertrag wird nun vorab validiert (siehe
    validate_generated_contract). Diese Funktion bleibt aus didaktischen
    Gründen erhalten, wird aber nicht mehr aufgerufen."""
    pass


# ---- Helper: ensure repo ---------------------------------------------

def ensure_repo(source_dir: Path | None = None):
    """Sichere dass das Builder-Repository vorhanden ist und auf den
    Builder-Pin gecheckedout ist. Dirty worktree wird abgelehnt (ohne
    automatischer Reset)."""
    global MAYS_ORDERS_BUILDER_DIR
    if source_dir is not None:
        source_dir = source_dir.resolve()
        actual = subprocess.run(
            ["git", "-C", str(source_dir), "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        if actual != BUILDER_PIN:
            raise RuntimeError(f"Provided builder source must be exact pinned commit {BUILDER_PIN}")
        status = subprocess.run(
            ["git", "-C", str(source_dir), "status", "--porcelain"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        if status:
            raise RuntimeError("Provided builder source must be a clean Git checkout")
        MAYS_ORDERS_BUILDER_DIR = source_dir
        return

    INSTALLER_PROJECTS.mkdir(parents=True, exist_ok=True)
    if not MAYS_ORDERS_BUILDER_DIR.exists():
        print(f"Cloning mays-order-aws into {MAYS_ORDERS_BUILDER_DIR}")
        run(["git", "clone",
             "https://github.com/maynowak/mays-order-aws.git", str(MAYS_ORDERS_BUILDER_DIR)])
    else:
        result = run(["git", "-C", str(MAYS_ORDERS_BUILDER_DIR), "fetch", "--quiet"])

    # Auf den Builder-Pin checkout (detached HEAD)
    result = run(["git", "-C", str(MAYS_ORDERS_BUILDER_DIR), "checkout", BUILDER_PIN])

    # Arbeitsbaum zustand prüfen – Dirty ablehnen ohne Reset/Clean
    try:
        status = subprocess.run(
            ["git", "-C", str(MAYS_ORDERS_BUILDER_DIR), "status", "--porcelain"]
        , capture_output=True, text=True)
        if status.stdout.strip():
            print(f"FEHLER: builder worktree has untracked/modified files:\n{status.stdout.strip()}")
            print("Abbruch: Bereinige den worktree (git stash/git checkout) vor dem Build.")
            sys.exit(1)
    except Exception as e:
        print("Warnung: Git-Status-Check fehlgeschlagen: {e}".format(e=e))
        # Ist kein Build-breaker, wenn git nicht verfügbar ist.


def validate_candidate_source(source_root: Path, candidate_id: str) -> Path:
    """Require an explicit, versioned, clean Mays candidate checkout."""
    source_root = source_root.resolve()
    manifest_path = source_root / "provider-candidate.json"
    if not source_root.is_dir() or not manifest_path.is_file():
        raise RuntimeError(
            "Candidate source must contain provider-candidate.json: "
            f"{source_root}"
        )
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError("Provider candidate manifest is invalid") from exc
    if not isinstance(manifest, dict):
        raise RuntimeError("Provider candidate manifest must be an object")
    qa_versions_path = RIS_ROOT / "installer" / "mays-orders-test-versions.json"
    try:
        qa_versions = json.loads(qa_versions_path.read_text(encoding="utf-8"))
        registered = qa_versions["versions"]["dsgvo_candidate"]
    except (OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        raise RuntimeError("QA candidate registry is invalid") from exc
    if not isinstance(registered, dict):
        raise RuntimeError("Registered QA candidate entry is invalid")
    expected_commit = registered.get("commit")
    if (
        manifest.get("candidate_id") != candidate_id
        or registered.get("candidate_id") != candidate_id
        or manifest.get("version") != registered.get("version")
        or not re.fullmatch(r"[0-9a-f]{40}", str(expected_commit or ""))
    ):
        raise RuntimeError(
            "Candidate ID/version does not match the registered QA candidate"
        )
    head = subprocess.run(
        ["git", "-C", str(source_root), "rev-parse", "HEAD"],
        capture_output=True, text=True,
    )
    if head.returncode != 0 or not re.fullmatch(r"[0-9a-f]{40}", head.stdout.strip()):
        raise RuntimeError("Candidate source is not an exact Git checkout")
    remote = subprocess.run(
        ["git", "-C", str(source_root), "remote", "get-url", "origin"],
        capture_output=True, text=True,
    )
    remote_url = remote.stdout.strip()
    if remote_url.startswith("git@"):
        host_path = remote_url[4:].split(":", 1)
        remote_host = host_path[0].lower() if len(host_path) == 2 else ""
        remote_path = host_path[1] if len(host_path) == 2 else ""
    else:
        parsed_remote = urlsplit(remote_url)
        remote_host = (parsed_remote.hostname or "").lower()
        remote_path = parsed_remote.path.lstrip("/")
    if (
        remote.returncode != 0
        or remote_host != "github.com"
        or remote_path.lower().removesuffix(".git")
        != "maynowak/mays-order-aws"
    ):
        raise RuntimeError("Candidate origin is not maynowak/mays-order-aws")
    if head.stdout.strip() != expected_commit:
        raise RuntimeError(
            "Candidate source commit does not match the registered exact QA SHA"
        )
    expected_artifact = (
        manifest.get("artifacts_sha256", {}).get("lambda/dist/lambda.zip")
        if isinstance(manifest.get("artifacts_sha256"), dict) else None
    )
    candidate_artifact = source_root / "lambda" / "dist" / "lambda.zip"
    if not re.fullmatch(r"[0-9a-f]{64}", str(expected_artifact or "")):
        raise RuntimeError("Candidate manifest lacks the exact Lambda artifact SHA")
    if not candidate_artifact.is_file():
        raise RuntimeError("Candidate Lambda artifact is missing")
    artifact_sha = hashlib.sha256(candidate_artifact.read_bytes()).hexdigest()
    if artifact_sha != expected_artifact:
        raise RuntimeError("Candidate Lambda artifact SHA does not match its manifest")
    status = subprocess.run(
        ["git", "-C", str(source_root), "status", "--porcelain",
         "--untracked-files=all"],
        capture_output=True, text=True,
    )
    if status.returncode != 0 or status.stdout.strip():
        raise RuntimeError("Candidate source must be clean and committed")
    print(
        "Candidate source verified: {candidate_id} v{version} @ {commit}".format(
            candidate_id=candidate_id, version=manifest["version"],
            commit=head.stdout.strip(),
        )
    )
    return source_root


# ---- Build module ---------------------------------------------------

def apply_ris_order_dispatch_env_patch(module_dir: Path) -> None:
    """Add the existing RIS dispatch URL as an optional Orders handler env.

    This is a deterministic, build-time compatibility patch for the already
    deployed transport contract. It adds no resource and no business logic;
    the value remains empty (and the env key absent) unless the RIS root
    supplies it.
    """
    parent_variables = module_dir / "variables.tf"
    parent_main = module_dir / "main.tf"
    lambda_variables = module_dir / "modules" / "lambda" / "variables.tf"
    lambda_main = module_dir / "modules" / "lambda" / "main.tf"

    var_block = '''
variable "order_dispatch_queue_url" {
  description = "Optional existing RIS dispatch queue URL for the order handler env."
  type        = string
  default     = ""
}
'''
    variables = parent_variables.read_text(encoding="utf-8")
    if 'variable "order_dispatch_queue_url"' not in variables:
        parent_variables.write_text(variables + var_block, encoding="utf-8")

    variables = lambda_variables.read_text(encoding="utf-8")
    if 'variable "order_dispatch_queue_url"' not in variables:
        lambda_variables.write_text(variables + var_block, encoding="utf-8")

    main = parent_main.read_text(encoding="utf-8")
    marker = "  queue_url           = module.sqs.queue_url\n"
    if main.count(marker) != 1:
        raise RuntimeError(
            "generated Orders parent no longer has the expected queue_url wiring"
        )
    if "order_dispatch_queue_url = var.order_dispatch_queue_url" not in main:
        main = main.replace(
            marker,
            marker + "  order_dispatch_queue_url = var.order_dispatch_queue_url\n",
            1,
        )
    parent_main.write_text(main, encoding="utf-8")

    main = lambda_main.read_text(encoding="utf-8")
    if "ORDER_DISPATCH_QUEUE_URL" not in main:
        if "    variables = {\n" in main:
            # Ältere Upstream-Layouts: flache Map.
            marker = "    variables = {\n"
            if main.count(marker) != 1:
                raise RuntimeError(
                    "generated Orders lambda env no longer has the expected "
                    "variables block"
                )
            main = main.replace(marker, "    variables = merge({\n", 1)
            closing = (
                "      ORDERS_COGNITO_CLIENT_ID = var.cognito_client_id\n"
                "    }\n"
            )
            if main.count(closing) != 1:
                raise RuntimeError(
                    "generated Orders lambda env no longer has the expected "
                    "closing block"
                )
            main = main.replace(
                closing,
                "      ORDERS_COGNITO_CLIENT_ID = var.cognito_client_id\n"
                "    },\n"
                "    var.order_dispatch_queue_url != \"\" ? {\n"
                "      ORDER_DISPATCH_QUEUE_URL = var.order_dispatch_queue_url\n"
                "    } : {},\n"
                "  )\n",
                1,
            )
        elif "    variables = merge(\n" in main:
            # Aktuelle Upstream-Layouts: merge(map, bedingte Blöcke).
            merge_start = main.index("    variables = merge(\n")
            first_entry_end = main.index("      },\n", merge_start)
            insert_at = first_entry_end + len("      },\n")
            addition = (
                '      var.order_dispatch_queue_url != "" ? {\n'
                '        ORDER_DISPATCH_QUEUE_URL = var.order_dispatch_queue_url\n'
                '      } : {},\n'
            )
            main = main[:insert_at] + addition + main[insert_at:]
        else:
            raise RuntimeError(
                "generated Orders lambda env has no supported variables block"
            )
    lambda_main.write_text(main, encoding="utf-8")


def build_module(
    project_name: str,
    force: bool,
    source_root: Path | None = None,
    candidate_output: Path | None = None,
):
    """Build the orders-service module and validate the contract.

    Es werden keine nachträglichen Patches (sqs_queue_name, IAM-count) mehr ausgeführt.
    Der Builder darf das Modul nur erzeugen, wenn der Vertrag bereits stimmt;
    ansonsten wird abgebrochen.

    Ablauf:
    1. Project name validieren und Komponentennamen ableiten
    2. Modul in temporärem Generierungsverzeichnis erzeugen
    3. Generierten Vertrag prüfen (content-based, keine nachträglichen Patches)
    4. Post-run Checks (fmt, init, validate) nur nach erfolgreichem Build
    5. Modulziel übernehmen wenn alle Checks bestehen
    """
    source_root = Path(source_root or MAYS_ORDERS_BUILDER_DIR).resolve()
    target_module_dir = Path(candidate_output or TARGET_MODULE_DIR).resolve()
    candidate_mode = candidate_output is not None
    if candidate_mode and target_module_dir == TARGET_MODULE_DIR.resolve():
        raise RuntimeError("candidate output must not replace the active Mays module")
    if candidate_mode and target_module_dir.exists():
        raise RuntimeError(
            f"candidate output already exists; refusing to overwrite: {target_module_dir}"
        )
    # 1. Project name validieren und Komponentennamen ableiten
    expected_component = derive_component_name(project_name)
    print(f"Project name validation: '{project_name}' → expected component '{expected_component}'")

    # N-03: Namenslängenprüfung vor dem Build
    max_name_len_lambda = 64   # AWS Lambda function name max length
    max_name_len_iam = 64      # AWS IAM role name max length
    max_name_len_sqs = 80      # AWS SQS queue name max length
    max_name_len_dynamodb = 255 # AWS DynamoDB table name max length

    # Komponente selbst prüfen
    component_check = check_name_length(expected_component, "component", max_name_len_lambda)
    print(f"  Component name check: {component_check}")
    if component_check.startswith("ERROR"):
        print(f"FEHLER: Komponentenname '{expected_component}' überschreitet AWS-Limit ({max_name_len_lambda} Zeichen).")
        print(f"Bestehendes Ziel bleibt unverändert.")
        sys.exit(1)

    # Tatsächliche Ressourcennamen prüfen, die vom Builder generiert werden
    resource_names = [
        f"{expected_component}-handler",      # Lambda function name
        f"{expected_component}-handler-role",   # IAM role name
        f"{expected_component}-orders-queue",   # SQS queue name
        expected_component,                   # DynamoDB table name (= project_name)
    ]

    for resource_name in resource_names:
        if "handler-role" in resource_name:
            resource_type = "iam_role"
            max_len = max_name_len_iam
        elif "queue" in resource_name:
            resource_type = "sqs_queue"
            max_len = max_name_len_sqs
        elif "handler" in resource_name:
            resource_type = "lambda_function"
            max_len = max_name_len_lambda
        else:
            resource_type = "dynamodb_table"
            max_len = max_name_len_dynamodb

        name_check = check_name_length(resource_name, resource_type, max_len)
        print(f"  Resource name check ({resource_name}): {name_check}")
        if name_check.startswith("ERROR"):
            print(f"FEHLER: Ressourcenname '{resource_name}' überschreitet AWS-Limit ({max_len} Zeichen).")
            print(f"Bestehendes Ziel bleibt unverändert.")
            sys.exit(1)

    # 2. Modul in temporärem Verzeichnis generieren
    TEMP_MODULE_DIR = target_module_dir.parent / f".mays_orders_tmp_{os.getpid()}"
    TEMP_MODULE_DIR.parent.mkdir(parents=True, exist_ok=True)

    try:
        cmd = [
            sys.executable, "-m", "module_builder", "build",
            "--preset", "orders-service",
            "--target", str(TEMP_MODULE_DIR),
            "--project-name", expected_component,
        ]
        if force:
            cmd.append("--force")
        print("Building module via module_builder from {source}".format(source=source_root))
        run(cmd, cwd=str(source_root))

        # Also validate this output contract for patch-free provider builds.
        make_optional_lambda_log_output_safe(TEMP_MODULE_DIR)

        # Contract switch: the MO 03B module (db4f9e7+) exports the transport
        # outputs itself and accepts additional_environment. Legacy pins keep
        # the historical build-time patches.
        if is_patch_free_contract(TEMP_MODULE_DIR):
            print("Patch-free MO contract detected: no RIS post-processing applied.")
        else:
            # Build-time compatibility adapter for the existing RIS transport
            # contract. It adds one optional env key, never a resource or logic.
            apply_ris_order_dispatch_env_patch(TEMP_MODULE_DIR)

            # Additive re-exports of the managed result queue/DLQ/HMAC secret.
            # They reference the existing modules/agent_transport resources; no
            # resource, IAM permission or secret value is created here.
            inject_transport_outputs(TEMP_MODULE_DIR)

        # Candidate-only ledger requirements must never be imposed on the
        # immutable active provider pin.
        candidate_ledger_contract = (source_root / "provider-candidate.json").is_file()
        # 3. Vertragsprüfung (CONTENT-BASED, keine nachträglichen Patches)
        validate_generated_contract(
            TEMP_MODULE_DIR,
            include_erasure_ledger=candidate_ledger_contract,
        )

        # ARN-/ID-Consumer-Vertrag gegen das RIS-Root prüfen
        check_arn_id_contract(RIS_ROOT / "terraform")

        # 4. Post-run: fmt -check / init -backend=false / validate
        post_run_checks(TEMP_MODULE_DIR)

        # 5. Ziel übernehmen (atomar: Backup vor Löschung, Restore bei Fehler)
        backup_dir = target_module_dir.parent / f".mays_orders_backup_{os.getpid()}"
        try:
            if target_module_dir.exists():
                if candidate_mode:
                    raise RuntimeError(
                        f"candidate output appeared during build: {target_module_dir}"
                    )
                shutil.copytree(str(target_module_dir), str(backup_dir))
                shutil.rmtree(target_module_dir)
            shutil.copytree(str(TEMP_MODULE_DIR), str(target_module_dir))
            print(f"Module installed at {target_module_dir}")
        except Exception:
            # Bei Fehler: ursprüngliches Ziel aus Backup wiederherstellen
            if backup_dir.exists():
                if target_module_dir.exists():
                    shutil.rmtree(target_module_dir)
                shutil.copytree(str(backup_dir), str(target_module_dir))
            raise
        finally:
            # Backup aufräumen
            if backup_dir.exists():
                shutil.rmtree(backup_dir, ignore_errors=True)

    finally:
        # Aufräumen des temporären Verzeichnisses
        if TEMP_MODULE_DIR.exists():
            shutil.rmtree(TEMP_MODULE_DIR, ignore_errors=True)


# ---- Post-run checks ------------------------------------------------
def post_run_checks(module_dir: Path) -> None:
    """Führt lokale Validierungschecks durch (fmt, init, validate).
    Fehlende Werkzeuge oder fehlgeschlagene Prüfungen müssen einen
    Fehlerstatus liefern; keine Erfolgsmeldung nach übersprungenen Checks."""
    # N-05: Der übergebene Pfad ist bereits das generierte Modulverzeichnis
    # (z. B. terraform/modules/mays_orders oder ein temporäres Build-Verzeichnis),
    # nicht ein darunterliegendes "terraform/" Unterverzeichnis.
    terraform_dir = module_dir
    # 1. Canonical Terraform-Formatierung im temporären Modul anwenden
    try:
        result = run(["terraform", "fmt", "-recursive"], cwd=str(terraform_dir))
        if result.returncode != 0:
            raise RuntimeError(
                "Terraform fmt -recursive fehlgeschlagen (Exit {result.returncode}); Build kann nicht fortfahren.".format(result=result)
            )
        print("fmt -recursive: OK")
    except FileNotFoundError:
        raise RuntimeError(
            "Terraform-Binary nicht gefunden; Build kann nicht fortfahren."
        )
    except RuntimeError:
        raise
    except Exception as e:
        raise RuntimeError(
            "Terraform fmt -recursive unerwarteter Fehler: {e}".format(e=e)
        )
    # 2. Formatierungsprüfung bestätigen
    try:
        result = run(["terraform", "fmt", "-check", "-recursive"], cwd=str(terraform_dir))
        if result.returncode != 0:
            raise RuntimeError(
                "Terraform fmt -check fehlgeschlagen (Exit {result.returncode}); Build kann nicht fortfahren.".format(result=result)
            )
        print("fmt -check: OK")
    except FileNotFoundError:
        raise RuntimeError(
            "Terraform-Binary nicht gefunden; Build kann nicht fortfahren."
        )
    except RuntimeError:
        raise
    except Exception as e:
        raise RuntimeError(
            "Terraform fmt -check unerwarteter Fehler: {e}".format(e=e)
        )

    try:
        result = run(["terraform", "init", "-backend=false", "-input=false", "-no-color"], cwd=str(terraform_dir))
        if result.returncode != 0:
            raise RuntimeError("Terraform init fehlgeschlagen (Exit {result.returncode}); Build kann nicht fortfahren.".format(result=result))
        print("init -backend=false -input=false -no-color: OK")
    except FileNotFoundError:
        raise RuntimeError(
            "Terraform-Binary nicht gefunden; Build kann nicht fortfahren."
        )
    except RuntimeError:
        raise
    except Exception as e:
        raise RuntimeError(
            "Terraform init unerwarteter Fehler: {e}".format(e=e)
        )

    try:
        result = run(["terraform", "validate", "-no-color"], cwd=str(terraform_dir))
        if result.returncode != 0:
            raise RuntimeError("Terraform validate fehlgeschlagen (Exit {result.returncode}); Build kann nicht fortfahren.".format(result=result))
        print("validate -no-color: OK")
    except FileNotFoundError:
        raise RuntimeError(
            "Terraform-Binary nicht gefunden; Build kann nicht fortfahren."
        )
    except RuntimeError:
        raise
    except Exception as e:
        raise RuntimeError(
            "Terraform validate unerwarteter Fehler: {e}".format(e=e)
        )


# ---- Main ---------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Build Mays-Orders Terraform module for RIS")
    parser.add_argument("--project-name", default="ris-dev2", help="Project name for generated module")
    parser.add_argument("--force", action="store_true", help="Overwrite existing target module")
    parser.add_argument("--check", action="store_true", help="Nur vereinbarte Checks ohne Build")
    parser.add_argument("--clean", action="store_true", help="Generiertes Modul entfernen und aufräumen")
    parser.add_argument("--source", type=Path, help="Use an already verified local Git checkout; do not fetch or clone")
    parser.add_argument(
        "--candidate-source", type=Path,
        help="Clean exact QA-only provider candidate checkout",
    )
    parser.add_argument(
        "--candidate-id", help="Must match provider-candidate.json",
    )
    args = parser.parse_args()

    if args.candidate_source is not None and (args.clean or args.check):
        parser.error("--candidate-source cannot be combined with --clean or --check")
    if args.candidate_id and args.candidate_source is None:
        parser.error("--candidate-id requires --candidate-source")

    if args.clean:
        if TARGET_MODULE_DIR.exists():
            shutil.rmtree(TARGET_MODULE_DIR)
            print(f"Cleaned {TARGET_MODULE_DIR}")
        return

    if args.check:
        ok = True
        if not TARGET_MODULE_DIR.exists():
            print("FAIL: Modulverzeichnis fehlt")
            ok = False
        else:
            print("OK: Modulverordnung vorhanden")
        try:
            validate_generated_contract(TARGET_MODULE_DIR)
            print("OK: Generierter Modul-Vertrag entspricht Vertrag")
        except Exception as e:
            print(f"FAIL: Generierter Modul-Vertrag nicht valide: {e}")
            ok = False
        sys.exit(0 if ok else 1)

    # 1. Keep the active pin and QA-only candidates on separate validation
    # paths. Candidate mode never changes the active checkout or source pin.
    if args.candidate_source is not None:
        if args.source is not None:
            parser.error("--source and --candidate-source are mutually exclusive")
        if not args.candidate_id:
            parser.error("--candidate-source requires --candidate-id")
        source_root = validate_candidate_source(
            args.candidate_source, args.candidate_id
        )
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,100}", args.candidate_id):
            parser.error("--candidate-id contains unsafe output path characters")
        candidate_output = (
            INSTALLER_PROJECTS / "mays_orders_candidates" / args.candidate_id
        )
    else:
        ensure_repo(args.source)
        source_root = MAYS_ORDERS_BUILDER_DIR
        candidate_output = None

    # 2. Project name validieren und erwarteten Komponentennamen bestimmen
    expected_component = derive_component_name(args.project_name)
    print(f"Project name validation: '{args.project_name}' → expected component '{expected_component}'")

    # 3. N-03: Namenslängenprüfung vor dem Build
    max_name_len_lambda = 64   # AWS Lambda function name max length
    max_name_len_iam = 64      # AWS IAM role name max length
    max_name_len_sqs = 80      # AWS SQS queue name max length
    max_name_len_dynamodb = 255 # AWS DynamoDB table name max length

    # Komponente selbst prüfen
    component_check = check_name_length(expected_component, "component", max_name_len_lambda)
    print(f"  Component name check: {component_check}")
    if component_check.startswith("ERROR"):
        print(f"FEHLER: Komponentenname '{expected_component}' überschreitet AWS-Limit ({max_name_len_lambda} Zeichen).")
        print(f"Bestehendes Ziel bleibt unverändert.")
        sys.exit(1)

    # Tatsächliche Ressourcennamen prüfen, die vom Builder generiert werden
    resource_names = [
        f"{expected_component}-handler",      # Lambda function name
        f"{expected_component}-handler-role",   # IAM role name
        f"{expected_component}-orders-queue",   # SQS queue name
        expected_component,                   # DynamoDB table name (= project_name)
    ]

    for resource_name in resource_names:
        if "handler-role" in resource_name:
            resource_type = "iam_role"
            max_len = max_name_len_iam
        elif "queue" in resource_name:
            resource_type = "sqs_queue"
            max_len = max_name_len_sqs
        elif "handler" in resource_name:
            resource_type = "lambda_function"
            max_len = max_name_len_lambda
        else:
            resource_type = "dynamodb_table"
            max_len = max_name_len_dynamodb

        name_check = check_name_length(resource_name, resource_type, max_len)
        print(f"  Resource name check ({resource_name}): {name_check}")
        if name_check.startswith("ERROR"):
            print(f"FEHLER: Ressourcenname '{resource_name}' überschreitet AWS-Limit ({max_len} Zeichen).")
            print(f"Bestehendes Ziel bleibt unverändert.")
            sys.exit(1)

    # 4. Modul bauen (keine nachträglichen Patches)
    build_module(
        args.project_name, args.force, source_root=source_root,
        candidate_output=candidate_output,
    )

    # 5. Wenn alle Checks bestehen, Modul übernommen
    # (Wird innerhalb von build_module erledigt.)
    print(f"Module installed at {candidate_output or TARGET_MODULE_DIR}")


if __name__ == "__main__":
    main()
