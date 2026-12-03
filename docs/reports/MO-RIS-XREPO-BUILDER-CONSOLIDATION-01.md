# MO-RIS-XREPO-BUILDER-CONSOLIDATION-01 — Module-Builder-Abgleich

**Status: `BUILDER CONSOLIDATION ANALYZED — READY FOR OWNER REVIEW`**
**Datum:** 2026-12-03 · **Modus:** Discovery / Consolidation / Verification (read-only)
**Vergleichsbasis:** `maynowak/mays-order-aws` `origin/main` = **`a12ab757cea559780d7fbff0936c76dabb7f6b80`**
**RIS-Referenz:** `maynowak/Mays-Recruiting-Intelligence-System` `origin/main` = **`f4e08edabfca38f5c86a72647a18dd963555f1a4`**

## Phasen-Index (Auftrag → Bericht)

| Prompt-Abschnitt | Bericht | Status |
|---|---|---|
| **1 — Bestandsaufnahme** | §1 | DONE |
| **2 — Module-Builder-Abgleich** | §2 | DONE (B1–B9 klassifiziert) |
| **3 — Konsolidierungsvorschlag** | §3 | DONE (minimaler Patch, nicht angewendet) |
| **4 — Verifikation** | §4 | DONE (lokale Tests/Builds; Grenzen ausgewiesen) |
| **5 — Abschlussbericht** | §5 | DONE |

---

## 1 — Bestandsaufnahme

### 1.1 Git-Stände

| Repo | Branch (lokal) | HEAD lokal | `origin/main` | Working Tree |
|---|---|---|---|---|
| mays-order-aws | `main` | `a12ab75` | `a12ab75` | clean |
| Mays-Recruiting-Intelligence-System | `main` | `97005bb` (hinter `origin/main`) | `f4e08ed` | 1 untracked Report (`docs/reports/TF-APPLY-CONTROLLED-2026-10-31.md`), unberührt |

- Orders: **keine offenen PRs**; relevante RIS-XRepo-Branches ungemergt (s. 1.3).
- RIS: 73 Remote-Branches; offene Draft-PRs **#21**, **#19**, **#14**, **#11** (nicht Teil dieses Auftrags).
- XRepo-Arbeitskopien unter `mays-xrepo-orchestration/worktrees/orders-gate07-*` und `orders-pin08-a` (alte Stände, nicht übernommen).

### 1.2 Gelesene Governance

- Orders `AGENTS.md` (inkl. Module-Builder-Befehle, Ephemeral-QA-Policy §14) und relevante `docs/AI_AUDITLOG.md`-Einträge (MODULE-CONTRACT-01, B1/B2, RIS-XRepo-07/08).
- RIS `AGENTS.md` (Builder-Pin-Workflow `python -m installer.build_mays_orders_module`, Verbot ungeprüfter Pin-Erhöhungen) und Auditlog-Einträge RIS-XRepo/07D/08A.

### 1.3 Identifizierte RIS-XRepo-Builder-Stände

| Branch (Orders) | Head | Merge-Base zu `main` | Builder-relevante Commits |
|---|---|---|---|
| `fix/mo-module-builder-preset-07a` | `386d741` | `9627eb2f` | `48659cf`, `95f8921`, `386d741` |
| `fix/mo-orders-service-terraform-07b` | `570bbe7` | `8830da29` | `570bbe7` |
| `integration/mo-ris-module-contract-07c` | `f85071d` | `8830da29` | `0093dd8`, `b161b18` |
| `integration/mo-ris-module-version-07` | `c322baf` | `9627eb2f` | `48659cf`, `95f8921`, `386d741` (+ Konsolidierung) |
| `fix/mo-ris-pin-compat-08a` | `ceebc37` | `9627eb2f` | `48659cf`, `95f8921`, `386d741`, `ceebc37` |
| RIS `fix/ris-module-builder-portability-07d` | `cce4cf5` | RIS `d76fb99` | `cce4cf5` (RIS-Wrapper) |

