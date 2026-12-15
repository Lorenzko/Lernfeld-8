"""Tests fuer Messwert 3 (#27: RAM je Prozess) und die Kommandozeilenparameter (#24: --nur, --limit)."""
import configparser
import sys
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
for ordner in ("skripte", "client-monitoring"):
    sys.path.insert(0, str(REPO / ordner))

import client_check  # noqa: E402
import monitor  # noqa: E402
import ram_prozesse  # noqa: E402


def prozess(name, pid, prozent, mb):
    """Baut eine Attrappe fuer einen psutil-Prozess."""
    info = {"name": name, "pid": pid, "memory_percent": prozent,
            "memory_info": mock.Mock(rss=mb * 1024**2) if mb is not None else None}
    return mock.Mock(info=info)


class Messwert3Test(unittest.TestCase):

    def test_groesster_ram_verbraucher(self):
        prozesse = [mock.Mock(info={"memory_percent": p}) for p in (3.2, 41.75, None, 12.0)]
        with mock.patch("psutil.process_iter", return_value=prozesse):
            self.assertEqual(client_check.ram_top_process(), 41.8)

    def test_ohne_prozesse_ist_null(self):
        with mock.patch("psutil.process_iter", return_value=[]):
            self.assertEqual(client_check.ram_top_process(), 0)

    def test_liste_sortiert_und_gekuerzt(self):
        prozesse = [prozess("a.exe", 1, 5.0, 500), prozess("b.exe", 2, 20.0, 2000),
                    prozess("system", 3, None, None), prozess("c.exe", 4, 10.0, 1000)]
        with mock.patch("psutil.process_iter", return_value=prozesse):
            liste = ram_prozesse.ram_je_prozess(2)
        self.assertEqual([eintrag[0] for eintrag in liste], ["b.exe", "c.exe"])
        self.assertAlmostEqual(liste[0][3], 2000)

    def test_ramproc_hat_limits_in_der_ini(self):
        config = monitor.lade_config(str(REPO / "client-monitoring" / "monitor.ini"))
        self.assertLess(config["limits"].getfloat("ramproc_soft"), config["limits"].getfloat("ramproc_hard"))


class ParameterTest(unittest.TestCase):

    def neue_config(self):
        config = configparser.ConfigParser()
        config["limits"] = {"ram_soft": "80", "ram_hard": "95"}
        return config

    def test_limit_ueberschreiben(self):
        config = self.neue_config()
        monitor.setze_limits(config, ["ram=70:90"])
        self.assertEqual(config["limits"].getfloat("ram_soft"), 70)
        self.assertEqual(config["limits"].getfloat("ram_hard"), 90)

    def test_soft_muss_kleiner_als_hard_sein(self):
        with self.assertRaises(SystemExit):
            monitor.setze_limits(self.neue_config(), ["ram=90:70"])

    def test_unbekannter_wert(self):
        with self.assertRaises(SystemExit):
            monitor.setze_limits(self.neue_config(), ["temperatur=1:2"])

    def test_falsches_format(self):
        with self.assertRaises(SystemExit):
            monitor.setze_limits(self.neue_config(), ["ram=70"])

    def test_nur_ausgewaehlte_werte_messen(self):
        werte = monitor.messe({"ram": 50, "disk": 60}, nur=["ram", "disk"])
        self.assertEqual(werte, {"ram": 50, "disk": 60})

    def test_simulierte_werte_werden_nicht_gemessen(self):
        # Vorher wurde trotz Simulation immer gemessen (CPU kostet 1 Sekunde)
        with mock.patch.dict(monitor.CHECKS, {"cpu": ("CPU", mock.Mock(side_effect=AssertionError))}):
            self.assertEqual(monitor.messe({"cpu": 10}, nur=["cpu"]), {"cpu": 10})


if __name__ == "__main__":
    unittest.main()
