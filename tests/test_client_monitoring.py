"""Unit-Tests fuer client-monitoring: Schwellenwerte (monitor.py) und Eingabepruefung (zentrale.py)."""
import sys
import unittest
from pathlib import Path

# Ordner mit den Skripten in den Suchpfad aufnehmen (klappt so auch ohne PYTHONPATH)
REPO = Path(__file__).resolve().parent.parent
for ordner in ("client-monitoring", "client-monitoring/zentrale"):
    sys.path.insert(0, str(REPO / ordner))

import monitor  # noqa: E402
import zentrale  # noqa: E402


class BewerteTest(unittest.TestCase):
    """monitor.bewerte(wert, soft, hard) -> OK / SOFT / HARD"""

    def test_unter_softlimit_ist_ok(self):
        self.assertEqual(monitor.bewerte(50, 80, 95), monitor.OK)

    def test_genau_softlimit_ist_soft(self):
        self.assertEqual(monitor.bewerte(80, 80, 95), monitor.SOFT)

    def test_zwischen_den_limits_ist_soft(self):
        self.assertEqual(monitor.bewerte(90, 80, 95), monitor.SOFT)

    def test_ab_hardlimit_ist_hard(self):
        self.assertEqual(monitor.bewerte(95, 80, 95), monitor.HARD)
        self.assertEqual(monitor.bewerte(100, 80, 95), monitor.HARD)


class SimulationTest(unittest.TestCase):
    """monitor.lies_simulation() wandelt Kommandozeilen-Werte wie 'ram=97' um."""

    def test_gueltige_werte(self):
        self.assertEqual(monitor.lies_simulation(["ram=97", "cpu=10"]), {"ram": 97.0, "cpu": 10.0})

    def test_unbekannter_wert_bricht_ab(self):
        with self.assertRaises(SystemExit):
            monitor.lies_simulation(["temperatur=50"])

    def test_benutzer_nicht_simulierbar(self):
        with self.assertRaises(SystemExit):
            monitor.lies_simulation(["users=3"])

    def test_fehlender_wert_bricht_ab(self):
        with self.assertRaises(SystemExit):
            monitor.lies_simulation(["ram="])


class ZentraleMeldungTest(unittest.TestCase):
    """zentrale.pruefe_meldung() prueft, ob eine Meldung das richtige Format hat."""

    def gueltige_meldung(self):
        return {"zeit": "2026-12-15T10:00:00", "host": "pc1", "gesamt": "OK", "werte": {}}

    def test_gueltige_meldung(self):
        meldung = self.gueltige_meldung()
        self.assertIsNone(zentrale.pruefe_meldung(meldung))
        self.assertFalse(meldung["simuliert"])  # wird automatisch ergaenzt

    def test_kein_objekt(self):
        self.assertIsNotNone(zentrale.pruefe_meldung(["kein", "dict"]))

    def test_feld_fehlt(self):
        meldung = self.gueltige_meldung()
        del meldung["host"]
        self.assertIn("host", zentrale.pruefe_meldung(meldung))

    def test_hostname_zu_lang(self):
        meldung = self.gueltige_meldung()
        meldung["host"] = "x" * 101
        self.assertEqual(zentrale.pruefe_meldung(meldung), "Hostname ungueltig")


if __name__ == "__main__":
    unittest.main()
