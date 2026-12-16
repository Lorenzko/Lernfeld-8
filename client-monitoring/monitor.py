"""
monitor.py - Alarmlogik fuer LF8 Szenario B
Misst die Werte des Clients (ueber client_check.py), vergleicht sie mit
Soft- und Hardlimit aus monitor.ini und reagiert:

    OK          -> Eintrag ins Log (INFO)
    Softlimit   -> Warnung ins Log (WARNING)
    Hardlimit   -> Log (CRITICAL) + Alarm-Mail per SMTP
                   (pro Wert nur eine Mail, bis er wieder normal ist oder die
                    Sperrzeit aus monitor.ini abgelaufen ist)
    Entwarnung  -> Wert faellt wieder unter das Hardlimit: Log + Entwarnungs-Mail

Zusaetzlich gehen alle Messwerte jeder Runde als JSON an die Zentrale
(zentrale/zentrale.py), die alle Clients an einer Stelle sammelt.

Aufruf:
    py monitor.py                       # einmal messen und pruefen
    py monitor.py --simuliere ram=97    # Testwert vorgeben (fuer Vorfuehrung)
    py monitor.py --intervall 60        # alle 60 Sekunden pruefen (Strg+C beendet)
    py monitor.py -h                    # alle Parameter mit Erklaerung anzeigen

Eigene Grenzwerte (z. B. aus der Verlaufsgrafik gespeichert) stehen in
monitor.local.ini neben monitor.ini. Sie ueberschreiben die Standardwerte und
werden nicht ins Repo hochgeladen.

Rueckgabewert (Exit-Code): 0 = alles OK, 1 = Softlimit, 2 = Hardlimit
"""
import argparse
import configparser
import json
import logging
import os
import smtplib
import socket
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

from client_check import CHECKS

ORDNER = Path(__file__).resolve().parent
STATUS_DATEI = ORDNER / "alarm_status.json"
OK, SOFT, HARD = 0, 1, 2
STATUS_TEXT = {OK: "OK", SOFT: "SOFTLIMIT", HARD: "HARDLIMIT"}

log = logging.getLogger("monitor")


def eigene_ini(pfad):
    """Pfad der persoenlichen Einstellungen: monitor.ini -> monitor.local.ini"""
    return Path(pfad).with_suffix(".local.ini")


def lade_config(pfad):
    config = configparser.ConfigParser()
    # zusaetzlich deutsche Werte fuer ja/nein erlauben
    config.BOOLEAN_STATES = {**config.BOOLEAN_STATES, "ja": True, "nein": False}
    # utf-8-sig: funktioniert auch, wenn ein Editor die Datei mit BOM gespeichert hat
    if not config.read(pfad, encoding="utf-8-sig"):
        sys.exit(f"Konfigurationsdatei nicht gefunden: {pfad}")
    # Eigene Werte (falls vorhanden) ueberschreiben die Standardwerte
    config.read(eigene_ini(pfad), encoding="utf-8-sig")
    return config


def speichere_eigene(pfad, aenderungen):
    """Schreibt eigene Einstellungen in monitor.local.ini.

    aenderungen: {"limits": {"ram_soft": "70", "ram_hard": None}, ...}
    None loescht den Eintrag wieder (dann gilt der Standardwert aus monitor.ini).
    """
    datei = eigene_ini(pfad)
    eigene = configparser.ConfigParser()
    eigene.read(datei, encoding="utf-8-sig")
    for abschnitt, werte in aenderungen.items():
        if not eigene.has_section(abschnitt):
            eigene.add_section(abschnitt)
        for schluessel, wert in werte.items():
            if wert is None:
                eigene.remove_option(abschnitt, schluessel)
            else:
                eigene[abschnitt][schluessel] = str(wert)
        if not eigene[abschnitt]:
            eigene.remove_section(abschnitt)
    with open(datei, "w", encoding="utf-8") as f:
        f.write("; Eigene Einstellungen - ueberschreiben monitor.ini, werden nicht hochgeladen\n")
        eigene.write(f)


def pruefe_limits(soft, hard):
    """Wirft ValueError, wenn die Grenzwerte nicht zusammenpassen."""
    if soft < 0 or hard < 0:
        raise ValueError("Grenzwerte duerfen nicht negativ sein")
    if soft >= hard:
        raise ValueError("Softlimit muss kleiner als Hardlimit sein")


def richte_log_ein(config):
    datei = ORDNER / config.get("log", "datei", fallback="monitor.log")
    format_ = logging.Formatter("%(asctime)s %(levelname)-8s %(message)s", "%Y-%m-%d %H:%M:%S")
    handlers = [logging.FileHandler(datei, encoding="utf-8")]
    if sys.stderr:  # ohne Konsole (pyw, Aufgabenplanung) nur in die Datei schreiben
        handlers.append(logging.StreamHandler())
    for handler in handlers:
        handler.setFormatter(format_)
        log.addHandler(handler)
    log.setLevel(logging.INFO)


