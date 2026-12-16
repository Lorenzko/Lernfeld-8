"""Tests fuer die Einstellungen ohne Code: Intervall und Grenzwerte (monitor.local.ini)."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "gui"))
sys.path.insert(0, str(REPO / "client-monitoring"))

import monitor  # noqa: E402
import verlauf  # noqa: E402


class IntervallTest(unittest.TestCase):

    def test_umrechnung_in_sekunden(self):
        self.assertEqual(verlauf.in_sekunden("10", "Sekunden"), 10)
        self.assertEqual(verlauf.in_sekunden("2", "Minuten"), 120)
        self.assertEqual(verlauf.in_sekunden("0,5", "Minuten"), 30)

    def test_grenzen_2_sekunden_bis_24_stunden(self):
        self.assertEqual(verlauf.in_sekunden("1", "Sekunden"), 2)
        self.assertEqual(verlauf.in_sekunden("5000", "Minuten"), 24 * 3600)

    def test_unsinn_wird_abgelehnt(self):
        with self.assertRaises(ValueError):
            verlauf.in_sekunden("abc", "Sekunden")

    def test_anzeige_im_eingabefeld(self):
        self.assertEqual(verlauf.zahl_und_einheit(600), (10, "Minuten"))
        self.assertEqual(verlauf.zahl_und_einheit(90), (90, "Sekunden"))

    def test_texte(self):
        self.assertEqual(verlauf.dauer_text(5), "5 s")
        self.assertEqual(verlauf.dauer_text(90), "1 min 30 s")
        self.assertEqual(verlauf.takt_text(5), "= 12 Messungen pro Minute")
        self.assertEqual(verlauf.takt_text(7), "≈ 8,6 Messungen pro Minute")
        self.assertEqual(verlauf.takt_text(60), "= 1 Messung pro Minute")
        self.assertEqual(verlauf.takt_text(600), "= 6 Messungen pro Stunde")


class GrenzwertEingabeTest(unittest.TestCase):

    def test_gueltige_eingabe_mit_komma(self):
        self.assertEqual(verlauf.lies_grenzwerte({"ram": ("RAM in %", "70,5", "90")}), {"ram": (70.5, 90.0)})

    def test_fehler_nennen_den_messwert(self):
        faelle = [("RAM in %", "90", "70"), ("RAM in %", "x", "90"), ("RAM in %", "80", "120"),
                  ("Prozesse", "-1", "5")]
        for eingabe in faelle:
            with self.subTest(eingabe=eingabe), self.assertRaisesRegex(ValueError, eingabe[0]):
                verlauf.lies_grenzwerte({"wert": eingabe})

    def test_prozesse_duerfen_ueber_100(self):
        self.assertEqual(verlauf.lies_grenzwerte({"procs": ("Prozesse", "400", "600")}), {"procs": (400.0, 600.0)})


class EigeneIniTest(unittest.TestCase):
    """monitor.local.ini ueberschreibt monitor.ini, ohne sie zu veraendern."""

    def setUp(self):
        self.ordner = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.ordner)
        self.ini = self.ordner / "monitor.ini"
        shutil.copy(REPO / "client-monitoring" / "monitor.ini", self.ini)
        self.original = self.ini.read_text(encoding="utf-8")

    def test_eigene_werte_ueberschreiben_standard(self):
        monitor.speichere_eigene(self.ini, {"limits": {"ram_soft": "70", "ram_hard": "85"}})
        config = monitor.lade_config(str(self.ini))
        self.assertEqual(config["limits"].getfloat("ram_soft"), 70)
        self.assertEqual(config["limits"].getfloat("cpu_soft"), 80)   # unveraendert aus monitor.ini
        self.assertEqual(self.ini.read_text(encoding="utf-8"), self.original)
        self.assertTrue((self.ordner / "monitor.local.ini").exists())

    def test_none_loescht_eigenen_wert(self):
        monitor.speichere_eigene(self.ini, {"limits": {"ram_soft": "70"}})
        monitor.speichere_eigene(self.ini, {"limits": {"ram_soft": None}})
        self.assertEqual(monitor.lade_config(str(self.ini))["limits"].getfloat("ram_soft"), 80)

    def test_pruefe_limits(self):
        monitor.pruefe_limits(70, 90)
        for soft, hard in ((90, 70), (80, 80), (-1, 5)):
            with self.subTest(soft=soft, hard=hard), self.assertRaises(ValueError):
                monitor.pruefe_limits(soft, hard)

    def live(self, **kwargs):
        with mock.patch.object(monitor, "richte_log_ein"):
            return verlauf.LiveMessung(ini=self.ini, **kwargs)

    def test_intervall_wird_gespeichert(self):
        self.assertEqual(self.live().intervall, 5)          # Standard ohne eigene Datei
        self.live().setze_intervall(120)
        self.assertEqual(self.live().intervall, 120)        # naechster Start nimmt den gespeicherten Wert
        self.assertEqual(self.live(intervall=10).intervall, 10)   # --intervall hat Vorrang

    def test_grenzwerte_speichern_und_zuruecksetzen(self):
        live = self.live()
        live.speichere_grenzwerte({"ram": (70.0, 85.0), "cpu": (80.0, 95.0)})
        werte = {name: (soft, hard) for name, _, soft, hard, _, _ in live.grenzwerte()}
        self.assertEqual(werte["ram"], (70, 85))
        eigene = (self.ordner / "monitor.local.ini").read_text(encoding="utf-8")
        self.assertIn("ram_soft = 70", eigene)
        self.assertNotIn("cpu_soft", eigene)                # gleich dem Standard -> nicht gespeichert

        live.speichere_grenzwerte({"ram": (80.0, 95.0)})    # zurueck auf Standard
        self.assertNotIn("ram_soft", (self.ordner / "monitor.local.ini").read_text(encoding="utf-8"))

    def test_neue_grenzwerte_gelten_fuer_die_naechste_messung(self):
        live = self.live()
        live.speichere_grenzwerte({"ram": (10.0, 20.0)})
        with mock.patch.object(monitor, "messe", return_value={"ram": 50.0}), \
                mock.patch.object(monitor, "sende_mail", return_value=False), \
                mock.patch.object(monitor, "sende_an_zentrale"), \
                mock.patch.object(monitor, "speichere_status"), \
                mock.patch.object(monitor, "lade_status", return_value={}):
            self.assertEqual(monitor.pruefe(live.config, {}), monitor.HARD)


if __name__ == "__main__":
    unittest.main()
