# Lernfeld-8: Code Erklärung Zeile für Zeile

Stand: 11.12.2026 

Dieses Dokument erklärt **jede Codezeile** aller Python-Skripte im Repo [Lorenzko/Lernfeld-8](https://github.com/Lorenzko/Lernfeld-8) und der neuen Dateien (Prozess-Skript, GUI, Start.bat). Leere Zeilen und reine Kommentarzeilen (`# …` bzw. `rem …`) sind keine Befehle und werden übersprungen. Ein Befehl über mehrere Zeilen wird einmal zusammen erklärt.

## So hängen die Skripte zusammen


Start.bat ──startet──► gui/gui_start.py (GUI)
                          │ startet als eigene Prozesse und zeigt die Ausgaben live:
                          ├── skripte/prozess_anzahl.py     Anzahl laufender Prozesse
                          ├── skripte/ram_auslastung.py     RAM-Werte
                          ├── skripte/ram_prozesse.py       RAM je Prozess (Messwert 3)
                          ├── skripte/speicher_warnung.py   Speicherplatz C: überwachen (dauerhaft)
                          ├── gui/verlauf.py                Verlaufsgrafik aus monitor.log
                          ├── tests/  (pytest / unittest)   Unit- und Integrationstests
                          └── client-monitoring/
                              ├── client_check.py       Messwerte (psutil) ◄── importiert von monitor.py
                              ├── monitor.py            Limits prüfen, Log, Mail ──HTTP POST──┐
                              └── zentrale/zentrale.py  Webserver :8000, SQLite  ◄────────────┘


## Testergebnis TJ Rechner

| Skript | Ergebnis |
|---|---|
| skripte/prozess_anzahl.py |  356 laufende Prozesse, Exit 0 |
| skripte/ram_auslastung.py |  63,78 GB RAM gesamt, 38,3 % belegt |
| skripte/speicher_warnung.py |  läuft (C: 45,4 %, also unter dem Softlimit, keine Warnung) |
| Unit-Tests (test_warnung + test_prozess_anzahl) |  6 von 6 OK |
| client_check.py |  Text- und JSON-Ausgabe |
| monitor.py |  Exit 0 (echt), Exit 2 (simuliert RAM 97 %), Meldung an die Zentrale angekommen |
| zentrale/zentrale.py |  HTTP 201/200, Übersichtsseite erreichbar |
| gui_start.py + Start.bat |  „Alle starten“ startet alle 7 Skripte mit Live-Ausgabe |

Nicht getestet: `demo.ps1`, `docker-compose.yml` und die `vms/`-Skripte. Dafür wären Docker Desktop und Multipass mit drei VMs nötig, die auf dem PC nicht liefen. Sie werden am Ende abschnittsweise erklärt.

## Inhalt

- [skripte/prozess_anzahl.py](#skripteprozess_anzahlpy)
- [tests/test_prozess_anzahl.py](#teststest_prozess_anzahlpy)
- [skripte/speicher_warnung.py](#skriptespeicher_warnungpy-früher-warnung-skriptpy)
- [tests/test_speicher_warnung.py](#teststest_speicher_warnungpy-früher-test_warnungpy)
- [skripte/ram_auslastung.py](#skripteram_auslastungpy-früher-belastungs-skript)
- [client-monitoring/client_check.py](#client-monitoring-client-check-py)
- [client-monitoring/monitor.py](#client-monitoring-monitor-py)
- [client-monitoring/zentrale/zentrale.py](#client-monitoring-zentrale-zentrale-py)
- [gui/gui_start.py](#guigui_startpy)
- [Start.bat (neu)](#start-bat-neu)
- [Infrastruktur-Dateien (abschnittsweise)](#infrastruktur-dateien-abschnittsweise)
- [Gefundene Auffälligkeiten und Verbesserungsideen](#gefundene-auffälligkeiten-und-verbesserungsideen)


## skripte/prozess_anzahl.py

**Was macht das Skript?** Ermittelt die **Anzahl der laufenden Prozesse** und gibt sie aus. Als Zusatz listet es die Programme mit den meisten Prozessen (Standard: Top 5). Das ist die neue Aufgabe aus dem Sprint.

**Test auf deinem PC:**  läuft, Exit-Code 0. Auf deinem PC liefen beim Test 356 Prozesse.

```text
[2026-12-11 00:08:05] Host: DESKTOP-OKUCQBS
Laufende Prozesse: 356

Top 5 Programme nach Anzahl der Prozesse:
    85 x svchost.exe
    65 x opera.exe
    28 x msedgewebview2.exe
    11 x claude.exe
     7 x RuntimeBroker.exe
```

| Zeile | Code | Erklärung |
|---:|---|---|
| 1–9 | `"""`<br>`prozess_anzahl.py - ermittelt die Anzahl der laufenden Prozesse und gibt sie aus.`<br>`Aufruf:`<br>`    py prozess_anzahl.py          # Anzahl + die 5 Programme mit den meisten Prozessen`<br>`    py prozess_anzahl.py --top 10 # die 10 haeufigsten Programme anzeigen`<br>`Voraussetzung: pip install psutil`<br>`"""` | Docstring: sagt, was das Skript macht, wie es aufgerufen wird und dass `psutil` nötig ist. |
| 10 | `import argparse` | `argparse` für den optionalen Parameter `--top`. |
| 11 | `import socket` | `socket` für den Hostnamen. |
| 12 | `from collections import Counter` | `Counter` ist ein spezielles Dictionary zum Zählen: Jeder neue Schlüssel startet bei 0. |
| 13 | `from datetime import datetime` | `datetime` für den Zeitstempel. |
| 15 | `import psutil` | `psutil` liest die Prozesse des Betriebssystems aus. |
| 18 | `def anzahl_prozesse():` | Funktion `anzahl_prozesse`: Das ist die eigentliche Aufgabe. |
| 19 | `    """Gibt zurueck, wie viele Prozesse gerade laufen."""` | Docstring. |
| 20 | `    return len(psutil.pids())` | `psutil.pids()` gibt eine Liste aller Prozess-IDs zurück, `len()` zählt sie. Das Ergebnis ist die Anzahl laufender Prozesse. Das klappt unter Windows und Linux gleich, ohne Admin-Rechte. |
| 23 | `def haeufigste_programme(anzahl=5):` | Funktion `haeufigste_programme`: Zusatzinfo, welche Programme die meisten Prozesse haben (z. B. Chrome mit vielen Tabs). Standard sind 5 Einträge. |
| 24 | `    """Zaehlt, wie oft jeder Programmname vorkommt, und gibt die haeufigsten zurueck."""` | Docstring. |
| 25 | `    namen = Counter()` | Leerer Zähler. |
| 26 | `    for prozess in psutil.process_iter(["name"]):` | `process_iter(["name"])` geht alle Prozesse durch und liest dabei gleich deren Namen. Ein Prozess, der inzwischen beendet ist, wird automatisch übersprungen. |
| 27 | `        name = prozess.info["name"] or "(unbekannt)"` | Holt den Namen. Ist er leer (z. B. bei Systemprozessen ohne Rechte), wird „(unbekannt)“ genommen. |
| 28 | `        namen[name] += 1` | Erhöht den Zähler für diesen Namen um 1. |
| 29 | `    return namen.most_common(anzahl)` | `most_common(anzahl)` gibt die häufigsten Namen als Liste von Paaren (Name, Anzahl) zurück, absteigend sortiert. |
| 32 | `def main():` | Hauptprogramm. |
| 33 | `    parser = argparse.ArgumentParser(description="Zeigt die Anzahl laufender Prozesse an.")` | Parser mit Beschreibung für `-h`. |
| 34 | `    parser.add_argument("--top", type=int, default=5, help="wie viele Programme gelistet werden")` | Parameter `--top` (ganze Zahl, Standard 5): Wie viele Programme werden gelistet? Mit 0 wird die Liste abgeschaltet. |
| 35 | `    args = parser.parse_args()` | Parameter einlesen. |
| 37 | `    zeit = datetime.now().strftime("%Y-%m-%d %H:%M:%S")` | Aktuelle Zeit als Text. |
| 38 | `    print(f"[{zeit}] Host: {socket.gethostname()}")` | Kopfzeile mit Zeit und Hostname. |
| 39 | `    print(f"Laufende Prozesse: {anzahl_prozesse()}")` | **Ausgabe der Prozessanzahl**: Hier wird `anzahl_prozesse()` aufgerufen und das Ergebnis ausgegeben. |
| 41 | `    if args.top > 0:` | Wurde nicht `--top 0` angegeben … |
| 42 | `        print(f"\nTop {args.top} Programme nach Anzahl der Prozesse:")` | … kommt die Überschrift (mit Leerzeile davor, `\n`). |
| 43 | `        for name, menge in haeufigste_programme(args.top):` | Für jedes Paar aus Name und Anzahl: |
| 44 | `            print(f"  {menge:>4} x {name}")` | Ausgabe, z. B. `  42 x chrome.exe`. `:>4` richtet die Zahl rechtsbündig auf 4 Zeichen aus. |
| 47 | `if __name__ == "__main__":` | Nur bei direktem Start (nicht beim Import durch den Test) … |
| 48 | `    main()` | … wird das Hauptprogramm ausgeführt. |

---

## tests/test_prozess_anzahl.py

**Was macht das Skript?** Drei Unit-Tests für `prozess_anzahl.py`: zwei mit Attrappen (Mocks), einer gegen das echte System.

**Test auf deinem PC:**  alle 3 Tests OK (zusammen mit test_warnung.py: 6 Tests, 6 OK).

| Zeile | Code | Erklärung |
|---:|---|---|
| 1 | `"""Unit-Tests fuer prozess_anzahl.py (psutil wird durch Attrappen ersetzt)."""` | Docstring der Testdatei. |
| 2 | `import unittest` | Das Test-Framework `unittest`. |
| 3 | `from unittest import mock` | `mock` für Attrappen. |
| 5 | `import prozess_anzahl` | Importiert das zu testende Skript. Weil der Dateiname kein Leerzeichen hat, reicht ein normaler `import`. |
| 8 | `class ProzessTest(unittest.TestCase):` | Testklasse, erbt von `unittest.TestCase`. |
| 10 | `    def test_anzahl_zaehlt_alle_pids(self):` | Test 1: Wird richtig gezählt? |
| 11 | `        with mock.patch("psutil.pids", return_value=[1, 2, 3, 4]):` | Ersetzt `psutil.pids` durch eine Attrappe, die genau 4 PIDs zurückgibt. |
| 12 | `            self.assertEqual(prozess_anzahl.anzahl_prozesse(), 4)` | Die Funktion muss dann 4 liefern. |
| 14 | `    def test_haeufigste_programme(self):` | Test 2: Werden die häufigsten Programme richtig ermittelt? |
| 15 | `        prozesse = [mock.Mock(info={"name": n}) for n in ["chrome.exe", "chrome.exe", "svchost.exe", None]]` | Baut vier falsche Prozessobjekte: zweimal chrome.exe, einmal svchost.exe und einmal ohne Namen (`None`). |
| 16 | `        with mock.patch("psutil.process_iter", return_value=prozesse):` | Ersetzt `psutil.process_iter` so, dass es diese Attrappen liefert. |
| 17 | `            ergebnis = prozess_anzahl.haeufigste_programme(2)` | Ruft die Funktion für die Top 2 auf. |
| 18 | `        self.assertEqual(ergebnis[0], ("chrome.exe", 2))` | Platz 1 muss chrome.exe mit 2 Prozessen sein. |
| 19 | `        self.assertEqual(len(ergebnis), 2)` | Es dürfen genau 2 Einträge sein. |
| 21 | `    def test_echter_wert_ist_positiv(self):` | Test 3: ohne Attrappe gegen das echte System. |
| 23 | `        self.assertGreater(prozess_anzahl.anzahl_prozesse(), 0)` | Es muss mindestens 1 Prozess laufen, denn der Test selbst ist einer. |
| 26 | `if __name__ == "__main__":` | Nur bei direktem Start … |
| 27 | `    unittest.main()` | … alle Tests ausführen. |

---

## skripte/speicher_warnung.py (früher „Warnung Skript.py“)

**Was macht das Skript?** Überwacht dauerhaft den belegten Speicherplatz von Laufwerk C: und warnt ab 50 % (Softlimit) bzw. 80 % (Hardlimit). Es prüft alle 60 Sekunden und läuft endlos, bis es gestoppt wird.

**Test auf deinem PC:**  läuft unter Windows. Laufwerk C: ist zu 45,4 % belegt, also unter dem Softlimit von 50 %. Deshalb kommt außer der Startzeile keine Ausgabe, das ist korrekt. ⚠️ Unter Linux bricht das Skript ab (C:\ ist fest eingetragen).

```text
Überwache C:\ alle 60 s, Softlimit 50 %, Hardlimit 80 %
```

| Zeile | Code | Erklärung |
|---:|---|---|
| 5 | `import shutil       # Werkzeuge für Dateien und Laufwerke, hier: Speicherplatz abfragen` | Importiert das Modul `shutil`. Daraus wird später `shutil.disk_usage()` benutzt, um den Speicherplatz eines Laufwerks abzufragen. |
| 6 | `import time         # Zeitfunktionen, hier: time.sleep() zum Warten zwischen den Prüfungen` | Importiert das Modul `time`. Gebraucht wird `time.sleep()`, damit das Skript zwischen zwei Prüfungen wartet. |
| 7 | `import datetime     # Datum und Uhrzeit, hier: Zeitstempel in der Warnung` | Importiert das Modul `datetime`, um für die Warnmeldung das aktuelle Datum und die Uhrzeit zu erzeugen. |
| 12 | `PFAD = "C:\\"       # Das Laufwerk, das überwacht wird. "\\" ist ein normaler Backslash` | Legt die Konstante `PFAD` fest: Überwacht wird Laufwerk C:. Der Backslash wird doppelt geschrieben, weil `\` in Python-Strings ein Sonderzeichen (Escape) ist. **Hinweis:** Weil C: fest eingetragen ist, läuft das Skript nur unter Windows. Unter Linux (z. B. auf den VMs) bricht es mit `FileNotFoundError` ab. |
| 14 | `SOFTLIMIT = 50      # Ab 50 % belegtem Speicher gibt es eine erste, leise Warnung.` | Softlimit / Soft Limit: Ab 50 % belegtem Speicher kommt eine erste Warnung. |
| 15 | `HARDLIMIT = 80      # Ab 80 % belegtem Speicher gibt es die ernste Warnung.` | Hardlimit / Hard Limit: Ab 80 % belegtem Speicher kommt die ernste Warnung und `aktion()` wird aufgerufen. |
| 16 | `INTERVALL = 60      # Das Skript prüft alle 60 Sekunden.` | Prüfintervall / Check Interval: Alle 60 Sekunden wird erneut gemessen. |
| 22 | `def belegung_prozent(pfad):` | Definiert die Funktion `belegung_prozent`. Sie bekommt einen Laufwerkspfad und gibt die Belegung in Prozent zurück. |
| 25 | `    gesamt, belegt, frei = shutil.disk_usage(pfad)` | `shutil.disk_usage(pfad)` liefert drei Zahlen in Bytes (gesamt, belegt, frei). Mit *Tuple Unpacking* landen sie direkt in drei Variablen. |
| 27 | `    return belegt / gesamt * 100` | Rechnet belegt ÷ gesamt × 100 und gibt das Ergebnis als Prozentzahl (Kommazahl, float) zurück. |
| 30 | `def warnung(stufe, prozent):` | Definiert die Funktion `warnung`. Sie bekommt die Warnstufe (Text) und den Prozentwert. |
| 32 | `    zeit = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")` | Holt mit `datetime.datetime.now()` die aktuelle Zeit und formatiert sie mit `strftime` als Text, z. B. `2026-12-10 23:15:00`. |
| 34 | `    print(f"[{zeit}] {stufe}: Speicherplatz {prozent:.1f} % belegt")` | Gibt die Warnung als f-String aus. `{prozent:.1f}` zeigt die Zahl mit genau einer Nachkommastelle an. |
| 37 | `def aktion():` | Definiert die Funktion `aktion`. Sie ist ein Platzhalter für eine automatische Reaktion beim Hardlimit. |
| 40 | `    pass` | `pass` heißt „nichts tun“. Die Funktion ist absichtlich leer, bis das Team eine Reaktion festlegt. |
| 45 | `def main():` | Definiert das Hauptprogramm `main`. |
| 46 | `    print(f"Überwache {PFAD} alle {INTERVALL} s, Softlimit {SOFTLIMIT} %, Hardlimit {HARDLIMIT} %")` | Gibt beim Start einmal aus, was überwacht wird und welche Grenzwerte gelten. |
| 49 | `    while True:` | `while True:` startet eine Endlosschleife. Das Skript läuft, bis es mit Strg + C (oder dem Stopp-Button in der GUI) beendet wird. |
| 50 | `        prozent = belegung_prozent(PFAD)` | Ruft `belegung_prozent` für das Laufwerk C: auf und speichert das Ergebnis in `prozent`. |
| 52 | `        if prozent >= HARDLIMIT:` | Prüft zuerst das Hardlimit: Ist die Belegung 80 % oder mehr? |
| 54 | `            warnung("HARDLIMIT-WARNUNG", prozent)` | Wenn ja: Ausgabe der Warnung mit der Stufe „HARDLIMIT-WARNUNG“. |
| 55 | `            aktion()` | … und Aufruf der (noch leeren) Reaktion `aktion()`. |
| 56 | `        elif prozent >= SOFTLIMIT:` | `elif` = „sonst wenn“. Nur wenn das Hardlimit **nicht** erreicht ist, wird geprüft, ob die Belegung mindestens 50 % beträgt. Die Reihenfolge ist wichtig: Das höhere Limit wird zuerst geprüft. |
| 58 | `            warnung("SOFTLIMIT-WARNUNG", prozent)` | Dann kommt nur die Softlimit-Warnung, ohne Aktion. Unter 50 % gibt das Skript nichts aus. |
| 61 | `        time.sleep(INTERVALL)` | Wartet 60 Sekunden, dann beginnt die Schleife von vorn. |
| 66 | `if __name__ == "__main__":` | Diese Bedingung ist nur wahr, wenn die Datei direkt gestartet wird (`py "Warnung Skript.py"`). Lädt ein anderes Skript die Datei (z. B. der Test), ist sie falsch. |
| 67 | `    main()` | Startet dann das Hauptprogramm. |

---

## tests/test_speicher_warnung.py (früher test_warnung.py)

**Was macht das Skript?** Drei Unit-Tests für `Warnung Skript.py`: Prozentrechnung, Verhalten bei 85 % (Hardlimit) und bei 40 % (nichts).

**Test auf deinem PC:**  alle 3 Tests OK.

```text
test_belegung_wird_richtig_berechnet (test_warnung.SchwellenTest.test_belegung_wird_richtig_berechnet) ... ok
test_hardlimit_warnung_und_aktion (test_warnung.SchwellenTest.test_hardlimit_warnung_und_aktion) ... ok
test_keine_warnung_unter_softlimit (test_warnung.SchwellenTest.test_keine_warnung_unter_softlimit) ... ok
Ran 6 tests in 0.002s
OK
```

| Zeile | Code | Erklärung |
|---:|---|---|
| 4 | `import importlib.util   # Werkzeug, um eine Python-Datei per Pfad zu laden (wegen des Leerzeichens im Dateinamen)` | Importiert `importlib.util`. Damit lässt sich eine Python-Datei über ihren Pfad laden. Nötig, weil `import Warnung Skript` wegen des Leerzeichens im Dateinamen nicht geht. |
| 5 | `import unittest         # Das eingebaute Testmodul von Python` | Importiert `unittest`, das in Python eingebaute Test-Framework. |
| 6 | `from pathlib import Path  # Erleichtert den Umgang mit Dateipfaden` | Importiert die Klasse `Path` für bequeme, betriebssystemunabhängige Dateipfade. |
| 7 | `from unittest import mock # "mock" ersetzt echte Funktionen durch Attrappen, z. B. den echten Speicherzugriff` | Importiert `mock`. Damit werden echte Funktionen im Test durch Attrappen (Mocks) ersetzt. |
| 13 | `pfad = Path(__file__).resolve().parent.parent / "skripte" / "speicher_warnung.py"  # Pfad zum Skript im Ordner skripte/` | `Path(__file__).resolve()` ist der absolute Pfad dieser Testdatei. `.parent.parent` geht von `tests/` zurück ins Hauptverzeichnis, dann weiter nach `skripte/speicher_warnung.py`. |
| 14 | `spec = importlib.util.spec_from_file_location("warnung", pfad)  # Bauplan für das Modul erstellen, Name "warnung"` | Erstellt eine *Modul-Spezifikation* (Bauplan) für die Datei unter dem Modulnamen `warnung`. |
| 15 | `warnung = importlib.util.module_from_spec(spec)        # Leeres Modul aus dem Bauplan erstellen` | Erzeugt aus dem Bauplan ein noch leeres Modulobjekt. |
| 16 | `spec.loader.exec_module(warnung)                       # Den Code der Datei in das Modul ausführen` | Führt den Code der Datei in diesem Modul aus. Danach stehen alle Funktionen und Konstanten als `warnung.xyz` zur Verfügung. `main()` startet dabei nicht, wegen `if __name__ == "__main__"`. |
| 25 | `class SchwellenTest(unittest.TestCase):` | Definiert die Testklasse `SchwellenTest`. Sie erbt von `unittest.TestCase` und bekommt dadurch die Prüfmethoden (`assert…`). |
| 28 | `    def test_belegung_wird_richtig_berechnet(self):` | Test 1: Jede Methode, deren Name mit `test_` beginnt, wird automatisch als Test ausgeführt. |
| 31 | `        with mock.patch("shutil.disk_usage", return_value=(100, 85, 15)):` | Ersetzt `shutil.disk_usage` für die Dauer des `with`-Blocks durch eine Attrappe, die immer (100, 85, 15) zurückgibt. So hängt der Test nicht vom echten Laufwerk ab. |
| 34 | `            self.assertAlmostEqual(warnung.belegung_prozent("C:\\"), 85)` | Ruft die echte Funktion auf und prüft mit `assertAlmostEqual`, dass 85 herauskommt. Fast gleich genügt, weil Kommazahlen kleine Rundungsfehler haben können. |
| 38 | `    def test_hardlimit_warnung_und_aktion(self):` | Test 2: Bei 85 % müssen die Hardlimit-Warnung und die Aktion kommen. |
| 43–46 | `        with mock.patch.object(warnung, "belegung_prozent", return_value=85), \`<br>`             mock.patch.object(warnung, "warnung") as mock_warnung, \`<br>`             mock.patch.object(warnung, "aktion") as mock_aktion, \`<br>`             mock.patch.object(warnung.time, "sleep", side_effect=KeyboardInterrupt):` | Vier Attrappen gleichzeitig (der Backslash `\` am Zeilenende setzt die Zeile fort): `belegung_prozent` liefert immer 85. `warnung` und `aktion` werden durch Mocks ersetzt, die ihre Aufrufe mitzählen (`as mock_warnung`, `as mock_aktion`). `time.sleep` löst `KeyboardInterrupt` aus, damit die Endlosschleife nach der ersten Runde abbricht. |
| 50 | `            with self.assertRaises(KeyboardInterrupt):` | Erwartet, dass im Block ein `KeyboardInterrupt` auftritt. Kommt er, gilt das als Erfolg und der Test läuft weiter. |
| 51 | `                warnung.main()` | Startet das Hauptprogramm. Es läuft genau eine Runde und bricht dann bei `sleep` ab. |
| 55 | `            mock_warnung.assert_called_once_with("HARDLIMIT-WARNUNG", 85)` | Prüft, dass `warnung` genau einmal mit „HARDLIMIT-WARNUNG“ und 85 aufgerufen wurde. |
| 58 | `            mock_aktion.assert_called_once()` | Prüft, dass `aktion` genau einmal aufgerufen wurde. |
| 61 | `    def test_keine_warnung_unter_softlimit(self):` | Test 3: Unter dem Softlimit darf nichts passieren. |
| 63–66 | `        with mock.patch.object(warnung, "belegung_prozent", return_value=40), \`<br>`             mock.patch.object(warnung, "warnung") as mock_warnung, \`<br>`             mock.patch.object(warnung, "aktion") as mock_aktion, \`<br>`             mock.patch.object(warnung.time, "sleep", side_effect=KeyboardInterrupt):` | Gleicher Aufbau wie in Test 2, aber die Belegung ist 40 %. |
| 69 | `            with self.assertRaises(KeyboardInterrupt):` | Erwartet wieder den Abbruch durch `KeyboardInterrupt`. |
| 70 | `                warnung.main()` | Startet eine Runde von `main()`. |
| 73 | `            mock_warnung.assert_not_called()` | Prüft, dass **keine** Warnung ausgegeben wurde. |
| 74 | `            mock_aktion.assert_not_called()` | Prüft, dass **keine** Aktion ausgeführt wurde. |
| 79 | `if __name__ == "__main__":` | Läuft nur, wenn die Testdatei direkt gestartet wird. |
| 80 | `    unittest.main()  # Führt alle Tests in dieser Datei aus und zeigt das Ergebnis an` | `unittest.main()` sucht alle Testmethoden der Datei, führt sie aus und gibt das Ergebnis aus (OK oder FAILED). |

---

## skripte/ram_auslastung.py (früher „Belastungs Skript“)

**Was macht das Skript?** Liest einmal den Arbeitsspeicher (RAM) aus und gibt Gesamt, Verfügbar, Belegt und Auslastung aus. Es misst nur und erzeugt keine Last. Deshalb heißt es seit dem Umbau `ram_auslastung.py` statt „Belastungs Skript“.

**Test auf deinem PC:**  läuft, Exit-Code 0.

```text
Gesamt:     63.78 GB
Verfügbar:  39.36 GB
Belegt:     24.42 GB
Auslastung: 38.3 %
```

| Zeile | Code | Erklärung |
|---:|---|---|
| 3 | `import psutil` | Importiert `psutil` (process and system utilities). Die externe Bibliothek liest Systemwerte wie RAM, CPU und Prozesse aus. Sie muss einmal mit `pip install psutil` installiert werden. Das übernimmt die Start.bat. |
| 5 | `ram = psutil.virtual_memory()` | `psutil.virtual_memory()` fragt den Arbeitsspeicher ab und gibt ein Objekt mit den Feldern `total`, `available`, `used` und `percent` zurück. Es wird in `ram` gespeichert. |
| 7 | `print(f"Gesamt:     {ram.total / 1024**3:.2f} GB")` | Gibt den gesamten RAM aus. Die Werte kommen in Bytes, `/ 1024**3` rechnet in Gigabyte um (1024³ Bytes = 1 GB). `:.2f` zeigt zwei Nachkommastellen. |
| 8 | `print(f"Verfügbar:  {ram.available / 1024**3:.2f} GB")` | Gibt den verfügbaren RAM aus, also was Programme noch nutzen können. |
| 9 | `print(f"Belegt:     {ram.used / 1024**3:.2f} GB")` | Gibt den belegten RAM aus. |
| 10 | `print(f"Auslastung: {ram.percent} %")` | Gibt die RAM-Auslastung in Prozent aus. psutil rechnet sie schon fertig aus. |


---

## skripte/ram_prozesse.py (neu, Messwert 3)

**Was macht das Skript?** Zeigt, welche Prozesse wie viel Arbeitsspeicher belegen. Das ist Messwert 3 aus Issue #27. Für die Überwachung mit Soft- und Hardlimit gibt es zusätzlich `ramproc` in `client_check.py`: der RAM-Anteil des größten Prozesses, Limits 30/50 % in `monitor.ini`.

**Test:** `tests/test_messwert3_parameter.py` prüft Sortierung, Kürzung und das Überspringen von Prozessen ohne Zugriffsrechte.

| Zeile | Code | Erklärung |
|---:|---|---|
| 1–9 | `"""`<br>`ram_prozesse.py - Messwert 3: welche Prozesse belegen wie viel Arbeitsspeicher?`<br>`Aufruf:`<br>`    py skripte/ram_prozesse.py          # die 10 groessten RAM-Verbraucher`<br>`    py skripte/ram_prozesse.py --top 5  # nur die 5 groessten`<br>`Voraussetzung: pip install psutil`<br>`"""` | Docstring: Zweck (Messwert 3), Aufruf mit und ohne `--top` und die Voraussetzung `psutil`. |
| 10 | `import argparse` | `argparse` für den Parameter `--top`. |
| 11 | `import socket` | `socket` für den Hostnamen. |
| 12 | `from datetime import datetime` | `datetime` für den Zeitstempel. |
| 14 | `import psutil` | `psutil` liest Prozesse und Speicher aus. |
| 17 | `def ram_je_prozess(anzahl=10):` | Funktion `ram_je_prozess`: liefert die `anzahl` größten RAM-Verbraucher. |
| 18 | `    """Gibt die Prozesse mit dem groessten RAM-Anteil zurueck: Liste aus (Name, PID, Prozent, MB)."""` | Docstring mit dem Aufbau eines Eintrags: (Name, PID, Prozent, MB). |
| 19 | `    liste = []` | Leere Ergebnisliste. |
| 20 | `    for prozess in psutil.process_iter(["name", "pid", "memory_percent", "memory_info"]):` | `process_iter([...])` geht alle Prozesse durch und liest dabei gleich Name, Prozess-ID, RAM-Anteil in % und Speicherinfo. |
| 21 | `        info = prozess.info` | Die gelesenen Werte als Dictionary. |
| 22 | `        if info["memory_percent"] is None or info["memory_info"] is None:` | Fehlen die Speicherwerte, weil Windows den Zugriff auf einen Systemprozess verweigert … |
| 23 | `            continue  # kein Zugriff (z. B. Systemprozess ohne Rechte)` | … wird der Prozess übersprungen. |
| 24 | `        mb = info["memory_info"].rss / 1024**2` | `rss` (Resident Set Size) ist der Arbeitsspeicher, den der Prozess wirklich belegt, in Bytes. `/ 1024**2` rechnet in Megabyte um. |
| 25 | `        liste.append((info["name"] or "(unbekannt)", info["pid"], info["memory_percent"], mb))` | Eintrag als Tupel anhängen. Ein leerer Name wird zu „(unbekannt)“. |
| 26 | `    liste.sort(key=lambda eintrag: eintrag[2], reverse=True)` | Sortiert nach dem RAM-Anteil (drittes Feld, Index 2), größter zuerst (`reverse=True`). `lambda` ist eine kleine namenlose Funktion, die sagt, wonach sortiert wird. |
| 27 | `    return liste[:anzahl]` | Gibt nur die ersten `anzahl` Einträge zurück (*Slicing*). |
| 30 | `def main():` | Hauptprogramm. |
| 31 | `    parser = argparse.ArgumentParser(description="Zeigt, welche Prozesse wie viel RAM belegen (Messwert 3).")` | Parser mit Beschreibung für `-h`. |
| 32 | `    parser.add_argument("--top", type=int, default=10, help="wie viele Prozesse angezeigt werden")` | Parameter `--top`: wie viele Prozesse angezeigt werden, Standard 10. |
| 33 | `    args = parser.parse_args()` | Parameter einlesen. |
| 35 | `    ram = psutil.virtual_memory()` | RAM-Gesamtwerte für die Kopfzeile. |
| 36 | `    zeit = datetime.now().strftime("%Y-%m-%d %H:%M:%S")` | Aktuelle Zeit als Text. |
| 37 | `    print(f"[{zeit}] Host: {socket.gethostname()}")` | Kopfzeile mit Zeit und Hostname. |
| 38 | `    print(f"RAM gesamt: {ram.total / 1024**3:.1f} GB, belegt: {ram.percent} %\n")` | Gesamter RAM in GB und Auslastung in %. `\n` erzeugt eine Leerzeile. |
| 39 | `    print(f"Top {args.top} Prozesse nach RAM-Anteil:")` | Überschrift der Liste. |
| 40 | `    print(f"  {'RAM %':>6}  {'MB':>8}  {'PID':>7}  Name")` | Spaltenköpfe. `:>6` richtet rechtsbündig auf 6 Zeichen aus, damit die Spalten untereinander stehen. |
| 41 | `    for name, pid, prozent, mb in ram_je_prozess(args.top):` | Für jeden der größten Prozesse: |
| 42 | `        print(f"  {prozent:6.1f}  {mb:8.0f}  {pid:7}  {name}")` | Eine Zeile mit RAM-Anteil (eine Nachkommastelle), MB (ohne Komma), PID und Name. |
| 45 | `if __name__ == "__main__":` | Nur bei direktem Start (nicht beim Import durch den Test) … |
| 46 | `    main()` | … das Hauptprogramm ausführen. |
---

## client-monitoring/client_check.py

**Was macht das Skript?** Liest CPU, RAM, Plattenplatz, Prozessanzahl und angemeldete Benutzer per psutil aus, wahlweise als Text oder JSON. Die Messfunktionen nutzt auch `monitor.py`.

**Test auf deinem PC:**  läuft als Text und als JSON, Exit-Code 0.

```text
2026-12-11 00:08 Host: DESKTOP-OKUCQBS
  CPU-Auslastung in %: 17.2
  Plattenplatz belegt in %: 45.4
  Arbeitsspeicher belegt in %: 38.4
  Anzahl laufender Prozesse: 356
  Angemeldete Benutzer: Dark

{"zeit": "2026-12-11T00:08:12", "host": "DESKTOP-OKUCQBS", "werte": {"procs": 356}}
```

| Zeile | Code | Erklärung |
|---:|---|---|
| 1–13 | `"""`<br>`client_check.py - Proof of Concept fuer LF8 Szenario B, Aufgabe #3`<br>`Liest die Messwerte eines Clients per CLI aus (Windows und Linux).`<br>`Aufruf:`<br>`    python client_check.py                 # alle Werte`<br>`    python client_check.py -c cpu          # nur CPU-Auslastung`<br>`    python client_check.py -c disk         # nur Plattenplatz`<br>`    python client_check.py -c procs --json # Prozessanzahl als JSON`<br>`    python client_check.py -h              # Hilfe`<br>`Voraussetzung: pip install psutil`<br>`"""` | *Docstring* (Text in dreifachen Anführungszeichen): beschreibt, was das Skript macht, wie man es aufruft und was es voraussetzt. Er wird nicht ausgeführt, erscheint aber z. B. in `help()`. |
| 14 | `import argparse` | Importiert `argparse`, um Kommandozeilen-Parameter wie `-c cpu` oder `--json` auszuwerten. |
| 15 | `import json` | Importiert `json`, um die Ausgabe als JSON-Text zu erzeugen. |
| 16 | `import os` | Importiert `os`, um das Betriebssystem zu erkennen und Umgebungsvariablen zu lesen. |
| 17 | `import socket` | Importiert `socket`, um den Rechnernamen (Hostname) abzufragen. |
| 18 | `from datetime import datetime` | Importiert die Klasse `datetime` für Zeitstempel. |
| 20 | `import psutil` | Importiert `psutil` für die eigentlichen Messwerte. |
| 23 | `def cpu_percent():` | Definiert die Funktion `cpu_percent`. |
| 24 | `    """CPU-Auslastung in Prozent (gemessen ueber 1 Sekunde)."""` | Docstring der Funktion. |
| 25 | `    return psutil.cpu_percent(interval=1)` | Misst die CPU-Auslastung über 1 Sekunde (`interval=1`) und gibt sie in Prozent zurück. Ohne Intervall wäre der erste Wert ungenau. Deshalb dauert dieser Check 1 Sekunde. |
| 28 | `def disk_percent():` | Definiert die Funktion `disk_percent`. |
| 29 | `    """Belegter Plattenplatz des Systemlaufwerks in Prozent."""` | Docstring der Funktion. |
| 30 | `    pfad = os.environ.get("SystemDrive", "C:") + "\\" if os.name == "nt" else "/"` | Bestimmt das Systemlaufwerk. Unter Windows (`os.name == "nt"`) kommt es aus der Umgebungsvariable `SystemDrive` (meist `C:`) plus Backslash, unter Linux ist es `/`. Das ist ein *bedingter Ausdruck* (`A if Bedingung else B`). Anders als das Warnung-Skript läuft diese Funktion deshalb auf beiden Systemen. |
| 31 | `    return psutil.disk_usage(pfad).percent` | Fragt die Belegung des Laufwerks ab und gibt den Prozentwert zurück. |
| 34 | `def ram_percent():` | Definiert die Funktion `ram_percent`. |
| 35 | `    """Belegter Arbeitsspeicher in Prozent."""` | Docstring der Funktion. |
| 36 | `    return psutil.virtual_memory().percent` | Gibt die RAM-Auslastung in Prozent zurück. |
| 39 | `def process_count():` | Definiert die Funktion `process_count`. |
| 40 | `    """Anzahl der laufenden Prozesse."""` | Docstring der Funktion. |
| 41 | `    return len(psutil.pids())` | `psutil.pids()` liefert eine Liste mit allen Prozess-IDs (PIDs), `len()` zählt sie. Das Ergebnis ist die Anzahl laufender Prozesse. |
| 44 | `def ram_top_process():` | Funktion `ram_top_process`: **Messwert 3 (#27)**. |
| 45 | `    """RAM-Anteil des groessten Prozesses in Prozent (Messwert 3)."""` | Docstring. |
| 46 | `    anteile = (p.info["memory_percent"] or 0 for p in psutil.process_iter(["memory_percent"]))` | *Generator-Ausdruck*: Für jeden Prozess wird sein RAM-Anteil in Prozent geholt (`memory_percent`). Ist er bei einem Systemprozess ohne Zugriffsrechte `None`, zählt er als 0 (`or 0`). |
| 47 | `    return round(max(anteile, default=0), 1)` | `max(..., default=0)` liefert den größten Anteil, also den größten RAM-Verbraucher. `default=0` verhindert einen Fehler bei leerer Liste. `round(…, 1)` rundet auf eine Nachkommastelle. |
| 50 | `def logged_in_users():` | Definiert die Funktion `logged_in_users`. |
| 51 | `    """Namen der angemeldeten Benutzer (ohne Doppelte)."""` | Docstring der Funktion. |
| 52 | `    return sorted({u.name for u in psutil.users()})` | `psutil.users()` liefert alle Anmeldesitzungen. Die *Set Comprehension* `{u.name for u in …}` sammelt die Namen ohne Doppelte, `sorted()` macht daraus eine sortierte Liste. |
| 55–62 | `CHECKS = {`<br>`    "cpu": ("CPU-Auslastung in %", cpu_percent),`<br>`    "disk": ("Plattenplatz belegt in %", disk_percent),`<br>`    "ram": ("Arbeitsspeicher belegt in %", ram_percent),`<br>`    "procs": ("Anzahl laufender Prozesse", process_count),`<br>`    "ramproc": ("Groesster RAM-Verbraucher in %", ram_top_process),`<br>`    "users": ("Angemeldete Benutzer", logged_in_users),`<br>`}` | Das Dictionary `CHECKS` ordnet jedem Kurznamen (Schlüssel) ein Paar aus Anzeigetext und Funktion zu. Die Funktion steht **ohne** Klammern da, wird hier also nur hinterlegt, nicht aufgerufen. Neu ist `"ramproc"` für Messwert 3. `monitor.py` benutzt dieses Dictionary ebenfalls, und damit kann der neue Wert automatisch mit Limits geprüft werden. |
| 65 | `def main():` | Definiert das Hauptprogramm. |
| 66–68 | `    parser = argparse.ArgumentParser(`<br>`        description="Liest Messwerte eines Clients aus (PoC fuer LF8 Szenario B)."`<br>`    )` | Erzeugt den Parser für die Kommandozeile mit einer Beschreibung für die Hilfe (`-h`). |
| 69–72 | `    parser.add_argument(`<br>`        "-c", "--check", choices=list(CHECKS) + ["all"], default="all",`<br>`        help="welcher Wert gelesen wird (Standard: all)",`<br>`    )` | Parameter `-c` / `--check`: Erlaubt sind nur die Schlüssel aus `CHECKS` oder „all“. Standard ist „all“. |
| 73 | `    parser.add_argument("--json", action="store_true", help="Ausgabe als JSON")` | Parameter `--json`: ein Schalter. Ist er angegeben, wird `args.json` True. |
| 74 | `    args = parser.parse_args()` | Liest die tatsächlich übergebenen Parameter ein. |
| 76 | `    namen = list(CHECKS) if args.check == "all" else [args.check]` | Legt fest, welche Werte gemessen werden: bei „all“ alle Schlüssel, sonst nur der eine. |
| 77 | `    werte = {name: CHECKS[name][1]() for name in namen}` | *Dict Comprehension*: Für jeden Namen wird die hinterlegte Funktion aufgerufen (`CHECKS[name][1]()`), das Ergebnis landet in `werte`. |
| 79 | `    if args.json:` | Wurde `--json` angegeben … |
| 80–84 | `        print(json.dumps({`<br>`            "zeit": datetime.now().isoformat(timespec="seconds"),`<br>`            "host": socket.gethostname(),`<br>`            "werte": werte,`<br>`        }, ensure_ascii=False))` | … wird ein Dictionary mit Zeit, Hostname und Messwerten als JSON-Text ausgegeben. `ensure_ascii=False` lässt Umlaute lesbar. |
| 85 | `        return` | `return` beendet die Funktion. Die normale Textausgabe darunter entfällt dann. |
| 87 | `    print(f"{datetime.now():%Y-%m-%d %H:%M} Host: {socket.gethostname()}")` | Kopfzeile der Textausgabe mit Datum, Uhrzeit und Hostname. |
| 88 | `    for name in namen:` | Schleife über alle gemessenen Namen. |
| 89 | `        text, _ = CHECKS[name]` | Holt den Anzeigetext. Die Funktion wird mit `_` verworfen, weil sie hier nicht gebraucht wird. |
| 90 | `        wert = werte[name]` | Holt den gemessenen Wert. |
| 91 | `        if isinstance(wert, list):` | Ist der Wert eine Liste (das gilt nur für die Benutzer) … |
| 92 | `            wert = ", ".join(wert) or "(keine)"` | … wird sie zu einem Text mit Kommas verbunden. Bei einer leeren Liste wird „(keine)“ angezeigt. |
| 93 | `        print(f"  {text}: {wert}")` | Gibt Text und Wert eingerückt aus. |
| 96 | `if __name__ == "__main__":` | Startet `main()` nur bei direktem Aufruf, nicht beim Import durch `monitor.py`. |
| 97 | `    main()` | Aufruf des Hauptprogramms. |

---

## client-monitoring/monitor.py

**Was macht das Skript?** Die Alarmlogik: Misst alle Werte, vergleicht sie mit den Limits aus `monitor.ini`, schreibt ins Log, verschickt bei einem Hardlimit eine Mail (mit Sperrzeit gegen Mail-Flut), schickt eine Entwarnung und meldet alle Werte an die Zentrale. Exit-Code: 0 = OK, 1 = Softlimit, 2 = Hardlimit.

**Test auf deinem PC:**  Echtbetrieb: alles OK (Exit 0). Mit `--simuliere ram=97`: CRITICAL/HARDLIMIT (Exit 2). Die Alarm-Mail schlägt erwartungsgemäß fehl, weil Mailpit (Docker) nicht lief. Die Zentrale hat beide Meldungen angenommen.

```text
2026-12-11 00:08:18 INFO     Simulation aktiv: {'ram': 97.0}
2026-12-11 00:08:19 INFO     DESKTOP-OKUCQBS CPU-Auslastung in %: 19.4 [OK] (Soft 80 / Hard 95)
2026-12-11 00:08:19 INFO     DESKTOP-OKUCQBS Plattenplatz belegt in %: 45.4 [OK] (Soft 85 / Hard 95)
2026-12-11 00:08:19 CRITICAL DESKTOP-OKUCQBS Arbeitsspeicher belegt in %: 97.0 [HARDLIMIT] (Soft 80 / Hard 95)
2026-12-11 00:08:19 INFO     DESKTOP-OKUCQBS Anzahl laufender Prozesse: 356 [OK] (Soft 400 / Hard 600)
2026-12-11 00:08:23 ERROR    Alarm-Mail konnte nicht gesendet werden: [WinError 10061] No connection could be made because the target machine actively refused it
```

| Zeile | Code | Erklärung |
|---:|---|---|
| 1–27 | `"""`<br>`monitor.py - Alarmlogik fuer LF8 Szenario B`<br>`Misst die Werte des Clients (ueber client_check.py), vergleicht sie mit`<br>`Soft- und Hardlimit aus monitor.ini und reagiert:`<br>`    OK          -> Eintrag ins Log (INFO)`<br>`    Softlimit   -> Warnung ins Log (WARNING)`<br>`    Hardlimit   -> Log (CRITICAL) + Alarm-Mail per SMTP`<br>`                   (pro Wert nur eine Mail, bis er wieder normal ist oder die`<br>`                    Sperrzeit aus monitor.ini abgelaufen ist)`<br>`    Entwarnung  -> Wert faellt wieder unter das Hardlimit: Log + Entwarnungs-Mail`<br>`Zusaetzlich gehen alle Messwerte jeder Runde als JSON an die Zentrale`<br>`(zentrale/zentrale.py), die alle Clients an einer Stelle sammelt.`<br>`Aufruf:`<br>`    py monitor.py                       # einmal messen und pruefen`<br>`    py monitor.py --simuliere ram=97    # Testwert vorgeben (fuer Vorfuehrung)`<br>`    py monitor.py --intervall 60        # alle 60 Sekunden pruefen (Strg+C beendet)`<br>`    py monitor.py -h                    # alle Parameter mit Erklaerung anzeigen`<br>`Eigene Grenzwerte (z. B. aus der Verlaufsgrafik gespeichert) stehen in`<br>`monitor.local.ini neben monitor.ini. Sie ueberschreiben die Standardwerte und`<br>`werden nicht ins Repo hochgeladen.`<br>`Rueckgabewert (Exit-Code): 0 = alles OK, 1 = Softlimit, 2 = Hardlimit`<br>`"""` | Docstring: beschreibt die Alarmlogik (OK → Log, Softlimit → Warnung, Hardlimit → Log + Mail, Entwarnung), die Zentrale, die Aufrufvarianten (neu: `-h` zeigt alle Parameter) und die Exit-Codes 0/1/2. Neu ist der Hinweis auf `monitor.local.ini` für eigene Grenzwerte. |
| 28 | `import argparse` | `argparse`: wertet Kommandozeilen-Parameter aus (`--simuliere`, `--intervall`, `--config`). |
| 29 | `import configparser` | `configparser`: liest die INI-Datei `monitor.ini`. |
| 30 | `import json` | `json`: wandelt Daten in JSON-Text um und zurück (Zentrale, Statusdatei). |
| 31 | `import logging` | `logging`: schreibt Log-Einträge mit Zeitstempel und Stufe (INFO, WARNING, CRITICAL …). |
| 32 | `import os` | `os`: hier für Umgebungsvariablen (SMTP-Passwort). |
| 33 | `import smtplib` | `smtplib`: verschickt E-Mails über das Protokoll SMTP (Simple Mail Transfer Protocol). |
| 34 | `import socket` | `socket`: liefert den Hostnamen. |
| 35 | `import sys` | `sys`: für `sys.exit()` (Programm mit Exit-Code beenden) und `sys.stderr`. |
| 36 | `import time` | `time`: für Zeitstempel in Sekunden (`time.time()`) und Wartezeiten. |
| 37 | `import urllib.error` | `urllib.error`: Fehlerklassen für HTTP-Anfragen. |
| 38 | `import urllib.request` | `urllib.request`: schickt HTTP-Anfragen an die Zentrale. Das geht ohne Zusatzbibliothek. |
| 39 | `from datetime import datetime` | `datetime`: Zeitstempel im ISO-Format für die Zentrale. |
| 40 | `from email.message import EmailMessage` | `EmailMessage`: baut eine E-Mail mit Betreff, Absender, Empfänger und Text zusammen. |
| 41 | `from pathlib import Path` | `Path`: für Dateipfade. |
| 43 | `from client_check import CHECKS` | Importiert das Dictionary `CHECKS` aus `client_check.py`. So werden die Messfunktionen wiederverwendet und nicht doppelt programmiert (DRY, „Don't repeat yourself“). |
| 45 | `ORDNER = Path(__file__).resolve().parent` | Ordner, in dem `monitor.py` liegt. `.resolve()` macht den Pfad absolut, `.parent` nimmt den Ordner. So funktionieren alle Pfade, egal aus welchem Ordner das Skript gestartet wird. |
| 46 | `STATUS_DATEI = ORDNER / "alarm_status.json"` | Pfad der Statusdatei `alarm_status.json`. Der Operator `/` verbindet bei `Path` Ordner und Dateiname. |
| 47 | `OK, SOFT, HARD = 0, 1, 2` | Drei Konstanten für die Zustände: OK = 0, SOFT = 1, HARD = 2. Weil es Zahlen sind, lässt sich mit `max()` der schlimmste Zustand bestimmen. Sie sind auch die Exit-Codes. |
| 48 | `STATUS_TEXT = {OK: "OK", SOFT: "SOFTLIMIT", HARD: "HARDLIMIT"}` | Dictionary, das jeder Zustandszahl einen lesbaren Text zuordnet. |
| 50 | `log = logging.getLogger("monitor")` | Erzeugt einen benannten Logger „monitor“. Alle Log-Ausgaben laufen über dieses Objekt. |
| 53 | `def eigene_ini(pfad):` | Funktion `eigene_ini`: liefert den Pfad der persönlichen Einstellungsdatei. |
| 54 | `    """Pfad der persoenlichen Einstellungen: monitor.ini -> monitor.local.ini"""` | Docstring: aus `monitor.ini` wird `monitor.local.ini`. |
| 55 | `    return Path(pfad).with_suffix(".local.ini")` | `with_suffix()` tauscht die Endung `.ini` gegen `.local.ini`. Die Datei liegt also immer direkt neben der Haupt-INI. |
| 58 | `def lade_config(pfad):` | Funktion `lade_config`: liest die Konfiguration. |
| 59 | `    config = configparser.ConfigParser()` | Erzeugt einen leeren INI-Parser. |
| 61 | `    config.BOOLEAN_STATES = {**config.BOOLEAN_STATES, "ja": True, "nein": False}` | Erweitert die erlaubten Wahrheitswerte um die deutschen Wörter „ja“ und „nein“. `**` entpackt das vorhandene Dictionary in ein neues. |
| 63 | `    if not config.read(pfad, encoding="utf-8-sig"):` | Liest die Datei. `utf-8-sig` verträgt auch ein BOM (unsichtbares Zeichen am Dateianfang, das manche Windows-Editoren schreiben). `read()` gibt eine leere Liste zurück, wenn die Datei fehlt … |
| 64 | `        sys.exit(f"Konfigurationsdatei nicht gefunden: {pfad}")` | … dann beendet `sys.exit()` das Programm mit einer Fehlermeldung. |
| 65–66 | `    # Eigene Werte (falls vorhanden) ueberschreiben die Standardwerte`<br>`    config.read(eigene_ini(pfad), encoding="utf-8-sig")` | Danach wird zusätzlich `monitor.local.ini` gelesen. Was dort steht, überschreibt den gleichnamigen Wert aus `monitor.ini`, alles andere bleibt Standard. Fehlt die Datei, macht `read()` einfach nichts (kein Abbruch). |
| 67 | `    return config` | Gibt die gelesene Konfiguration zurück. |
| 70 | `def speichere_eigene(pfad, aenderungen):` | Funktion `speichere_eigene`: schreibt eigene Einstellungen (z. B. aus der Verlaufsgrafik) in `monitor.local.ini`. |
| 71–75 | `    """Schreibt eigene Einstellungen in monitor.local.ini.`<br>`    aenderungen: {"limits": {"ram_soft": "70", "ram_hard": None}, ...}`<br>`    None loescht den Eintrag wieder (dann gilt der Standardwert aus monitor.ini).`<br>`    """` | Docstring: Format der Änderungen. Der Wert `None` löscht einen Eintrag, dann gilt wieder der Standard. |
| 76–78 | `    datei = eigene_ini(pfad)`<br>`    eigene = configparser.ConfigParser()`<br>`    eigene.read(datei, encoding="utf-8-sig")` | Pfad bestimmen und die vorhandenen eigenen Werte einlesen, damit nichts verloren geht, was schon gespeichert ist. |
| 79–81 | `    for abschnitt, werte in aenderungen.items():`<br>`        if not eigene.has_section(abschnitt):`<br>`            eigene.add_section(abschnitt)` | Für jeden Abschnitt (z. B. `[limits]`, `[verlauf]`): Abschnitt anlegen, falls er noch fehlt. |
| 82–86 | `        for schluessel, wert in werte.items():`<br>`            if wert is None:`<br>`                eigene.remove_option(abschnitt, schluessel)`<br>`            else:`<br>`                eigene[abschnitt][schluessel] = str(wert)` | Jeden Wert setzen, bei `None` den Eintrag entfernen. `str()` ist nötig, weil `configparser` nur Texte speichert. |
| 87–88 | `        if not eigene[abschnitt]:`<br>`            eigene.remove_section(abschnitt)` | Ist ein Abschnitt danach leer, wird er ganz entfernt. |
| 89–91 | `    with open(datei, "w", encoding="utf-8") as f:`<br>`        f.write("; Eigene Einstellungen - ueberschreiben monitor.ini, werden nicht hochgeladen\n")`<br>`        eigene.write(f)` | Datei neu schreiben: zuerst eine Kommentarzeile, dann alle Abschnitte mit `write()`. `with` schließt die Datei automatisch. |
| 94 | `def pruefe_limits(soft, hard):` | Funktion `pruefe_limits`: gemeinsame Prüfung für `--limit` und andere Aufrufer. |
| 95 | `    """Wirft ValueError, wenn die Grenzwerte nicht zusammenpassen."""` | Docstring. |
| 96–97 | `    if soft < 0 or hard < 0:`<br>`        raise ValueError("Grenzwerte duerfen nicht negativ sein")` | Negative Grenzwerte ergeben keinen Sinn → `ValueError` mit Meldung. |
| 98–99 | `    if soft >= hard:`<br>`        raise ValueError("Softlimit muss kleiner als Hardlimit sein")` | Softlimit muss kleiner als Hardlimit sein, sonst ebenfalls `ValueError`. |
| 102 | `def richte_log_ein(config):` | Funktion `richte_log_ein`: richtet die Log-Ausgabe ein. |
| 103 | `    datei = ORDNER / config.get("log", "datei", fallback="monitor.log")` | Liest den Dateinamen der Log-Datei aus `[log] datei`. `fallback` gilt, falls der Eintrag fehlt. |
| 104 | `    format_ = logging.Formatter("%(asctime)s %(levelname)-8s %(message)s", "%Y-%m-%d %H:%M:%S")` | Legt das Format jeder Log-Zeile fest: Zeit, Stufe (auf 8 Zeichen aufgefüllt) und Meldung. |
| 105 | `    handlers = [logging.FileHandler(datei, encoding="utf-8")]` | Erster Ausgabeweg (Handler): die Log-Datei. |
| 106 | `    if sys.stderr:  # ohne Konsole (pyw, Aufgabenplanung) nur in die Datei schreiben` | `sys.stderr` ist `None`, wenn kein Konsolenfenster existiert (z. B. bei `pyw.exe` oder in der Aufgabenplanung). Nur wenn es eine Konsole gibt … |
| 107 | `        handlers.append(logging.StreamHandler())` | … kommt ein zweiter Handler für die Bildschirmausgabe dazu. |
| 108 | `    for handler in handlers:` | Für jeden Handler: |
| 109 | `        handler.setFormatter(format_)` | Format setzen. |
| 110 | `        log.addHandler(handler)` | Handler beim Logger anmelden. |
| 111 | `    log.setLevel(logging.INFO)` | Ab Stufe INFO wird alles geloggt (DEBUG würde ignoriert). |
| 114 | `def bewerte(wert, soft, hard):` | Funktion `bewerte`: vergleicht einen Messwert mit Soft- und Hardlimit. |
| 115 | `    """Vergleicht einen Messwert mit seinen Limits."""` | Docstring. |
| 116 | `    if wert >= hard:` | Ist der Wert mindestens so groß wie das Hardlimit … |
| 117 | `        return HARD` | … wird HARD zurückgegeben. Mit `return` endet die Funktion sofort. |
| 118 | `    if wert >= soft:` | Sonst: Ist er mindestens so groß wie das Softlimit … |
| 119 | `        return SOFT` | … wird SOFT zurückgegeben. |
| 120 | `    return OK` | Sonst ist alles OK. |
| 123 | `def messe(simuliert, nur=None):` | Funktion `messe`: liest alle Messwerte. `simuliert` enthält vorgegebene Testwerte, `nur` optional die Namen der Werte, die gemessen werden sollen (#24, Parameter `--nur`). |
| 124 | `    """Liest alle Werte, die ein Limit haben koennen (nicht 'users'), oder nur die aus 'nur'."""` | Docstring. |
| 125 | `    werte = {}` | Leeres Dictionary für die Ergebnisse. |
| 126 | `    for name, (_, funktion) in CHECKS.items():` | Läuft über alle Einträge aus `CHECKS`. `(_, funktion)` entpackt das Paar und verwirft den Anzeigetext. |
| 127 | `        if name == "users" or (nur and name not in nur):` | Übersprungen werden die Benutzerliste (sie hat keine Grenzwerte) und, falls `nur` gesetzt ist, alle Werte, die nicht ausgewählt wurden … |
| 128 | `            continue` | … also wird sie mit `continue` übersprungen. |
| 129 | `        werte[name] = simuliert[name] if name in simuliert else funktion()` | Gibt es einen simulierten Wert, wird er genommen, sonst wird gemessen. Anders als früher (`simuliert.get(name, funktion())`) wird die Messfunktion jetzt **nur** aufgerufen, wenn sie gebraucht wird. Das spart z. B. bei der CPU 1 Sekunde pro Simulation. |
| 130 | `    return werte` | Gibt alle Werte zurück. |
| 133 | `def sende_mail(config, betreff, zeilen, art="Alarm"):` | Funktion `sende_mail`: verschickt eine Alarm- oder Entwarnungs-Mail. |
| 134 | `    """Schickt eine Mail per SMTP. Gibt True zurueck, wenn sie raus ist."""` | Docstring. |
| 135 | `    smtp = config["smtp"]` | Holt den Abschnitt `[smtp]` aus der INI-Datei. |
| 136 | `    if not smtp.getboolean("aktiv", fallback=False):` | Ist SMTP in der INI-Datei abgeschaltet … |
| 137 | `        log.info("SMTP deaktiviert, keine %s-Mail gesendet", art)` | … wird das geloggt … |
| 138 | `        return False` | … und die Funktion gibt False zurück (keine Mail gesendet). |
| 140 | `    nachricht = EmailMessage()` | Erstellt ein leeres E-Mail-Objekt. |
| 141 | `    nachricht["Subject"] = betreff` | Setzt den Betreff. |
| 142 | `    nachricht["From"] = smtp.get("absender")` | Setzt den Absender aus der INI-Datei. |
| 143 | `    nachricht["To"] = smtp.get("empfaenger")` | Setzt den Empfänger aus der INI-Datei. |
| 144 | `    nachricht.set_content("\n".join(zeilen + ["", "Diese Mail wurde automatisch von monitor.py gesendet."]))` | Setzt den Mailtext: die Zeilen plus Leerzeile und Hinweis, mit Zeilenumbrüchen (`\n`) verbunden. |
| 146 | `    try:` | `try`: Fehler in diesem Block werden abgefangen und nicht als Absturz behandelt. |
| 147 | `        with smtplib.SMTP(smtp.get("host"), smtp.getint("port"), timeout=10) as server:` | Baut eine Verbindung zum SMTP-Server auf (Host und Port aus der INI-Datei, Timeout 10 s). Mit `with` wird die Verbindung am Ende automatisch geschlossen. |
| 148 | `            if smtp.getboolean("starttls", fallback=False):` | Ist STARTTLS eingeschaltet … |
| 149 | `                server.starttls()` | … wird die Verbindung verschlüsselt. |
| 150 | `            benutzer = smtp.get("benutzer", fallback="").strip()` | Liest den Benutzernamen. `.strip()` entfernt Leerzeichen. |
| 151 | `            if benutzer:` | Nur wenn ein Benutzer eingetragen ist … |
| 152 | `                server.login(benutzer, os.environ.get("LF8_SMTP_PASSWORT", ""))` | … erfolgt die Anmeldung. Das Passwort kommt aus der Umgebungsvariable `LF8_SMTP_PASSWORT` und steht nie in der Datei (Sicherheit). |
| 153 | `            server.send_message(nachricht)` | Verschickt die Mail. |
| 154 | `        log.info("%s-Mail an %s gesendet", art, smtp.get("empfaenger"))` | Loggt den Erfolg. |
| 155 | `        return True` | Gibt True zurück. |
| 156 | `    except (OSError, smtplib.SMTPException) as fehler:` | Fängt Netzwerkfehler (`OSError`, z. B. „Verbindung verweigert“) und SMTP-Fehler ab … |
| 157 | `        log.error("%s-Mail konnte nicht gesendet werden: %s", art, fehler)` | … loggt sie als ERROR … |
| 158 | `        return False` | … und gibt False zurück. Das Monitoring läuft trotzdem weiter. |
| 161 | `def sende_an_zentrale(config, daten):` | Funktion `sende_an_zentrale`: schickt die Messwerte an die Zentrale. |
| 162 | `    """Schickt die Messwerte dieser Runde als JSON an die Zentrale (HTTP POST)."""` | Docstring. |
| 163 | `    if not config.getboolean("zentrale", "aktiv", fallback=False):` | Ist die Zentrale in der INI-Datei abgeschaltet … |
| 164 | `        return` | … passiert nichts. |
| 165 | `    url = config.get("zentrale", "url")` | Liest die URL der Zentrale. |
| 166–168 | `    anfrage = urllib.request.Request(`<br>`        url, data=json.dumps(daten).encode("utf-8"),`<br>`        headers={"Content-Type": "application/json"}, method="POST")` | Baut eine HTTP-POST-Anfrage: Die Daten werden in JSON umgewandelt und als UTF-8-Bytes kodiert, der Header sagt dem Server, dass JSON kommt. |
| 169 | `    try:` | Fehler abfangen: |
| 170 | `        with urllib.request.urlopen(anfrage, timeout=5) as antwort:` | Schickt die Anfrage (Timeout 5 s) … |
| 171 | `            antwort.read()` | … und liest die Antwort, damit die Verbindung sauber abgeschlossen wird. |
| 172 | `    except (OSError, urllib.error.URLError) as fehler:` | Ist die Zentrale nicht erreichbar … |
| 174 | `        log.warning("Zentrale %s nicht erreichbar: %s", url, fehler)` | … gibt es nur eine Warnung im Log. Das lokale Log bleibt die Rückfallebene (Fallback). |
| 177 | `def lade_status():` | Funktion `lade_status`: liest, wann zuletzt für welchen Wert eine Alarm-Mail ging. |
| 178 | `    """Merkt sich, wann zuletzt fuer welchen Wert eine Alarm-Mail ging (gegen Mail-Flut)."""` | Docstring. |
| 179 | `    try:` | Versuchen: |
| 180 | `        return json.loads(STATUS_DATEI.read_text(encoding="utf-8"))` | Datei lesen und den JSON-Text in ein Dictionary umwandeln. |
| 181 | `    except (OSError, ValueError):` | Fehlt die Datei (`OSError`) oder ist sie kaputt (`ValueError`) … |
| 182 | `        return {}` | … wird mit einem leeren Status weitergemacht. |
| 185 | `def speichere_status(status):` | Funktion `speichere_status`: speichert den Status für die nächste Runde. |
| 186 | `    try:` | Versuchen: |
| 187 | `        STATUS_DATEI.write_text(json.dumps(status), encoding="utf-8")` | Dictionary als JSON in die Datei schreiben. |
| 188 | `    except OSError as fehler:` | Bei einem Schreibfehler … |
| 189 | `        log.error("Alarm-Status konnte nicht gespeichert werden: %s", fehler)` | … wird nur ein Fehler geloggt. |
| 192 | `def pruefe(config, simuliert, nur=None):` | Funktion `pruefe`: eine komplette Prüfrunde. Das ist das Herzstück. Mit `nur` wird die Auswahl aus `--nur` an `messe` weitergereicht. |
| 193 | `    """Eine Pruefrunde. Gibt den schlimmsten Status zurueck."""` | Docstring. |
| 194 | `    host = socket.gethostname()` | Hostname des Rechners. |
| 195 | `    limits = config["limits"]` | Abschnitt `[limits]` aus der INI-Datei. |
| 196 | `    schlimmster = OK` | Startwert: OK. Am Ende steht hier der schlimmste Zustand dieser Runde. |
| 197 | `    alarme = []          # Zeilen fuer die Alarm-Mail` | Liste für die Zeilen der Alarm-Mail. |
| 198 | `    mail_fuer = []       # Namen der Werte, fuer die jetzt eine Alarm-Mail geht` | Liste der Werte, für die jetzt eine Mail rausgeht. |
| 199 | `    unterdrueckt = []    # Texte der Werte, deren Mail wegen Sperrzeit entfaellt` | Liste der Werte, deren Mail wegen der Sperrzeit entfällt. |
| 200 | `    entwarnungen = []    # Zeilen fuer die Entwarnungs-Mail` | Liste für die Zeilen der Entwarnungs-Mail. |
| 201 | `    ergebnisse = {}      # fuer die Zentrale` | Dictionary mit allen Ergebnissen für die Zentrale. |
| 206 | `    minuten = config.getfloat("alarm", "sperrzeit_minuten", fallback=60)` | Sperrzeit in Minuten aus `[alarm]`, Standard 60. |
| 207 | `    jetzt = time.time()` | Aktuelle Zeit in Sekunden seit 1970 (Unix-Zeit). |
| 208 | `    status_alt = {} if simuliert else lade_status()` | Alter Status aus der Datei. Bei einer Simulation wird er ignoriert (leeres Dictionary). |
| 209 | `    status_neu = {}` | Neuer Status, der am Ende gespeichert wird. |
| 211 | `    for name, wert in messe(simuliert, nur).items():` | Schleife über alle gemessenen bzw. ausgewählten Messwerte (Name und Wert). |
| 212 | `        if f"{name}_soft" not in limits:` | Gibt es für den Wert kein Limit in der INI-Datei … |
| 213 | `            continue` | … wird er übersprungen. |
| 214 | `        soft = limits.getfloat(f"{name}_soft")` | Softlimit lesen (als Kommazahl). |
| 215 | `        hard = limits.getfloat(f"{name}_hard")` | Hardlimit lesen. |
| 216 | `        status = bewerte(wert, soft, hard)` | Zustand bestimmen (OK, SOFT oder HARD). |
| 217 | `        text = CHECKS[name][0]` | Anzeigetext aus `CHECKS`. |
| 218 | `        meldung = f"{host} {text}: {wert} [{STATUS_TEXT[status]}] (Soft {soft:g} / Hard {hard:g})"` | Baut die Log-Meldung. `:g` lässt unnötige Nachkommastellen weg (95.0 wird 95). |
| 219–220 | `        ergebnisse[name] = {"text": text, "wert": wert, "status": STATUS_TEXT[status],`<br>`                            "soft": soft, "hard": hard}` | Speichert das Ergebnis für die Zentrale. |
| 222 | `        if status == HARD:` | Ist das Hardlimit überschritten: |
| 223 | `            log.critical(meldung)` | Log-Eintrag mit Stufe CRITICAL. |
| 224 | `            letzte_mail = status_alt.get(name)` | Wann ging die letzte Mail für diesen Wert? `None`, wenn noch keine. |
| 225 | `            if letzte_mail is None or jetzt - letzte_mail >= minuten * 60:` | Noch nie eine Mail **oder** die Sperrzeit ist abgelaufen (Minuten × 60 = Sekunden): |
| 226 | `                alarme.append(f"  {text}: {wert} (Hardlimit {hard:g})")` | Zeile für die Alarm-Mail vormerken. |
| 227 | `                mail_fuer.append(name)` | Wert in die Liste „Mail geht raus“ eintragen. |
| 228 | `            else:` | Sonst, also innerhalb der Sperrzeit: |
| 229 | `                status_neu[name] = letzte_mail` | Den alten Zeitpunkt behalten, damit die Sperre bestehen bleibt. |
| 230 | `                unterdrueckt.append(text)` | Merken, dass die Mail unterdrückt wird. Das verhindert eine Mail-Flut. |
| 231 | `        else:` | Sonst (kein Hardlimit): |
| 232 | `            if status == SOFT:` | Bei Softlimit … |
| 233 | `                log.warning(meldung)` | … Log-Eintrag WARNING. |
| 234 | `            else:` | Sonst (OK) … |
| 235 | `                log.info(meldung)` | … Log-Eintrag INFO. |
| 236 | `            if name in status_alt:` | Stand der Wert vorher im Alarmstatus (es ging also eine Alarm-Mail) … |
| 238 | `                log.info("Entwarnung: %s wieder unter dem Hardlimit", text)` | … wird die Entwarnung geloggt … |
| 239 | `                entwarnungen.append(f"  {text}: {wert} (Hardlimit {hard:g}, jetzt {STATUS_TEXT[status]})")` | … und eine Zeile für die Entwarnungs-Mail vorgemerkt. |
| 240 | `        schlimmster = max(schlimmster, status)` | Merkt sich den schlimmsten Zustand der Runde. Hier zahlt es sich aus, dass die Zustände Zahlen sind. |
| 242 | `    if alarme:` | Gibt es Alarme: |
| 243 | `        zeilen = [f"Auf dem Client {host} wurde ein Hardlimit ueberschritten:", ""] + alarme` | Text der Alarm-Mail zusammenbauen. |
| 244 | `        if sende_mail(config, f"[LF8-Monitoring] HARDLIMIT auf {host}", zeilen, "Alarm"):` | Mail senden. Nur wenn das klappt … |
| 245 | `            for name in mail_fuer:` | … wird für jeden betroffenen Wert … |
| 246 | `                status_neu[name] = jetzt` | … der aktuelle Zeitpunkt gespeichert. Damit beginnt die Sperrzeit. |
| 247 | `    if unterdrueckt:` | Gab es unterdrückte Mails … |
| 248–249 | `        log.info("Keine neue Mail fuer %s (Sperrzeit %g min, Mail wurde schon gesendet)",`<br>`                 ", ".join(unterdrueckt), minuten)` | … wird im Log vermerkt, für welche Werte und warum. |
| 250 | `    if entwarnungen:` | Gibt es Entwarnungen … |
| 251 | `        zeilen = [f"Auf dem Client {host} ist wieder alles unter dem Hardlimit:", ""] + entwarnungen` | … wird der Text der Entwarnungs-Mail gebaut … |
| 252 | `        sende_mail(config, f"[LF8-Monitoring] ENTWARNUNG auf {host}", zeilen, "Entwarnungs")` | … und die Mail gesendet. |
| 253 | `    if not simuliert:` | Nur im Echtbetrieb (keine Simulation) … |
| 254 | `        speichere_status(status_neu)` | … wird der neue Status gespeichert. |
| 256–262 | `    sende_an_zentrale(config, {`<br>`        "zeit": datetime.now().isoformat(timespec="seconds"),`<br>`        "host": host,`<br>`        "gesamt": STATUS_TEXT[schlimmster],`<br>`        "simuliert": bool(simuliert),`<br>`        "werte": ergebnisse,`<br>`    })` | Schickt alle Werte der Runde als JSON an die Zentrale: Zeit, Host, Gesamtstatus, ob simuliert, alle Einzelwerte. |
| 263 | `    return schlimmster` | Gibt den schlimmsten Zustand zurück. Er wird später zum Exit-Code. |
| 266 | `def lies_simulation(eintraege):` | Funktion `lies_simulation`: wandelt Testwerte von der Kommandozeile um. |
| 267 | `    """Wandelt z. B. ['ram=97', 'cpu=50'] in {'ram': 97.0, 'cpu': 50.0} um."""` | Docstring mit Beispiel. |
| 268 | `    ergebnis = {}` | Leeres Ergebnis-Dictionary. |
| 269 | `    for eintrag in eintraege:` | Für jeden Eintrag wie „ram=97“: |
| 270 | `        name, _, wert = eintrag.partition("=")` | `partition("=")` teilt am Gleichheitszeichen in Name, „=“ und Wert. Das `=` wird mit `_` verworfen. |
| 271 | `        if name not in CHECKS or name == "users" or not wert:` | Ist der Name unbekannt, ist es „users“ oder fehlt der Wert … |
| 272 | `            sys.exit(f"Ungueltige Simulation: {eintrag} (Beispiel: ram=97)")` | … bricht das Programm mit einer Fehlermeldung ab. |
| 273 | `        ergebnis[name] = float(wert)` | Sonst wird der Wert als Kommazahl gespeichert. |
| 274 | `    return ergebnis` | Gibt die Simulationswerte zurück. |
| 277 | `def setze_limits(config, eintraege):` | Funktion `setze_limits` (#24): überschreibt Limits aus `monitor.ini` für diesen einen Aufruf, z. B. `--limit ram=70:90`. Die Datei selbst wird nicht verändert. |
| 278 | `    """Ueberschreibt Limits aus der INI per Kommandozeile, z. B. ['ram=70:90']."""` | Docstring. |
| 279 | `    for eintrag in eintraege:` | Für jeden Eintrag wie „ram=70:90“: |
| 280 | `        name, _, grenzen = eintrag.partition("=")` | `partition("=")` teilt in Name („ram“) und Grenzen („70:90“). |
| 281 | `        soft, _, hard = grenzen.partition(":")` | `partition(":")` teilt die Grenzen in Soft („70“) und Hard („90“). |
| 282 | `        try:` | Versuchen: |
| 283 | `            soft, hard = float(soft), float(hard)` | Beide Texte in Kommazahlen umwandeln. |
| 284 | `        except ValueError:` | Klappt das nicht (z. B. „ram=70“ ohne Hardlimit) … |
| 285 | `            sys.exit(f"Ungueltiges Limit '{eintrag}' (erwartet z. B. ram=70:90)")` | … bricht das Programm mit einer verständlichen Meldung ab. |
| 286–287 | `        if name not in CHECKS or name == "users":`<br>`            sys.exit(f"Ungueltiges Limit '{eintrag}' (unbekannter Messwert)")` | Unbekannter Name oder „users“ (hat keine Limits) → Abbruch mit Meldung. |
| 288–291 | `        try:`<br>`            pruefe_limits(soft, hard)`<br>`        except ValueError as fehler:`<br>`            sys.exit(f"Ungueltiges Limit '{eintrag}' ({fehler})")` | Die Grenzwerte prüft `pruefe_limits()`. Wirft sie einen Fehler, steht dessen Text in der Abbruchmeldung (z. B. „Softlimit muss kleiner als Hardlimit sein“). |
| 292 | `        config["limits"][f"{name}_soft"] = str(soft)` | Softlimit in die geladene Konfiguration schreiben (nur im Arbeitsspeicher). `configparser` speichert Werte als Text, deshalb `str()`. |
| 293 | `        config["limits"][f"{name}_hard"] = str(hard)` | Hardlimit ebenso. |
| 296 | `def main():` | Hauptprogramm. |
| 297–303 | `    parser = argparse.ArgumentParser(`<br>`        description="Prueft Client-Werte gegen Soft-/Hardlimits.",`<br>`        epilog="Beispiele:\n"`<br>`               "  py monitor.py --intervall 60\n"`<br>`               "  py monitor.py --simuliere ram=97\n"`<br>`               "  py monitor.py --nur ram disk --limit ram=70:90",`<br>`        formatter_class=argparse.RawDescriptionHelpFormatter)` | Parser mit Beschreibung. `epilog` hängt Beispiele unten an die Hilfe an. `RawDescriptionHelpFormatter` sorgt dafür, dass die Zeilenumbrüche der Beispiele bei `-h` erhalten bleiben. |
| 304 | `    parser.add_argument("--config", default=str(ORDNER / "monitor.ini"), help="Pfad zur INI-Datei")` | Parameter `--config`: Pfad zur INI-Datei, Standard ist `monitor.ini` neben dem Skript. |
| 305–306 | `    parser.add_argument("--simuliere", nargs="*", default=[], metavar="WERT=ZAHL",`<br>`                        help="Messwert vorgeben, z. B. ram=97 disk=90")` | Parameter `--simuliere`: beliebig viele Werte (`nargs="*"`), z. B. `ram=97 disk=90`. |
| 307–308 | `    parser.add_argument("--intervall", type=int, default=0,`<br>`                        help="alle N Sekunden wiederholen (0 = nur einmal)")` | Parameter `--intervall`: ganze Zahl in Sekunden. 0 heißt nur einmal prüfen. |
| 309–310 | `    parser.add_argument("--nur", nargs="+", choices=[n for n in CHECKS if n != "users"], metavar="WERT",`<br>`                        help="nur diese Messwerte pruefen, z. B. --nur ram disk")` | Parameter `--nur` (#24): ein oder mehrere Messwerte (`nargs="+"`). Erlaubt sind nur die Namen aus `CHECKS` außer „users“, Tippfehler lehnt argparse also selbst ab. Beispiel: `--nur ram disk`. |
| 311–312 | `    parser.add_argument("--limit", nargs="*", default=[], metavar="WERT=SOFT:HARD",`<br>`                        help="Limits fuer diesen Aufruf setzen, z. B. --limit ram=70:90 disk=80:90")` | Parameter `--limit` (#24): beliebig viele Einträge im Format `WERT=SOFT:HARD`, z. B. `--limit ram=70:90 disk=80:90`. |
| 313 | `    args = parser.parse_args()` | Parameter einlesen. |
| 315 | `    config = lade_config(args.config)` | Konfiguration laden. |
| 316 | `    richte_log_ein(config)` | Logging einrichten. |
| 317 | `    setze_limits(config, args.limit)` | Wendet die Limits aus `--limit` auf die Konfiguration an, bevor geprüft wird. |
| 318 | `    simuliert = lies_simulation(args.simuliere)` | Simulationswerte umwandeln. |
| 319 | `    if simuliert:` | Gibt es welche … |
| 320 | `        log.info("Simulation aktiv: %s", simuliert)` | … wird das geloggt. |
| 322 | `    if args.intervall <= 0:` | Ist kein Intervall angegeben … |
| 323 | `        sys.exit(pruefe(config, simuliert, args.nur))` | … läuft genau eine Runde (nur mit den Werten aus `--nur`, falls angegeben). Ihr Ergebnis (0/1/2) wird als Exit-Code zurückgegeben. Das ist wichtig für die Aufgabenplanung und andere Skripte. |
| 325 | `    try:` | Sonst: Dauerbetrieb. |
| 326 | `        while True:` | Endlosschleife: |
| 327 | `            pruefe(config, simuliert, args.nur)` | Prüfrunde (mit derselben Auswahl) … |
| 328 | `            time.sleep(args.intervall)` | … dann `intervall` Sekunden warten. |
| 329 | `    except KeyboardInterrupt:` | Bei Strg + C … |
| 330 | `        log.info("Monitoring beendet")` | … wird sauber beendet und das ins Log geschrieben. |
| 333 | `if __name__ == "__main__":` | Startet `main()` nur bei direktem Aufruf. |
| 334 | `    main()` | Aufruf. |

---

## client-monitoring/zentrale/zentrale.py

**Was macht das Skript?** Ein kleiner Webserver (Port 8000) als Sammelstelle: Er nimmt die Werte aller Clients per HTTP-POST an, speichert sie 7 Tage in SQLite und zeigt unter http://localhost:8000 eine farbige Übersicht.

**Test auf deinem PC:**  startet. Hat zwei Meldungen vom Monitor angenommen (HTTP 201), `/api/hosts` und die Übersichtsseite `/` antworten mit HTTP 200. Ungültige Meldungen werden mit HTTP 400 abgelehnt (in der Cloud getestet).

```text
Zentrale laeuft auf Port 8765
127.0.0.1 "POST /api/werte HTTP/1.1" 201 -
127.0.0.1 "POST /api/werte HTTP/1.1" 201 -
127.0.0.1 "GET /api/hosts HTTP/1.1" 200 -
127.0.0.1 "GET / HTTP/1.1" 200 -
```

| Zeile | Code | Erklärung |
|---:|---|---|
| 1–13 | `"""`<br>`zentrale.py - Zentrale Sammelstelle fuer LF8 Szenario B`<br>`Nimmt die Messwerte aller Clients (monitor.py) per HTTP an, speichert sie in`<br>`einer SQLite-Datenbank und zeigt eine Uebersicht im Browser.`<br>`    POST /api/werte          Client schickt seine Werte (JSON)`<br>`    GET  /                   Uebersicht aller Clients (aktualisiert sich alle 30 s)`<br>`    GET  /api/hosts          letzter Stand je Client als JSON`<br>`    GET  /api/verlauf?host=X letzte Messungen eines Clients als JSON`<br>`Nur Python-Standardbibliothek. Laeuft als Docker-Container (siehe docker-compose.yml),`<br>`geht aber auch direkt:  py zentrale.py`<br>`"""` | Docstring: beschreibt die Zentrale und ihre vier Adressen (Endpoints): `POST /api/werte`, `GET /`, `GET /api/hosts`, `GET /api/verlauf`. Sie nutzt nur die Standardbibliothek. |
| 14 | `import html` | `html`: maskiert Sonderzeichen wie `<` und `>`, damit eingeschleuster HTML-Code nicht ausgeführt wird (Schutz vor XSS). |
| 15 | `import json` | `json`: JSON lesen und schreiben. |
| 16 | `import os` | `os`: Umgebungsvariablen und Pfade. |
| 17 | `import sqlite3` | `sqlite3`: SQLite-Datenbank. Die ganze Datenbank ist eine einzige Datei, ein Server ist nicht nötig. |
| 18 | `import threading` | `threading`: für die Sperre (Lock) bei gleichzeitigen Zugriffen. |
| 19 | `import time` | `time`: Zeitstempel. |
| 20 | `from contextlib import contextmanager` | `contextmanager`: Damit wird eine eigene Funktion für `with …` nutzbar (siehe `db()`). |
| 21 | `from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer` | `BaseHTTPRequestHandler` beantwortet einzelne HTTP-Anfragen. `ThreadingHTTPServer` ist ein Webserver, der jede Anfrage in einem eigenen Thread bearbeitet, also mehrere gleichzeitig. |
| 22 | `from urllib.parse import parse_qs, urlparse` | `urlparse` zerlegt eine URL in Pfad und Abfrage, `parse_qs` liest Parameter wie `?host=lf8-vm1`. |
| 24 | `DB_PFAD = os.environ.get("DB_PFAD", os.path.join(os.path.dirname(os.path.abspath(__file__)), "zentrale.db"))` | Pfad der Datenbank: aus der Umgebungsvariable `DB_PFAD` (gesetzt im Docker-Container), sonst `zentrale.db` neben dem Skript. |
| 25 | `PORT = int(os.environ.get("PORT", "8000"))` | TCP-Port des Webservers: aus der Umgebungsvariable `PORT`, sonst 8000. `int()` macht aus dem Text eine Zahl. |
| 26 | `AUFBEWAHRUNG_TAGE = 7          # aeltere Messungen werden geloescht` | Messungen, die älter als 7 Tage sind, werden gelöscht. |
| 27 | `VERALTET_SEKUNDEN = 180        # Client gilt als "keine Meldung", wenn er so lange nichts geschickt hat` | Meldet sich ein Client 180 s (3 min) nicht, wird er grau angezeigt. |
| 28 | `MAX_GROESSE = 64 * 1024        # maximale Groesse einer Meldung in Byte` | Eine Meldung darf höchstens 64 KB groß sein. Das schützt vor zu großen Anfragen. |
| 30 | `SPALTEN = [("cpu", "CPU %"), ("ram", "RAM %"), ("disk", "Platte %"), ("procs", "Prozesse")]` | Liste der Tabellenspalten: interner Name und Überschrift. |
| 31 | `FARBEN = {"OK": "#d4edda", "SOFTLIMIT": "#fff3cd", "HARDLIMIT": "#f8d7da"}` | Hintergrundfarben je Status: grün, gelb, rot. |
| 33 | `sperre = threading.Lock()` | Eine Sperre (Lock). Speichern immer nur zwei Threads gleichzeitig, kommen sie sich nicht in die Quere. |
| 36 | `@contextmanager` | *Decorator* `@contextmanager`: macht aus der folgenden Generator-Funktion etwas, das man mit `with db() as v:` benutzen kann. |
| 37 | `def db():` | Funktion `db`: stellt eine Datenbankverbindung bereit. |
| 38 | `    """Oeffnet die Datenbank, speichert die Aenderungen (commit) und schliesst sie wieder."""` | Docstring. |
| 39 | `    verbindung = sqlite3.connect(DB_PFAD, timeout=10)` | Öffnet die SQLite-Datei. Ist sie gesperrt, wird bis zu 10 s gewartet. |
| 40 | `    verbindung.row_factory = sqlite3.Row` | Ergebniszeilen lassen sich dadurch per Spaltenname ansprechen (`z["host"]`) statt nur per Nummer. |
| 41 | `    try:` | `try` … `finally`: Der `finally`-Teil läuft auf jeden Fall, auch bei Fehlern. |
| 42 | `        with verbindung:` | `with verbindung:` bestätigt die Änderungen am Ende automatisch (commit) oder macht sie bei einem Fehler rückgängig (rollback). |
| 43 | `            yield verbindung` | `yield` gibt die Verbindung an den `with`-Block des Aufrufers. Nach dessen Ende geht es hier weiter. |
| 44 | `    finally:` | Zum Schluss … |
| 45 | `        verbindung.close()` | … wird die Verbindung geschlossen. |
| 48 | `def db_einrichten():` | Funktion `db_einrichten`: legt Tabelle und Indizes an. |
| 49 | `    with db() as v:` | Datenbank öffnen. |
| 50–57 | `        v.execute("""CREATE TABLE IF NOT EXISTS messungen (`<br>`                         id        INTEGER PRIMARY KEY AUTOINCREMENT,`<br>`                         empfangen REAL NOT NULL,`<br>`                         zeit      TEXT NOT NULL,`<br>`                         host      TEXT NOT NULL,`<br>`                         gesamt    TEXT NOT NULL,`<br>`                         simuliert INTEGER NOT NULL,`<br>`                         werte     TEXT NOT NULL)""")` | SQL-Befehl `CREATE TABLE IF NOT EXISTS`: erstellt die Tabelle `messungen`, falls sie noch fehlt. Spalten: fortlaufende `id` (Primärschlüssel / Primary Key), Empfangszeit der Zentrale, Zeit des Clients, Host, Gesamtstatus, Simulation ja/nein und alle Werte als JSON-Text. |
| 58 | `        v.execute("CREATE INDEX IF NOT EXISTS idx_host ON messungen(host, id)")` | Index über Host und ID. Er beschleunigt die Abfragen „letzter Stand je Host“. |
| 59 | `        v.execute("CREATE INDEX IF NOT EXISTS idx_empfangen ON messungen(empfangen)")` | Index über die Empfangszeit. Er beschleunigt das Löschen alter Daten. |
| 62 | `def speichern(daten):` | Funktion `speichern`: legt eine Meldung in der Datenbank ab. |
| 63 | `    jetzt = time.time()` | Aktuelle Zeit der Zentrale. |
| 64 | `    with sperre, db() as v:` | Sperre holen **und** Datenbank öffnen. Beides wird am Ende automatisch freigegeben. |
| 65–67 | `        v.execute("INSERT INTO messungen (empfangen, zeit, host, gesamt, simuliert, werte) VALUES (?,?,?,?,?,?)",`<br>`                  (jetzt, daten["zeit"], daten["host"], daten["gesamt"], int(daten["simuliert"]),`<br>`                   json.dumps(daten["werte"])))` | SQL `INSERT`: fügt eine Zeile ein. Die `?` sind Platzhalter, die Werte kommen getrennt hinterher. Das schützt vor SQL-Injection. Die Werte werden als JSON-Text gespeichert. |
| 68 | `        v.execute("DELETE FROM messungen WHERE empfangen < ?", (jetzt - AUFBEWAHRUNG_TAGE * 86400,))` | SQL `DELETE`: löscht alles, was älter als 7 Tage ist (7 × 86 400 Sekunden). |
| 71 | `def pruefe_meldung(daten):` | Funktion `pruefe_meldung`: prüft die Eingabe (Input Validation). |
| 72 | `    """Prueft, ob die Meldung das erwartete Format hat. Gibt einen Fehlertext oder None zurueck."""` | Docstring. |
| 73 | `    if not isinstance(daten, dict):` | Ist die Meldung kein JSON-Objekt (Dictionary) … |
| 74 | `        return "JSON-Objekt erwartet"` | … gibt es eine Fehlermeldung. |
| 75 | `    for feld, typ in (("zeit", str), ("host", str), ("gesamt", str), ("werte", dict)):` | Für jedes Pflichtfeld mit seinem erwarteten Datentyp: |
| 76 | `        if not isinstance(daten.get(feld), typ):` | Fehlt das Feld oder hat es den falschen Typ … |
| 77 | `            return f"Feld '{feld}' fehlt oder hat den falschen Typ"` | … gibt es eine Fehlermeldung mit dem Feldnamen. |
| 78 | `    if not 0 < len(daten["host"]) <= 100:` | Der Hostname muss 1 bis 100 Zeichen lang sein, sonst … |
| 79 | `        return "Hostname ungueltig"` | … Fehler. |
| 80 | `    daten.setdefault("simuliert", False)` | Fehlt „simuliert“, wird es auf False gesetzt. |
| 81 | `    return None` | `None` heißt: Die Meldung ist in Ordnung. |
| 84 | `def letzter_stand():` | Funktion `letzter_stand`: holt die neueste Meldung je Client. |
| 85 | `    with db() as v:` | Datenbank öffnen. |
| 86–87 | `        zeilen = v.execute("""SELECT * FROM messungen WHERE id IN`<br>`                              (SELECT MAX(id) FROM messungen GROUP BY host) ORDER BY host""").fetchall()` | SQL mit Unterabfrage (Subquery): `MAX(id) … GROUP BY host` findet je Host die neueste ID, die äußere Abfrage holt diese Zeilen, sortiert nach Host. `fetchall()` liefert alle Ergebniszeilen. |
| 88 | `    return [zeile_zu_dict(z) for z in zeilen]` | *List Comprehension*: Jede Datenbankzeile wird in ein Dictionary umgewandelt. |
| 91 | `def verlauf(host, anzahl):` | Funktion `verlauf`: die letzten Messungen eines Hosts. |
| 92 | `    with db() as v:` | Datenbank öffnen. |
| 93–94 | `        zeilen = v.execute("SELECT * FROM messungen WHERE host = ? ORDER BY id DESC LIMIT ?",`<br>`                           (host, anzahl)).fetchall()` | SQL: Zeilen dieses Hosts, die neuesten zuerst (`ORDER BY id DESC`), höchstens `anzahl` Stück (`LIMIT`). |
| 95 | `    return [zeile_zu_dict(z) for z in zeilen]` | In Dictionaries umwandeln. |
| 98 | `def letzte_meldungen(anzahl=20):` | Funktion `letzte_meldungen`: die letzten 20 Warnungen und Alarme. |
| 99 | `    with db() as v:` | Datenbank öffnen. |
| 100–101 | `        zeilen = v.execute("SELECT * FROM messungen WHERE gesamt != 'OK' ORDER BY id DESC LIMIT ?",`<br>`                           (anzahl,)).fetchall()` | SQL: alle Zeilen, deren Gesamtstatus nicht OK ist, die neuesten zuerst. |
| 102 | `    return [zeile_zu_dict(z) for z in zeilen]` | In Dictionaries umwandeln. |
| 105 | `def zeile_zu_dict(z):` | Funktion `zeile_zu_dict`: wandelt eine Datenbankzeile in ein Dictionary für JSON und HTML um. |
| 107–110 | `    return {"host": z["host"], "zeit": z["zeit"], "gesamt": z["gesamt"], "simuliert": bool(z["simuliert"]),`<br>`            "empfangen": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(z["empfangen"])),`<br>`            "uhr_abweichung_s": uhr_abweichung(z["zeit"], z["empfangen"]),`<br>`            "sekunden_her": int(time.time() - z["empfangen"]), "werte": json.loads(z["werte"])}` | Baut das Dictionary: Host, Zeit, Status, ob simuliert, die Empfangszeit als lesbarer Text, die Uhrabweichung des Clients, wie viele Sekunden die Meldung her ist, und die Werte (JSON-Text zurück in ein Dictionary). |
| 113 | `def uhr_abweichung(client_zeit, empfangen):` | Funktion `uhr_abweichung`: Wie stark weicht die Uhr des Clients ab? |
| 114 | `    """Wie viele Sekunden die Uhr des Clients von der Zentrale abweicht (None, wenn unlesbar)."""` | Docstring. |
| 115 | `    try:` | Versuchen: |
| 116 | `        client = time.mktime(time.strptime(client_zeit[:19], "%Y-%m-%dT%H:%M:%S"))` | Die ersten 19 Zeichen der Client-Zeit (z. B. `2026-12-10T23:15:00`) werden mit `strptime` gelesen und mit `mktime` in Sekunden umgerechnet. |
| 117 | `    except ValueError:` | Ist die Zeit unlesbar … |
| 118 | `        return None` | … gibt es `None`. |
| 119 | `    return int(client - empfangen)` | Unterschied in ganzen Sekunden. |
| 122 | `def zelle(wert):` | Funktion `zelle`: erzeugt eine HTML-Tabellenzelle für einen Messwert. |
| 123 | `    if not wert:` | Gibt es keinen Wert … |
| 124 | `        return "<td>-</td>"` | … wird eine Zelle mit Strich ausgegeben. |
| 125 | `    zahl = wert["wert"]` | Holt die Zahl. |
| 126 | `    text = f"{zahl:.1f}" if isinstance(zahl, float) and not zahl.is_integer() else f"{zahl:g}"` | Kommazahlen mit Nachkommastellen werden auf eine Stelle gerundet, ganze Zahlen ohne Komma angezeigt. |
| 127–128 | `    return (f'<td style="background:{FARBEN.get(wert["status"], "#fff")}" '`<br>`            f'title="Soft {wert["soft"]:g} / Hard {wert["hard"]:g}">{html.escape(text)}</td>')` | HTML-Zelle mit der Hintergrundfarbe des Status und einem Tooltip (`title`) mit Soft- und Hardlimit. Der Text wird mit `html.escape` maskiert. |
| 131 | `def seite():` | Funktion `seite`: baut die komplette HTML-Übersichtsseite. |
| 132 | `    zeilen = []` | Liste für die Tabellenzeilen der Clients. |
| 133 | `    for s in letzter_stand():` | Für jeden Client (letzter Stand): |
| 134 | `        veraltet = s["sekunden_her"] > VERALTET_SEKUNDEN` | Ist die letzte Meldung älter als 180 s, gilt der Client als veraltet. |
| 135 | `        status = "KEINE MELDUNG" if veraltet else s["gesamt"]` | Status-Text: „KEINE MELDUNG“ oder der echte Status. |
| 136 | `        farbe = "#e2e3e5" if veraltet else FARBEN.get(s["gesamt"], "#fff")` | Farbe: grau bei veraltet, sonst die Statusfarbe. |
| 137 | `        zellen = "".join(zelle(s["werte"].get(name)) for name, _ in SPALTEN)` | Baut die vier Messwert-Zellen (CPU, RAM, Platte, Prozesse) und hängt sie aneinander. |
| 138 | `        abw = s["uhr_abweichung_s"]` | Uhrabweichung des Clients. |
| 139–140 | `        hinweis = (f'<br><small style="color:#b00">Uhr des Clients weicht {abs(abw) // 60} min ab</small>'`<br>`                   if abw is not None and abs(abw) > 120 else "")` | Weicht die Uhr mehr als 2 Minuten ab, kommt ein roter Hinweis dazu, sonst ein leerer Text. `//` ist die ganzzahlige Division. |
| 141–143 | `        zeilen.append(f'<tr><td><b>{html.escape(s["host"])}</b></td>'`<br>`                      f'<td style="background:{farbe}">{html.escape(status)}</td>{zellen}'`<br>`                      f'<td>{s["empfangen"]}<br><small>vor {s["sekunden_her"]} s</small>{hinweis}</td></tr>')` | Fügt die fertige Tabellenzeile hinzu: Host (fett), Status, Messwerte, Zeit der letzten Meldung. |
| 145 | `    meldungen = []` | Liste für die Tabelle „Letzte Warnungen und Alarme“. |
| 146 | `    for m in letzte_meldungen():` | Für jede der letzten Meldungen mit Problem: |
| 147 | `        betroffen = ", ".join(f'{w["text"]}: {w["wert"]:g}' for w in m["werte"].values() if w["status"] != "OK")` | Text aller betroffenen Werte (nur die nicht OK sind), mit Kommas verbunden. |
| 148 | `        sim = " (simuliert)" if m["simuliert"] else ""` | Zusatz „(simuliert)“, falls es eine Simulation war. |
| 149–151 | `        meldungen.append(f'<tr><td>{m["empfangen"]}</td><td>{html.escape(m["host"])}</td>'`<br>`                         f'<td style="background:{FARBEN.get(m["gesamt"], "#fff")}">{html.escape(m["gesamt"] + sim)}</td>'`<br>`                         f'<td>{html.escape(betroffen)}</td></tr>')` | Fügt die Tabellenzeile hinzu: Zeit, Client, Status (farbig), betroffene Werte. |
| 153 | `    kopf = "".join(f"<th>{t}</th>" for _, t in SPALTEN)` | Baut die Spaltenüberschriften aus `SPALTEN`. |
| 154–175 | `    return f"""<!DOCTYPE html>`<br>`<html lang="de"><head><meta charset="utf-8"><meta http-equiv="refresh" content="30">`<br>`<title>LF8 Monitoring - Zentrale</title>`<br>`<style>`<br>` body {{ font-family: Segoe UI, Arial, sans-serif; margin: 2em; color: #222; }}`<br>` table {{ border-collapse: collapse; margin-bottom: 2em; }}`<br>` th, td {{ border: 1px solid #bbb; padding: .4em .8em; text-align: left; }}`<br>` th {{ background: #f0f0f0; }}`<br>` small {{ color: #666; }}`<br>`</style></head><body>`<br>`<h1>LF8 Monitoring - Zentrale</h1>`<br>`<p>Letzter Stand aller Clients. Gruen = OK, Gelb = Softlimit, Rot = Hardlimit, Grau = seit`<br>`{VERALTET_SEKUNDEN // 60} Minuten keine Meldung. Die Seite aktualisiert sich alle 30 Sekunden.</p>`<br>`<table><tr><th>Client</th><th>Status</th>{kopf}<th>Letzte Meldung</th></tr>`<br>`{"".join(zeilen) or '<tr><td colspan="7">Noch keine Meldungen</td></tr>'}`<br>`</table>`<br>`<h2>Letzte Warnungen und Alarme</h2>`<br>`<table><tr><th>Zeit</th><th>Client</th><th>Status</th><th>Betroffene Werte</th></tr>`<br>`{"".join(meldungen) or '<tr><td colspan="4">Keine</td></tr>'}`<br>`</table>`<br>`<p><small>Daten der letzten {AUFBEWAHRUNG_TAGE} Tage. JSON: /api/hosts, /api/verlauf?host=NAME</small></p>`<br>`</body></html>"""` | Gibt die komplette HTML-Seite als mehrzeiligen f-String zurück. Wichtige Teile: `meta refresh 30` lädt die Seite alle 30 s neu. Im `<style>`-Block (CSS) stehen doppelte geschweifte Klammern `{{ }}`, weil einfache in f-Strings Platzhalter wären. Dann folgen die Überschrift, die Erklärung der Farben, die Client-Tabelle (oder „Noch keine Meldungen“) und die Tabelle der letzten Warnungen (oder „Keine“). |
| 178 | `class Handler(BaseHTTPRequestHandler):` | Klasse `Handler`: Sie erbt von `BaseHTTPRequestHandler` und legt fest, wie Anfragen beantwortet werden. |
| 179 | `    def antworte(self, code, inhalt, typ="application/json; charset=utf-8"):` | Hilfsmethode `antworte`: schickt eine Antwort mit Statuscode, Inhalt und Inhaltstyp (Standard JSON). |
| 180 | `        daten = inhalt.encode("utf-8")` | Text in UTF-8-Bytes umwandeln. |
| 181 | `        self.send_response(code)` | HTTP-Statuszeile senden, z. B. `200 OK`. |
| 182 | `        self.send_header("Content-Type", typ)` | Header `Content-Type` (Art des Inhalts). |
| 183 | `        self.send_header("Content-Length", str(len(daten)))` | Header `Content-Length` (Länge in Bytes). |
| 184 | `        self.end_headers()` | Header abschließen (Leerzeile). |
| 185 | `        self.wfile.write(daten)` | Inhalt senden. |
| 187 | `    def do_GET(self):` | Methode `do_GET`: wird bei jeder GET-Anfrage aufgerufen. |
| 188 | `        url = urlparse(self.path)` | URL zerlegen. |
| 189 | `        if url.path == "/":` | Pfad `/` … |
| 190 | `            self.antworte(200, seite(), "text/html; charset=utf-8")` | … liefert die HTML-Übersicht mit Status 200. |
| 191 | `        elif url.path == "/api/hosts":` | Pfad `/api/hosts` … |
| 192 | `            self.antworte(200, json.dumps(letzter_stand(), ensure_ascii=False))` | … liefert den letzten Stand als JSON. |
| 193 | `        elif url.path == "/api/verlauf":` | Pfad `/api/verlauf` … |
| 194 | `            q = parse_qs(url.query)` | … Abfrageparameter lesen. |
| 195 | `            host = q.get("host", [""])[0]` | Parameter `host`, leer, falls er fehlt. |
| 196 | `            try:` | Versuchen: |
| 197 | `                anzahl = min(int(q.get("anzahl", ["60"])[0]), 1000)` | Parameter `anzahl`, Standard 60, höchstens 1000. |
| 198 | `            except ValueError:` | Ist es keine Zahl … |
| 199 | `                anzahl = 60` | … gilt 60. |
| 200 | `            self.antworte(200, json.dumps(verlauf(host, anzahl), ensure_ascii=False))` | Verlauf als JSON senden. |
| 201 | `        else:` | Jeder andere Pfad … |
| 202 | `            self.antworte(404, json.dumps({"fehler": "nicht gefunden"}))` | … bekommt `404 Not Found`. |
| 204 | `    def do_POST(self):` | Methode `do_POST`: wird bei jeder POST-Anfrage aufgerufen (Clients schicken Werte). |
| 205 | `        if urlparse(self.path).path != "/api/werte":` | Nur `/api/werte` ist erlaubt, sonst … |
| 206 | `            return self.antworte(404, json.dumps({"fehler": "nicht gefunden"}))` | … `404`. |
| 207 | `        try:` | Versuchen: |
| 208 | `            laenge = int(self.headers.get("Content-Length", "0"))` | Länge der Nachricht aus dem Header lesen. |
| 209 | `        except ValueError:` | Ist sie ungültig … |
| 210 | `            laenge = 0` | … gilt 0. |
| 211 | `        if not 0 < laenge <= MAX_GROESSE:` | Leer oder größer als 64 KB … |
| 212 | `            return self.antworte(400, json.dumps({"fehler": "leere oder zu grosse Meldung"}))` | … ergibt `400 Bad Request`. |
| 213 | `        try:` | Versuchen: |
| 214 | `            daten = json.loads(self.rfile.read(laenge).decode("utf-8"))` | Genau so viele Bytes lesen, als UTF-8 dekodieren und das JSON umwandeln. |
| 215 | `        except (ValueError, UnicodeDecodeError):` | Ist das kein gültiges JSON … |
| 216 | `            return self.antworte(400, json.dumps({"fehler": "kein gueltiges JSON"}))` | … ergibt es `400`. |
| 217 | `        fehler = pruefe_meldung(daten)` | Format prüfen. |
| 218 | `        if fehler:` | Gibt es einen Fehler … |
| 219 | `            return self.antworte(400, json.dumps({"fehler": fehler}))` | … `400` mit Fehlertext. |
| 220 | `        speichern(daten)` | Sonst speichern … |
| 221 | `        self.antworte(201, json.dumps({"ok": True}))` | … und mit `201 Created` antworten. |
| 223 | `    def log_message(self, format, *args):` | Überschreibt die eingebaute Log-Methode des Servers. |
| 225 | `        print(f"{self.address_string()} {format % args}", flush=True)` | Gibt jede Anfrage kurz auf der Konsole aus (Client-IP und Anfrage). `flush=True` sorgt dafür, dass es sofort erscheint. |
| 228 | `if __name__ == "__main__":` | Nur bei direktem Start: |
| 229 | `    db_einrichten()` | Datenbank und Tabelle anlegen. |
| 230 | `    print(f"Zentrale laeuft auf Port {PORT}, Datenbank {DB_PFAD}", flush=True)` | Startmeldung ausgeben. |
| 231 | `    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()` | Startet den Webserver auf allen Netzwerkkarten (`0.0.0.0`) und dem Port. `serve_forever()` läuft endlos. Weil auf `0.0.0.0` gelauscht wird, fragt die Windows-Firewall beim ersten Start einmal nach. |

---

## gui/gui_start.py

**Was macht das Skript?** Die grafische Oberfläche (tkinter): ein Reiter pro Skript mit Start/Stopp und Live-Ausgabe, dazu „Alle starten“, „Alle stoppen“, ein Gesamt-Reiter und „Ausgaben speichern“.

**Test auf deinem PC:**  Per Start.bat gestartet, „Alle starten“ geklickt: Alle 7 Reiter liefen. Zentrale und Speicher-Warnung laufen dauerhaft (▶), die übrigen enden mit Exit 0, und der Monitor meldet an die Zentrale (HTTP 201).

### So ist die GUI gebaut

Die GUI besteht aus **einer Konfigurationsliste, zwei Klassen und einer Warteschlange**. Jedes Skript läuft als eigener Prozess. Die GUI liest nur dessen Ausgabe mit und zeigt sie an. Kein Skript musste dafür geändert werden.

```text
 Klick auf „Start“
        │
        ▼
 SkriptTab.start() ──subprocess.Popen──► eigener Python-Prozess (z. B. monitor.py)
        │                                         │ print(...) → stdout/stderr (Pipe)
        │ startet                                 ▼
        └──────────► Lese-Thread  lies_ausgabe()  liest Zeile für Zeile
                                  │ put((tab, zeile)) … am Ende put((tab, exit_code))
                                  ▼
                           queue.Queue  (thread-sicher)
                                  │ get_nowait()
                                  ▼
 Hauptthread: App.verarbeite_warteschlange()  – alle 100 ms per fenster.after()
        ├── Text  → schreibe(): in den Reiter des Skripts + in „Gesamt“ ([Name] davor)
        └── Zahl  → SkriptTab.fertig(): Status grün / gelb / rot setzen
```

| Baustein | Wo im Code | Aufgabe |
|---|---|---|
| Liste `SKRIPTE` | Zeilen 24–34 | Name, Befehl, Ordner, dauerhaft ja/nein, Startverzögerung. Ein neues Skript kommt mit **einer** Zeile dazu, der Rest des Codes bleibt gleich (datengetrieben). |
| Klasse `App` | ab Zeile 127 | Das Hauptfenster: obere Leiste (Alle starten/stoppen, Speichern), Reiterleiste (`ttk.Notebook`), Reiter „Gesamt“, Warteschlange, Fehleranzeige. |
| Klasse `SkriptTab` | ab Zeile 42 | Ein Reiter pro Skript: Buttons, Statusfeld, Textfeld und der laufende Prozess. Sieben Objekte dieser Klasse, eins pro Eintrag in `SKRIPTE`. |
| `subprocess.Popen` | `start()` | Startet das Skript mit demselben Python (`sys.executable`) und `-u` (ungepuffert), damit jede Zeile sofort ankommt. stdout und stderr laufen in eine Pipe, Konsolenfenster gibt es keine. |
| Lese-Thread | `lies_ausgabe()` | Das Lesen aus der Pipe **blockiert**, bis eine Zeile kommt. Im Hauptthread würde das Fenster einfrieren. Deshalb bekommt jedes Skript einen eigenen Hintergrund-Thread (`daemon=True`). |
| `queue.Queue` | `App.__init__` | tkinter darf nur aus dem Hauptthread verändert werden. Die Threads schreiben daher nie ins Fenster, sondern legen Zeilen in die Warteschlange. |
| `after(100, …)` | `verarbeite_warteschlange()` | Eine Schleife ohne `while`: Die Methode plant sich alle 100 ms selbst neu ein. Dazwischen bleibt die GUI bedienbar. |
| Statusfarben | `fertig()` | Exit-Code 0 = grün, gestoppt = gelb, sonst rot. Beim Monitor gilt 1 als Softlimit (gelb) und 2 als Hardlimit (rot), weil `monitor.py` damit Zustände meldet, keine Fehler. |

**Warum dieser Aufbau?** Das ist das klassische Muster *Producer–Consumer*: Die Threads produzieren Zeilen, der Hauptthread verbraucht sie. Dadurch bleibt die GUI flüssig, auch wenn Zentrale und Speicher-Warnung endlos laufen. Ein hängendes Skript blockiert nur seinen eigenen Thread.

**Ein neues Skript einbinden**, z. B. ein künftiges `cpu_last.py`: in `SKRIPTE` eine Zeile ergänzen, etwa `("CPU-Last", ["cpu_last.py"], ORDNER, False, 0),`. Mehr ist nicht nötig.

### Zeile für Zeile

| Zeile | Code | Erklärung |
|---:|---|---|
| 1–7 | `"""`<br>`gui_start.py - Skript-Zentrale fuer Lernfeld 8`<br>`Startet alle Skripte des Repos und zeigt ihre Ausgaben live in einem Fenster an.`<br>`Jedes Skript bekommt einen eigenen Reiter, der Reiter "Gesamt" zeigt alles zusammen.`<br>`Start: Doppelklick auf Start.bat (oder: py gui/gui_start.py)`<br>`"""` | Docstring: Die GUI startet alle Skripte, zeigt sie in Reitern (Tabs) an und wird über die Start.bat gestartet. |
| 8 | `import os` | `os` für Umgebungsvariablen und die Erkennung von Windows. |
| 9 | `import queue` | `queue`: thread-sichere Warteschlange. Darüber reichen die Lese-Threads ihre Zeilen an die GUI weiter. |
| 10 | `import subprocess` | `subprocess` startet andere Programme (hier die Skripte) als eigene Prozesse. |
| 11 | `import sys` | `sys`: `sys.executable` ist der Pfad des laufenden Python-Interpreters. |
| 12 | `import threading` | `threading`: Jedes Skript bekommt einen eigenen Lese-Thread, damit die GUI nicht einfriert. |
| 13 | `import tkinter as tk` | `tkinter` ist die GUI-Bibliothek, die bei Python schon dabei ist. Sie wird kurz `tk` genannt. |
| 14 | `import traceback` | `traceback` formatiert Fehlermeldungen (Tracebacks) als Text, damit sie in der GUI angezeigt werden können. |
| 15 | `import webbrowser` | `webbrowser` öffnet eine URL im Standardbrowser. |
| 16 | `from datetime import datetime` | `datetime` für Zeitstempel. |
| 17 | `from pathlib import Path` | `Path` für Pfade. |
| 18 | `from tkinter import messagebox, scrolledtext, ttk` | Aus tkinter: `messagebox` (Hinweisfenster), `scrolledtext` (Textfeld mit Scrollbalken), `ttk` (modernere Widgets). |
| 20 | `ORDNER = Path(__file__).resolve().parent.parent  # Hauptordner des Repos` | Hauptordner des Repos. Die GUI liegt in `gui/`, deshalb geht `.parent.parent` zwei Ebenen nach oben (Datei → `gui/` → Repo). |
| 21 | `CM = ORDNER / "client-monitoring"` | Unterordner `client-monitoring`. |
| 22 | `SUCHPFAD = os.pathsep.join(str(ORDNER / p) for p in ("skripte", "client-monitoring", "client-monitoring/zentrale"))` | Suchpfad für Python-Module (`PYTHONPATH`): die Ordner `skripte`, `client-monitoring` und `client-monitoring/zentrale`. `os.pathsep` ist das Trennzeichen des Betriebssystems (`;` unter Windows, `:` unter Linux). So finden die Tests die Skripte per `import`. |
| 24–34 | `SKRIPTE = [`<br>`    ("Zentrale (Server)", ["zentrale/zentrale.py"], CM, True, 0),`<br>`    ("Prozess-Anzahl", ["skripte/prozess_anzahl.py"], ORDNER, False, 0),`<br>`    ("RAM-Auslastung", ["skripte/ram_auslastung.py"], ORDNER, False, 0),`<br>`    ("RAM je Prozess", ["skripte/ram_prozesse.py"], ORDNER, False, 0),`<br>`    ("Client-Check", ["client_check.py"], CM, False, 0),`<br>`    ("Speicher-Warnung", ["skripte/speicher_warnung.py"], ORDNER, True, 0),`<br>`    ("Monitor", ["monitor.py"], CM, False, 2000),`<br>`    ("Unit-Tests", ["-m", "unittest", "discover", "-s", "tests", "-v"], ORDNER, False, 0),`<br>`    ("Verlauf (Grafik)", ["gui/verlauf.py"], ORDNER, True, 0),`<br>`]` | Liste aller Skripte. Jeder Eintrag enthält: Anzeigename, Befehl (ohne Python davor), Arbeitsordner, ob das Skript dauerhaft läuft und die Wartezeit beim „Alle starten“. Die Zentrale steht vorn, damit sie läuft, bevor der Monitor (2000 ms später) seine Werte schickt. Neu sind „RAM je Prozess“ (Messwert 3, #27) und „Verlauf (Grafik)“ (#30). Die Grafik öffnet ein eigenes Fenster. |
| 36 | `HINTERGRUND = "#1e1e1e"` | Hintergrundfarbe der Textfelder (dunkel wie in VS Code). |
| 37 | `SCHRIFT = "#d4d4d4"` | Schriftfarbe. |
| 38–39 | `FARBEN = {"bereit": "#808080", "läuft": "#3794ff", "fertig": "#4ec9b0",`<br>`          "Fehler": "#f14c4c", "gestoppt": "#cca700"}` | Farben der Statusanzeige: grau = bereit, blau = läuft, grün = fertig, rot = Fehler, gelb = gestoppt bzw. Softlimit. |
| 42 | `class SkriptTab:` | Klasse `SkriptTab`: ein Reiter für ein Skript. |
| 43 | `    """Ein Reiter mit Buttons, Statusanzeige und Ausgabefeld fuer ein Skript."""` | Docstring. |
| 45 | `    def __init__(self, app, name, befehl, ordner, dauerhaft):` | Konstruktor: wird beim Erstellen eines Reiters aufgerufen. |
| 46 | `        self.app = app` | Merkt sich das Hauptfenster-Objekt. |
| 47 | `        self.name = name` | Anzeigename. |
| 48 | `        self.befehl = befehl` | Befehl. |
| 49 | `        self.ordner = ordner` | Arbeitsordner. |
| 50 | `        self.dauerhaft = dauerhaft` | Ob das Skript dauerhaft läuft. |
| 51 | `        self.prozess = None` | Noch kein laufender Prozess. |
| 52 | `        self.gestoppt = False` | Merker: Wurde das Skript vom Benutzer gestoppt? |
| 54 | `        self.rahmen = ttk.Frame(app.reiter)` | Rahmen (Frame) als Inhalt des Reiters. |
| 55 | `        leiste = ttk.Frame(self.rahmen)` | Leiste für die Buttons. |
| 56 | `        leiste.pack(fill="x", padx=6, pady=6)` | Leiste oben einfügen, über die volle Breite. |
| 57 | `        ttk.Button(leiste, text="▶ Start", command=self.start).pack(side="left")` | Button „Start“: ruft beim Klick `self.start` auf. |
| 58 | `        ttk.Button(leiste, text="■ Stopp", command=self.stopp).pack(side="left", padx=4)` | Button „Stopp“. |
| 59 | `        ttk.Button(leiste, text="Leeren", command=self.leeren).pack(side="left")` | Button „Leeren“: löscht das Ausgabefeld. |
| 60 | `        if name.startswith("Zentrale"):` | Nur beim Reiter der Zentrale … |
| 61–62 | `            ttk.Button(leiste, text="Im Browser öffnen",`<br>`                       command=lambda: webbrowser.open("http://localhost:8000")).pack(side="left", padx=4)` | … gibt es zusätzlich den Button „Im Browser öffnen“ für http://localhost:8000. `lambda` erzeugt eine kleine namenlose Funktion. |
| 63 | `        art = "läuft dauerhaft bis Stopp" if dauerhaft else "läuft einmal durch"` | Text, ob das Skript einmal oder dauerhaft läuft. |
| 64 | `        ttk.Label(leiste, text=f"{' '.join(befehl)}  ({art})").pack(side="left", padx=10)` | Zeigt den Befehl und diesen Text als Beschriftung an. |
| 65 | `        self.status = tk.Label(leiste, text="bereit", fg="white", bg=FARBEN["bereit"], width=16)` | Statusanzeige (farbiges Feld, anfangs „bereit“). |
| 66 | `        self.status.pack(side="right")` | Statusanzeige rechts einfügen. |
| 68 | `        self.text = app.neues_textfeld(self.rahmen)` | Ausgabefeld erzeugen. |
| 69 | `        app.reiter.add(self.rahmen, text=f"● {name}")` | Reiter mit dem Namen in die Reiterleiste einfügen. |
| 71 | `    def setze_status(self, text, farbe):` | Methode `setze_status`: ändert Text und Farbe der Statusanzeige. |
| 72 | `        self.status.config(text=text, bg=FARBEN[farbe])` | Text und Hintergrundfarbe setzen. |
| 73 | `        index = self.app.reiter.index(self.rahmen)` | Position dieses Reiters ermitteln. |
| 74 | `        self.app.reiter.tab(index, text=f"{'▶' if farbe == 'läuft' else '●'} {self.name}")` | Reitertitel anpassen: ▶ während das Skript läuft, sonst ●. |
| 76 | `    def start(self):` | Methode `start`: startet das Skript. |
| 77 | `        if self.prozess and self.prozess.poll() is None:` | Läuft der Prozess noch (`poll()` gibt `None` zurück, solange er läuft) … |
| 78 | `            return  # laeuft schon` | … wird nichts getan, damit es nicht doppelt startet. |
| 79 | `        self.gestoppt = False` | Merker zurücksetzen. |
| 80 | `        befehl = [sys.executable, "-u", *self.befehl]  # -u: Ausgabe sofort, nicht gepuffert` | Befehl zusammenbauen: Python-Interpreter, `-u` (unbuffered, damit jede Ausgabe sofort ankommt) und der Skriptbefehl. `*` entpackt die Liste. |
| 81 | `        umgebung = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1", "PYTHONPATH": SUCHPFAD}` | Umgebungsvariablen kopieren, UTF-8 erzwingen (damit Umlaute korrekt ankommen) und `PYTHONPATH` auf den Suchpfad aus Zeile 22 setzen. |
| 82 | `        extra = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}` | Unter Windows kein zusätzliches schwarzes Konsolenfenster öffnen (`CREATE_NO_WINDOW`). |
| 83 | `        self.app.schreibe(self, f"=== {datetime.now():%H:%M:%S} Start: {' '.join(self.befehl)} ===\n")` | Startzeile in die Ausgabe schreiben. |
| 84 | `        try:` | Fehler abfangen: |
| 85–88 | `            self.prozess = subprocess.Popen(`<br>`                befehl, cwd=self.ordner, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,`<br>`                stdin=subprocess.DEVNULL, env=umgebung, text=True, encoding="utf-8",`<br>`                errors="replace", **extra)` | Startet das Skript als eigenen Prozess (`Popen`). Die normale Ausgabe (stdout) und die Fehlerausgabe (stderr) landen gemeinsam in einer Pipe, die Eingabe ist abgeschaltet (`DEVNULL`), der Text wird als UTF-8 gelesen. |
| 89 | `        except OSError as fehler:` | Kann das Programm nicht gestartet werden … |
| 90 | `            self.app.schreibe(self, f"Start fehlgeschlagen: {fehler}\n")` | … wird die Fehlermeldung ausgegeben … |
| 91 | `            self.setze_status("Fehler", "Fehler")` | … der Status auf Fehler gesetzt … |
| 92 | `            return` | … und abgebrochen. |
| 93 | `        self.setze_status("läuft", "läuft")` | Status „läuft“ (blau). |
| 94 | `        threading.Thread(target=self.lies_ausgabe, daemon=True).start()` | Startet einen Hintergrund-Thread, der die Ausgabe liest. `daemon=True` beendet ihn automatisch mit der GUI. |
| 96 | `    def lies_ausgabe(self):` | Methode `lies_ausgabe`: läuft im Hintergrund-Thread. |
| 97 | `        """Laeuft in einem eigenen Thread: liest jede Zeile und legt sie in die Warteschlange."""` | Docstring. |
| 98 | `        for zeile in self.prozess.stdout:` | Liest Zeile für Zeile, sobald das Skript etwas ausgibt. |
| 99 | `            self.app.warteschlange.put((self, zeile))` | Legt die Zeile zusammen mit dem Reiter in die Warteschlange. |
| 100 | `        code = self.prozess.wait()` | Nach der letzten Zeile wird auf das Prozessende gewartet und der Exit-Code geholt. |
| 101 | `        self.app.warteschlange.put((self, code))` | Der Exit-Code (eine Zahl) kommt ebenfalls in die Warteschlange. |
| 103 | `    def fertig(self, code):` | Methode `fertig`: wird aufgerufen, wenn das Skript beendet ist. |
| 104 | `        self.app.schreibe(self, f"=== {datetime.now():%H:%M:%S} beendet, Exit-Code {code} ===\n\n")` | Endzeile mit Uhrzeit und Exit-Code. |
| 105 | `        if self.gestoppt:` | Hat der Benutzer gestoppt … |
| 106 | `            self.setze_status("gestoppt", "gestoppt")` | … ist der Status gelb „gestoppt“. |
| 107 | `        elif code == 0:` | Exit-Code 0 bedeutet Erfolg … |
| 108 | `            self.setze_status("fertig (Exit 0)", "fertig")` | … grün „fertig“. |
| 109 | `        elif self.name == "Monitor" and code in (1, 2):` | Beim Monitor bedeuten die Exit-Codes 1 und 2 Softlimit und Hardlimit, keinen Programmfehler … |
| 111–112 | `            self.setze_status("Softlimit (Exit 1)" if code == 1 else "Hardlimit (Exit 2)",`<br>`                              "gestoppt" if code == 1 else "Fehler")` | … deshalb wird dort „Softlimit“ (gelb) oder „Hardlimit“ (rot) angezeigt. |
| 113 | `        else:` | Jeder andere Exit-Code … |
| 114 | `            self.setze_status(f"Exit-Code {code}", "Fehler")` | … wird rot als Fehler angezeigt. |
| 116 | `    def stopp(self):` | Methode `stopp`. |
| 117 | `        if self.prozess and self.prozess.poll() is None:` | Nur wenn der Prozess noch läuft: |
| 118 | `            self.gestoppt = True` | Merker setzen. |
| 119 | `            self.prozess.terminate()` | Prozess beenden (`terminate`; unter Windows sofort). |
| 121 | `    def leeren(self):` | Methode `leeren`. |
| 122 | `        self.text.config(state="normal")` | Das Textfeld ist normalerweise gesperrt (nur lesen), also kurz entsperren … |
| 123 | `        self.text.delete("1.0", "end")` | … alles von Zeile 1, Zeichen 0 bis zum Ende löschen … |
| 124 | `        self.text.config(state="disabled")` | … und wieder sperren. |
| 127 | `class App:` | Klasse `App`: das Hauptfenster. |
| 128 | `    def __init__(self, fenster):` | Konstruktor. |
| 129 | `        self.fenster = fenster` | Fenster merken. |
| 130 | `        self.warteschlange = queue.Queue()` | Warteschlange für die Ausgaben aller Skripte. |
| 131 | `        fenster.title("LF8 Skript-Zentrale")` | Fenstertitel. |
| 132 | `        fenster.geometry("1100x700")` | Fenstergröße 1100 × 700 Pixel. |
| 133 | `        fenster.configure(bg=HINTERGRUND)` | Dunkler Hintergrund. |
| 135 | `        leiste = ttk.Frame(fenster)` | Obere Leiste. |
| 136 | `        leiste.pack(fill="x", padx=8, pady=8)` | Leiste einfügen. |
| 137 | `        ttk.Button(leiste, text="▶▶ Alle starten", command=self.alle_starten).pack(side="left")` | Button „Alle starten“. |
| 138 | `        ttk.Button(leiste, text="■ Alle stoppen", command=self.alle_stoppen).pack(side="left", padx=4)` | Button „Alle stoppen“. |
| 139 | `        ttk.Button(leiste, text="Ausgaben speichern", command=self.speichern).pack(side="left")` | Button „Ausgaben speichern“. |
| 140 | `        ttk.Label(leiste, text=f"Python {sys.version.split()[0]}  \|  Ordner: {ORDNER}").pack(side="right")` | Rechts stehen die Python-Version und der Ordner. Das hilft bei der Fehlersuche. |
| 142 | `        self.reiter = ttk.Notebook(fenster)` | Reiterleiste (Notebook). |
| 143 | `        self.reiter.pack(fill="both", expand=True, padx=8, pady=(0, 8))` | Füllt den Rest des Fensters. |
| 144 | `        gesamt = ttk.Frame(self.reiter)` | Rahmen für den Reiter „Gesamt“. |
| 145 | `        self.gesamt_text = self.neues_textfeld(gesamt)` | Textfeld für alle Ausgaben zusammen. |
| 146 | `        self.reiter.add(gesamt, text="Gesamt")` | Reiter „Gesamt“ einfügen. |
| 148 | `        self.tabs = [SkriptTab(self, n, b, o, d) for n, b, o, d, _ in SKRIPTE]` | Erzeugt für jedes Skript aus `SKRIPTE` einen Reiter. Die Wartezeit `_` wird hier nicht gebraucht. |
| 149 | `        self.wartezeiten = [w for *_, w in SKRIPTE]` | Liste der Wartezeiten (`*_` verwirft alle Felder außer dem letzten). |
| 151 | `        fenster.protocol("WM_DELETE_WINDOW", self.schliessen)` | Beim Schließen des Fensters (X) wird zuerst `schliessen` aufgerufen. |
| 152 | `        fenster.report_callback_exception = self.zeige_fehler` | Leitet Programmfehler in Button-Funktionen an `zeige_fehler` weiter. Ohne das würden Fehler unter `pyw` (ohne Konsole) unsichtbar bleiben. |
| 153 | `        self.verarbeite_warteschlange()` | Startet das regelmäßige Abholen der Ausgaben. |
| 155 | `    def zeige_fehler(self, typ, wert, tb):` | Methode `zeige_fehler`: wird von tkinter bei einem unerwarteten Fehler aufgerufen (Typ, Fehlerobjekt, Traceback). |
| 156 | `        """Zeigt Programmfehler der GUI im Gesamt-Reiter an (pyw hat keine Konsole)."""` | Docstring. |
| 157 | `        text = "".join(traceback.format_exception(typ, wert, tb))` | Wandelt den Fehler in den üblichen Python-Fehlertext um. |
| 158 | `        self.gesamt_text.config(state="normal")` | Gesamt-Textfeld entsperren. |
| 159 | `        self.gesamt_text.insert("end", f"GUI-FEHLER:\n{text}\n")` | Fehlertext mit der Überschrift „GUI-FEHLER“ anhängen. |
| 160 | `        self.gesamt_text.config(state="disabled")` | Wieder sperren. |
| 162 | `    def neues_textfeld(self, eltern):` | Methode `neues_textfeld`: erzeugt ein dunkles Ausgabefeld. |
| 163–164 | `        feld = scrolledtext.ScrolledText(eltern, bg=HINTERGRUND, fg=SCHRIFT, insertbackground=SCHRIFT,`<br>`                                         font=("Consolas", 10), state="disabled", wrap="word")` | Textfeld mit Scrollbalken, dunklen Farben, Schrift Consolas 10, schreibgeschützt und mit Zeilenumbruch. |
| 165 | `        feld.pack(fill="both", expand=True, padx=6, pady=(0, 6))` | Einfügen, füllt den Platz. |
| 166 | `        return feld` | Feld zurückgeben. |
| 168 | `    def schreibe(self, tab, text):` | Methode `schreibe`: hängt Text an. |
| 169 | `        """Haengt Text an den Reiter des Skripts und an den Gesamt-Reiter an."""` | Docstring. |
| 170 | `        for feld, inhalt in ((tab.text, text), (self.gesamt_text, f"[{tab.name}] {text}")):` | Für zwei Ziele: den Reiter des Skripts (Text unverändert) und den Gesamt-Reiter (mit `[Name]` davor). |
| 171 | `            feld.config(state="normal")` | Entsperren. |
| 172 | `            feld.insert("end", inhalt)` | Text am Ende einfügen. |
| 173 | `            feld.see("end")` | Zum Ende scrollen, damit die neueste Zeile sichtbar ist. |
| 174 | `            feld.config(state="disabled")` | Wieder sperren. |
| 176 | `    def verarbeite_warteschlange(self):` | Methode `verarbeite_warteschlange`. |
| 177 | `        """Holt alle 100 ms neue Zeilen ab. tkinter darf nur aus dem Hauptthread geaendert werden."""` | Docstring: tkinter darf nur aus dem Hauptthread verändert werden. Deshalb schreiben die Threads nicht direkt ins Fenster, sondern in die Warteschlange. |
| 178 | `        try:` | Versuchen: |
| 179 | `            while True:` | So lange etwas da ist: |
| 180 | `                tab, inhalt = self.warteschlange.get_nowait()` | Nächsten Eintrag holen, ohne zu warten (`get_nowait`). |
| 181 | `                if isinstance(inhalt, int):` | Ist der Inhalt eine Zahl (Exit-Code) … |
| 182 | `                    tab.fertig(inhalt)` | … ist das Skript fertig. |
| 183 | `                else:` | Sonst (eine Textzeile) … |
| 184 | `                    self.schreibe(tab, inhalt)` | … wird sie angezeigt. |
| 185 | `        except queue.Empty:` | Ist die Warteschlange leer … |
| 186 | `            pass` | … passiert nichts. |
| 187 | `        self.fenster.after(100, self.verarbeite_warteschlange)` | In 100 ms ruft sich die Methode selbst wieder auf. So entsteht eine Schleife, ohne die GUI zu blockieren. |
| 189 | `    def alle_starten(self):` | Methode `alle_starten`. |
| 190 | `        for tab, warten in zip(self.tabs, self.wartezeiten):` | Für jeden Reiter mit seiner Wartezeit: |
| 191 | `            self.fenster.after(warten, tab.start)` | Startet ihn nach der Wartezeit (`after`). So läuft die Zentrale schon, wenn der Monitor startet. |
| 193 | `    def alle_stoppen(self):` | Methode `alle_stoppen`. |
| 194 | `        for tab in self.tabs:` | Für jeden Reiter: |
| 195 | `            tab.stopp()` | Stoppen. |
| 197 | `    def speichern(self):` | Methode `speichern`. |
| 198 | `        datei = ORDNER / f"ausgaben_{datetime.now():%Y-%m-%d_%H-%M-%S}.txt"` | Dateiname mit Datum und Uhrzeit, z. B. `ausgaben_2026-12-11_00-30-00.txt`. |
| 199 | `        datei.write_text(self.gesamt_text.get("1.0", "end"), encoding="utf-8")` | Inhalt des Gesamt-Reiters in die Datei schreiben. |
| 200 | `        messagebox.showinfo("Gespeichert", f"Ausgaben gespeichert in:\n{datei}")` | Hinweisfenster mit dem Speicherort. |
| 202 | `    def schliessen(self):` | Methode `schliessen`. |
| 203 | `        self.alle_stoppen()` | Zuerst alle laufenden Skripte stoppen, damit keine Prozesse (z. B. die Zentrale auf Port 8000) im Hintergrund weiterlaufen. |
| 204 | `        self.fenster.destroy()` | Dann das Fenster schließen. |
| 207 | `if __name__ == "__main__":` | Nur bei direktem Start: |
| 208 | `    wurzel = tk.Tk()` | Hauptfenster erzeugen. |
| 209 | `    ttk.Style().theme_use("clam")` | ttk-Design „clam“ (sieht auf allen Systemen gleich aus). |
| 210 | `    App(wurzel)` | App aufbauen. |
| 211 | `    wurzel.mainloop()` | Ereignisschleife starten: Ab hier wartet tkinter auf Klicks, bis das Fenster geschlossen wird. |


---

## gui/verlauf.py (Grafik #30, mit Live-Messung und Tooltip)

**Was macht das Skript?** Ein eigenes Fenster, das die Messwerte aus `client-monitoring/monitor.log` als Verlauf zeichnet: eine Linie mit farbigen Punkten (grün OK, gelb Softlimit, rot Hardlimit) und die beiden Limits als gestrichelte Linien. Oben wählt man Host, Messwert und wie viele Punkte gezeigt werden.

- **Live-Messung:** Beim Start misst das Fenster selbst, standardmäßig alle 5 Sekunden. Es nutzt dafür `monitor.pruefe()`, also genau die Logik von `monitor.py` mit Log, Mail und Zentrale. Der Button schaltet die Live-Messung an und aus, „Jetzt messen“ startet eine einzelne Messung.
- **Intervall einstellen:** „Messen alle [Zahl] [Sekunden/Minuten]“. Daneben steht, was das ergibt (z. B. „= 12 Messungen pro Minute“). Die Änderung gilt sofort und wird gespeichert. Erlaubt sind 2 Sekunden bis 24 Stunden.
- **Grenzwerte einstellen:** Der Knopf „Grenzwerte …“ öffnet ein kleines Fenster mit Soft- und Hardlimit für jeden Messwert und dem Standardwert daneben. „Speichern“ prüft die Eingaben (Zahlen, Soft < Hard, Prozent höchstens 100) und übernimmt sie für die nächste Messung. „Standard eintragen“ setzt die Werte aus `monitor.ini` zurück in die Felder.
- **Wo wird gespeichert?** In `client-monitoring/monitor.local.ini`. Sie überschreibt nur die geänderten Werte aus `monitor.ini`. Per `.gitignore` kommt sie nicht ins Repo, also hat jeder Rechner seine eigenen Werte, und die Standardwerte für alle bleiben in `monitor.ini`. Auch `monitor.py` liest diese Datei.
- **Tooltip:** Fährt man mit der Maus über einen Punkt, zeigt ein Kasten Datum und Uhrzeit, Wert, Status und die Limits.
- **y-Achse:** Bei Prozentwerten geht sie bis 100. Bei allen anderen Werten (z. B. Prozessanzahl) bekommt sie etwas Luft über Hardlimit bzw. Maximum, aufgerundet auf eine glatte Zahl.

Das Fenster braucht nur tkinter, kein Zusatzpaket.

**Test:** `tests/test_verlauf.py` prüft den Log-Parser, die y-Achse, den Tooltip-Text, die Suche nach dem Punkt unter der Maus und die Live-Messung (mit Attrappe statt echter Messung). Außerdem schützt der Test davor, dass jemand das Log-Format in `monitor.py` ändert, ohne die Grafik anzupassen. `tests/test_einstellungen.py` prüft Intervall-Umrechnung, Eingabeprüfung der Grenzwerte und das Speichern in `monitor.local.ini` (in einem Temp-Ordner, die echte Datei bleibt unberührt).

Dieses Skript ist abschnittsweise erklärt:

| Zeilen | Abschnitt | Was passiert |
|---|---|---|
| 1–19 | Docstring | Zweck, was im Fenster einstellbar ist, und Aufruf (`--intervall`, `--ohne-messung`, `--datei`, `-h`). |
| 20–28 | Importe | `configparser` (Standardwerte lesen), `math` (Achse, Abstand), `re` (reguläre Ausdrücke), `sys` (Suchpfad für `monitor`), `threading` (Live-Messung im Hintergrund), `defaultdict`, `datetime`, `Path`. tkinter wird erst beim Öffnen des Fensters importiert, damit die Tests auch ohne Bildschirm laufen (z. B. auf GitHub). |
| 30–33 | Pfade | Repo-Ordner, `client-monitoring`, die Standard-Log-Datei und `monitor.ini`, berechnet von der Lage der Datei aus. |
| 37–40 | `MUSTER` | Regulärer Ausdruck für eine Messzeile. Benannte Gruppen (`(?P<name>…)`) holen Zeit, Host, Messwert-Text, Wert, Status, Soft- und Hardlimit heraus. |
| 42–46 | Konstanten | Status → Farbe, Farben der Fläche und des Tooltips, Auswahl „Anzeige“, Einheiten (Sekunden = 1, Minuten = 60) und die Grenzen fürs Intervall (2 s bis 24 h, Standard 5 s). |
| 51–65 | `lies_log()` | Geht alle Zeilen durch. Passt eine Zeile nicht auf das Muster (Fehler, Mail, Start), wird sie übersprungen. Treffer werden nach (Host, Messwert) gruppiert: `{(host, text): [(zeit, wert, status, soft, hard), …]}`. |
| 68–73 | `lies_datei()` | Liest die Datei (mit `errors="replace"` gegen kaputte Zeichen). Fehlt sie, gibt es eine leere Auswertung statt eines Absturzes. |
| 76–82 | `schoene_obergrenze()` | Rundet auf einen glatten Wert auf (660 → 700). `math.log10` bestimmt die Größenordnung, dann wird der kleinste passende Faktor gesucht. |
| 85–90 | `achsen_obergrenze()` | Für Messwerte mit „%“ im Namen ist die Achse genau 0–100. Sonst gibt es 10 % Luft über Hardlimit bzw. größtem Wert. |
| 93–97 | `beschreibung()` | Baut den Tooltip-Text: Datum + Uhrzeit, Messwert, Status, Soft-/Hardlimit. |
| 100–107 | `naechster_punkt()` | Sucht den Punkt, der dem Mauszeiger am nächsten ist. `math.hypot` berechnet den Abstand (Satz des Pythagoras). Nur Punkte bis 10 Pixel Abstand zählen. |
| 110–116 | `in_sekunden()` | Rechnet die Eingabe in Sekunden um („2“ + „Minuten“ → 120). Ein Komma wird zum Punkt („0,5“ geht). Ist der Text keine Zahl, kommt ein `ValueError`. Das Ergebnis wird mit `min(max(…))` auf 2 s bis 24 h begrenzt. |
| 119–123 | `zahl_und_einheit()` | Der umgekehrte Weg für die Anzeige: volle Minuten als Minuten (600 → 10 Minuten), sonst Sekunden. |
| 126–131 | `dauer_text()` | Kurzform für den Live-Knopf: „5 s“, „2 min“, „1 min 30 s“. `divmod` liefert Minuten und Rest auf einmal. |
| 134–139 | `takt_text()` | Wie viele Messungen das ergibt: bis 60 s pro Minute, darüber pro Stunde. Geht die Rechnung glatt auf, steht „=“, sonst „≈“ und eine Nachkommastelle mit deutschem Komma. |
| 142–161 | `lies_grenzwerte()` | Prüft alle Eingaben aus dem Grenzwerte-Fenster: Zahl (Komma erlaubt), nicht negativ, Soft kleiner als Hard, bei Prozentwerten höchstens 100. Jede Fehlermeldung nennt den Messwert, damit man sieht, welche Zeile falsch ist. |
| 166–184 | `LiveMessung.__init__` | Importiert `monitor.py`, lädt `monitor.ini` (mit eigenen Werten) und richtet das Log ein. Ohne `--intervall` gilt das gespeicherte Intervall aus `[verlauf]`, sonst 5 s. Zwei `threading.Event`: `stopp` beendet den Hintergrund-Thread, `wecker` unterbricht die Wartezeit. |
| 186–190 | `setze_intervall()` | Neues Intervall merken, in `monitor.local.ini` speichern und den Wecker auslösen: Es wird sofort gemessen und danach im neuen Takt weiter. Ohne Wecker würde ein alter Takt von 10 Minuten erst zu Ende gewartet. |
| 192–202 | `grenzwerte()` | Liste aller Messwerte mit Limits: aktueller Wert (mit eigenen Änderungen) und Standardwert. Für den Standard wird nur `monitor.ini` gelesen, ohne `monitor.local.ini`. |
| 204–214 | `speichere_grenzwerte()` | Schreibt die neuen Grenzwerte. Ist ein Wert gleich dem Standard, wird er aus der eigenen Datei entfernt (`None`), damit spätere Änderungen an `monitor.ini` wieder greifen. Danach wird die Konfiguration neu geladen und sofort gemessen. |
| 216–232 | `einmal`, `starten`, `anhalten`, `laeuft` | Eine Einzelmessung in eigenem Thread, die Dauer-Messung starten oder stoppen (Stopp weckt auch den Wecker, damit sie sofort endet), abfragen, ob sie läuft. |
| 234–241 | `_schleife()` | Der Hintergrund-Thread: `monitor.pruefe()` aufrufen, dann bis zu `intervall` Sekunden auf den Wecker warten und ihn zurücksetzen. Ein Fehler in einer Runde landet im Log, die Messung läuft weiter. |
| 249–321 | `VerlaufFenster.__init__` | Baut das Fenster: Leiste 1 mit Host, Messwert, Anzeige und Info-Text. Leiste 2 mit Live-Knopf, „Jetzt messen“, „Messen alle“ (`ttk.Spinbox` für die Zahl, `Combobox` für die Einheit, Text mit Messungen pro Minute) und „Grenzwerte …“. Enter, Verlassen des Felds, die Pfeile der Spinbox und die Einheitenwahl übernehmen das Intervall. Ohne Live-Messung sind diese Elemente ausgegraut. Darunter die Zeichenfläche (`tk.Canvas`) mit Tooltip bei Mausbewegung. Beim Schließen wird die Live-Messung gestoppt. |
| 324–330 | `knopf_beschriften()` | Live-Knopf beschriften („■ Live stoppen (5 s)“ oder „▶ Live-Messung starten“) und den Takt-Text aktualisieren. |
| 332–344 | `intervall_uebernehmen()` | Eingabe umrechnen. Bei Unsinn bleibt der alte Wert. Die Felder zeigen danach den tatsächlich genutzten Wert (z. B. 1 s → 2 s). Nur wenn sich etwas ändert, wird gespeichert. |
| 346–347 | `grenzwerte_oeffnen()` | Öffnet das Grenzwerte-Fenster. Nach dem Speichern wird die Grafik 2,5 s später neu geladen, damit der neue Punkt mit den neuen Limit-Linien schon da ist. |
| 349–363 | Bedienung | Live umschalten, Einzelmessung (nach 2,5 s neu laden, weil die CPU-Messung 1 s dauert), Schließen. |
| 366–384 | Daten | `laden_einmal()` liest das Log und füllt die Auswahllisten. `laden()` wiederholt das per `after()` alle 2 Sekunden bei laufender Live-Messung, sonst alle 10 Sekunden. |
| 387–401 | `zeichnen()`: Start | Fläche löschen, die gewählte Messreihe holen und auf die letzten N Punkte kürzen, Info-Text setzen. Ohne Daten erscheint ein Hinweis. |
| 403–411 | Koordinaten | Ränder und y-Obergrenze festlegen. `y(wert)` und `x(index)` rechnen Messwerte in Pixel um. In tkinter wächst y nach **unten**, deshalb `unten - …`. |
| 413–424 | Achsen und Limits | Achsen, waagrechte Hilfslinien mit Beschriftung, Soft- und Hardlimit als gestrichelte Linien (`dash=(6, 4)`). Die Limits kommen vom letzten Messpunkt, also zeigt die Grafik nach einer Änderung ab der nächsten Messung die neuen Linien. |
| 426–433 | Verlauf | Die Pixelpositionen werden für den Tooltip gemerkt. Dann wird die Linie gezeichnet und pro Messung ein Kreis in Statusfarbe (bei vielen Punkten kleiner). |
| 435–442 | Zeitachse | Erster, mittlerer und letzter Zeitpunkt unten, oben links der aktuelle Wert mit Uhrzeit. |
| 444–463 | `maus_bewegt()` | Alten Tooltip löschen (Tag `"tipp"`), Punkt unter der Maus suchen, ihn weiß umranden und einen Kasten mit `beschreibung()` daneben zeichnen. Der Kasten steht rechts vom Punkt, am rechten Rand links davon. |
| 466–505 | `GrenzwertFenster.__init__` | Ein `tk.Toplevel` (zweites Fenster). `transient()` hält es über dem Hauptfenster, `grab_set()` sperrt das Hauptfenster, solange es offen ist. Mit `grid()` entsteht eine Tabelle: Messwert, zwei Eingabefelder (`ttk.Entry`), Standardwert. Darunter eine Meldezeile und die Knöpfe. Enter speichert, Esc schließt. |
| 507–513 | `standard()` | Schreibt die Standardwerte aus `monitor.ini` in alle Felder. Gespeichert wird erst mit „Speichern“. |
| 515–524 | `speichern()` | Liest alle Felder, prüft sie mit `lies_grenzwerte()`. Bei einem Fehler erscheint die Meldung rot und das Fenster bleibt offen. Sonst wird gespeichert, das Fenster geschlossen und die Grafik neu geladen. |
| 527–555 | `main()` | Parameter lesen (`epilog` zeigt Beispiele bei `-h`). Ein angegebenes `--intervall` wird auf 2 s bis 24 h begrenzt und hat Vorrang vor dem gespeicherten Wert. Die Live-Messung gibt es nur für das eigene `monitor.log` und nicht bei `--ohne-messung`. Dann Fenster erzeugen und Ereignisschleife starten. |
---

## Neue Tests (Sprint 3)

| Datei | Tests | prüft |
|---|---:|---|
| `tests/test_messwert3_parameter.py` | 10 | Messwert 3 (größter RAM-Verbraucher, Top-Liste, Limits in der INI) und `--limit`/`--nur` aus #24, inkl. ungültiger Eingaben. Außerdem, dass simulierte Werte nicht mehr unnötig gemessen werden. |
| `tests/test_einstellungen.py` | 14 | Einstellungen ohne Code: Intervall-Umrechnung (Sekunden/Minuten, Grenzen 2 s bis 24 h), Anzeige-Texte, Eingabeprüfung der Grenzwerte, `monitor.local.ini` überschreibt `monitor.ini` ohne sie zu ändern, Intervall und Grenzwerte werden gespeichert und gelten für die nächste Messung. |
| `tests/test_verlauf.py` | 12 | Log-Parser der Grafik: nur Messzeilen, Gruppierung nach Host und Messwert, Limits und Zeit, fehlende Datei, y-Achse (Prozent bis 100), Tooltip-Text, Punkt unter der Maus, Live-Messung, Kopplung an das Log-Format von `monitor.py`. |

Alle Tests laufen bei jedem Push automatisch über GitHub Actions (`.github/workflows/tests.yml`).
---

## Start.bat 

**Was macht das Skript?** Startet per Doppelklick die GUI. Vorher prüft sie Python, installiert bei Bedarf `psutil` und prüft `tkinter`.

**Test auf deinem PC:**  Doppelklick öffnet die GUI ohne Konsolenfenster (über pyw). psutil war bereits installiert.

| Zeile | Code | Erklärung |
|---:|---|---|
| 1 | `@echo off` | `@echo off`: Die Befehle selbst werden nicht angezeigt, nur ihre Ausgaben. Das `@` blendet auch diese Zeile aus. |
| 6 | `title LF8 Skript-Zentrale` | Titel des Konsolenfensters. |
| 7 | `cd /d "%~dp0"` | Wechselt in den Ordner, in dem die Start.bat liegt (`%~dp0` = Laufwerk und Pfad dieser Datei). `/d` wechselt bei Bedarf auch das Laufwerk. So klappt der Doppelklick von überall. |
| 10 | `set "PY="` | Leert die Variable `PY`. |
| 11 | `where py >nul 2>nul && set "PY=py -3"` | `where py` sucht den Python-Launcher. Wird er gefunden (`&&` = nur bei Erfolg), wird `PY` auf `py -3` gesetzt. |
| 12 | `if not defined PY where python >nul 2>nul && set "PY=python"` | Ist `PY` noch leer, wird stattdessen `python` gesucht. |
| 13 | `if not defined PY (` | Ist überhaupt kein Python gefunden worden … |
| 14 | `    echo Python wurde nicht gefunden. Bitte von https://www.python.org installieren.` | … kommt ein Hinweis mit der Download-Adresse … |
| 15 | `    pause` | … `pause` wartet auf einen Tastendruck, damit man die Meldung lesen kann … |
| 16 | `    exit /b 1` | … und das Skript endet mit Fehlercode 1. |
| 17 | `)` | Ende des Blocks. |
| 20 | `%PY% -c "import psutil" >nul 2>nul` | Versucht, `psutil` zu importieren. Die Ausgaben werden verworfen (`>nul 2>nul`). |
| 21 | `if errorlevel 1 (` | `errorlevel 1` heißt: Der letzte Befehl ist fehlgeschlagen, `psutil` fehlt also. |
| 22 | `    echo psutil fehlt und wird jetzt installiert ...` | Hinweis ausgeben. |
| 23 | `    %PY% -m pip install --user psutil` | Installiert `psutil` mit pip für den aktuellen Benutzer (`--user`). Dafür sind keine Admin-Rechte nötig. |
| 24 | `    if errorlevel 1 (` | Ist die Installation fehlgeschlagen … |
| 25 | `        echo Installation von psutil fehlgeschlagen.` | … kommt eine Meldung … |
| 26 | `        pause` | … dann Pause … |
| 27 | `        exit /b 1` | … und Abbruch. |
| 28 | `    )` | Ende des inneren Blocks. |
| 29 | `)` | Ende des äußeren Blocks. |
| 32 | `%PY% -c "import tkinter" >nul 2>nul` | Prüft, ob `tkinter` vorhanden ist (die GUI-Bibliothek). |
| 33 | `if errorlevel 1 (` | Fehlt sie … |
| 34 | `    echo tkinter fehlt. Python neu installieren und "tcl/tk and IDLE" anhaken.` | … kommt der Hinweis, wie man es repariert … |
| 35 | `    pause` | … dann Pause … |
| 36 | `    exit /b 1` | … und Abbruch. |
| 37 | `)` | Ende des Blocks. |
| 40 | `where pyw >nul 2>nul` | Sucht `pyw`. Das ist die Python-Variante ohne Konsolenfenster. |
| 41 | `if errorlevel 1 (` | Gibt es kein `pyw` … |
| 42 | `    %PY% gui\gui_start.py` | … wird die GUI mit normalem Python gestartet. Das Konsolenfenster bleibt dann offen. |
| 43 | `) else (` | Sonst … |
| 44 | `    start "" pyw -3 gui\gui_start.py` | … startet `start ""` die GUI mit `pyw` als eigenes Programm. Die Batch-Datei muss nicht warten. |
| 45 | `)` | Ende des Blocks. |
| 46 | `exit /b 0` | Batch-Datei mit Code 0 (Erfolg) beenden. Das Konsolenfenster schließt sich. |

---

## Infrastruktur-Dateien (abschnittsweise)

Diese Dateien sind keine Python-Skripte, sondern Konfiguration und Automatisierung für die Vorführung. Sie werden deshalb nach Abschnitten erklärt.

| Datei | Abschnitt | Was passiert |
|---|---|---|
| `monitor.ini` | `[limits]` | Soft- und Hardlimit je Wert: CPU 80/95 %, RAM 80/95 %, Platte 85/95 %, Prozesse 400/600. |
| | `[alarm]` | `sperrzeit_minuten = 60`: höchstens eine Alarm-Mail pro Wert und Stunde. |
| | `[zentrale]` | Ein/Aus und die URL, an die `monitor.py` die Werte schickt (`http://localhost:8000/api/werte`). |
| | `[log]` | Name der Log-Datei. |
| | `[smtp]` | Mailserver (Standard: Mailpit auf localhost:1025, ohne Verschlüsselung), Absender, Empfänger. Das Passwort steht nie hier, sondern in der Umgebungsvariable `LF8_SMTP_PASSWORT`. |
| `demo.ps1` | `param(...)` | PowerShell-Parameter: Aktion (`start`, `status`, `last`, `alarm`, `stopp`), VM-Name und Dauer der Last. |
| | `Show-Mails` | Fragt die REST-API von Mailpit ab (`/api/v1/messages`) und zeigt die letzten 3 Mails. |
| | `start` | `docker compose up -d`, startet die 3 VMs mit Multipass und öffnet Zabbix, Mailpit und die Zentrale im Browser. |
| | `status` | Zeigt die Container, die VMs, die letzten 4 Log-Zeilen jeder VM, den Stand der Zentrale und die Mails. |
| | `last` | Startet `stress-ng` auf einer VM (120 s volle CPU-Last), wartet 70 s und zeigt dann Log und Mails. |
| | `alarm` | Führt `monitor.py --simuliere ram=97` in der VM aus (simulierter Hardlimit-Alarm). |
| | `stopp` | Hält VMs und Container an. Die Daten bleiben erhalten. |
| `docker-compose.yml` | `postgres-server` | PostgreSQL 16, die Datenbank für Zabbix. |
| | `zabbix-server` | Zabbix-Server 7.0, nimmt auf Port 10051 die Werte der Agents an. |
| | `zabbix-web` | Weboberfläche von Zabbix auf http://localhost:8080. |
| | `lf8-client-1` | Simulierter Client mit Zabbix-Agent. |
| | `mailpit` | Test-Mailserver: SMTP auf Port 1025, Postfach auf http://localhost:8025. |
| | `zentrale` | Läuft im Container `python:3.13-alpine` und startet `zentrale.py` auf Port 8000. Die Datenbank liegt im Volume `zentrale-daten`. |
| `vms/cloud-init.yaml` | `packages` | Installiert beim ersten Start der VM psutil, stress-ng und chrony (Zeitabgleich). |
| | `runcmd` | Bindet die Zabbix-7.0-Paketquelle ein, installiert den Agent, trägt das Gateway (= Windows-Host) als Zabbix-Server ein und setzt Hostname und `HostMetadata=lf8` für die Autoregistrierung. |
| `vms/setup-vms.ps1` | Schleife über `lf8-vm1..3` | Legt fehlende VMs an (1 CPU, 1,5 GB RAM, 8 GB Platte), kopiert `client_check.py`, `monitor.py`, `monitor.ini` und `setup-monitor.sh` hinein, entfernt die Windows-Zeilenenden und führt das Setup aus. |
| `vms/setup-monitor.sh` | chrony | Stellt die Uhr der VM sofort, auch bei großer Abweichung nach Standby. |
| | `/opt/lf8` | Kopiert die Skripte dorthin. |
| | `host-ip-aktualisieren.sh` | Ermittelt die IP des Windows-Hosts (Standard-Gateway) und trägt sie in `monitor.ini` (SMTP und Zentrale) und in die Zabbix-Agent-Konfiguration ein. |
| | `/etc/cron.d/lf8-monitor` | Beim Start: IP aktualisieren. Jede Minute: `monitor.py`. Alle 5 Minuten: Uhrzeit abgleichen. |

## Gefundene Auffälligkeiten und Verbesserungsideen

Beim Testen und Durchgehen der Zeilen ist Folgendes aufgefallen. Keiner der Punkte ist ein Absturz unter Windows. Es lohnt sich aber, sie im Team zu besprechen.

1. **`Warnung Skript.py` läuft nur unter Windows.** `PFAD = "C:\\"` ist fest eingetragen. Unter Linux (z. B. auf den VMs) bricht das Skript mit `FileNotFoundError` ab. Lösung wie in `client_check.py`: `"/" if os.name != "nt" else "C:\\"`.
2. **`Warnung Skript.py` ist unter 50 % stumm.** Es gibt nur die Startzeile aus, dann 60 s nichts. Das wirkt, als hinge es. Eine kurze OK-Zeile pro Runde würde helfen.
3. ~~**`Belastungs Skript`: Name und Endung.**~~ **Erledigt:** heißt jetzt `skripte/ram_auslastung.py`.
4. ~~**Leerzeichen in Dateinamen.**~~ **Erledigt:** `Warnung Skript.py` heißt jetzt `skripte/speicher_warnung.py`. Der Test lädt die Datei weiter per Pfad, ein normaler `import speicher_warnung` würde jetzt aber auch gehen.
5. ~~**`monitor.py`, Funktion `messe()`:** Es wurde immer gemessen, auch bei simulierten Werten.~~ **Erledigt:** Gemessen wird nur noch, wenn kein simulierter Wert vorliegt. Ein Test sichert das ab.
6. **Doppelte Logik:** `Warnung Skript.py` (Platte, 50/80 %) und `monitor.py` (Platte, 85/95 % aus `monitor.ini`) prüfen denselben Wert mit unterschiedlichen Limits. Das Team sollte sich auf einen Weg einigen.
7. ~~**Tests fehlen für `client-monitoring/`.**~~ **Erledigt:** `tests/test_client_monitoring.py` prüft `bewerte()`, `lies_simulation()` und `pruefe_meldung()`, `tests/test_integration.py` den Weg Monitor → Zentrale. GitHub Actions führt alle Tests bei jedem Push aus.
8. **Zentrale ohne Anmeldung** (steht schon im README): Sie lauscht auf `0.0.0.0`, deshalb fragt die Windows-Firewall beim ersten Start nach. Für den echten Betrieb wären HTTPS und ein API-Schlüssel nötig.
