# XREPO-RIS-JOBSEARCH-CONSENT-RESTORE-01

**Status:** `IMPLEMENTATION READY — READY FOR CONTROLLED LIVE ACCEPTANCE`
**Task:** `MAYS-XR-CONSENT-RESTORE-001` (MAYS-XREPO-V1)
**Datum:** 2026-12-07
**Zielumgebung:** `ris-dev` (read-only geprüft), Jobsearch Production `www.mays-job-matcher.app`

Kein RIS-Pull, kein Main-Merge, kein Terraform-Plan/Apply, keine
AWS-Mutation, kein Deployment, keine Änderung an Secrets, Consent-Texten,
Zwecken oder Consent-Gates. Keine echten Bewerberdaten.

---

## 1. DID — durchgeführt

- Read-only-Identifikation der tatsächlich betriebenen RIS-Version:
  - STS: Profil `mayaws`, Account `240571105849`, Region `eu-central-1`.
  - Terraform-Workspace `ris-dev`, State-Bucket `mays-ris-tf-state-dev`,
    Key `env:/ris-dev/dev/terraform.tfstate`, Serial **83**, Lineage
    `9cec61e5-c036-1ad5-6ae4-8b48a50122a4`, 271 Ressourcen.
  - Live-Lambda `ris-dev-dev-agent`: `$LATEST`, Active, CodeSha
    `UCdPXzMRdBFnnPQyIj6C53YMfqg5qAm8PW8Gy3sk/Cs=`, LastModified
    `2026-11-17T18:16:03Z`.
- Live-Bundle heruntergeladen (read-only) und analysiert:
  `ris-live-agent-20261207.zip`, 305767 Bytes, SHA-256
  `50274f5f33117411679cf432223e82e7760c7ea839a809bc3d6f06cb7b24fc2b`.
- **Provenienznachweis:** Ein deterministischer Build aus Commit `70a9fb9`
  (`fix(erasure): restore partner erasure route`) erzeugt **byte-identisch**
  dasselbe Bundle (`50274f5f…`). Das live betriebene Bundle ist damit
  **bundle-identisch** mit einem deterministischen Build aus `70a9fb9`
  (Bundle-Äquivalenz, keine exklusive Commit-Eindeutigkeit).
- Live-Vertrag im Bundle geprüft: `application-storage`, `cv-storage`,
  `search-profile-storage` (alle `APPROVED`), Art.-9-/Text-Nachweisfelder,
  `GET/POST /v1/partner/me/consents`, `/withdraw`, `/history`,
  `POST /v1/partner/me/erasure`.
- Live-Konfiguration geprüft (nur Schlüssel/Bools, keine Werte):
  `APPLICATION_CONSENT_ENFORCED=true`, `CV_STORAGE_CONSENT_ENFORCED=true`,
  `SEARCH_PROFILE_STORAGE_CONSENT_ENFORCED=true`,
  `CONSENT_NOTICE_STATE_ENFORCED=true`, `PARTNER_SURFACE_ENABLED=true`,
  `CONSENT_PILOT_ALLOWLIST` = 2 Einträge.
- Consents-Tabelle: 50 Zeilen, Verteilung `application-storage` 7 GRANTED /
  5 WITHDRAWN, `cv-storage` 11 / 3, `search-profile-storage` 16 / 8 —
  identisch zum dokumentierten Limited-Beta-Pilotstand.
- API Gateway (Jobsearch-Partner-API): JWT-Authorizer mit Issuer
  `…eu-central-1_ZURSMpD2O` und Audience `5hb3f6dj5ialg77jf4blur9g6g`;
  Consent- und Erasure-Routen vorhanden; Stage `$default` deployt.
- Jobsearch-Seite read-only geprüft: `consentsHandler.mjs` unverändert
  gegenüber dem letzten bekannt guten Stand; Produktions-BFF aktiv
  (`401` ohne Token); Consent-Text v4 / `APPROVED`.
- CloudWatch 7 Tage: Lambda `Errors=0`, API `4xx=0`; API `5xx` = 3
  (2026-12-06) + 1 (2026-12-07) = exakt die Lambda-`Throttles`.
  Account-Concurrency-Quota = **10**; `ConcurrentExecutions` erreichte 10
  genau in den Stunden mit Throttles.

