"""
gui_start.py - Skript-Zentrale fuer Lernfeld 8
Startet alle Skripte des Repos und zeigt ihre Ausgaben live in einem Fenster an.
Jedes Skript bekommt einen eigenen Reiter, der Reiter "Gesamt" zeigt alles zusammen.

Start: Doppelklick auf Start.bat (oder: py gui/gui_start.py)
"""
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
import traceback
import webbrowser
from datetime import datetime
from pathlib import Path
from tkinter import messagebox, scrolledtext, ttk

ORDNER = Path(__file__).resolve().parent.parent  # Hauptordner des Repos
CM = ORDNER / "client-monitoring"
SUCHPFAD = os.pathsep.join(str(ORDNER / p) for p in ("skripte", "client-monitoring", "client-monitoring/zentrale"))
# Name, Befehl (ohne Python), Arbeitsordner, laeuft dauerhaft?, Wartezeit beim "Alle starten" in ms
SKRIPTE = [
    ("Zentrale (Server)", ["zentrale/zentrale.py"], CM, True, 0),
    ("Prozess-Anzahl", ["skripte/prozess_anzahl.py"], ORDNER, False, 0),
    ("RAM-Auslastung", ["skripte/ram_auslastung.py"], ORDNER, False, 0),
    ("RAM je Prozess", ["skripte/ram_prozesse.py"], ORDNER, False, 0),
    ("Client-Check", ["client_check.py"], CM, False, 0),
    ("Speicher-Warnung", ["skripte/speicher_warnung.py"], ORDNER, True, 0),
    ("Monitor", ["monitor.py"], CM, False, 2000),
    ("Unit-Tests", ["-m", "unittest", "discover", "-s", "tests", "-v"], ORDNER, False, 0),
    ("Verlauf (Grafik)", ["gui/verlauf.py"], ORDNER, True, 0),
]

HINTERGRUND = "#1e1e1e"
SCHRIFT = "#d4d4d4"
FARBEN = {"bereit": "#808080", "läuft": "#3794ff", "fertig": "#4ec9b0",
          "Fehler": "#f14c4c", "gestoppt": "#cca700"}


class SkriptTab:
    """Ein Reiter mit Buttons, Statusanzeige und Ausgabefeld fuer ein Skript."""

    def __init__(self, app, name, befehl, ordner, dauerhaft):
        self.app = app
        self.name = name
        self.befehl = befehl
        self.ordner = ordner
        self.dauerhaft = dauerhaft
        self.prozess = None
        self.gestoppt = False

        self.rahmen = ttk.Frame(app.reiter)
        leiste = ttk.Frame(self.rahmen)
        leiste.pack(fill="x", padx=6, pady=6)
        ttk.Button(leiste, text="▶ Start", command=self.start).pack(side="left")
        ttk.Button(leiste, text="■ Stopp", command=self.stopp).pack(side="left", padx=4)
        ttk.Button(leiste, text="Leeren", command=self.leeren).pack(side="left")
        if name.startswith("Zentrale"):
            ttk.Button(leiste, text="Im Browser öffnen",
                       command=lambda: webbrowser.open("http://localhost:8000")).pack(side="left", padx=4)
        art = "läuft dauerhaft bis Stopp" if dauerhaft else "läuft einmal durch"
        ttk.Label(leiste, text=f"{' '.join(befehl)}  ({art})").pack(side="left", padx=10)
        self.status = tk.Label(leiste, text="bereit", fg="white", bg=FARBEN["bereit"], width=16)
        self.status.pack(side="right")

        self.text = app.neues_textfeld(self.rahmen)
        app.reiter.add(self.rahmen, text=f"● {name}")

    def setze_status(self, text, farbe):
        self.status.config(text=text, bg=FARBEN[farbe])
        index = self.app.reiter.index(self.rahmen)
        self.app.reiter.tab(index, text=f"{'▶' if farbe == 'läuft' else '●'} {self.name}")

    def start(self):
        if self.prozess and self.prozess.poll() is None:
            return  # laeuft schon
        self.gestoppt = False
        befehl = [sys.executable, "-u", *self.befehl]  # -u: Ausgabe sofort, nicht gepuffert
        umgebung = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1", "PYTHONPATH": SUCHPFAD}
        extra = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
        self.app.schreibe(self, f"=== {datetime.now():%H:%M:%S} Start: {' '.join(self.befehl)} ===\n")
        try:
            self.prozess = subprocess.Popen(
                befehl, cwd=self.ordner, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL, env=umgebung, text=True, encoding="utf-8",
                errors="replace", **extra)
        except OSError as fehler:
            self.app.schreibe(self, f"Start fehlgeschlagen: {fehler}\n")
            self.setze_status("Fehler", "Fehler")
            return
        self.setze_status("läuft", "läuft")
        threading.Thread(target=self.lies_ausgabe, daemon=True).start()

    def lies_ausgabe(self):
        """Laeuft in einem eigenen Thread: liest jede Zeile und legt sie in die Warteschlange."""
        for zeile in self.prozess.stdout:
            self.app.warteschlange.put((self, zeile))
        code = self.prozess.wait()
        self.app.warteschlange.put((self, code))

    def fertig(self, code):
        self.app.schreibe(self, f"=== {datetime.now():%H:%M:%S} beendet, Exit-Code {code} ===\n\n")
        if self.gestoppt:
            self.setze_status("gestoppt", "gestoppt")
        elif code == 0:
            self.setze_status("fertig (Exit 0)", "fertig")
        elif self.name == "Monitor" and code in (1, 2):
            # Beim Monitor bedeuten 1 und 2 keinen Fehler, sondern Softlimit bzw. Hardlimit
            self.setze_status("Softlimit (Exit 1)" if code == 1 else "Hardlimit (Exit 2)",
                              "gestoppt" if code == 1 else "Fehler")
        else:
            self.setze_status(f"Exit-Code {code}", "Fehler")

    def stopp(self):
        if self.prozess and self.prozess.poll() is None:
            self.gestoppt = True
            self.prozess.terminate()

    def leeren(self):
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.config(state="disabled")


