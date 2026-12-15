# Software Development Life Cycle (SDLC) im Projekt Lernfeld-8 (#14)

Das Team arbeitet nach **Scrum** in Sprints. Jede Änderung läuft über Branch → Pull Request → automatische Tests (GitHub Actions) → Review → Merge in `main`. Dadurch ist jeder Stand auf `main` getestet und nachvollziehbar.

## Phasen und wie wir sie umsetzen

| SDLC-Phase | Umsetzung im Projekt | Werkzeug / Ergebnis |
|---|---|---|
| 1. Planung | Anforderungen als Issues, Priorität P0/P1, Einteilung in Sprints | GitHub Issues + ScrumBoard (Backlog, Sprint 2, Sprint 3, In progress, Done) |
| 2. Analyse | Messwerte, Grenzwerte und Alarmwege festlegen | Issues #6, #7, #27 (Messwerte), #10 (Schwellenwerte), [`docs/Projektplan.md`](Projektplan.md) |
| 3. Entwurf | Ablauf Messung → Bewertung → Log → Mail → Zentrale | [`docs/Ablauf.md`](Ablauf.md) (Aktivitäts- und Sequenzdiagramm) |
| 4. Entwicklung | Kleine Änderungen auf eigenen Branches, Commit + Push | Python 3.12/3.13, VS Code, Git, GitHub Desktop |
| 5. Test | Unit- und Integrationstests, automatisch bei jedem Push | `tests/`, pytest, [`.github/workflows/tests.yml`](../.github/workflows/tests.yml) |
| 6. Auslieferung | Merge in `main`, `Start.bat` startet alles, Clients per VM-Skripten | Pull Request, `client-monitoring/vms/` |
| 7. Betrieb / Monitoring | `monitor.py` jede Minute, Alarm per Mail, Zentrale, Verlauf | Aufgabenplanung bzw. cron, Zentrale :8000, `gui/verlauf.py` |
| 8. Wartung | Fehler und Wünsche als neue Issues, nächster Sprint | GitHub Issues |

## Rollen (Scrum)

| Rolle | Person |
|---|---|
| Scrum Master | Mert |
| Sprint Planner | Thilo |
| Protokollant | Vincent A. |
| Developer | Vincent K. |
| Tester / QA | Maik |

## Pipeline: vom Commit bis `main`

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Entwickler/in
    participant Lokal as Lokaler PC (VS Code, Git)
    participant GH as GitHub Repository
    participant CI as GitHub Actions (4 VMs)
    actor QA as Reviewer/in (QA)

    Dev->>Lokal: Code + Test schreiben, py -m pytest
    Dev->>Lokal: git commit (Feature-Branch)
    Lokal->>GH: git push (HTTPS :443)
    GH->>CI: Event "push" (HTTPS)
    CI->>GH: git checkout (HTTPS)
    CI->>CI: ruff, pytest, Smoke-Test (Windows + Ubuntu, Python 3.12 + 3.13)
    CI-->>GH: Status-Check grün / rot (REST API, HTTPS)
    Dev->>GH: Pull Request öffnen ("Closes #Nr")
    GH->>CI: Event "pull_request" → Tests erneut
    GH->>QA: Review anfordern
    QA->>GH: Review + Approve
    Dev->>GH: Merge in main
    GH->>CI: Event "push" auf main → Tests, Badge
    GH-->>Dev: verknüpfte Issues automatisch geschlossen
```

## Qualitätssicherung

Neben den automatischen Tests sichern diese Maßnahmen die Qualität:

1. **Statische Code-Prüfung** mit `ruff` in der CI (Syntaxfehler, undefinierte Namen, ungenutzte Importe)
2. **Vier-Augen-Prinzip**: Änderungen nur per Pull Request mit Review
3. **Status-Checks**: Merge nur bei grüner CI
4. **Testmatrix**: Windows und Linux, zwei Python-Versionen
5. **Code-Erklärung** ([`docs/Code-Erklaerung.md`](Code-Erklaerung.md)): jede Zeile dokumentiert, Auffälligkeiten als Liste
6. **Issues mit Akzeptanzkriterium**: Ein Issue wird über `Closes #Nr` im Pull Request geschlossen, also erst, wenn der Code in `main` ist

### Teststufen

| Stufe | Dateien | Was wird geprüft |
|---|---|---|
| Unit-Tests | `test_speicher_warnung.py`, `test_prozess_anzahl.py`, `test_client_monitoring.py`, `test_messwert3_parameter.py`, `test_verlauf.py` | einzelne Funktionen isoliert, Psutil per Mock ersetzt |
| Integrationstest | `test_integration.py` | echte Zentrale + `monitor.py` über HTTP |
| Smoke-Test | Schritt im Workflow | jedes Skript startet ohne Fehler |
| Systemtest | Endtest auf den VMs (#11) | Alarm per `demo.ps1 alarm`, Mail in Mailpit, Anzeige in Zentrale und Zabbix |

## Anforderungen nach MoSCoW (Aufgabe „CD-Pipeline“)

| Priorität | Anforderung | Stand |
|---|---|---|
| Must | Commit kommt automatisch in die Testumgebung (CI) | erledigt: `tests.yml` bei jedem Push |
| Must | Unit-Tests laufen automatisch in der CI | erledigt: pytest in 4 Kombinationen |
| Must | Sequenzdiagramm der Pipeline mit Entwicklung, QS und Protokollen | erledigt: Diagramm oben |
| Should | Mindestens drei QS-Maßnahmen neben den Tests | erledigt: siehe Liste oben |
| Should | Integrationstests laufen automatisch | erledigt: `test_integration.py` |
| Could | Automatisches Deployment in die Produktivumgebung (CD) | offen: z. B. Kopie auf die VMs nach Merge |
| Could | Monitoring der Produktivumgebung | teilweise: `monitor.py`, Zentrale, Zabbix (manuell gestartet) |
