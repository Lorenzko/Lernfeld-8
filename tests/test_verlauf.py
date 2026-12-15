"""Tests fuer den Log-Parser der Verlaufsgrafik (#30)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "gui"))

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

    def test_passt_zum_format_von_monitor(self):
        # Schutz gegen Formataenderungen in monitor.py: die Meldungszeile muss weiter erkannt werden
        quelltext = (Path(__file__).resolve().parent.parent / "client-monitoring" / "monitor.py").read_text(
            encoding="utf-8")
        self.assertIn('meldung = f"{host} {text}: {wert} [{STATUS_TEXT[status]}] (Soft {soft:g} / Hard {hard:g})"',
                      quelltext)


if __name__ == "__main__":
    unittest.main()