def bewerte(wert, soft, hard):
    """Vergleicht einen Messwert mit seinen Limits."""
    if wert >= hard:
        return HARD
    if wert >= soft:
        return SOFT
    return OK


def messe(simuliert, nur=None):
    """Liest alle Werte, die ein Limit haben koennen (nicht 'users'), oder nur die aus 'nur'."""
    werte = {}
    for name, (_, funktion) in CHECKS.items():
        if name == "users" or (nur and name not in nur):
            continue
        werte[name] = simuliert[name] if name in simuliert else funktion()
    return werte


def sende_mail(config, betreff, zeilen, art="Alarm"):
    """Schickt eine Mail per SMTP. Gibt True zurueck, wenn sie raus ist."""
    smtp = config["smtp"]
    if not smtp.getboolean("aktiv", fallback=False):
        log.info("SMTP deaktiviert, keine %s-Mail gesendet", art)
        return False

    nachricht = EmailMessage()
    nachricht["Subject"] = betreff
    nachricht["From"] = smtp.get("absender")
    nachricht["To"] = smtp.get("empfaenger")
    nachricht.set_content("\n".join(zeilen + ["", "Diese Mail wurde automatisch von monitor.py gesendet."]))

    try:
        with smtplib.SMTP(smtp.get("host"), smtp.getint("port"), timeout=10) as server:
            if smtp.getboolean("starttls", fallback=False):
                server.starttls()
            benutzer = smtp.get("benutzer", fallback="").strip()
            if benutzer:
                server.login(benutzer, os.environ.get("LF8_SMTP_PASSWORT", ""))
            server.send_message(nachricht)
        log.info("%s-Mail an %s gesendet", art, smtp.get("empfaenger"))
        return True
    except (OSError, smtplib.SMTPException) as fehler:
        log.error("%s-Mail konnte nicht gesendet werden: %s", art, fehler)
        return False


