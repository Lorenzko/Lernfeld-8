"""
verlauf.py - Messdaten grafisch darstellen (#30)

Zeichnet die Messwerte aus client-monitoring/monitor.log als Verlauf mit Soft- und
Hardlimit. Beim Start misst das Fenster selbst alle paar Sekunden (Live-Messung) und
schreibt die Werte wie monitor.py ins Log. Faehrt man mit der Maus ueber einen Punkt,
erscheinen Zeit, Wert, Status und Limits.

Im Fenster einstellbar (ohne Code, gespeichert in client-monitoring/monitor.local.ini):
    - wie oft gemessen wird (alle N Sekunden oder Minuten)
    - Soft- und Hardlimit je Messwert (Knopf "Grenzwerte ...")

Aufruf:
    py gui/verlauf.py                       # mit Live-Messung (Intervall aus den Einstellungen, sonst 5 s)
    py gui/verlauf.py --intervall 10        # alle 10 Sekunden messen
    py gui/verlauf.py --ohne-messung        # nur anzeigen, nicht selbst messen
    py gui/verlauf.py --datei pfad/zur.log  # andere Log-Datei nur anzeigen
    py gui/verlauf.py -h                    # alle Parameter anzeigen
"""
import argparse
import configparser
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
INI = CM / "monitor.ini"

# Beispielzeile aus monitor.py:
# 2026-12-16 00:34:46 INFO     pc1 Arbeitsspeicher belegt in %: 38.3 [OK] (Soft 80 / Hard 95)
MUSTER = re.compile(
    r"^(?P<zeit>\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\S*\s+\w+\s+(?P<host>\S+) (?P<text>.+?): "
    r"(?P<wert>-?\d+(?:\.\d+)?) \[(?P<status>\w+)\] \(Soft (?P<soft>[\d.]+) / Hard (?P<hard>[\d.]+)\)"
)

FARBE = {"OK": "#4ec9b0", "SOFTLIMIT": "#cca700", "HARDLIMIT": "#f14c4c"}
HINTERGRUND, ACHSE, SCHRIFT, TIPP = "#1e1e1e", "#555555", "#d4d4d4", "#2d2d30"
ANZEIGE = {"letzte 30": 30, "letzte 100": 100, "letzte 500": 500, "alle": None}
EINHEITEN = {"Sekunden": 1, "Minuten": 60}
MIN_INTERVALL, MAX_INTERVALL, STANDARD_INTERVALL = 2, 24 * 3600, 5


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


def in_sekunden(zahl, einheit):
    """'10' + 'Minuten' -> 600. Begrenzt auf 2 Sekunden bis 24 Stunden."""
    try:
        sekunden = round(float(str(zahl).replace(",", ".")) * EINHEITEN[einheit])
    except (ValueError, KeyError):
        raise ValueError(f"'{zahl}' ist keine gueltige Zahl") from None
    return min(max(sekunden, MIN_INTERVALL), MAX_INTERVALL)


def zahl_und_einheit(sekunden):
    """600 -> (10, 'Minuten'), 90 -> (90, 'Sekunden'): fuer die Anzeige im Eingabefeld."""
    if sekunden >= 60 and sekunden % 60 == 0:
        return sekunden // 60, "Minuten"
    return sekunden, "Sekunden"


def dauer_text(sekunden):
    """Kurzform fuer Knopf und Info: 5 -> '5 s', 120 -> '2 min', 90 -> '1 min 30 s'."""
    minuten, rest = divmod(sekunden, 60)
    if not minuten:
        return f"{rest} s"
    return f"{minuten} min" + (f" {rest} s" if rest else "")


def takt_text(sekunden):
    """Wie viele Messungen das ergibt: 5 -> '= 12 Messungen pro Minute'."""
    pro, einheit = (60 / sekunden, "Minute") if sekunden <= 60 else (3600 / sekunden, "Stunde")
    zeichen = "=" if pro == int(pro) else "≈"
    zahl = f"{pro:.1f}".rstrip("0").rstrip(".").replace(".", ",")
    return f"{zeichen} {zahl} Messung{'' if zahl == '1' else 'en'} pro {einheit}"


