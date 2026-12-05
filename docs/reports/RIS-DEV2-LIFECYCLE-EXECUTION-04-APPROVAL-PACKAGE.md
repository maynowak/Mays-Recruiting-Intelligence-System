# RIS-DEV2-LIFECYCLE-EXECUTION-04 — gemeinsames Freigabepaket

## Status: DEV2-Testdaten teilweise bereinigt; CloudTrail-/S3-/Destroy-Gates offen

Dieses Paket setzt auf `BASE_HEAD=9d006d721a09a3e75aa340cbb9bc05ea6e176ca7`
auf. Es übernimmt die Lifecycle-Korrektur und die **88 bestandenen Tests** aus
`RIS-DEV2-TEARDOWN-CONTRACT-CLOSURE-03`; es wiederholt weder Discovery noch
Installer-Tests. Der dortige Plan (274 Deletes, Hash
`8007c801c5ab5c66fab9371c088ead8e2ae0afe3c508d17d4a228d8cc55311ae`, State
Serial 79) ist nur historische Scope-Evidence und **nicht** für Apply geeignet.
Nach Datenbereinigung/Archivierung ist ein frischer Plan erforderlich.

Zielkontext aus vorhandener Evidence: AWS `262370457690`, `eu-central-1`,
Workspace `ris-dev2`, State-Lineage
`a0bd361d-5cd1-a207-a8c0-e6888f0be082`, Serial 79. RIS-DEV,
Jobsearch-Produktionsdaten, Bootstrap-State/Lock und der aktive
`ris-agent-trail` bleiben außerhalb des Teardown-Scopes.

## A. Gemeinsame DEV2-Testdaten-Disposition

**Vorgeschlagene Entscheidung:** bestätigte, ausschließlich DEV2-eigene
Testbestände löschen. Unzugeordnete Bestände nur löschen, wenn der Owner sie in
dieser Freigabe ausdrücklich einschließt. Kein Tabellen-/Pool-/Queue-Inhalt
wurde erneut gelesen oder ausgegeben.

