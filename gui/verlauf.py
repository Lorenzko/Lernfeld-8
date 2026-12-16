"""
verlauf.py - Messdaten grafisch darstellen (#30)

Zeichnet die Messwerte aus client-monitoring/monitor.log als Verlauf mit Soft- und
Hardlimit. Beim Start misst das Fenster selbst alle paar Sekunden (Live-Messung) und
schreibt die Werte wie monitor.py ins Log. Faehrt man mit der Maus ueber einen Punkt,
erscheinen Zeit, Wert, Status und Limits.

Aufruf:
    py gui/verlauf.py                       # mit Live-Messung alle 5 Sekunden
    py gui/verlauf.py --intervall 10        # alle 10 Sekunden messen
    py gui/verlauf.py --ohne-messung        # nur anzeigen, nicht selbst messen
    py gui/verlauf.py --datei pfad/zur.log  # andere Log-Datei nur anzeigen
"""
import argparse
import math
import re
import sys
import threading
from collections import defaultdict
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CM = REPO / "client-monitoring"
STANDARD_LOG = CM / "monitor.log"

# Beispielzeile aus monitor.py:
# 2026-12-16 00:34:46 INFO     pc1 Arbeitsspeicher belegt in %: 38.3 [OK] (Soft 80 / Hard 95)
MUSTER = re.compile(
    r"^(?P<zeit>\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\S*\s+\w+\s+(?P<host>\S+) (?P<text>.+?): "
    r"(?P<wert>-?\d+(?:\.\d+)?) \[(?P<status>\w+)\] \(Soft (?P<soft>[\d.]+) / Hard (?P<hard>[\d.]+)\)"
)

FARBE = {"OK": "#4ec9b0", "SOFTLIMIT": "#cca700", "HARDLIMIT": "#f14c4c"}
HINTERGRUND, ACHSE, SCHRIFT, TIPP = "#1e1e1e", "#555555", "#d4d4d4", "#2d2d30"
ANZEIGE = {"letzte 30": 30, "letzte 100": 100, "letzte 500": 500, "alle": None}


# ---------------------------------------------------------------- Daten (ohne GUI, testbar)

def lies_log(zeilen):
    """Wandelt Log-Zeilen in Messreihen um.

    Rueckgabe: {(host, messwert): [(zeit, wert, status, soft, hard), ...]}
    Zeilen, die keine Messung sind (Fehler, Mail, Start), werden uebersprungen.
    """
    reihen = defaultdict(list)
    for zeile in zeilen:
        treffer = MUSTER.match(zeile.strip())
        if not treffer:
            continue
        zeit = datetime.strptime(treffer["zeit"], "%Y-%m-%d %H:%M:%S")
        reihen[(treffer["host"], treffer["text"])].append(
            (zeit, float(treffer["wert"]), treffer["status"], float(treffer["soft"]), float(treffer["hard"])))
    return dict(reihen)


def lies_datei(pfad):
    """Liest die Log-Datei. Fehlt sie, gibt es eine leere Auswertung."""
    try:
        return lies_log(Path(pfad).read_text(encoding="utf-8", errors="replace").splitlines())
    except OSError:
        return {}


def schoene_obergrenze(wert):
    """Rundet eine Zahl auf einen glatten Wert auf (z. B. 660 -> 700)."""
    stufe = 10 ** math.floor(math.log10(wert))
    for faktor in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 10):
        if wert <= faktor * stufe:
            return faktor * stufe
    return 10 * stufe


def achsen_obergrenze(text, punkte):
    """Obergrenze der y-Achse: bei Prozentwerten 100, sonst etwas Luft ueber Hardlimit/Maximum."""
    groesster = max(max(p[1] for p in punkte), punkte[-1][4])
    if "%" in text and groesster <= 100:
        return 100
    return schoene_obergrenze(max(groesster * 1.1, 1))


def beschreibung(text, punkt):
    """Text fuer den Tooltip eines Messpunkts."""
    zeit, wert, status, soft, hard = punkt
    return (f"{zeit:%d.%m.%Y %H:%M:%S}\n{text}: {wert:g}\n"
            f"Status: {status}\nSoftlimit {soft:g} / Hardlimit {hard:g}")


