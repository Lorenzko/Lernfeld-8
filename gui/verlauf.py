"""
verlauf.py - Messdaten grafisch darstellen (#30)

Liest die Messwerte aus client-monitoring/monitor.log und zeichnet sie als
Verlauf mit Soft- und Hardlimit. Aktualisiert sich alle 10 Sekunden selbst.

Aufruf:
    py gui/verlauf.py                       # Standard-Log client-monitoring/monitor.log
    py gui/verlauf.py --datei pfad/zur.log  # andere Log-Datei
"""
import argparse
import math
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path

STANDARD_LOG = Path(__file__).resolve().parent.parent / "client-monitoring" / "monitor.log"

# Beispielzeile aus monitor.py:
# 2026-12-16 00:34:46 INFO     pc1 Arbeitsspeicher belegt in %: 38.3 [OK] (Soft 80 / Hard 95)
MUSTER = re.compile(
    r"^(?P<zeit>\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\S*\s+\w+\s+(?P<host>\S+) (?P<text>.+?): "
    r"(?P<wert>-?\d+(?:\.\d+)?) \[(?P<status>\w+)\] \(Soft (?P<soft>[\d.]+) / Hard (?P<hard>[\d.]+)\)"
)

FARBE = {"OK": "#4ec9b0", "SOFTLIMIT": "#cca700", "HARDLIMIT": "#f14c4c"}
HINTERGRUND, ACHSE, SCHRIFT = "#1e1e1e", "#555555", "#d4d4d4"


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


def schoene_obergrenze(wert):
    """Rundet die Obergrenze der y-Achse auf einen glatten Wert (z. B. 106.7 -> 120)."""
    stufe = 10 ** math.floor(math.log10(wert))
    for faktor in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 10):
        if wert <= faktor * stufe:
            return faktor * stufe
    return 10 * stufe


def lies_datei(pfad):
    """Liest die Log-Datei. Fehlt sie, gibt es eine leere Auswertung."""
    try:
        return lies_log(Path(pfad).read_text(encoding="utf-8", errors="replace").splitlines())
    except OSError:
        return {}