def lies_grenzwerte(eingaben):
    """Prueft die Eingaben aus dem Grenzwerte-Fenster.

    eingaben: {name: (text, soft_als_text, hard_als_text)}
    Rueckgabe: {name: (soft, hard)} - bei einem Fehler ValueError mit verstaendlicher Meldung.
    """
    ergebnis = {}
    for name, (text, soft, hard) in eingaben.items():
        try:
            soft, hard = float(soft.replace(",", ".")), float(hard.replace(",", "."))
        except ValueError:
            raise ValueError(f"{text}: bitte nur Zahlen eintragen") from None
        if soft < 0 or hard < 0:
            raise ValueError(f"{text}: Grenzwerte duerfen nicht negativ sein")
        if soft >= hard:
            raise ValueError(f"{text}: Softlimit muss kleiner als Hardlimit sein")
        if "%" in text and hard > 100:
            raise ValueError(f"{text}: Prozentwerte gehen hoechstens bis 100")
        ergebnis[name] = (soft, hard)
    return ergebnis


# ---------------------------------------------------------------- Live-Messung

class LiveMessung:
    """Misst im Hintergrund-Thread alle 'intervall' Sekunden mit monitor.py (Log, Mail, Zentrale)."""

    def __init__(self, intervall=None, ini=INI):
        sys.path.insert(0, str(CM))
        import monitor  # erst hier importieren: wird nur fuer die Live-Messung gebraucht

        self.monitor = monitor
        self.ini = Path(ini)
        self.config = monitor.lade_config(str(self.ini))
        monitor.richte_log_ein(self.config)
        if intervall is None:  # kein --intervall: gespeicherten Wert nehmen, sonst 5 s
            intervall = self.config.getint("verlauf", "intervall_sekunden", fallback=STANDARD_INTERVALL)
            intervall = min(max(intervall, MIN_INTERVALL), MAX_INTERVALL)
        self.intervall = intervall
        self.stopp = threading.Event()
        self.wecker = threading.Event()  # unterbricht die Wartezeit (neues Intervall, neue Grenzwerte)
        self.thread = None

    # --- Einstellungen (landen in monitor.local.ini) ------------------------
    def setze_intervall(self, sekunden, speichern=True):
        self.intervall = sekunden
        if speichern:
            self.monitor.speichere_eigene(self.ini, {"verlauf": {"intervall_sekunden": sekunden}})
        self.wecker.set()  # sofort messen und danach im neuen Takt weiter

    def grenzwerte(self):
        """[(name, text, soft, hard, standard_soft, standard_hard), ...] fuer alle Messwerte mit Limits."""
        standard = configparser.ConfigParser()
        standard.read(self.ini, encoding="utf-8-sig")
        limits = self.config["limits"]
        liste = []
        for name, (text, _) in self.monitor.CHECKS.items():
            if f"{name}_soft" in limits:
                liste.append((name, text, limits.getfloat(f"{name}_soft"), limits.getfloat(f"{name}_hard"),
                              standard.getfloat("limits", f"{name}_soft"), standard.getfloat("limits", f"{name}_hard")))
        return liste

    def speichere_grenzwerte(self, neue):
        """neue: {name: (soft, hard)}. Werte gleich dem Standard werden aus der eigenen Datei entfernt."""
        standard = {name: (s_soft, s_hard) for name, _, _, _, s_soft, s_hard in self.grenzwerte()}
        aenderungen = {}
        for name, (soft, hard) in neue.items():
            gleich = (soft, hard) == standard.get(name)
            aenderungen[f"{name}_soft"] = None if gleich else f"{soft:g}"
            aenderungen[f"{name}_hard"] = None if gleich else f"{hard:g}"
        self.monitor.speichere_eigene(self.ini, {"limits": aenderungen})
        self.config = self.monitor.lade_config(str(self.ini))
        self.wecker.set()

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
        self.wecker.set()

    def laeuft(self):
        return self.thread is not None and self.thread.is_alive() and not self.stopp.is_set()

    def _schleife(self):
        while not self.stopp.is_set():
            try:
                self.monitor.pruefe(self.config, {})
            except Exception as fehler:  # eine kaputte Runde soll die Live-Messung nicht beenden
                self.monitor.log.error("Live-Messung fehlgeschlagen: %s", fehler)
            self.wecker.wait(self.intervall)
            self.wecker.clear()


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
        self.info = ttk.Label(leiste, text="")
        self.info.pack(side="right")

        leiste2 = ttk.Frame(fenster)
        leiste2.pack(fill="x", padx=8, pady=(0, 6))
        self.live_knopf = ttk.Button(leiste2, command=self.live_umschalten, width=22)
        self.live_knopf.pack(side="left")
        self.messen_knopf = ttk.Button(leiste2, text="Jetzt messen", command=self.jetzt_messen)
        self.messen_knopf.pack(side="left", padx=6)

        # Messintervall: Zahl + Einheit, wird sofort uebernommen und gespeichert
        ttk.Label(leiste2, text="Messen alle").pack(side="left", padx=(12, 4))
        zahl, einheit = zahl_und_einheit(self.live.intervall if self.live else STANDARD_INTERVALL)
        self.intervall_zahl = ttk.Spinbox(leiste2, from_=1, to=999, width=5, command=self.intervall_uebernehmen)
        self.intervall_zahl.set(zahl)
        self.intervall_zahl.pack(side="left")
        self.intervall_einheit = ttk.Combobox(leiste2, state="readonly", width=9, values=list(EINHEITEN))
        self.intervall_einheit.set(einheit)
        self.intervall_einheit.pack(side="left", padx=4)
        self.takt = ttk.Label(leiste2, text="")
        self.takt.pack(side="left", padx=(4, 12))
        self.intervall_zahl.bind("<Return>", lambda _: self.intervall_uebernehmen())
        self.intervall_zahl.bind("<FocusOut>", lambda _: self.intervall_uebernehmen())
        self.intervall_einheit.bind("<<ComboboxSelected>>", lambda _: self.intervall_uebernehmen())

        self.grenz_knopf = ttk.Button(leiste2, text="Grenzwerte …", command=self.grenzwerte_oeffnen)
        self.grenz_knopf.pack(side="left")
        if not self.live:
            for element in (self.live_knopf, self.messen_knopf, self.intervall_zahl, self.grenz_knopf):
                element.state(["disabled"])
            self.intervall_einheit.state(["disabled"])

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
            self.live_knopf.config(text=f"■ Live stoppen ({dauer_text(self.live.intervall)})")
        else:
            self.live_knopf.config(text="▶ Live-Messung starten")
        if self.live:
            self.takt.config(text=takt_text(self.live.intervall))

    def intervall_uebernehmen(self):
        if not self.live:
            return
        try:
            sekunden = in_sekunden(self.intervall_zahl.get(), self.intervall_einheit.get())
        except ValueError:
            sekunden = self.live.intervall  # Unsinn eingegeben: alten Wert wieder anzeigen
        zahl, einheit = zahl_und_einheit(sekunden)
        self.intervall_zahl.set(zahl)
        self.intervall_einheit.set(einheit)
        if sekunden != self.live.intervall:
            self.live.setze_intervall(sekunden)
        self.knopf_beschriften()

    def grenzwerte_oeffnen(self):
        GrenzwertFenster(self.fenster, self.live, nach_speichern=lambda: self.fenster.after(2500, self.laden_einmal))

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