def naechster_punkt(koordinaten, x, y, radius=10):
    """Index des Punkts, der der Maus am naechsten ist (hoechstens 'radius' Pixel), sonst None."""
    bester, abstand = None, radius
    for index, (px, py) in enumerate(koordinaten):
        d = math.hypot(px - x, py - y)
        if d <= abstand:
            bester, abstand = index, d
    return bester


# ---------------------------------------------------------------- Live-Messung

class LiveMessung:
    """Misst im Hintergrund-Thread alle 'intervall' Sekunden mit monitor.py (Log, Mail, Zentrale)."""

    def __init__(self, intervall):
        sys.path.insert(0, str(CM))
        import monitor  # erst hier importieren: wird nur fuer die Live-Messung gebraucht

        self.monitor = monitor
        self.config = monitor.lade_config(str(CM / "monitor.ini"))
        monitor.richte_log_ein(self.config)
        self.intervall = intervall
        self.stopp = threading.Event()
        self.thread = None

    def einmal(self):
        """Eine Pruefrunde in einem eigenen Thread (blockiert die GUI nicht)."""
        threading.Thread(target=self.monitor.pruefe, args=(self.config, {}), daemon=True).start()

    def starten(self):
        if self.laeuft():
            return
        self.stopp.clear()
        self.thread = threading.Thread(target=self._schleife, daemon=True)
        self.thread.start()

    def anhalten(self):
        self.stopp.set()

    def laeuft(self):
        return self.thread is not None and self.thread.is_alive() and not self.stopp.is_set()

    def _schleife(self):
        while not self.stopp.is_set():
            try:
                self.monitor.pruefe(self.config, {})
            except Exception as fehler:  # eine kaputte Runde soll die Live-Messung nicht beenden
                self.monitor.log.error("Live-Messung fehlgeschlagen: %s", fehler)
            self.stopp.wait(self.intervall)


# ---------------------------------------------------------------- Fenster