## 2. DONE — abgeschlossen

- Betriebsstand und Bundle-Provenienz sind belegt; keine fehlenden
  Consent-Bestandteile im Live-Bundle gefunden.
- Regressionsschutz für die Upgrade-Routine ergänzt:
  `tests/test_consent_bundle_contract.py` baut das kanonische Agent-Bundle und
  prüft **im Bundle** Zwecke, genehmigte Notices, Textzuordnungen,
  Art.-9-Nachweis sowie Consent-/Erasure-Routen.
- Der Guard schlägt auf dem älteren Main-Vertrag (`b193b71`) erwartungsgemäß
  fehl (6 von 7 Fällen). Er **erkennt** den älteren Vertrag im Testlauf; eine
  automatische CI-/Installer-Sperre ist nicht verdrahtet.

## 3. ROOT CAUSE — konkrete Fehlerursache

**Keine Consent-Contract-Regression auf `ris-dev`.**

1. Das live betriebene Bundle enthält den vollständigen, freigegebenen
   Consent-Vertrag. Es wurde nicht durch ein älteres Artefakt ersetzt.
2. Ein **latentes** Risiko ist die Artefakt-/Versionszuordnung der
   Upgrade-Routine: Die betriebene Quelle `70a9fb9` ist in **keiner**
   Main-Linie enthalten (`b193b71`, `97a60df`, `bf415b9` sind keine
   Nachfahren). Ein Rebuild aus Main erzeugt ein anderes Bundle; `97a60df`
   enthält z. B. die Partner-Erasure-Route nicht. Diese Überschreibungsgefahr
   ist im Testlauf sichtbar; sie ist **nicht** die beobachtete Fehlerursache.
   Eine automatische Sperre im CI/Installer ist nicht verdrahtet.
3. Das Jobsearch-Fehlerbild „Status nicht verfügbar“ ist der generische
   Client-Fehlerzustand für **jede** fehlgeschlagene Anfrage. Auf RIS wurden
   im Beobachtungsfenster ausschließlich 4 fehlgeschlagene Requests gesehen,
   alle als Lambda-Throttles bei ausgeschöpfter Account-Concurrency (Quota
   10). Zusätzlich ist `mays-jobsearch.vercel.app` ein Stub-Deployment ohne
   RIS-Variablen und liefert `503 consent_disabled`; dort kann kein
   Live-Status erscheinen.
4. Ein persistenter, vertraglicher Fehler ist mit den vorliegenden
   read-only-Daten **nicht** belegbar; dafür fehlt eine autorisierte
   Testidentität für den authentifizierten Live-Aufruf.

## 4. FIX — wiederhergestellte/abgesicherte Bestandteile

- **RIS:** neuer Regressionstest `tests/test_consent_bundle_contract.py`
  (7 Tests). Er macht im Testlauf sichtbar, wenn ein Bundle ohne
  `application-storage`, `cv-storage`, `search-profile-storage`, ohne
  genehmigte Notices/Textzuordnungen, ohne Art.-9-Nachweis oder ohne
  Consent-/Erasure-Routen gebaut wurde. Eine automatische CI-/Installer-Sperre
  ist nicht Teil dieses Auftrags.
- **Keine** Änderung an Consent-Texten, Zwecken, Gates, Umgebungsvariablen,
  Terraform, AWS, Cognito, CloudFront, DNS oder Jobsearch-Produktcode.
- Live ist bereits der korrekte Stand (`70a9fb9`); ein Deployment ist für die
  Wiederherstellung **nicht** erforderlich.

## 5. TESTS — PASS / FAIL / BLOCKED