class GrenzwertFenster:
    """Kleines Fenster: Soft- und Hardlimit je Messwert eintragen, speichern oder auf Standard setzen."""

    def __init__(self, eltern, live, nach_speichern):
        import tkinter as tk
        from tkinter import ttk

        self.live = live
        self.nach_speichern = nach_speichern
        self.zeilen = live.grenzwerte()
        self.fenster = tk.Toplevel(eltern)
        self.fenster.title("Grenzwerte")
        self.fenster.transient(eltern)
        self.fenster.resizable(False, False)
        rahmen = ttk.Frame(self.fenster, padding=12)
        rahmen.pack(fill="both", expand=True)

        for spalte, titel in enumerate(("Messwert", "Softlimit", "Hardlimit", "Standard")):
            ttk.Label(rahmen, text=titel, font=("Segoe UI", 9, "bold")).grid(row=0, column=spalte, sticky="w", padx=4)
        self.felder = {}
        for zeile, (name, text, soft, hard, s_soft, s_hard) in enumerate(self.zeilen, start=1):
            ttk.Label(rahmen, text=text).grid(row=zeile, column=0, sticky="w", padx=4, pady=2)
            feld_soft, feld_hard = ttk.Entry(rahmen, width=8), ttk.Entry(rahmen, width=8)
            feld_soft.insert(0, f"{soft:g}")
            feld_hard.insert(0, f"{hard:g}")
            feld_soft.grid(row=zeile, column=1, padx=4)
            feld_hard.grid(row=zeile, column=2, padx=4)
            ttk.Label(rahmen, text=f"{s_soft:g} / {s_hard:g}").grid(row=zeile, column=3, sticky="w", padx=4)
            self.felder[name] = (text, feld_soft, feld_hard)

        self.meldung = ttk.Label(rahmen, text="Gilt nur fuer diesen Rechner (monitor.local.ini).", foreground="#888")
        self.meldung.grid(row=len(self.zeilen) + 1, column=0, columnspan=4, sticky="w", padx=4, pady=(8, 4))
        knoepfe = ttk.Frame(rahmen)
        knoepfe.grid(row=len(self.zeilen) + 2, column=0, columnspan=4, sticky="e")
        ttk.Button(knoepfe, text="Standard eintragen", command=self.standard).pack(side="left", padx=4)
        ttk.Button(knoepfe, text="Abbrechen", command=self.fenster.destroy).pack(side="left", padx=4)
        ttk.Button(knoepfe, text="Speichern", command=self.speichern).pack(side="left", padx=4)
        self.fenster.bind("<Return>", lambda _: self.speichern())
        self.fenster.bind("<Escape>", lambda _: self.fenster.destroy())
        self.fenster.grab_set()  # Hauptfenster sperren, solange dieses offen ist

    def standard(self):
        for name, _, _, _, s_soft, s_hard in self.zeilen:
            _, feld_soft, feld_hard = self.felder[name]
            for feld, wert in ((feld_soft, s_soft), (feld_hard, s_hard)):
                feld.delete(0, "end")
                feld.insert(0, f"{wert:g}")
        self.meldung.config(text="Standardwerte eingetragen - mit Speichern uebernehmen.", foreground="#888")

    def speichern(self):
        eingaben = {name: (text, soft.get(), hard.get()) for name, (text, soft, hard) in self.felder.items()}
        try:
            neue = lies_grenzwerte(eingaben)
        except ValueError as fehler:
            self.meldung.config(text=str(fehler), foreground=FARBE["HARDLIMIT"])
            return
        self.live.speichere_grenzwerte(neue)
        self.fenster.destroy()
        self.nach_speichern()


