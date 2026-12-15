# ---------- IMPORTS ----------
# Ein Import holt fertigen Code aus Python, damit wir ihn nicht selbst schreiben müssen.

import importlib.util   # Werkzeug, um eine Python-Datei per Pfad zu laden (wegen des Leerzeichens im Dateinamen)
import unittest         # Das eingebaute Testmodul von Python
from pathlib import Path  # Erleichtert den Umgang mit Dateipfaden
from unittest import mock # "mock" ersetzt echte Funktionen durch Attrappen, z. B. den echten Speicherzugriff

# ---------- DAS ZU TESTENDE SKRIPT LADEN ----------
# Das Skript liegt im Ordner skripte/ (früher "Warnung Skript.py"). Wir laden die Datei per Pfad,
# damit der Test aus jedem Ordner heraus funktioniert.

pfad = Path(__file__).resolve().parent.parent / "skripte" / "speicher_warnung.py"  # Pfad zum Skript im Ordner skripte/
spec = importlib.util.spec_from_file_location("warnung", pfad)  # Bauplan für das Modul erstellen, Name "warnung"
warnung = importlib.util.module_from_spec(spec)        # Leeres Modul aus dem Bauplan erstellen
spec.loader.exec_module(warnung)                       # Den Code der Datei in das Modul ausführen

# Ab hier kann der Test auf alles zugreifen, was im Skript steht, z. B. warnung.belegung_prozent


# ---------- DIE TESTKLASSE ----------
# Eine Klasse fasst mehrere zusammengehörige Tests zusammen.
# unittest.TestCase bringt die nötigen Prüffunktionen (assert...) mit.

class SchwellenTest(unittest.TestCase):

    # ----- Test 1: Rechnet der Prozentwert richtig? -----
    def test_belegung_wird_richtig_berechnet(self):
        # mock.patch ersetzt shutil.disk_usage kurzzeitig durch eine Attrappe.
        # Die Attrappe gibt (gesamt, belegt, frei) = (100, 85, 15) zurück, also 85 von 100 Bytes belegt.
        with mock.patch("shutil.disk_usage", return_value=(100, 85, 15)):
            # Wir rufen die echte Funktion auf. Sie sollte 85 % zurückgeben.
            # assertAlmostEqual prüft, dass beide Werte (fast) gleich sind.
            self.assertAlmostEqual(warnung.belegung_prozent("C:\\"), 85)
            # "C:\\" ist der Laufwerkspfad. Der doppelte Backslash ist in Python ein normaler Backslash.

    # ----- Test 2: Bei 85 % muss die Hardlimit-Warnung und die Aktion kommen -----
    def test_hardlimit_warnung_und_aktion(self):
        # Mehrere Attrappen gleichzeitig:
        # - belegung_prozent gibt immer 85 zurück
        # - warnung und aktion werden ersetzt, damit wir zählen können, wie oft sie aufgerufen werden
        # - time.sleep wirft beim ersten Aufruf KeyboardInterrupt, damit die Endlosschleife sofort endet
        with mock.patch.object(warnung, "belegung_prozent", return_value=85), \
             mock.patch.object(warnung, "warnung") as mock_warnung, \
             mock.patch.object(warnung, "aktion") as mock_aktion, \
             mock.patch.object(warnung.time, "sleep", side_effect=KeyboardInterrupt):

            # main() läuft eine Endlosschleife. Das KeyboardInterrupt stoppt sie nach dem ersten Durchlauf.
            # assertRaises erwartet genau diesen Abbruch. Ohne ihn würde der Test nie enden.
            with self.assertRaises(KeyboardInterrupt):
                warnung.main()

            # Prüfen, ob warnung genau einmal mit diesen Werten aufgerufen wurde:
            # Stufe "HARDLIMIT-WARNUNG" und Prozentwert 85
            mock_warnung.assert_called_once_with("HARDLIMIT-WARNUNG", 85)

            # Prüfen, ob aktion genau einmal aufgerufen wurde
            mock_aktion.assert_called_once()

    # ----- Test 3: Bei 40 % darf nichts passieren -----
    def test_keine_warnung_unter_softlimit(self):
        # Gleicher Aufbau wie oben, aber der Füllstand ist 40 % (unter dem Softlimit von 50 %)
        with mock.patch.object(warnung, "belegung_prozent", return_value=40), \
             mock.patch.object(warnung, "warnung") as mock_warnung, \
             mock.patch.object(warnung, "aktion") as mock_aktion, \
             mock.patch.object(warnung.time, "sleep", side_effect=KeyboardInterrupt):

            # Auch hier beendet KeyboardInterrupt die Schleife nach einem Durchlauf
            with self.assertRaises(KeyboardInterrupt):
                warnung.main()

            # Bei 40 % darf weder gewarnt noch eine Aktion ausgeführt werden
            mock_warnung.assert_not_called()
            mock_aktion.assert_not_called()


# ---------- START DER TESTS ----------
# Dieser Block startet die Tests nur, wenn du die Datei direkt ausführst.
if __name__ == "__main__":
    unittest.main()  # Führt alle Tests in dieser Datei aus und zeigt das Ergebnis an