# ---------- IMPORTS ----------
# Ein Import holt fertigen Code aus der Python-Standardbibliothek,
# damit du ihn nicht selbst schreiben musst.

import shutil       # Werkzeuge für Dateien und Laufwerke, hier: Speicherplatz abfragen
import time         # Zeitfunktionen, hier: time.sleep() zum Warten zwischen den Prüfungen
import datetime     # Datum und Uhrzeit, hier: Zeitstempel in der Warnung

# ---------- EINSTELLUNGEN ----------
# Diese Werte kannst du ändern, ohne den restlichen Code anzufassen.

PFAD = "C:\\"       # Das Laufwerk, das überwacht wird. "\\" ist ein normaler Backslash
                    # (in Python muss er doppelt geschrieben werden).
SOFTLIMIT = 50      # Ab 50 % belegtem Speicher gibt es eine erste, leise Warnung.
HARDLIMIT = 80      # Ab 80 % belegtem Speicher gibt es die ernste Warnung.
INTERVALL = 60      # Das Skript prüft alle 60 Sekunden.


# ---------- FUNKTIONEN ----------
# Eine Funktion ist ein benannter Codeblock, den du mit ihrem Namen aufrufst.

def belegung_prozent(pfad):
    # shutil.disk_usage gibt drei Zahlen in Bytes zurück:
    # gesamt = Speicher insgesamt, belegt = belegt, frei = noch frei
    gesamt, belegt, frei = shutil.disk_usage(pfad)
    # Belegt geteilt durch gesamt, mal 100, ergibt den Prozentwert
    return belegt / gesamt * 100


def warnung(stufe, prozent):
    # Aktuelle Uhrzeit als lesbaren Text, z. B. "2026-12-10 12:30:00"
    zeit = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # :.1f bedeutet: eine Nachkommastelle anzeigen
    print(f"[{zeit}] {stufe}: Speicherplatz {prozent:.1f} % belegt")


def aktion():
    # Platzhalter für eine Reaktion auf das Hardlimit, z. B. einen Dienst neu starten.
    # "pass" heißt "nichts tun". Absichtlich leer, weil ein Neustart Daten kosten kann.
    pass


# ---------- HAUPTPROGRAMM ----------

def main():
    print(f"Überwache {PFAD} alle {INTERVALL} s, Softlimit {SOFTLIMIT} %, Hardlimit {HARDLIMIT} %")

    # while True läuft endlos, bis du das Skript mit Strg + C stoppst
    while True:
        prozent = belegung_prozent(PFAD)

        if prozent >= HARDLIMIT:
            # Hardlimit erreicht: ernste Warnung und Reaktion
            warnung("HARDLIMIT-WARNUNG", prozent)
            aktion()
        elif prozent >= SOFTLIMIT:
            # Nur Softlimit erreicht: Warnung, keine Reaktion
            warnung("SOFTLIMIT-WARNUNG", prozent)

        # Warten bis zur nächsten Prüfung
        time.sleep(INTERVALL)


# Dieser Block sorgt dafür, dass main() nur startet, wenn du die Datei direkt ausführst.
# Beim Testen (test_warnung.py) wird main() dadurch nicht automatisch gestartet.
if __name__ == "__main__":
    main()
