"""
zentrale.py - Zentrale Sammelstelle fuer LF8 Szenario B
Nimmt die Messwerte aller Clients (monitor.py) per HTTP an, speichert sie in
einer SQLite-Datenbank und zeigt eine Uebersicht im Browser.

    POST /api/werte          Client schickt seine Werte (JSON)
    GET  /                   Uebersicht aller Clients (aktualisiert sich alle 30 s)
    GET  /api/hosts          letzter Stand je Client als JSON
    GET  /api/verlauf?host=X letzte Messungen eines Clients als JSON

Nur Python-Standardbibliothek. Laeuft als Docker-Container (siehe docker-compose.yml),
geht aber auch direkt:  py zentrale.py
"""
import html
import json
import os
import sqlite3
import threading
import time
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

DB_PFAD = os.environ.get("DB_PFAD", os.path.join(os.path.dirname(os.path.abspath(__file__)), "zentrale.db"))
PORT = int(os.environ.get("PORT", "8000"))
AUFBEWAHRUNG_TAGE = 7          # aeltere Messungen werden geloescht
VERALTET_SEKUNDEN = 180        # Client gilt als "keine Meldung", wenn er so lange nichts geschickt hat
MAX_GROESSE = 64 * 1024        # maximale Groesse einer Meldung in Byte

SPALTEN = [("cpu", "CPU %"), ("ram", "RAM %"), ("disk", "Platte %"), ("procs", "Prozesse")]
FARBEN = {"OK": "#d4edda", "SOFTLIMIT": "#fff3cd", "HARDLIMIT": "#f8d7da"}

sperre = threading.Lock()


@contextmanager
def db():
    """Oeffnet die Datenbank, speichert die Aenderungen (commit) und schliesst sie wieder."""
    verbindung = sqlite3.connect(DB_PFAD, timeout=10)
    verbindung.row_factory = sqlite3.Row
    try:
        with verbindung:
            yield verbindung
    finally:
        verbindung.close()


def db_einrichten():
    with db() as v:
        v.execute("""CREATE TABLE IF NOT EXISTS messungen (
                         id        INTEGER PRIMARY KEY AUTOINCREMENT,
                         empfangen REAL NOT NULL,
                         zeit      TEXT NOT NULL,
                         host      TEXT NOT NULL,
                         gesamt    TEXT NOT NULL,
                         simuliert INTEGER NOT NULL,
                         werte     TEXT NOT NULL)""")
        v.execute("CREATE INDEX IF NOT EXISTS idx_host ON messungen(host, id)")
        v.execute("CREATE INDEX IF NOT EXISTS idx_empfangen ON messungen(empfangen)")


def speichern(daten):
    jetzt = time.time()
    with sperre, db() as v:
        v.execute("INSERT INTO messungen (empfangen, zeit, host, gesamt, simuliert, werte) VALUES (?,?,?,?,?,?)",
                  (jetzt, daten["zeit"], daten["host"], daten["gesamt"], int(daten["simuliert"]),
                   json.dumps(daten["werte"])))
        v.execute("DELETE FROM messungen WHERE empfangen < ?", (jetzt - AUFBEWAHRUNG_TAGE * 86400,))


def pruefe_meldung(daten):
    """Prueft, ob die Meldung das erwartete Format hat. Gibt einen Fehlertext oder None zurueck."""
    if not isinstance(daten, dict):
        return "JSON-Objekt erwartet"
    for feld, typ in (("zeit", str), ("host", str), ("gesamt", str), ("werte", dict)):
        if not isinstance(daten.get(feld), typ):
            return f"Feld '{feld}' fehlt oder hat den falschen Typ"
    if not 0 < len(daten["host"]) <= 100:
        return "Hostname ungueltig"
    daten.setdefault("simuliert", False)
    return None


def letzter_stand():
    with db() as v:
        zeilen = v.execute("""SELECT * FROM messungen WHERE id IN
                              (SELECT MAX(id) FROM messungen GROUP BY host) ORDER BY host""").fetchall()
    return [zeile_zu_dict(z) for z in zeilen]


def verlauf(host, anzahl):
    with db() as v:
        zeilen = v.execute("SELECT * FROM messungen WHERE host = ? ORDER BY id DESC LIMIT ?",
                           (host, anzahl)).fetchall()
    return [zeile_zu_dict(z) for z in zeilen]


def letzte_meldungen(anzahl=20):
    with db() as v:
        zeilen = v.execute("SELECT * FROM messungen WHERE gesamt != 'OK' ORDER BY id DESC LIMIT ?",
                           (anzahl,)).fetchall()
    return [zeile_zu_dict(z) for z in zeilen]


def zeile_zu_dict(z):
    # "empfangen" = Uhr der Zentrale (massgeblich), "zeit" = Uhr des Clients (kann abweichen)
    return {"host": z["host"], "zeit": z["zeit"], "gesamt": z["gesamt"], "simuliert": bool(z["simuliert"]),
            "empfangen": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(z["empfangen"])),
            "uhr_abweichung_s": uhr_abweichung(z["zeit"], z["empfangen"]),
            "sekunden_her": int(time.time() - z["empfangen"]), "werte": json.loads(z["werte"])}


def uhr_abweichung(client_zeit, empfangen):
    """Wie viele Sekunden die Uhr des Clients von der Zentrale abweicht (None, wenn unlesbar)."""
    try:
        client = time.mktime(time.strptime(client_zeit[:19], "%Y-%m-%dT%H:%M:%S"))
    except ValueError:
        return None
    return int(client - empfangen)