def sende_an_zentrale(config, daten):
    """Schickt die Messwerte dieser Runde als JSON an die Zentrale (HTTP POST)."""
    if not config.getboolean("zentrale", "aktiv", fallback=False):
        return
    url = config.get("zentrale", "url")
    anfrage = urllib.request.Request(
        url, data=json.dumps(daten).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(anfrage, timeout=5) as antwort:
            antwort.read()
    except (OSError, urllib.error.URLError) as fehler:
        # Monitoring laeuft trotzdem weiter, das lokale Log ist der Fallback
        log.warning("Zentrale %s nicht erreichbar: %s", url, fehler)


def lade_status():
    """Merkt sich, wann zuletzt fuer welchen Wert eine Alarm-Mail ging (gegen Mail-Flut)."""
    try:
        return json.loads(STATUS_DATEI.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def speichere_status(status):
    try:
        STATUS_DATEI.write_text(json.dumps(status), encoding="utf-8")
    except OSError as fehler:
        log.error("Alarm-Status konnte nicht gespeichert werden: %s", fehler)


def pruefe(config, simuliert, nur=None):
    """Eine Pruefrunde. Gibt den schlimmsten Status zurueck."""
    host = socket.gethostname()
    limits = config["limits"]
    schlimmster = OK
    alarme = []          # Zeilen fuer die Alarm-Mail
    mail_fuer = []       # Namen der Werte, fuer die jetzt eine Alarm-Mail geht
    unterdrueckt = []    # Texte der Werte, deren Mail wegen Sperrzeit entfaellt
    entwarnungen = []    # Zeilen fuer die Entwarnungs-Mail
    ergebnisse = {}      # fuer die Zentrale

    # Sperrzeit: pro Wert hoechstens eine Mail, bis er wieder unter das Hardlimit faellt
    # oder die Sperrzeit abgelaufen ist. Simulationen (Vorfuehrung) ignorieren die Sperrzeit
    # und veraendern den gespeicherten Zustand nicht.
    minuten = config.getfloat("alarm", "sperrzeit_minuten", fallback=60)
    jetzt = time.time()
    status_alt = {} if simuliert else lade_status()
    status_neu = {}

    for name, wert in messe(simuliert, nur).items():
        if f"{name}_soft" not in limits:
            continue
        soft = limits.getfloat(f"{name}_soft")
        hard = limits.getfloat(f"{name}_hard")
        status = bewerte(wert, soft, hard)
        text = CHECKS[name][0]
        meldung = f"{host} {text}: {wert} [{STATUS_TEXT[status]}] (Soft {soft:g} / Hard {hard:g})"
        ergebnisse[name] = {"text": text, "wert": wert, "status": STATUS_TEXT[status],
                            "soft": soft, "hard": hard}

        if status == HARD:
            log.critical(meldung)
            letzte_mail = status_alt.get(name)
            if letzte_mail is None or jetzt - letzte_mail >= minuten * 60:
                alarme.append(f"  {text}: {wert} (Hardlimit {hard:g})")
                mail_fuer.append(name)
            else:
                status_neu[name] = letzte_mail
                unterdrueckt.append(text)
        else:
            if status == SOFT:
                log.warning(meldung)
            else:
                log.info(meldung)
            if name in status_alt:
                # Fuer diesen Wert ging vorher eine Alarm-Mail -> jetzt Entwarnung
                log.info("Entwarnung: %s wieder unter dem Hardlimit", text)
                entwarnungen.append(f"  {text}: {wert} (Hardlimit {hard:g}, jetzt {STATUS_TEXT[status]})")
        schlimmster = max(schlimmster, status)

    if alarme:
        zeilen = [f"Auf dem Client {host} wurde ein Hardlimit ueberschritten:", ""] + alarme
        if sende_mail(config, f"[LF8-Monitoring] HARDLIMIT auf {host}", zeilen, "Alarm"):
            for name in mail_fuer:
                status_neu[name] = jetzt
    if unterdrueckt:
        log.info("Keine neue Mail fuer %s (Sperrzeit %g min, Mail wurde schon gesendet)",
                 ", ".join(unterdrueckt), minuten)
    if entwarnungen:
        zeilen = [f"Auf dem Client {host} ist wieder alles unter dem Hardlimit:", ""] + entwarnungen
        sende_mail(config, f"[LF8-Monitoring] ENTWARNUNG auf {host}", zeilen, "Entwarnungs")
    if not simuliert:
        speichere_status(status_neu)

    sende_an_zentrale(config, {
        "zeit": datetime.now().isoformat(timespec="seconds"),
        "host": host,
        "gesamt": STATUS_TEXT[schlimmster],
        "simuliert": bool(simuliert),
        "werte": ergebnisse,
    })
    return schlimmster


def lies_simulation(eintraege):
    """Wandelt z. B. ['ram=97', 'cpu=50'] in {'ram': 97.0, 'cpu': 50.0} um."""
    ergebnis = {}
    for eintrag in eintraege:
        name, _, wert = eintrag.partition("=")
        if name not in CHECKS or name == "users" or not wert:
            sys.exit(f"Ungueltige Simulation: {eintrag} (Beispiel: ram=97)")
        ergebnis[name] = float(wert)
    return ergebnis


def setze_limits(config, eintraege):
    """Ueberschreibt Limits aus der INI per Kommandozeile, z. B. ['ram=70:90']."""
    for eintrag in eintraege:
        name, _, grenzen = eintrag.partition("=")
        soft, _, hard = grenzen.partition(":")
        try:
            soft, hard = float(soft), float(hard)
        except ValueError:
            sys.exit(f"Ungueltiges Limit '{eintrag}' (erwartet z. B. ram=70:90)")
        if name not in CHECKS or name == "users":
            sys.exit(f"Ungueltiges Limit '{eintrag}' (unbekannter Messwert)")
        try:
            pruefe_limits(soft, hard)
        except ValueError as fehler:
            sys.exit(f"Ungueltiges Limit '{eintrag}' ({fehler})")
        config["limits"][f"{name}_soft"] = str(soft)
        config["limits"][f"{name}_hard"] = str(hard)


def main():
    parser = argparse.ArgumentParser(
        description="Prueft Client-Werte gegen Soft-/Hardlimits.",
        epilog="Beispiele:\n"
               "  py monitor.py --intervall 60\n"
               "  py monitor.py --simuliere ram=97\n"
               "  py monitor.py --nur ram disk --limit ram=70:90",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", default=str(ORDNER / "monitor.ini"), help="Pfad zur INI-Datei")
    parser.add_argument("--simuliere", nargs="*", default=[], metavar="WERT=ZAHL",
                        help="Messwert vorgeben, z. B. ram=97 disk=90")
    parser.add_argument("--intervall", type=int, default=0,
                        help="alle N Sekunden wiederholen (0 = nur einmal)")
    parser.add_argument("--nur", nargs="+", choices=[n for n in CHECKS if n != "users"], metavar="WERT",
                        help="nur diese Messwerte pruefen, z. B. --nur ram disk")
    parser.add_argument("--limit", nargs="*", default=[], metavar="WERT=SOFT:HARD",
                        help="Limits fuer diesen Aufruf setzen, z. B. --limit ram=70:90 disk=80:90")
    args = parser.parse_args()

    config = lade_config(args.config)
    richte_log_ein(config)
    setze_limits(config, args.limit)
    simuliert = lies_simulation(args.simuliere)
    if simuliert:
        log.info("Simulation aktiv: %s", simuliert)

    if args.intervall <= 0:
        sys.exit(pruefe(config, simuliert, args.nur))

    try:
        while True:
            pruefe(config, simuliert, args.nur)
            time.sleep(args.intervall)
    except KeyboardInterrupt:
        log.info("Monitoring beendet")


if __name__ == "__main__":
    main()
