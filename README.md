# Lernfeld-8

[![Tests](https://github.com/Lorenzko/Lernfeld-8/actions/workflows/tests.yml/badge.svg)](https://github.com/Lorenzko/Lernfeld-8/actions/workflows/tests.yml)

Systemmonitoring in Python: Messwerte erfassen (Speicherplatz, RAM, CPU, Prozesse, RAM je Prozess, Benutzer), mit Soft- und Hardlimit prüfen, Alarm ins Log und per Mail, Sammelstelle (Zentrale) mit Weboberfläche, Verlaufsgrafik und eine GUI, die alle Skripte startet.

## Team

| Name       | Rolle          |
|------------|----------------|
| Mert       | Scrum Master   |
| Thilo      | Sprint Planner |
| Vincent A. | Protokollant   |
| Vincent K. | Developer      |
| Maik       | Tester / QA    |

## Installation

Voraussetzung: Windows 10/11 oder Linux mit **Python 3.10 oder neuer**.

```bash
git clone https://github.com/Lorenzko/Lernfeld-8.git
cd Lernfeld-8
py -m pip install -r requirements.txt        # unter Linux: python3 -m pip ...
```

Am einfachsten: **`Start.bat` doppelklicken.** Sie installiert `psutil` bei Bedarf und öffnet die GUI mit allen Skripten.

## Ordnerstruktur

```text
Lernfeld-8/
├── Start.bat                     Doppelklick: startet die GUI
├── gui/
│   ├── gui_start.py              GUI: ein Reiter pro Skript, Live-Ausgabe, "Alle starten"
│   └── verlauf.py                Verlaufsgrafik: Live-Messung, Tooltip, Intervall und Grenzwerte einstellbar
├── skripte/
│   ├── prozess_anzahl.py         Messwert 2: Anzahl laufender Prozesse
│   ├── ram_prozesse.py           Messwert 3: welcher Prozess belegt wie viel RAM
│   ├── ram_auslastung.py         RAM gesamt / belegt
│   └── speicher_warnung.py       Messwert 1: Speicherplatz C: mit Soft-/Hardlimit
├── client-monitoring/            Monitoring mit Alarm, Zentrale, VMs und Docker (eigenes README)
│   ├── client_check.py           alle Messwerte, Text oder JSON
│   ├── monitor.py                Limits prüfen, Log, Mail, Meldung an Zentrale
│   ├── monitor.ini               Grenzwerte und Einstellungen
│   └── zentrale/zentrale.py      Webserver (Port 8000) + SQLite
├── tests/                        Unit- und Integrationstests (laufen automatisch auf GitHub)
├── docs/
│   ├── Ablauf.md                 Aktivitäts- und Sequenzdiagramm
│   ├── SDLC.md                   Vorgehen, Pipeline, Qualitätssicherung, MoSCoW
│   ├── Code-Erklaerung.md        jede Codezeile erklärt
│   └── Projektplan.md            Stand der Issues und nächste Schritte
├── .github/workflows/tests.yml   GitHub Actions: Tests bei jedem Push
├── requirements.txt              benötigte Pakete (psutil)
└── requirements-dev.txt          zusätzlich für Entwicklung und Tests (pytest, ruff)
```

## Bedienung mit Beispielen

Alle Skripte zeigen mit `-h` ihre Hilfe.

```bash
# Einzelne Messwerte
py skripte/prozess_anzahl.py                    # Anzahl laufender Prozesse + Top 5 Programme
py skripte/ram_prozesse.py --top 5              # die 5 größten RAM-Verbraucher
py skripte/speicher_warnung.py                  # Speicherplatz C: dauerhaft überwachen (Strg+C beendet)
py client-monitoring/client_check.py            # alle Werte auf einen Blick
py client-monitoring/client_check.py -c ram --json

# Monitoring mit Alarm
py client-monitoring/monitor.py                         # eine Prüfrunde, Exit-Code 0/1/2
py client-monitoring/monitor.py --intervall 60          # jede Minute
py client-monitoring/monitor.py --nur ram disk          # nur ausgewählte Messwerte
py client-monitoring/monitor.py --limit ram=70:90       # Limits für diesen Aufruf ändern
py client-monitoring/monitor.py --simuliere ram=97      # Alarm vorführen

# Zentrale und Grafik
py client-monitoring/zentrale/zentrale.py               # danach http://localhost:8000 öffnen
py gui/verlauf.py                                       # Verlauf + Live-Messung (Intervall im Fenster einstellbar)
py gui/verlauf.py --intervall 10 --ohne-messung        # andere Intervalle / nur anzeigen
```

Beispielausgabe von `monitor.py --simuliere ram=97`:

```text
2026-12-16 00:31:00 CRITICAL pc1 Arbeitsspeicher belegt in %: 97.0 [HARDLIMIT] (Soft 80 / Hard 95)
```

Die Standard-Grenzwerte stehen in [`client-monitoring/monitor.ini`](client-monitoring/monitor.ini). Jeder kann sie ohne Code für seinen Rechner ändern: in der Verlaufsgrafik über **Grenzwerte …**. Die eigenen Werte landen in `client-monitoring/monitor.local.ini`, die nicht ins Repo hochgeladen wird. Dort speichert die Grafik auch das Messintervall (**Messen alle … Sekunden/Minuten**).

## Anforderungen und Nachweis

| Anforderung | umgesetzt in | Nachweis |
|---|---|---|
| Messwert 1: Speicherplatz | `speicher_warnung.py`, `client_check.py -c disk` | `test_speicher_warnung.py` |
| Messwert 2: Prozesse | `prozess_anzahl.py`, `client_check.py -c procs` | `test_prozess_anzahl.py` |
| Messwert 3: RAM je Prozess | `ram_prozesse.py`, `client_check.py -c ramproc` | `test_messwert3_parameter.py` |
| Aktive Benutzer | `client_check.py -c users` | Smoke-Test |
| Zweistufige Prüfung, Soft-/Hardlimit | `monitor.py` + `monitor.ini` | `test_client_monitoring.py` |
| Log mit Datum, Uhrzeit, Hostname | `monitor.log` | `test_verlauf.py` (Log-Format) |
| Alarm per Mail mit Sperrzeit | `monitor.py` → SMTP (Mailpit) | Integrationstest, Endtest auf VMs |
| Kommandozeilenparameter, Hilfe `-h` | argparse in allen Skripten (`--nur`, `--limit`, `--top`) | `test_messwert3_parameter.py` |
| Grafische Darstellung | `gui/verlauf.py` (Live-Messung, Tooltip pro Punkt), Zentrale im Browser | `test_verlauf.py` |
| Einstellungen ohne Code | Intervall und Grenzwerte in `gui/verlauf.py`, `monitor.local.ini` | `test_einstellungen.py` |
| Automatische Tests | `.github/workflows/tests.yml` | Badge oben, Reiter **Actions** |

## Tests

```bash
py -m pip install -r requirements-dev.txt
py -m pytest -v
```

| Datei | prüft |
|---|---|
| `test_speicher_warnung.py` | Prozentrechnung, Hardlimit-Warnung + Aktion, keine Warnung unter dem Softlimit |
| `test_prozess_anzahl.py` | Zählen der Prozesse, häufigste Programme, echter Wert > 0 |
| `test_client_monitoring.py` | `bewerte()` (OK/Soft/Hard), Simulation, Eingabeprüfung der Zentrale |
| `test_messwert3_parameter.py` | Messwert 3, `--limit` und `--nur` |
| `test_verlauf.py` | Log-Parser, y-Achse, Tooltip und Live-Messung der Verlaufsgrafik |
| `test_einstellungen.py` | Intervall-Umrechnung, Prüfung der Grenzwerte, Speichern in `monitor.local.ini` |
| `test_integration.py` | startet eine echte Zentrale, ruft `monitor.py` auf und prüft, ob die Meldung ankommt |

### Automatisch auf GitHub (CI)

Bei **jedem Push und jedem Pull Request** startet GitHub Actions den Workflow [`tests.yml`](.github/workflows/tests.yml). Er prüft unter **Windows und Linux** mit **Python 3.12 und 3.13**:

1. Code-Prüfung mit `ruff` (Syntaxfehler, undefinierte Namen, ungenutzte Importe)
2. alle Tests mit `pytest`
3. Smoke-Test: Die Skripte werden einmal ausgeführt.

Das Ergebnis steht im Reiter **Actions** und als grüner bzw. roter Haken am Commit oder Pull Request. Der Badge oben zeigt den Stand von `main`. Wie das genau funktioniert und wie wir arbeiten: [`docs/SDLC.md`](docs/SDLC.md).

## Dokumentation

- [Ablauf (Diagramme)](docs/Ablauf.md)
- [SDLC, Pipeline und Qualitätssicherung](docs/SDLC.md)
- [Code-Erklärung, Zeile für Zeile](docs/Code-Erklaerung.md)
- [Projektplan und Stand der Issues](docs/Projektplan.md)
- [Client-Monitoring mit Zabbix, Zentrale und VMs](client-monitoring/README.md)