def zelle(wert):
    if not wert:
        return "<td>-</td>"
    zahl = wert["wert"]
    text = f"{zahl:.1f}" if isinstance(zahl, float) and not zahl.is_integer() else f"{zahl:g}"
    return (f'<td style="background:{FARBEN.get(wert["status"], "#fff")}" '
            f'title="Soft {wert["soft"]:g} / Hard {wert["hard"]:g}">{html.escape(text)}</td>')


def seite():
    zeilen = []
    for s in letzter_stand():
        veraltet = s["sekunden_her"] > VERALTET_SEKUNDEN
        status = "KEINE MELDUNG" if veraltet else s["gesamt"]
        farbe = "#e2e3e5" if veraltet else FARBEN.get(s["gesamt"], "#fff")
        zellen = "".join(zelle(s["werte"].get(name)) for name, _ in SPALTEN)
        abw = s["uhr_abweichung_s"]
        hinweis = (f'<br><small style="color:#b00">Uhr des Clients weicht {abs(abw) // 60} min ab</small>'
                   if abw is not None and abs(abw) > 120 else "")
        zeilen.append(f'<tr><td><b>{html.escape(s["host"])}</b></td>'
                      f'<td style="background:{farbe}">{html.escape(status)}</td>{zellen}'
                      f'<td>{s["empfangen"]}<br><small>vor {s["sekunden_her"]} s</small>{hinweis}</td></tr>')

    meldungen = []
    for m in letzte_meldungen():
        betroffen = ", ".join(f'{w["text"]}: {w["wert"]:g}' for w in m["werte"].values() if w["status"] != "OK")
        sim = " (simuliert)" if m["simuliert"] else ""
        meldungen.append(f'<tr><td>{m["empfangen"]}</td><td>{html.escape(m["host"])}</td>'
                         f'<td style="background:{FARBEN.get(m["gesamt"], "#fff")}">{html.escape(m["gesamt"] + sim)}</td>'
                         f'<td>{html.escape(betroffen)}</td></tr>')

    kopf = "".join(f"<th>{t}</th>" for _, t in SPALTEN)
    return f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><meta http-equiv="refresh" content="30">
<title>LF8 Monitoring - Zentrale</title>
<style>
 body {{ font-family: Segoe UI, Arial, sans-serif; margin: 2em; color: #222; }}
 table {{ border-collapse: collapse; margin-bottom: 2em; }}
 th, td {{ border: 1px solid #bbb; padding: .4em .8em; text-align: left; }}
 th {{ background: #f0f0f0; }}
 small {{ color: #666; }}
</style></head><body>
<h1>LF8 Monitoring - Zentrale</h1>
<p>Letzter Stand aller Clients. Gruen = OK, Gelb = Softlimit, Rot = Hardlimit, Grau = seit
{VERALTET_SEKUNDEN // 60} Minuten keine Meldung. Die Seite aktualisiert sich alle 30 Sekunden.</p>
<table><tr><th>Client</th><th>Status</th>{kopf}<th>Letzte Meldung</th></tr>
{"".join(zeilen) or '<tr><td colspan="7">Noch keine Meldungen</td></tr>'}
</table>
<h2>Letzte Warnungen und Alarme</h2>
<table><tr><th>Zeit</th><th>Client</th><th>Status</th><th>Betroffene Werte</th></tr>
{"".join(meldungen) or '<tr><td colspan="4">Keine</td></tr>'}
</table>
<p><small>Daten der letzten {AUFBEWAHRUNG_TAGE} Tage. JSON: /api/hosts, /api/verlauf?host=NAME</small></p>
</body></html>"""


class Handler(BaseHTTPRequestHandler):
    def antworte(self, code, inhalt, typ="application/json; charset=utf-8"):
        daten = inhalt.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(daten)))
        self.end_headers()
        self.wfile.write(daten)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/":
            self.antworte(200, seite(), "text/html; charset=utf-8")
        elif url.path == "/api/hosts":
            self.antworte(200, json.dumps(letzter_stand(), ensure_ascii=False))
        elif url.path == "/api/verlauf":
            q = parse_qs(url.query)
            host = q.get("host", [""])[0]
            try:
                anzahl = min(int(q.get("anzahl", ["60"])[0]), 1000)
            except ValueError:
                anzahl = 60
            self.antworte(200, json.dumps(verlauf(host, anzahl), ensure_ascii=False))
        else:
            self.antworte(404, json.dumps({"fehler": "nicht gefunden"}))

    def do_POST(self):
        if urlparse(self.path).path != "/api/werte":
            return self.antworte(404, json.dumps({"fehler": "nicht gefunden"}))
        try:
            laenge = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            laenge = 0
        if not 0 < laenge <= MAX_GROESSE:
            return self.antworte(400, json.dumps({"fehler": "leere oder zu grosse Meldung"}))
        try:
            daten = json.loads(self.rfile.read(laenge).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return self.antworte(400, json.dumps({"fehler": "kein gueltiges JSON"}))
        fehler = pruefe_meldung(daten)
        if fehler:
            return self.antworte(400, json.dumps({"fehler": fehler}))
        speichern(daten)
        self.antworte(201, json.dumps({"ok": True}))

    def log_message(self, format, *args):
        # kurze Zugriffsprotokolle auf der Konsole (docker compose logs zentrale)
        print(f"{self.address_string()} {format % args}", flush=True)


if __name__ == "__main__":
    db_einrichten()
    print(f"Zentrale laeuft auf Port {PORT}, Datenbank {DB_PFAD}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