| Prüfung | Ergebnis |
|---|---|
| RIS fokussiert (Consent + neuer Bundle-Guard) | **34 PASS** |
| RIS Bundle-Guard auf `70a9fb9` | **7 PASS** |
| RIS Bundle-Guard auf älterem Main `b193b71` (Negativkontrolle) | **6 FAIL / 1 PASS** (erwartet) |
| RIS Packaging | **6 PASS / 2 skipped** |
| Jobsearch fokussiert Consent (API + UI + Display) | **73 PASS** |
| Jobsearch volle Serie | **2716 PASS / 5 skipped** |
| Jobsearch Build | **PASS** |
| Live-Bundle-Reproduzierbarkeit | **PASS** (SHA-256 identisch) |
| Authentifizierte Live-E2E (Grant/Reload/Withdraw/Regrant, CV, Search) | **BLOCKED** — keine autorisierte Testidentität |

## 6. XREPO — Issues, Sequenzen, Runs

- Task-ID: `MAYS-XR-CONSENT-RESTORE-001`
- RIS-Issue: `maynowak/Mays-Recruiting-Intelligence-System#22`
- Jobsearch-Issue: `maynowak/mays-jobsearch#110`
- Beide Issues enthalten die Task-ID als eigenständiges Token und verlinken
  einander.

| Seq | Status | Sender → Receiver | Sender-Run | Receiver-Run |
|---|---|---|---|---|
| 1 | `REQUESTED` | Jobsearch → RIS | 47776193330 | 47776270244 |
| 2 | `ACCEPTED` | RIS → Jobsearch | 47776348339 | 47776376696 |
| 3 | `IMPLEMENTING` | Jobsearch → RIS | 47776470624 | 47776534753 |
| 4 | `IMPLEMENTATION_READY` | RIS → Jobsearch | 47776603449 | 47776641635 |

Keine manuellen State-Marker; keine parallelen Dispatches; jeder Dispatch
wurde vor dem nächsten sequenziell verifiziert.

## 7. AGENTS — beteiligte Agenten und Modelle

- Commander / Analyse / Implementierung / Tests / XRepo:
  **DeepSeek V4.1 Flash 1017** — Provider `opencode-go`, Model-ID
  `deepseek-v4.1-flash`.
- Keine separaten Subagenten-Sessions gestartet: Die Aufgabe reduzierte sich
  nach der Evidenzprüfung auf **einen** isolierten RIS-Worktree ohne
  unabhängige Schreib-Pipelines. Zusätzliche Agenten nur zur Visualisierung
  wurden bewusst nicht gestartet.
- Modell eines externen Reviewers: nicht anwendbar (`Model unverified`).

## 8. WORKTREES

| Repo | Worktree | Branch | Basis |
|---|---|---|---|
| RIS | `worktrees/ris-consent-restore-01` | `feature/xrepo-ris-consent-restore-01` | `70a9fb9` |
| Jobsearch | `worktrees/jobsearch-consent-restore-01` | `feature/xrepo-jm-consent-restore-01` | `origin/main` `994e5881` |

## 9. GIT

- RIS: Implementierung `faeae4d5a52342c3de2bea117e558444175a3464`,
  Dokumentation `e2f2d51` (weitere Commits nur Report-Metadaten) — gepusht;
  Remote-HEAD im Abschlussbericht verifiziert.
- Jobsearch: Dokumentations-Commit auf `feature/xrepo-jm-consent-restore-01`
  (siehe Jobsearch-Report); kein Produktcode.
- Keine Force-Pushes, kein Rebase, keine Branch-Löschung, kein Main-Merge.

## 10. NEXT — erforderliche Owner-Freigabe

1. **Autorisierte Testidentität** für den authentifizierten Live-Lauf
   (`GET/POST /api/ris/consents`, Reload, Withdraw, Regrant; CV- und
   Search-Profile-Consent) bereitstellen.
2. **Kapazitätsentscheidung:** Account-Concurrency-Quota (`10`) erhöhen oder
   die parallelen RIS-Aufrufe im Jobsearch-UI drosseln/retryen. Beides ist
   nicht Teil dieses Auftrags (AWS-Mutation bzw. Produktentscheidung).
3. **Domain-Entscheidung:** `mays-jobsearch.vercel.app` entweder mit den
   RIS-Variablen konfigurieren oder als Stub klar abkündigen.
4. Erst danach `INTEGRATING` → `VERIFIED` → `COMPLETED` im XRepo-Protokoll.

**Keine Erfolgsmeldung für die Live-Verifikation ohne autorisierte Evidenz.**