| Ziel / aktueller Bestand | Vorhandene Zuordnung | Freigabe/Zuordnung, die noch fehlt | Vorgesehene Operation nach Freigabe |
|---|---|---|---|
| RIS DynamoDB: `ris-dev2-dev-api-profiles` (5), `ris-dev2-dev-entitlements` (2), `ris-dev2-dev-partner-applications` (2), `ris-dev2-dev-work-items` (15) | Historische Testnachweise; DEV2/Test-Metadaten bei diesen Gruppen und den meisten WorkItems. | Data Owner bestätigt die genaue DEV2/Test-Zuordnung; ausdrücklich den einen tenantlosen WorkItem einschließen oder ausnehmen. | Nach Freigabe nur owner-bestätigte Kandidaten per exakten Tabellen-Primärschlüsseln löschen; tenantlose/unbestätigte Items auslassen und stoppen, falls die Freigabe deren Löschung nicht ausdrücklich deckt. |
| RIS DynamoDB: `ris-dev2-dev-offers` (1), `ris-dev2-dev-agent-catalog` (4) | Offer ohne `tenantId`; Catalog-Einträge sind Terraform-Seeds. | Data Owner bestätigt Löschung/Neuerzeugbarkeit des Offers und der vier Seeds oder benennt Erhalt. | Nach Freigabe gezielte Deletes der bestätigten Primärschlüssel; danach Counts prüfen. Leere Tabellen werden später durch den genehmigten Destroy gelöscht. |
| Orders DynamoDB: `ris-dev2-mays-orders` (13: 11 `PENDING`, 2 `CONFIRMED`) | Historische synthetische Evidenz deckt 10 Einträge vom 18.11.2026. Je ein Eintrag vom 25., 26. und 28.11. ist davon nicht belegt. | Data Owner klassifiziert alle 13; für die drei neueren Einträge ist eine ausdrückliche DEV2-Test-/Löschfreigabe erforderlich. | Nach Freigabe gezielte Deletes nach exakten Primärschlüsseln nur für bestätigte Testorders; danach Count prüfen. Die leere Tabelle wird später im Destroy gelöscht. |
| Cognito Pool `eu-central-1_OYN9QiHc5` | Aktuell 1 enabled/confirmed User; historische synthetische User wurden erstellt und bereinigt, aber nicht mit diesem aktuellen User identifiziert. | Data Owner/Identity Owner bestätigt, dass der aktuelle User eine DEV2-Testidentität ist und gelöscht werden darf. | Nach Freigabe den aktuellen Nutzer read-only mit der bestätigten Zuordnung binden, dann exakt diesen Nutzer löschen; keinen anderen Pool/User ändern. |
| DEV2 DLQ `ris-dev2-dev-dlq` | 1 sichtbare Nachricht; historische Test-/Redrive-Belege identifizieren die aktuelle Nachricht nicht. | Queue/Data Owner ordnet den aktuellen Inhalt DEV2-Testbetrieb zu und autorisiert dessen Entfernung. | Nach Freigabe Queue-Count direkt vor Mutation prüfen und nur die genehmigte DEV2-Queue leeren; bei geänderter Nachrichtenzahl stoppen. Kein Receive/Redrive. |
| Health Public Bucket `ris-dev2-dev-health-public` | 2 Versionen, 0 Delete Marker, 1,004 Bytes; historische Hinweise auf Terraform-generierte Projektion, keine Bindung an genau diese Versionen. Bucket hat kein `force_destroy`. | Owner bestätigt, dass beide Versionen reproduzierbare DEV2-Statusprojektionen sind und gelöscht werden dürfen. | Nach Freigabe die zwei Version-IDs gezielt aus Metadaten ermitteln und nur diese löschen; danach 0 Versionen/Marker verifizieren, damit der Bucket-Delete im frischen Plan ausführbar ist. Keine Keys/Inhalte in dieses Paket aufgenommen. |
| Root Data Bucket `ris-dev2-dev-data` | 0 Versionen/Marker; kein Runtime-Caller im Repository; keine externe Bucket-Policy/Replication/Access-Points/Logging-Konfiguration beobachtet. DEV2-Lambda/IAM hat noch S3-Berechtigungen; diese Rollen liegen im selben Workspace. | Keine erneute allgemeine Zweckanalyse. Die übergeordnete DEV2-Destroy-Freigabe muss den exakten Bucket-Delete einschließen; installer-seitige Exklusivitäts-/State-Prüfung bleibt zwingend. | Exakter Bucket-Delete nur über den bestehenden Installer-Plan; keine manuelle Löschung. |

## B. CloudTrail-Aufbewahrung und Archivierung

| Ressource | Vorhandene Evidence | Zur Freigabe vorzulegende Entscheidung |
|---|---|---|
| Trail `ris-dev2-trail`; Bucket `ris-dev2-cloudtrail-262370457690` | 11.853 Versionen, 0 Delete Marker, 23.675.123 Bytes, Zeitraum 16.11.–05.12.2026; keine Lifecycle-Ablaufregel. Trail aktiv, Multi-Region, Management Events. | Audit Owner legt erforderliche Aufbewahrungsdauer und Ziel fest und wählt genau eine untenstehende Option. |
| Zweiter Trail `ris-agent-trail` / Bucket `ris-agent-cloudtrail-262370457690` | Aktiv und geteilt; Management-Event-Abdeckung ist kein Beweis identischer historischer Logs und kein genehmigtes Archivziel. | **Nicht** als Archivziel oder Ersatz ohne ausdrückliche Freigabe des Audit-/Shared-Resource-Owners verwenden. Er bleibt bestehen. |
| Vorhandene Dateiablage `archived-evidence/cloudtrail-v1/` | 374 Git-getrackte Dateien, lokal 577.793 Bytes; historische Evidence ordnet sie dem Mays-E2E-Testtrail im Konto `240571105849` zu, nicht dem aktuellen DEV2-Konto `262370457690`. | Kein automatisches Ziel. Wiederverwendung würde DEV2-Auditlogs in das Git-Repo aufnehmen; explizite Freigabe für Ziel, Repository-Zugriff und Retention wäre erforderlich. |