class VerlaufFenster:
    """Fenster mit Auswahl (Host, Messwert) und einer Zeichenflaeche (Canvas)."""

    def __init__(self, fenster, pfad):
        import tkinter as tk
        from tkinter import ttk

        self.fenster = fenster
        self.pfad = Path(pfad)
        self.reihen = {}
        fenster.title("LF8 Messwert-Verlauf")
        fenster.geometry("900x520")
        fenster.configure(bg=HINTERGRUND)

        leiste = ttk.Frame(fenster)
        leiste.pack(fill="x", padx=8, pady=8)
        ttk.Label(leiste, text="Host:").pack(side="left")
        self.host = ttk.Combobox(leiste, state="readonly", width=18)
        self.host.pack(side="left", padx=(4, 12))
        ttk.Label(leiste, text="Messwert:").pack(side="left")
        self.messwert = ttk.Combobox(leiste, state="readonly", width=34)
        self.messwert.pack(side="left", padx=4)
        ttk.Button(leiste, text="Neu laden", command=self.laden).pack(side="left", padx=8)
        self.info = ttk.Label(leiste, text="")
        self.info.pack(side="right")
        self.host.bind("<<ComboboxSelected>>", lambda _: self.auswahl_aktualisieren())
        self.messwert.bind("<<ComboboxSelected>>", lambda _: self.zeichnen())

        self.canvas = tk.Canvas(fenster, bg=HINTERGRUND, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.canvas.bind("<Configure>", lambda _: self.zeichnen())
        self.laden()

    def laden(self):
        """Log neu einlesen, Auswahllisten fuellen, alle 10 Sekunden wiederholen."""
        self.reihen = lies_datei(self.pfad)
        hosts = sorted({host for host, _ in self.reihen})
        self.host["values"] = hosts
        if hosts and self.host.get() not in hosts:
            self.host.set(hosts[0])
        self.auswahl_aktualisieren()
        anzahl = sum(len(r) for r in self.reihen.values())
        self.info.config(text=f"{anzahl} Messungen aus {self.pfad.name}")
        self.fenster.after(10_000, self.laden)

    def auswahl_aktualisieren(self):
        texte = sorted(text for host, text in self.reihen if host == self.host.get())
        self.messwert["values"] = texte
        if texte and self.messwert.get() not in texte:
            self.messwert.set(texte[0])
        self.zeichnen()

    def zeichnen(self):
        c = self.canvas
        c.delete("all")
        breite, hoehe = c.winfo_width(), c.winfo_height()
        punkte = self.reihen.get((self.host.get(), self.messwert.get()), [])
        if not punkte:
            c.create_text(breite / 2, hoehe / 2, fill=SCHRIFT, font=("Segoe UI", 12),
                          text=f"Noch keine Messwerte in {self.pfad}\nZuerst monitor.py ausfuehren.")
            return

        links, rechts, oben, unten = 60, breite - 20, 20, hoehe - 40
        soft, hard = punkte[-1][3], punkte[-1][4]
        y_max = schoene_obergrenze(max(hard * 1.1, max(p[1] for p in punkte) * 1.1, 1))

        def y(wert):
            return unten - (wert / y_max) * (unten - oben)

        def x(index):
            return links + (index / max(len(punkte) - 1, 1)) * (rechts - links)

        # Achsen und Beschriftung der y-Achse
        c.create_line(links, oben, links, unten, rechts, unten, fill=ACHSE)
        for anteil in (0, 0.25, 0.5, 0.75, 1):
            wert = y_max * anteil
            c.create_line(links - 4, y(wert), links, y(wert), fill=ACHSE)
            c.create_text(links - 8, y(wert), text=f"{wert:g}", anchor="e", fill=SCHRIFT, font=("Consolas", 9))

        # Soft- und Hardlimit als gestrichelte Linien
        for grenze, farbe, name in ((soft, FARBE["SOFTLIMIT"], "Softlimit"), (hard, FARBE["HARDLIMIT"], "Hardlimit")):
            c.create_line(links, y(grenze), rechts, y(grenze), fill=farbe, dash=(6, 4))
            c.create_text(rechts - 4, y(grenze) - 4, text=f"{name} {grenze:g}", anchor="se", fill=farbe,
                          font=("Segoe UI", 9))

        # Verlauf als Linie, jeder Messpunkt in der Farbe seines Status
        if len(punkte) > 1:
            c.create_line(*[koord for i, p in enumerate(punkte) for koord in (x(i), y(p[1]))],
                          fill=SCHRIFT, width=2)
        for i, (_, wert, status, _, _) in enumerate(punkte):
            c.create_oval(x(i) - 4, y(wert) - 4, x(i) + 4, y(wert) + 4, fill=FARBE.get(status, SCHRIFT), outline="")

        # Zeitachse: erster, mittlerer und letzter Zeitpunkt
        for i in sorted({0, len(punkte) // 2, len(punkte) - 1}):
            ausrichtung = "nw" if i == 0 else ("ne" if i == len(punkte) - 1 else "n")
            c.create_text(x(i), unten + 6, text=punkte[i][0].strftime("%d.%m. %H:%M"), anchor=ausrichtung,
                          fill=SCHRIFT, font=("Consolas", 9))
        letzter = punkte[-1]
        c.create_text(links + 8, oben + 8, anchor="nw", fill=FARBE.get(letzter[2], SCHRIFT), font=("Segoe UI", 11),
                      text=f"Aktuell: {letzter[1]:g} ({letzter[2]})")


def main():
    parser = argparse.ArgumentParser(description="Zeigt den Verlauf der Messwerte aus monitor.log (#30).")
    parser.add_argument("--datei", default=str(STANDARD_LOG), help="Pfad zur Log-Datei von monitor.py")
    args = parser.parse_args()

    import tkinter as tk
    from tkinter import ttk

    wurzel = tk.Tk()
    ttk.Style().theme_use("clam")
    VerlaufFenster(wurzel, args.datei)
    wurzel.mainloop()


if __name__ == "__main__":
    main()
