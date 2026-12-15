"""
client_check.py - Proof of Concept fuer LF8 Szenario B, Aufgabe #3
Liest die Messwerte eines Clients per CLI aus (Windows und Linux).

Aufruf:
    python client_check.py                 # alle Werte
    python client_check.py -c cpu          # nur CPU-Auslastung
    python client_check.py -c disk         # nur Plattenplatz
    python client_check.py -c procs --json # Prozessanzahl als JSON
    python client_check.py -h              # Hilfe

Voraussetzung: pip install psutil
"""
import argparse
import json
import os
import socket
from datetime import datetime

import psutil


def cpu_percent():
    """CPU-Auslastung in Prozent (gemessen ueber 1 Sekunde)."""
    return psutil.cpu_percent(interval=1)


def disk_percent():
    """Belegter Plattenplatz des Systemlaufwerks in Prozent."""
    pfad = os.environ.get("SystemDrive", "C:") + "\\" if os.name == "nt" else "/"
    return psutil.disk_usage(pfad).percent


def ram_percent():
    """Belegter Arbeitsspeicher in Prozent."""
    return psutil.virtual_memory().percent


def process_count():
    """Anzahl der laufenden Prozesse."""
    return len(psutil.pids())


def ram_top_process():
    """RAM-Anteil des groessten Prozesses in Prozent (Messwert 3)."""
    anteile = (p.info["memory_percent"] or 0 for p in psutil.process_iter(["memory_percent"]))
    return round(max(anteile, default=0), 1)


def logged_in_users():
    """Namen der angemeldeten Benutzer (ohne Doppelte)."""
    return sorted({u.name for u in psutil.users()})


CHECKS = {
    "cpu": ("CPU-Auslastung in %", cpu_percent),
    "disk": ("Plattenplatz belegt in %", disk_percent),
    "ram": ("Arbeitsspeicher belegt in %", ram_percent),
    "procs": ("Anzahl laufender Prozesse", process_count),
    "ramproc": ("Groesster RAM-Verbraucher in %", ram_top_process),
    "users": ("Angemeldete Benutzer", logged_in_users),
}


def main():
    parser = argparse.ArgumentParser(
        description="Liest Messwerte eines Clients aus (PoC fuer LF8 Szenario B)."
    )
    parser.add_argument(
        "-c", "--check", choices=list(CHECKS) + ["all"], default="all",
        help="welcher Wert gelesen wird (Standard: all)",
    )
    parser.add_argument("--json", action="store_true", help="Ausgabe als JSON")
    args = parser.parse_args()

    namen = list(CHECKS) if args.check == "all" else [args.check]
    werte = {name: CHECKS[name][1]() for name in namen}

    if args.json:
        print(json.dumps({
            "zeit": datetime.now().isoformat(timespec="seconds"),
            "host": socket.gethostname(),
            "werte": werte,
        }, ensure_ascii=False))
        return

    print(f"{datetime.now():%Y-%m-%d %H:%M} Host: {socket.gethostname()}")
    for name in namen:
        text, _ = CHECKS[name]
        wert = werte[name]
        if isinstance(wert, list):
            wert = ", ".join(wert) or "(keine)"
        print(f"  {text}: {wert}")


if __name__ == "__main__":
    main()