**Option 1 — bevorzugte Erhaltung, falls Audit Owner sie bestätigt:** ein bereits
genehmigtes vorhandenes Archivziel benennen (kein neues dauerhaftes AWS-System),
alle 11.853 Versionen versionstreu dorthin kopieren, Anzahl/Bytes und
SHA-256-Manifest verifizieren, anschließend den DEV2-Quell-Bucket leeren und
0 Versionen/Marker read-only bestätigen. Die `archive-and-source-emptied`
Disposition darf erst danach referenziert werden. Falls das vorhandene
Git-Archivziel gewünscht wird, müssen Git-Ablage der Logs und deren Retention
explizit eingeschlossen sein.

**Option 2 — nur bei ausdrücklicher Audit-Freigabe:** permanente Löschung der
11.853 Versionen genehmigen; geplante Operationen sind `ris-dev2-trail`
kontrolliert stoppen, finale Zustellung abwarten, alle Quellversionen entfernen
und vollständige Leerung verifizieren. Der `ris-agent-trail` wird nicht
gestoppt. Danach kann die Referenz `delete-approved-and-source-emptied`
verwendet werden. Es wurde keine Option ausgewählt oder ausgeführt.

## C. Einmalige Freigabeantwort

Bitte in einer Antwort/Change-Referenz vollständig ausfüllen:

```text
DEV2-Teardown-Referenz:
Data Owner: genehmigt / abgelehnt
  - RIS DynamoDB-Testbestände einschließlich tenantloser WorkItem, Offer und 4 Catalog-Seeds:
  - alle 13 Orders-Zeilen, insbesondere 25./26./28.11.2026:
  - aktueller Cognito-User ist DEV2-Testidentität und darf gelöscht werden: ja/nein
  - eine aktuelle DEV2-DLQ-Nachricht darf entfernt werden: ja/nein
  - beide Health Public Versionen dürfen gelöscht werden: ja/nein
Root Data `ris-dev2-dev-data`: exakter DEV2-Bucket-Delete im Plan genehmigt: ja/nein
CloudTrail Audit Owner: Option 1 oder Option 2
  - Aufbewahrungsdauer:
  - genehmigtes vorhandenes Archivziel (bei Option 1):
  - Archivzugriff/Retention bzw. permanente Löschung (Option 2):
CloudTrail Shared-Resource Owner (falls Ziel geteilt): genehmigt / n.a.
Freigabe-Referenz(en) für Installer:
```

Teilfreigaben autorisieren keine Teillöschung. Bei Ablehnung oder nicht
zuordenbaren Daten bleiben die betreffenden Ressourcen erhalten und der
Gesamtplan bleibt blockiert.

## D. Fortsetzung nach vollständiger Freigabe

1. Nur die genehmigten, exakt zugeordneten DynamoDB-/Cognito-/DLQ-/Health-
   Bereinigungen durchführen. CloudTrail-Archivmanifest/Integrität sichern und
   Quellbucket auf 0 Versionen/Marker prüfen. Bei abweichenden Metadaten,
   Zählungen oder nicht freigegebenen Datensätzen sofort stoppen.
2. Mit demselben Installer und verifizierter Identität/Workspace den frischen
   `destroy --plan-only --no-composite` ausführen. State Serial/Lineage,
   vollständigen Löschumfang und neuen Hash prüfen; Plan erneut zur
   Destroy-Freigabe vorlegen.
3. Erst nach dieser separaten Freigabe Destroy ausführen. Danach
   Neuinstallation/Packages vorbereiten und Apply-Plan/Freigabe separat
   einholen; vereinbarte Live-Abnahme durchführen und Nachweise sichern.
4. Abschließenden DEV2-Destroy über denselben Plan-/Owner-Freigabeprozess
   vorbereiten und separat freigeben lassen.

## E. Owner-Entscheidung und gezielte DEV2-Testdatenbereinigung (Execution-05)