class VerlaufFenster:
    """Fenster mit Auswahl (Host, Messwert, Anzahl), Live-Messung und Zeichenflaeche."""

    def __init__(self, fenster, pfad, live):
        import tkinter as tk
        from tkinter import ttk

        self.fenster = fenster
        self.pfad = Path(pfad)
        self.live = live
        self.reihen = {}
        self.koordinaten = []   # Pixelpositionen der gezeichneten Punkte (fuer den Tooltip)
        self.sichtbar = []      # die gezeichneten Messpunkte in derselben Reihenfolge
        fenster.title("LF8 Messwert-Verlauf")
        fenster.geometry("960x560")
        fenster.configure(bg=HINTERGRUND)

        leiste = ttk.Frame(fenster)
        leiste.pack(fill="x", padx=8, pady=(8, 4))
        ttk.Label(leiste, text="Host:").pack(side="left")
        self.host = ttk.Combobox(leiste, state="readonly", width=18)
        self.host.pack(side="left", padx=(4, 10))
        ttk.Label(leiste, text="Messwert:").pack(side="left")
        self.messwert = ttk.Combobox(leiste, state="readonly", width=32)
        self.messwert.pack(side="left", padx=(4, 10))
        ttk.Label(leiste, text="Anzeige:").pack(side="left")
        self.anzeige = ttk.Combobox(leiste, state="readonly", width=10, values=list(ANZEIGE))
        self.anzeige.set("letzte 100")
        self.anzeige.pack(side="left", padx=4)

        leiste2 = ttk.Frame(fenster)
        leiste2.pack(fill="x", padx=8, pady=(0, 6))
        self.live_knopf = ttk.Button(leiste2, command=self.live_umschalten, width=20)
        self.live_knopf.pack(side="left")
        self.messen_knopf = ttk.Button(leiste2, text="Jetzt messen", command=self.jetzt_messen)
        self.messen_knopf.pack(side="left", padx=6)
        self.info = ttk.Label(leiste2, text="")
        self.info.pack(side="right")
        if not self.live:
            self.live_knopf.state(["disabled"])
            self.messen_knopf.state(["disabled"])

        self.host.bind("<<ComboboxSelected>>", lambda _: self.auswahl_aktualisieren())
        self.messwert.bind("<<ComboboxSelected>>", lambda _: self.zeichnen())
        self.anzeige.bind("<<ComboboxSelected>>", lambda _: self.zeichnen())

        self.canvas = tk.Canvas(fenster, bg=HINTERGRUND, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.canvas.bind("<Configure>", lambda _: self.zeichnen())
        self.canvas.bind("<Motion>", self.maus_bewegt)
        self.canvas.bind("<Leave>", lambda _: self.canvas.delete("tipp"))
        fenster.protocol("WM_DELETE_WINDOW", self.schliessen)

        if self.live:
            self.live.starten()
        self.knopf_beschriften()
        self.laden()

    # --- Bedienung -------------------------------------------------------
    def knopf_beschriften(self):
        if self.live and self.live.laeuft():
            self.live_knopf.config(text=f"■ Live stoppen ({self.live.intervall} s)")
        else:
            self.live_knopf.config(text="▶ Live-Messung starten")

    def live_umschalten(self):
        if self.live.laeuft():
            self.live.anhalten()
        else:
            self.live.starten()
        self.knopf_beschriften()

    def jetzt_messen(self):
        self.live.einmal()
        self.fenster.after(2500, self.laden_einmal)  # eine Messung dauert gut 1 Sekunde (CPU)

    def schliessen(self):
        if self.live:
            self.live.anhalten()
        self.fenster.destroy()

    # --- Daten -----------------------------------------------------------
    def laden_einmal(self):
        self.reihen = lies_datei(self.pfad)
        hosts = sorted({host for host, _ in self.reihen})
        self.host["values"] = hosts
        if hosts and self.host.get() not in hosts:
            self.host.set(hosts[0])
        self.auswahl_aktualisieren()

    def laden(self):
        """Log neu einlesen und sich selbst wieder einplanen (live alle 2 s, sonst alle 10 s)."""
        self.laden_einmal()
        self.fenster.after(2000 if self.live and self.live.laeuft() else 10_000, self.laden)

    def auswahl_aktualisieren(self):
        texte = sorted(text for host, text in self.reihen if host == self.host.get())
        self.messwert["values"] = texte
        if texte and self.messwert.get() not in texte:
            self.messwert.set(texte[0])
        self.zeichnen()

    # --- Zeichnen --------------------------------------------------------
    def zeichnen(self):
        c = self.canvas
        c.delete("all")
        self.koordinaten, self.sichtbar = [], []
        breite, hoehe = c.winfo_width(), c.winfo_height()
        alle = self.reihen.get((self.host.get(), self.messwert.get()), [])
        anzahl = ANZEIGE.get(self.anzeige.get())
        punkte = alle[-anzahl:] if anzahl else alle
        zustand = "Live-Messung aktiv" if self.live and self.live.laeuft() else "Live-Messung aus"
        self.info.config(text=f"{zustand} · zeige {len(punkte)} von {len(alle)} Messungen · {self.pfad.name}")
        if not punkte:
            c.create_text(breite / 2, hoehe / 2, fill=SCHRIFT, font=("Segoe UI", 12),
                          text=f"Noch keine Messwerte in {self.pfad}\n"
                               "Live-Messung starten oder monitor.py ausfuehren.")
            return

        links, rechts, oben, unten = 60, breite - 20, 20, hoehe - 40
        soft, hard = punkte[-1][3], punkte[-1][4]
        y_max = achsen_obergrenze(self.messwert.get(), punkte)

        def y(wert):
            return unten - (min(wert, y_max) / y_max) * (unten - oben)

        def x(index):
            return links + (index / max(len(punkte) - 1, 1)) * (rechts - links)

        # Achsen, Hilfslinien und Beschriftung der y-Achse
        c.create_line(links, oben, links, unten, rechts, unten, fill=ACHSE)
        for anteil in (0, 0.25, 0.5, 0.75, 1):
            wert = y_max * anteil
            c.create_line(links, y(wert), rechts, y(wert), fill="#2a2a2a")
            c.create_text(links - 8, y(wert), text=f"{wert:g}", anchor="e", fill=SCHRIFT, font=("Consolas", 9))

        # Soft- und Hardlimit als gestrichelte Linien
        for grenze, farbe, name in ((soft, FARBE["SOFTLIMIT"], "Softlimit"), (hard, FARBE["HARDLIMIT"], "Hardlimit")):
            c.create_line(links, y(grenze), rechts, y(grenze), fill=farbe, dash=(6, 4))
            c.create_text(rechts - 4, y(grenze) - 4, text=f"{name} {grenze:g}", anchor="se", fill=farbe,
                          font=("Segoe UI", 9))

        # Verlauf als Linie, jeder Messpunkt in der Farbe seines Status
        self.koordinaten = [(x(i), y(p[1])) for i, p in enumerate(punkte)]
        self.sichtbar = punkte
        if len(punkte) > 1:
            c.create_line(*[k for xy in self.koordinaten for k in xy], fill=SCHRIFT, width=2)
        r = 4 if len(punkte) <= 150 else 2
        for (px, py), (_, _, status, _, _) in zip(self.koordinaten, punkte):
            c.create_oval(px - r, py - r, px + r, py + r, fill=FARBE.get(status, SCHRIFT), outline="")

        # Zeitachse: erster, mittlerer und letzter Zeitpunkt
        for i in sorted({0, len(punkte) // 2, len(punkte) - 1}):
            ausrichtung = "nw" if i == 0 else ("ne" if i == len(punkte) - 1 else "n")
            c.create_text(x(i), unten + 6, text=punkte[i][0].strftime("%d.%m. %H:%M:%S"), anchor=ausrichtung,
                          fill=SCHRIFT, font=("Consolas", 9))
        letzter = punkte[-1]
        c.create_text(links + 8, oben + 8, anchor="nw", fill=FARBE.get(letzter[2], SCHRIFT), font=("Segoe UI", 11),
                      text=f"Aktuell: {letzter[1]:g} ({letzter[2]}) · {letzter[0]:%H:%M:%S}")

    def maus_bewegt(self, ereignis):
        """Tooltip: Infos zum Messpunkt unter der Maus anzeigen."""
        c = self.canvas
        c.delete("tipp")
        index = naechster_punkt(self.koordinaten, ereignis.x, ereignis.y)
        if index is None:
            return
        px, py = self.koordinaten[index]
        punkt = self.sichtbar[index]
        c.create_oval(px - 7, py - 7, px + 7, py + 7, outline="white", width=2, tags="tipp")
        text = c.create_text(0, 0, text=beschreibung(self.messwert.get(), punkt), anchor="nw",
                             fill=SCHRIFT, font=("Segoe UI", 9), tags="tipp")
        x1, y1, x2, y2 = c.bbox(text)
        b, h = x2 - x1 + 16, y2 - y1 + 12
        tx = px + 12 if px + 12 + b < c.winfo_width() else px - 12 - b   # rechts, sonst links vom Punkt
        ty = max(4, min(py - h / 2, c.winfo_height() - h - 4))
        c.coords(text, tx + 8, ty + 6)
        rahmen = c.create_rectangle(tx, ty, tx + b, ty + h, fill=TIPP, outline=FARBE.get(punkt[2], SCHRIFT),
                                    tags="tipp")
        c.tag_raise(text, rahmen)


def main():
    parser = argparse.ArgumentParser(description="Zeigt den Verlauf der Messwerte aus monitor.log (#30).")
    parser.add_argument("--datei", default=str(STANDARD_LOG), help="Pfad zur Log-Datei (nur anzeigen)")
    parser.add_argument("--intervall", type=int, default=5, help="Sekunden zwischen zwei Live-Messungen")
    parser.add_argument("--ohne-messung", action="store_true", help="nicht selbst messen, nur das Log anzeigen")
    args = parser.parse_args()

    eigenes_log = Path(args.datei).resolve() == STANDARD_LOG.resolve()
    live = LiveMessung(max(args.intervall, 2)) if eigenes_log and not args.ohne_messung else None

    import tkinter as tk
    from tkinter import ttk

    wurzel = tk.Tk()
    ttk.Style().theme_use("clam")
    VerlaufFenster(wurzel, args.datei, live)
    wurzel.mainloop()


if __name__ == "__main__":
    main()