class App:
    def __init__(self, fenster):
        self.fenster = fenster
        self.warteschlange = queue.Queue()
        fenster.title("LF8 Skript-Zentrale")
        fenster.geometry("1100x700")
        fenster.configure(bg=HINTERGRUND)

        leiste = ttk.Frame(fenster)
        leiste.pack(fill="x", padx=8, pady=8)
        ttk.Button(leiste, text="▶▶ Alle starten", command=self.alle_starten).pack(side="left")
        ttk.Button(leiste, text="■ Alle stoppen", command=self.alle_stoppen).pack(side="left", padx=4)
        ttk.Button(leiste, text="Ausgaben speichern", command=self.speichern).pack(side="left")
        ttk.Label(leiste, text=f"Python {sys.version.split()[0]}  |  Ordner: {ORDNER}").pack(side="right")

        self.reiter = ttk.Notebook(fenster)
        self.reiter.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        gesamt = ttk.Frame(self.reiter)
        self.gesamt_text = self.neues_textfeld(gesamt)
        self.reiter.add(gesamt, text="Gesamt")

        self.tabs = [SkriptTab(self, n, b, o, d) for n, b, o, d, _ in SKRIPTE]
        self.wartezeiten = [w for *_, w in SKRIPTE]

        fenster.protocol("WM_DELETE_WINDOW", self.schliessen)
        fenster.report_callback_exception = self.zeige_fehler
        self.verarbeite_warteschlange()

    def zeige_fehler(self, typ, wert, tb):
        """Zeigt Programmfehler der GUI im Gesamt-Reiter an (pyw hat keine Konsole)."""
        text = "".join(traceback.format_exception(typ, wert, tb))
        self.gesamt_text.config(state="normal")
        self.gesamt_text.insert("end", f"GUI-FEHLER:\n{text}\n")
        self.gesamt_text.config(state="disabled")

    def neues_textfeld(self, eltern):
        feld = scrolledtext.ScrolledText(eltern, bg=HINTERGRUND, fg=SCHRIFT, insertbackground=SCHRIFT,
                                         font=("Consolas", 10), state="disabled", wrap="word")
        feld.pack(fill="both", expand=True, padx=6, pady=(0, 6))
        return feld

    def schreibe(self, tab, text):
        """Haengt Text an den Reiter des Skripts und an den Gesamt-Reiter an."""
        for feld, inhalt in ((tab.text, text), (self.gesamt_text, f"[{tab.name}] {text}")):
            feld.config(state="normal")
            feld.insert("end", inhalt)
            feld.see("end")
            feld.config(state="disabled")

    def verarbeite_warteschlange(self):
        """Holt alle 100 ms neue Zeilen ab. tkinter darf nur aus dem Hauptthread geaendert werden."""
        try:
            while True:
                tab, inhalt = self.warteschlange.get_nowait()
                if isinstance(inhalt, int):
                    tab.fertig(inhalt)
                else:
                    self.schreibe(tab, inhalt)
        except queue.Empty:
            pass
        self.fenster.after(100, self.verarbeite_warteschlange)

    def alle_starten(self):
        for tab, warten in zip(self.tabs, self.wartezeiten):
            self.fenster.after(warten, tab.start)

    def alle_stoppen(self):
        for tab in self.tabs:
            tab.stopp()

    def speichern(self):
        datei = ORDNER / f"ausgaben_{datetime.now():%Y-%m-%d_%H-%M-%S}.txt"
        datei.write_text(self.gesamt_text.get("1.0", "end"), encoding="utf-8")
        messagebox.showinfo("Gespeichert", f"Ausgaben gespeichert in:\n{datei}")

    def schliessen(self):
        self.alle_stoppen()
        self.fenster.destroy()


if __name__ == "__main__":
    wurzel = tk.Tk()
    ttk.Style().theme_use("clam")
    App(wurzel)
    wurzel.mainloop()