def main():
    parser = argparse.ArgumentParser(
        description="Zeigt den Verlauf der Messwerte aus monitor.log (#30).",
        epilog="Beispiele:\n"
               "  py gui/verlauf.py --intervall 10\n"
               "  py gui/verlauf.py --ohne-messung\n"
               "Intervall und Grenzwerte lassen sich auch im Fenster einstellen.",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--datei", default=str(STANDARD_LOG), help="Pfad zur Log-Datei (nur anzeigen)")
    parser.add_argument("--intervall", type=int, default=None,
                        help="Sekunden zwischen zwei Live-Messungen (ohne Angabe: Wert aus dem Fenster, sonst 5)")
    parser.add_argument("--ohne-messung", action="store_true", help="nicht selbst messen, nur das Log anzeigen")
    args = parser.parse_args()

    eigenes_log = Path(args.datei).resolve() == STANDARD_LOG.resolve()
    intervall = None if args.intervall is None else min(max(args.intervall, MIN_INTERVALL), MAX_INTERVALL)
    live = LiveMessung(intervall) if eigenes_log and not args.ohne_messung else None

    import tkinter as tk
    from tkinter import ttk

    wurzel = tk.Tk()
    ttk.Style().theme_use("clam")
    VerlaufFenster(wurzel, args.datei, live)
    wurzel.mainloop()


if __name__ == "__main__":
    main()
