"""Integrationstest: monitor.py meldet an eine echt gestartete Zentrale.

Ablauf: Zentrale auf einem freien Port starten -> monitor.py mit simulierten Werten
aufrufen -> per HTTP pruefen, ob die Meldung in der Zentrale angekommen ist.
"""
import configparser
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CM = REPO / "client-monitoring"
ALLE_OK = ["cpu=10", "ram=10", "disk=10", "procs=10", "ramproc=10"]


def freier_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class MonitorZentraleTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        tmp = Path(cls.tmp.name)
        cls.port = freier_port()
        cls.basis = f"http://127.0.0.1:{cls.port}"
        env = {**os.environ, "PORT": str(cls.port), "DB_PFAD": str(tmp / "test.db"), "PYTHONUTF8": "1"}
        cls.zentrale = subprocess.Popen([sys.executable, "-u", str(CM / "zentrale" / "zentrale.py")],
                                        env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # Testkonfiguration: eigene Zentrale, kein Mailversand, Log im Temp-Ordner
        config = configparser.ConfigParser()
        config.read(CM / "monitor.ini", encoding="utf-8-sig")
        config["zentrale"]["url"] = f"{cls.basis}/api/werte"
        config["smtp"]["aktiv"] = "nein"
        config["log"]["datei"] = str(tmp / "monitor.log")
        cls.ini = tmp / "monitor_test.ini"
        with open(cls.ini, "w", encoding="utf-8") as datei:
            config.write(datei)
        # warten, bis die Zentrale antwortet
        for _ in range(50):
            try:
                urllib.request.urlopen(cls.basis + "/api/hosts", timeout=1)
                break
            except OSError:
                time.sleep(0.2)
        else:
            raise RuntimeError("Zentrale ist nicht gestartet")

    @classmethod
    def tearDownClass(cls):
        cls.zentrale.terminate()
        cls.zentrale.wait(timeout=10)
        cls.tmp.cleanup()

    def monitor(self, *simulation):
        return subprocess.run([sys.executable, str(CM / "monitor.py"), "--config", str(self.ini),
                               "--simuliere", *simulation],
                              capture_output=True, text=True, timeout=60)

    def hosts(self):
        with urllib.request.urlopen(self.basis + "/api/hosts", timeout=5) as antwort:
            return json.loads(antwort.read())

    def test_1_alles_ok_ergibt_exit_0(self):
        self.assertEqual(self.monitor(*ALLE_OK).returncode, 0)
        self.assertEqual(self.hosts()[0]["gesamt"], "OK")

    def test_2_hardlimit_ergibt_exit_2_und_kommt_in_zentrale_an(self):
        ergebnis = self.monitor("cpu=10", "ram=97", "disk=10", "procs=10", "ramproc=10")
        self.assertEqual(ergebnis.returncode, 2, ergebnis.stderr)
        eintrag = self.hosts()[0]
        self.assertEqual(eintrag["gesamt"], "HARDLIMIT")
        self.assertTrue(eintrag["simuliert"])

    def test_3_uebersichtsseite_erreichbar(self):
        with urllib.request.urlopen(self.basis + "/", timeout=5) as antwort:
            self.assertEqual(antwort.status, 200)
            self.assertIn("Zentrale", antwort.read().decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