**Builder-Pins (RIS):** `origin/main` → `db4f9e7`; Branch 07d → `016cdfd`; Branch `feature/ris-mo-pin-ceebc37-09b` → `ceebc37`.
`db4f9e7` ist **kein Ancestor** von Orders `main` (nur über den RIS-XRepo-Branch erreichbar).

## 2 — Module-Builder-Abgleich (einzeln)

| # | Anpassung (Commit) | Ursprünglich | RIS-XRepo-Anpassung | Aktuell auf Orders `main` | Notwendigkeit / Ownership | Tests | Klassifizierung |
|---|---|---|---|---|---|---|---|
| B1a | `48659cf` (Teil): Provenance | `git rev-parse --short HEAD`, Fallback `"unknown"` | voller SHA, fail-closed ohne Commit | unverändert: `builder.py:651`/`1054` `--short`, Fallback `unknown` | optional (Reproduzierbarkeit), Orders-Ownership | nicht in main | **MISSING_IN_MAIN** (nicht blockierend) |
| B1b | `48659cf` (Teil): Lambda aus Quelle bauen | kopiert `lambda/dist/lambda.zip` | ruft `lambda/build_zip.py` vor dem Kopieren | kopiert ZIP, prüft aber byte-identisch gegen `lambda/src` (`_verify_lambda_artifact`) | gleiche Garantie (kein veraltetes ZIP), anderer Weg | main testet Artefaktintegrität | **SUPERSEDED** |
| B1c | `48659cf` (Teil): Agent-Transport im Builder | Katalog/Preset ohne `agent_transport` | `agent_transport` in `COMPLETE_MODULES` + Variablenbindung | Modul existiert auf main **nicht** (`terraform/modules` ohne `agent_transport`) | RIS-spezifisch; auf main würde `complete` brechen | Branch-Build nur mit Branch-Terraform | **RIS_SPECIFIC** |
| B1d | `48659cf` (Teil): modus-sichere Cognito-Refs | nur `api`-Block umgeschrieben | `re.sub` auf **alle** `module.cognito.*` | nur `api` referenziert `module.cognito` (7-Modul-Vertrag) | erst mit erweitertem Kern nötig | — | **REDUNDANT** (für aktuellen Vertrag) |
| B2 | `95f8921` | submodul-default = kontospezifische Boundary-ARN | Builder neutralisiert Default (`""`) | `builder.py:996` neutralisiert auf **`null`** (portabler) | Main deckt das Ziel ab | main-Tests vorhanden | **SUPERSEDED** |
| B3 | `386d741` (07a) | Preset `complete`/Auswahl ohne Agent-Transport | `agent_transport` in `COMPLETE_MODULES`, `VARIABLE_MODULES`, 12-Modul-Doku, Parity-/Invariant-Tests | nicht vorhanden; Patch **applicability FAIL** gegen main (catalog/spec-Kontext) | RIS-spezifisch; nur mit Branch-Terraform gültig | 94 Tests auf 07a; `complete` PASS | **RIS_SPECIFIC** / **CONFLICTING** (Patch) |
| B4 | `b161b18` (07c) | 11-Modul-Paritätstest, `[a-z_]`-Variablenmuster | Cherry-Pick von `386d741` **ohne** RIS-Teile: Vergleich kopierter Modulverzeichnisse, neuer `test_generated_wiring_is_self_contained`, `[a-z0-9_]+`, Modulzahl-Doku | fehlt (nur 129 Tests) | generische Test-Härtung, Orders-Ownership | 07c: 136 Tests; Patch auf main anwendbar | **MISSING_IN_MAIN** (Test-only) |
| B5 | `570bbe7` = `0093dd8` (patch-id identisch) | orders-service-Modul referenziert `var.deployment_version`/`var.sqs_*` und `module.privacy_secret` ohne Deklaration | +5 Vertragsvariablen, fail-closed Verdrahtungs-Audit, Entfernen nur allowlisteter Privacy-Secret-Zeilen, Outputs-Filter, Vertrags-Audit vor dem Schreiben, README/Manifest | **fehlt** — Build `--preset orders-service --validate` schlägt fehl (Exit 1, „Reference to undeclared input variable") | generisch, **blockierend** für den Modulvertrag, Orders-Ownership | 07b: 134 Tests; Patch auf main: 134 Tests, beide Presets validate PASS | **MISSING_IN_MAIN** (Kernfix) |
| B6 | `ceebc37` (08a) | Katalog bindet `lambda_execution_boundary` nur an `sqs_worker` | zusätzlich an `agent_transport` | `agent_transport` fehlt; Bindung nicht sinnvoll | RIS-spezifisch | 96 Tests auf 08a | **RIS_SPECIFIC** |
| B7 | RIS `cce4cf5` (07d) | RIS-Wrapper nutzt `where`/`C:\Program Files\Git\...`, toter `hashlib`-Fragment | `shutil.which`/`TERRAFORM_EXE`/`GIT_EXE`, fail-closed, Tests | betrifft **RIS-Repo**, nicht Orders | RIS-Ownership | 16/16 Portabilitätstests PASS auf 07d; auf RIS `main` fehlt die Testdatei | **RIS_SPECIFIC** (nicht in RIS `main`) |
| B8 | `570bbe7` vs `0093dd8` | — | zweimal identischer Patch (Cherry-Pick) | — | Duplikat vermeiden | patch-id gleich | **REDUNDANT** |
| B9 | Container-Commits der 07/08-Branches (Result-Consumer, IAM-Boundary, Terraform/Lambda, ZIPs) | — | RIS-Integration in Orders-Terraform | auf main nicht vorhanden | RIS-XRepo-Integration, **außerhalb** Module-Builder-Scope | Branch-Tests | **RIS_SPECIFIC** (nicht Teil der Konsolidierung) |

## 3 — Konsolidierungsvorschlag (minimal, nicht angewendet)

**Umfang:** nur B5 (Kernfix) + B4 (Test-Guard) — exakt der Module-Builder-Delta des Branches 07c:

| Datei | Änderung |
|---|---|
| `module_builder/builder.py` | `VAR_REF_RE`, `_strip_out_of_contract_wiring` (fail-closed, allowlistete Privacy-Secret-Zeilen), Outputs-Filter + `EXTERNAL_COGNITO_OUTPUT_REPLACEMENTS`, Vertrags-Audit vor dem Schreiben, README-Vertragstabelle (5 zusätzliche Variablen), Privacy-Hinweis |
| `module_builder/spec.py` | `ORDERS_SERVICE_VARIABLES` + `deployment_version`, 4× `sqs_*`; `ORDERS_SERVICE_EXCLUDED_MODULE_REFS`/`_VARIABLES`; Doku-Zählung |
| `module_builder/tests/test_module_builder.py` | Referenz-Konsistenztest, Terraform-fmt/init/validate-Test des generierten Moduls, Parity-Verzeichnisvergleich, `test_generated_wiring_is_self_contained`, `[a-z0-9_]+` |

- **Patch:** `/tmp/opencode/MO-RIS-XREPO-BUILDER-CONSOLIDATION-01.patch`
  SHA-256 `2516df8ce0c2ee61f783b24e5e27e35041b2bf3ac0e477f4acc567a1afb28148`
  (3 Dateien, +398/−36; inhaltlich identisch zum Module-Builder-Delta von 07c, nicht byte-identisch wegen main-Drift `59ffd7b`).
- **Bewusst nicht enthalten:** B1c/B3/B6/B9 (Agent-Transport/RIS-Terraform), B1a (voller SHA, optionaler Folgeschritt), B1b/B2 (in main gleichwertig gelöst), B7 (RIS-Repo), B8 (Duplikat).

## 4 — Verifikation (lokal, read-only; keine AWS-/Terraform-Mutation)

| Prüfung | Ergebnis |
|---|---|
| Orders `main` Baseline | 129 Tests PASS; `build --preset complete --validate` PASS; `--preset orders-service --validate` **FAIL (Exit 1)** — `deployment_version`, `sqs_max_receive_count` u. a. nicht deklariert |
| B5 allein (Patch auf main, `/tmp`-Worktree) | Patch `git apply --check` PASS; **134 Tests PASS**; orders-service **PASS**; complete **PASS** |
| B5+B4 (minimaler Vorschlag) | **136 Tests PASS**; orders-service **PASS**; complete **PASS**; Patch anwendbar |
| Branch 07c (Referenz) | 136 Tests PASS; beide Presets PASS |
| Branch 07a (Agent-Transport) | 94 Tests PASS; `complete` PASS nur mit Branch-Terraform |
| RIS-Builder-Pins | `db4f9e7`: 100 Tests PASS, orders-service PASS · `ceebc37`: 96 Tests PASS, PASS · `016cdfd`: 90 PASS / **1 FAIL** (`test_full_custom_selection_equivalent_to_complete`), Build PASS |
| RIS 07d-Portabilität | 16/16 PASS (`tests/test_build_mays_orders_portability.py`); auf RIS `main` nicht vorhanden |
| RIS Transport-Outputs-Test | 8/8 PASS auf 07d; auf RIS `main` sammelt die Datei 0 Tests (BLOCKED — Prüfung/Grund offen) |
| `git diff --check` / keine Repo-Änderungen | PASS; nur `/tmp`-Worktrees + dieser Bericht |

**Grenzen / BLOCKED:** keine RIS-Live-/Pin-Erhöhung, kein Terraform apply, keine AWS-Prüfung; RIS-Transportintegration gegen neue Orders-Pins nicht live getestet; `016cdfd`-Pin hat einen bekannten Testfehler; RIS-`main`-Testkollektion für Transport-Outputs unklar.

## 5 — Empfehlung

1. **Isolierte Orders-Integration** des minimalen Patches (B5+B4) als eigener PR ohne RIS-Bestandteile; kleiner Scope (`module_builder/`), 136 Tests, beide Presets validieren.
2. **Keine Übernahme** der Branches 07a/07c/08a als Ganzes (Agent-Transport, Terraform-/Lambda-Änderungen = RIS-spezifisch).
3. **RIS-Pin** erst nach Merge des Orders-Fixes erhöhen (separater RIS-Auftrag); aktuelle Pins sind funktionsfähig, aber `016cdfd` trägt einen bekannten Testfehler.
4. **Optionaler Folgeschritt:** voller Commit-SHA im Builder-Manifest (B1a) — separat entscheiden.

**Risiken:** Patch stammt aus dem 26.11.-Stand; Orders-`main`-Drift in `builder.py` ist ein CodeQL-Commit (`59ffd7b`) — Patch appliziert sauber und ist getestet. Agent-Transport-Vertrag bleibt bewusst offen.

## Follow-up (2026-12-03) — MO-RIS-XREPO-BUILDER-CONSOLIDATION-02

- Orders branch `feature/mo-ris-xrepo-builder-consolidation-01`: `2d76f84` (B5), `eabd940` (B4),
  `cebee81` (evidence); Draft PR **#25**; CI 6/6 on the exact head.
- Verified on the candidate: builder 136 PASS, both presets `fmt/init/validate` PASS, installer
  780 OK/2 skipped, lambda 456 OK, fail-closed audit rejects undeclared/out-of-contract wiring.
- Agent transport (B1c/B3/B6) remains open by design; RIS builder pin unchanged
  (`db4f9e7`), no pin upgrade and no RIS main change from this follow-up.