Am 2026-12-05 erteilte der Owner im Auftrag
`RIS-DEV2-LIFECYCLE-EXECUTION-05` die Freigabe für die 29 RIS-DynamoDB-
Einträge, 13 Orders-Einträge, die bestätigte DEV2-Cognito-Testidentität, die
DEV2-DLQ-Testnachricht und beide DEV2-Health-Public-Versionen. Root Data ist
nur nach bestätigter exklusiver DEV2-Zuordnung, Nichtnutzung und Leerstand
freigegeben. CloudTrail-Quellversionen bleiben bis zur Archivverifikation und
separaten ausdrücklichen Freigabe geschützt.

Nach AWS-Identitätsprüfung (Konto `262370457690`, principal `devnemo`) und
gezielter Read-only Vorprüfung wurden im selben Konto/Region `eu-central-1`
gelöscht:

- RIS DynamoDB: `ris-dev2-dev-api-profiles` 5, `ris-dev2-dev-entitlements` 2,
  `ris-dev2-dev-partner-applications` 2, `ris-dev2-dev-work-items` 15,
  `ris-dev2-dev-offers` 1, `ris-dev2-dev-agent-catalog` 4;
- Orders DynamoDB `ris-dev2-mays-orders`: 13;
- Cognito Pool `eu-central-1_OYN9QiHc5`: genau 1 User;
- Queue `ris-dev2-dev-dlq`: vor Mutation 1 sichtbar, 0 in-flight; die Queue
  wurde gepurged.

Nachprüfung: alle sieben Tabellen 0 Items (stark konsistenter Scan), Cognito
Pool 0 User, DLQ approximate visible/not-visible beide 0. Es wurden keine
Datensatzinhalte oder Identifikatoren in dieses Repository geschrieben.

## F. Aktueller Blocker und S3-Preflight-Abweichungen

Die targeted Read-only Prüfung bestätigte AWS Konto `262370457690`, Region
`eu-central-1` und Workspace `ris-dev2`. Direkte Terraform-State-Befehle im
Repo-Root waren mangels lokal initialisiertem Backend nicht aussagekräftig.
Über den vorgeschriebenen Installer-`state pull` mit dokumentiertem Backend
(`ris-dev2-tf-state-dev`, Key `env:/ris-dev2/dev/terraform.tfstate`, Lock
`ris-dev2-tf-lock`) wurde der Remote-State gelesen: Lineage
`a0bd361d-5cd1-a207-a8c0-e6888f0be082`, Serial 79, 288 Resource-Blöcke. Der
State bindet `ris-dev2-dev-data` und `ris-dev2-dev-health-public` an exakt
benannte DEV2-Ressourcen. Das bestätigt State-Zuordnung, aber nicht die
Leerstandsbedingung für Root Data.

Außerdem weichen die aktuellen S3-Zählungen von der übernommenen Evidence ab:

- `ris-dev2-dev-health-public`: 2 aktuelle Objekte (`health.html`,
  `public-status.json`, jeweils Null-Version) **plus 1 Delete Marker**;
- `ris-dev2-dev-data`: 1 Null-Version plus 1 Delete Marker statt leer;
- beide Buckets befinden sich in `eu-central-1`.

Es wurden keine Versionen oder Marker gelöscht. Health-Versionen bleiben
freigegeben, aber die zusätzliche Marker-Lage muss vor jeder S3-Mutation
aufgelöst werden. Root Data erfüllt die ausdrücklich erforderliche
Leerstandsbedingung aktuell nicht und bleibt geschützt. Ein frischer
plan-only Destroy ist zusätzlich bis zur CloudTrail-Archivierung und
Source-empty-Verifikation gesperrt.

## G. CloudTrail-Archivierungsvorschlag — noch nicht genehmigt

