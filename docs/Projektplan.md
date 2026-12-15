# Projektplan Lernfeld-8

Stand: 16.12.2026 · Mit dem Pull Request „Sprint 3“ sind alle Funktionen umgesetzt. Danach bleiben **2 Issues offen**: der Endtest auf den VMs (#11) und der Englisch-Dialog (#18).

## Stand der Issues

### Mit Pull Request „Sprint 3“ umgesetzt

| Issue | Titel | umgesetzt in |
|---|---|---|
| #27 | Messwert 3 (RAM je Prozess) | `skripte/ram_prozesse.py`, `client_check.py -c ramproc`, Limits 30/50 % in `monitor.ini` |
| #24 | Kommandozeilenparameter | `monitor.py --nur ram disk` (auswählen) und `--limit ram=70:90` (Limits setzen) |
| #30 | Messdaten grafisch darstellen | `gui/verlauf.py`: Verlauf aus `monitor.log` mit Soft-/Hardlimit, auch als Reiter in der GUI |
| #28 | Aktivitäts-/Sequenzdiagramm | `docs/Ablauf.md` |
| #14 | SDLC planen und dokumentieren | `docs/SDLC.md` mit Phasen, Pipeline-Sequenzdiagramm, QS, MoSCoW |
| #31 | README fertigstellen | Installation, Bedienung mit Beispielen, Anforderungen mit Nachweis, Doku-Links |

### Schon vorher erledigt (werden beim Merge mit geschlossen)

| Issue | Titel | erledigt durch |
|---|---|---|
| #29 | GitHub Actions | `.github/workflows/tests.yml` (PR #35) |
| #26 | Erster automatisierter Test | pytest, `tests/` (PR #35) |
| #13, #4 | Projektstruktur | Ordner `skripte/`, `gui/`, `tests/`, `docs/` (PR #35) |
| #7 | Messwert 2 (Prozesse) | `skripte/prozess_anzahl.py` (PR #34) |
| #8 | Aktive User | `client_check.py -c users` |
| #15 | Systeminformation erfassen | `client_check.py` |
| #16 | Erste Unit-Tests | `tests/test_speicher_warnung.py`, `tests/test_prozess_anzahl.py` |
| #20 | Zweistufige Prüfung | `monitor.py` + `monitor.ini` |
| #21 | Softlimit Warnung | `monitor.py`: WARNING in Konsole und Log |
| #22 | Hardlimit Warnung | `monitor.py`: CRITICAL im Log + Mail |
| #23 | Übergabe der Messwerte | `monitor.py` übergibt Wert, Limits und Text an Mail und Zentrale |
| #25 | Hilfe Parameter | `-h` in allen Skripten |
| #9 | Log Features | `monitor.log` mit Datum, Uhrzeit, Stufe und Hostname |
| #3 | Client Monitoring einbinden | Zabbix + Zentrale in `client-monitoring/` (PR #33) |
| #12 | GitHub Repository einrichten | doppelt zu #5 |
| #2 | test2 | Test-Issue |

### Danach noch offen

| Issue | Titel | was fehlt | zuständig |
|---|---|---|---|
| #11 | Testung in einer Testumgebung | Endtest auf den VMs (`demo.ps1 start`, `demo.ps1 alarm`): Mail in Mailpit, Anzeige in Zentrale und Zabbix, Screenshots ins Protokoll | vknth |
| #18 | Englisch Dialog | Inhalt klären und Beschreibung ergänzen | Lorenzko |

## Nächste Schritte

1. Pull Request „Sprint 3“ reviewen (Tester/QA) und mergen. Die oben gelisteten Issues schließen sich dann automatisch.
2. Endtest #11 auf den VMs durchführen und protokollieren.
3. Präsentation vorbereiten: Live-Demo mit `Start.bat` → „Alle starten“, Alarm simulieren, Verlauf zeigen, GitHub Actions zeigen.
4. Optional (Could-have): `speicher_warnung.py` vereinheitlichen (läuft nur unter Windows, eigene Limits 50/80 %), Continuous Deployment auf die VMs.

## Spielregeln

- Jede Änderung über einen eigenen Branch und Pull Request, Merge nur bei grüner CI
- Pro Feature ein Test in `tests/`
- Issues im Pull Request mit `Closes #Nummer` verknüpfen, dann schließen sie sich beim Merge
