"""Unit-Tests fuer prozess_anzahl.py (psutil wird durch Attrappen ersetzt)."""
import unittest
from unittest import mock

import prozess_anzahl


class ProzessTest(unittest.TestCase):

    def test_anzahl_zaehlt_alle_pids(self):
        with mock.patch("psutil.pids", return_value=[1, 2, 3, 4]):
            self.assertEqual(prozess_anzahl.anzahl_prozesse(), 4)

    def test_haeufigste_programme(self):
        prozesse = [mock.Mock(info={"name": n}) for n in ["chrome.exe", "chrome.exe", "svchost.exe", None]]
        with mock.patch("psutil.process_iter", return_value=prozesse):
            ergebnis = prozess_anzahl.haeufigste_programme(2)
        self.assertEqual(ergebnis[0], ("chrome.exe", 2))
        self.assertEqual(len(ergebnis), 2)

    def test_echter_wert_ist_positiv(self):
        # Auf jedem laufenden System gibt es mindestens einen Prozess (diesen Test selbst)
        self.assertGreater(prozess_anzahl.anzahl_prozesse(), 0)


if __name__ == "__main__":
    unittest.main()
