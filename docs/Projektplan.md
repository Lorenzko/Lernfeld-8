# Projektplan Lernfeld-8

Stand: 15.12.2026 · 25 offene Issues, davon sind **16 durch vorhandenen Code bereits erledigt oder doppelt**. Wirklich offen sind noch **9 Punkte**, vor allem Messwert 3, die grafische Auswertung, Diagramme und die Abschlussdoku.

## Stand der Issues

### Mit Pull Request „CI + Ordnerstruktur“ erledigt (schließen sich beim Merge automatisch)

| Issue | Titel | erledigt durch |
|---|---|---|
| #29 | GitHub Actions | `.github/workflows/tests.yml`: Tests bei jedem Push, Windows + Linux |
| #26 | Erster automatisierter Test | pytest, `tests/test_client_monitoring.py` prüft die Schwellenwerte |
| #13 | Python-Projektstruktur erstellen | Ordner `skripte/`, `gui/`, `tests/`, `docs/`, `requirements.txt`, `pyproject.toml` |
| #4 | Projektstruktur Anlegen | doppelt zu #13 |

### Schon erledigt, kann geschlossen werden

| Issue | Titel | erledigt durch |
|---|---|---|
| #7 | Messwert 2 (Prozesse) | `skripte/prozess_anzahl.py`, `client_check.py -c procs` |
| #8 | Aktive User Ermittlungen | `client_check.py -c users` |
| #15 | Systeminformation erfassen | `client_check.py`: CPU, RAM, Platte, Prozesse, Benutzer |
| #16 | Erste Unit-Tests erstellen | `tests/test_speicher_warnung.py`, `tests/test_prozess_anzahl.py` |
| #20 | Zweistufige Prüfung | Soft-/Hardlimit in `speicher_warnung.py` und `monitor.py` (`monitor.ini`) |
| #21 | Softlimit Warnung | `monitor.py`: WARNING in Konsole und `monitor.log` |
| #22 | Hardlimit Warnung | `monitor.py`: CRITICAL mit Zeitstempel im Log + Mail |
| #23 | Übergabe der Messwerte | `monitor.py` gibt Wert, Limits und Text an Mail und Zentrale weiter |
| #25 | Hilfe Parameter | `-h` bei `client_check.py`, `monitor.py`, `prozess_anzahl.py` (argparse) |
| #9 | Log Features | Log mit Datum, Uhrzeit, Stufe und Hostname |
| #3 | Client Monitoring einbinden | Zabbix + Zentrale in `client-monitoring/` inkl. Auswertung (PDF) |
| #12 | GitHub Repository einrichten | doppelt zu #5 (geschlossen) |
| #2 | test2 | Test-Issue, schließen |

### Noch offen

| Issue | Titel | was fehlt noch | zuständig |
|---|---|---|---|
| #27 | Messwert 3: RAM je Prozess | Top-Prozesse nach RAM-Verbrauch (`psutil.process_iter(["memory_percent"])`), in `client_check.py` + Limit in `monitor.ini` | vknth |
| #30 | Messdaten grafisch darstellen | Verlauf aus `monitor.log` bzw. Zentrale `/api/verlauf` als Diagramm (matplotlib oder Reiter in der GUI) | Rainy-cell-ctrl |
| #24 | Kommandozeilenparameter | Limits per Parameter setzen, z. B. `monitor.py --soft ram=70 --hard ram=90` (Auswahl per `-c` gibt es schon) | offen |
| #28 | Aktivitäts-/Sequenzdiagramm | Ablauf Messung → Bewertung → Log → Mail → Zentrale als Diagramm in `docs/` | offen |
| #11 | Testung in einer Testumgebung | Endtest auf den VMs (`demo.ps1 alarm`) dokumentieren, Screenshots | vknth |
| #31 | README fertigstellen | Installation, Aufruf und Struktur sind drin. Es fehlen Beispiele und das Protokoll vom Endtest aller Anforderungen. | offen |
| #14 | SDLC planen und dokumentieren | Phasen, MoSCoW, Testkonzept, Pipeline beschreiben (Aufgabe aus Moodle) | offen |
| #18 | Englisch Dialog | Inhalt unklar, Beschreibung ergänzen | Lorenzko |
| – | `speicher_warnung.py` vereinheitlichen | läuft nur unter Windows (`C:\` fest), andere Limits als `monitor.py` (50/80 vs. 85/95), schreibt kein Log | offen |

## Grober Plan

### Phase 1: Aufräumen (diese Woche)
1. PR „CI + Ordnerstruktur“ reviewen und mergen, damit #29, #26, #13 und #4 geschlossen werden
2. Die 13 erledigten Issues oben mit kurzem Kommentar schließen
3. Für jedes offene Issue eine verantwortliche Person eintragen (Assignee)

### Phase 2: Fehlende Funktionen
1. **#27 Messwert 3** (RAM je Prozess) + Test
2. **#24 Limits per Kommandozeile**
3. **`speicher_warnung.py`** an `monitor.py` angleichen (Linux, Log, gleiche Limits) oder in `monitor.py` aufgehen lassen
4. **#30 Grafik** aus Log/Zentrale

Jede Funktion kommt mit eigenem Test in `tests/`, damit die CI sie automatisch prüft.

### Phase 3: Doku und Abgabe
1. **#28** Sequenz-/Aktivitätsdiagramm
2. **#14** SDLC-Dokumentation (inkl. CI-Pipeline aus diesem PR)
3. **#11** Endtest in der Testumgebung mit Protokoll
4. **#31** README fertigstellen, **#18** Englisch-Dialog, Präsentation

### Spielregeln
- Jede Änderung über einen eigenen Branch und Pull Request, Merge nur bei grüner CI
- Pro Feature ein Test in `tests/`
- Issues im PR mit `Closes #Nummer` verknüpfen, dann schließen sie sich beim Merge
