"""Tests fuer den Log-Parser der Verlaufsgrafik (#30)."""
import sys
import time
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "gui"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "client-monitoring"))

import monitor  # noqa: E402
import verlauf  # noqa: E402

LOG = """\
2026-12-16 00:30:00 INFO     pc1 Arbeitsspeicher belegt in %: 38.3 [OK] (Soft 80 / Hard 95)
2026-12-16 00:30:00 INFO     Simulation aktiv: {'ram': 97.0}
2026-12-16 00:31:00 CRITICAL pc1 Arbeitsspeicher belegt in %: 97.0 [HARDLIMIT] (Soft 80 / Hard 95)
2026-12-16 00:31:00 ERROR    Alarm-Mail konnte nicht gesendet werden: [Errno 111] Connection refused
2026-12-16 00:31:00 WARNING  pc1 Anzahl laufender Prozesse: 412 [SOFTLIMIT] (Soft 400 / Hard 600)
2026-12-16 00:32:00 INFO     vm2 Arbeitsspeicher belegt in %: 12 [OK] (Soft 80 / Hard 95)
"""


class LogParserTest(unittest.TestCase):

    def setUp(self):
        self.reihen = verlauf.lies_log(LOG.splitlines())

    def test_nur_messzeilen_werden_gelesen(self):
        self.assertEqual(sum(len(r) for r in self.reihen.values()), 4)

    def test_reihen_nach_host_und_messwert(self):
        ram = self.reihen[("pc1", "Arbeitsspeicher belegt in %")]
        self.assertEqual([p[1] for p in ram], [38.3, 97.0])
        self.assertEqual(ram[1][2], "HARDLIMIT")
        self.assertIn(("vm2", "Arbeitsspeicher belegt in %"), self.reihen)

    def test_limits_und_zeit(self):
        zeit, wert, status, soft, hard = self.reihen[("pc1", "Anzahl laufender Prozesse")][0]
        self.assertEqual((wert, status, soft, hard), (412, "SOFTLIMIT", 400, 600))
        self.assertEqual(zeit.strftime("%H:%M"), "00:31")

    def test_fehlende_datei_ist_leer(self):
        self.assertEqual(verlauf.lies_datei("gibt/es/nicht.log"), {})

    def test_glatte_achsen_obergrenze(self):
        self.assertEqual(verlauf.schoene_obergrenze(106.7), 120)
        self.assertEqual(verlauf.schoene_obergrenze(660), 700)
        self.assertEqual(verlauf.schoene_obergrenze(55), 60)

    def test_prozentwerte_enden_bei_100(self):
        punkte = [(None, 97.0, "HARDLIMIT", 80, 95), (None, 40.0, "OK", 80, 95)]
        self.assertEqual(verlauf.achsen_obergrenze("Arbeitsspeicher belegt in %", punkte), 100)

    def test_andere_werte_bekommen_luft(self):
        punkte = [(None, 325.0, "OK", 400, 600)]
        self.assertEqual(verlauf.achsen_obergrenze("Anzahl laufender Prozesse", punkte), 700)

    def test_tooltip_text(self):
        punkt = (datetime(2026, 12, 16, 0, 40, 32), 97.0, "HARDLIMIT", 80.0, 95.0)
        text = verlauf.beschreibung("Arbeitsspeicher belegt in %", punkt)
        self.assertIn("16.12.2026 00:40:32", text)
        self.assertIn("Arbeitsspeicher belegt in %: 97", text)
        self.assertIn("HARDLIMIT", text)
        self.assertIn("Softlimit 80 / Hardlimit 95", text)

    def test_naechster_punkt_unter_der_maus(self):
        koordinaten = [(10, 10), (50, 50), (90, 20)]
        self.assertEqual(verlauf.naechster_punkt(koordinaten, 52, 47), 1)
        self.assertIsNone(verlauf.naechster_punkt(koordinaten, 200, 200))

    def test_passt_zum_format_von_monitor(self):
        # Schutz gegen Formataenderungen in monitor.py: die Meldungszeile muss weiter erkannt werden
        quelltext = (Path(__file__).resolve().parent.parent / "client-monitoring" / "monitor.py").read_text(
            encoding="utf-8")
        self.assertIn('meldung = f"{host} {text}: {wert} [{STATUS_TEXT[status]}] (Soft {soft:g} / Hard {hard:g})"',
                      quelltext)


class LiveMessungTest(unittest.TestCase):
    """Die Live-Messung ruft monitor.pruefe() wiederholt im Hintergrund auf."""

    def test_misst_wiederholt_und_stoppt(self):
        with mock.patch.object(monitor, "richte_log_ein"), mock.patch.object(monitor, "pruefe") as pruefe:
            live = verlauf.LiveMessung(intervall=0.05)
            live.starten()
            self.assertTrue(live.laeuft())
            time.sleep(0.3)
            live.anhalten()
            live.thread.join(timeout=2)
        self.assertGreaterEqual(pruefe.call_count, 2)
        self.assertFalse(live.laeuft())

    def test_fehler_beendet_live_messung_nicht(self):
        with mock.patch.object(monitor, "richte_log_ein"), \
                mock.patch.object(monitor, "pruefe", side_effect=[RuntimeError("kaputt"), None, None, None]) as pruefe:
            live = verlauf.LiveMessung(intervall=0.05)
            live.starten()
            time.sleep(0.3)
            live.anhalten()
            live.thread.join(timeout=2)
        self.assertGreaterEqual(pruefe.call_count, 2)


if __name__ == "__main__":
    unittest.main()