**Vorgeschlagener Weg:** neuer, ausschließlich für diesen DEV2-Archivlauf
bestimmter S3-Bucket im selben Konto `262370457690` und derselben Region
`eu-central-1`. Kein Fremdkonto, keine Git-Ablage und keine Änderung am aktiven
`ris-agent-cloudtrail`. Der Bucket wäre privat (alle vier S3 Block Public
Access Schalter), SSE-S3 verschlüsselt, HTTPS-only per Bucket Policy und
versioniert. Speicherklasse S3 Standard ermöglicht unmittelbare
Wiederherstellung ohne Retrieval-Wartezeit. Die zusätzliche Bucket-Ressource
würde erst nach ausdrücklicher Owner-/Audit-Owner-Freigabe erstellt; es gibt
keine automatische Ablaufregel oder dauerhafte Infrastruktur ohne Retention-
Entscheidung.

**Ablauf nach Freigabe:** finale Zustellung und Stop-Zeitpunkt des ausschließlich
DEV2-Trails abwarten; alle Quellversionen (nicht nur aktuelle Objekte) samt
CloudTrail-Digest-Dateien und erforderlichen Metadaten unter eindeutigen
Key-/Version-ID-Pfaden kopieren. Ein außerhalb Git gespeichertes Manifest
enthält Quell-Key, Version-ID, Größe, Änderungszeit, Ziel-Key und SHA-256.
Vollständigkeit wird durch Anzahl-/Byte-Abgleich über alle 11.853 Versionen
verifiziert; Integrität durch SHA-256 der Quelle und jedes erneut gelesenen
Zielobjekts; Zugriffsschutz durch Prüfung von Encryption, Public Access Block,
Bucket Policy und Principal-Zugriff; Wiederherstellbarkeit durch vollständigen
Rücklese-/Hash-Test in einen temporären lokalen Prüfpfad. Danach erfolgt ein
separater, expliziter Owner-Auftrag für Quellversionen; bis dahin bleibt der
DEV2-Quellbucket unverändert.

**Retention/Freigaben:** konkrete Dauer und ggf. regulatorische Sperrfrist sind
nicht bekannt. Owner/Audit Owner müssen Retention (Vorschlag zur Entscheidung:
7 Jahre, nicht vorab gesetzt), Bucket-Name/Schutz, Zugriffskreis und spätere
Löschung bzw. Lifecycle-Transition ausdrücklich festlegen. S3 Object Lock ist
nicht vorgeschlagen, weil die notwendige Dauer/Compliance-Mode-Entscheidung
fehlt und Object Lock die Bucket-Erstellung beeinflusst.

**Grobe Kostenannahme:** 23,675,123 Bytes entsprechen ca. 0.022 GiB. Bei
angenommenen, nicht live verifizierten S3-Standard-Richtwerten von
`$0.023/GB-Monat`, `$0.005/1,000 PUT/COPY` und `$0.0004/1,000 GET` ergeben
11,853 Kopien ca. **$0.06 einmalig** an PUT-Anfragen, 11,853 vollständige
Verifikationslesungen ca. **$0.005**, sowie ca. **$0.0005 pro Monat** für die
Archivbytes (ohne Retention-bedingte weitere Kosten). Listen/Manifest-Requests
und Datenübertragung sind in dieser Rundschätzung nicht eingepreist; gleicher
Region-Zugriff vorausgesetzt. Vor Freigabe sind die konkreten Regionstarife im
AWS Pricing Calculator zu bestätigen. Neue Bucket-Kosten sind nicht pauschal
eingerechnet; bezahlt wird die tatsächliche Speicherung, solange das Archiv
aufbewahrt wird. Keine Ressourcen wurden angelegt.

**Zur Entscheidung:** genehmigter Archiv-Bucket-Name/Erstellung, Retention,
Zugriffskreis und Kostenlimit; separate Freigabe für Trail-Stop; und erst nach
vollständiger Archivprüfung eine weitere ausdrückliche Quelllöschfreigabe.

Bis diese Blocker und Freigaben geklärt sind: keine S3-Mutation, keine
CloudTrail-Archivierung oder Trail-Änderung, kein Destroy/Apply, keine
Pin-Aktivierung und kein Main-Merge.
