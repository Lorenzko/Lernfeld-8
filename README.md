# Lernfeld-8

[![Tests](https://github.com/Lorenzko/Lernfeld-8/actions/workflows/tests.yml/badge.svg)](https://github.com/Lorenzko/Lernfeld-8/actions/workflows/tests.yml)

Systemmonitoring in Python: Messwerte erfassen (Speicherplatz, RAM, CPU, Prozesse, Benutzer), mit Soft- und Hardlimit prüfen, Alarm ins Log und per Mail, Sammelstelle (Zentrale) mit Weboberfläche und eine GUI, die alle Skripte startet.

## Team

| Name       | Rolle          |
|------------|----------------|
| Mert       | Scrum Master   |
| Thilo      | Sprint Planner |
| Vincent A. | Protokollant   |
| Vincent K. | Developer      |
| Maik       | Tester / QA    |

## Ordnerstruktur

```text
Lernfeld-8/
├── Start.bat                     Doppelklick: startet die GUI (installiert psutil bei Bedarf)
├── gui/
│   └── gui_start.py              GUI: ein Reiter pro Skript, Live-Ausgabe, "Alle starten"
├── skripte/                      einzelne Messwert-Skripte
│   ├── prozess_anzahl.py         Anzahl laufender Prozesse (Messwert 2)
│   ├── ram_auslastung.py         RAM-Werte (früher "Belastungs Skript")
│   └── speicher_warnung.py       Speicherplatz C: mit Soft-/Hardlimit (früher "Warnung Skript.py")
├── client-monitoring/            Monitoring mit Alarm, Zentrale, VMs und Docker (siehe eigenes README)
│   ├── client_check.py           alle Messwerte, Text oder JSON
│   ├── monitor.py                Limits prüfen, Log, Mail, Meldung an Zentrale
│   ├── monitor.ini               Grenzwerte und Einstellungen
│   └── zentrale/zentrale.py      Webserver (Port 8000) + SQLite
├── tests/                        Unit- und Integrationstests (laufen automatisch auf GitHub)
├── docs/
│   ├── Code-Erklaerung.md        jede Codezeile erklärt
│   └── Projektplan.md            Stand der Issues und nächste Schritte
├── .github/workflows/tests.yml   GitHub Actions: Tests bei jedem Push
├── requirements.txt              benötigte Pakete (psutil)
└── requirements-dev.txt          zusätzlich für Entwicklung und Tests (pytest, ruff)
```

## Schnellstart

```bash
py -m pip install -r requirements.txt
py skripte/prozess_anzahl.py            # Anzahl laufender Prozesse
py skripte/ram_auslastung.py            # RAM-Auslastung
py client-monitoring/client_check.py -h # Hilfe zu allen Parametern
```

Oder einfach **`Start.bat`** doppelklicken. Dann öffnet sich die GUI mit allen Skripten.

## Tests

```bash
py -m pip install -r requirements-dev.txt
py -m pytest -v
```

Die Tests liegen in `tests/`:

| Datei | prüft |
|---|---|
| `test_speicher_warnung.py` | Prozentrechnung, Hardlimit-Warnung + Aktion, keine Warnung unter dem Softlimit |
| `test_prozess_anzahl.py` | Zählen der Prozesse, häufigste Programme, echter Wert > 0 |
| `test_client_monitoring.py` | `bewerte()` (OK/Soft/Hard), Simulation per Kommandozeile, Eingabeprüfung der Zentrale |
| `test_integration.py` | startet eine echte Zentrale, ruft `monitor.py` auf und prüft, ob die Meldung ankommt |

### Automatisch auf GitHub (CI)

Bei **jedem Push und jedem Pull Request** startet GitHub Actions den Workflow [`tests.yml`](.github/workflows/tests.yml). Er prüft unter **Windows und Linux** mit **Python 3.12 und 3.13**:

1. Code-Prüfung mit `ruff` (Syntaxfehler, undefinierte Namen, ungenutzte Importe)
2. alle Tests mit `pytest`
3. Smoke-Test: Die Skripte werden einmal ausgeführt.

Das Ergebnis steht im Reiter **Actions** und als grüner bzw. roter Haken am Commit oder Pull Request. Der Badge oben zeigt den Stand von `main`.
