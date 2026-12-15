"""
ram_prozesse.py - Messwert 3: welche Prozesse belegen wie viel Arbeitsspeicher?

Aufruf:
    py skripte/ram_prozesse.py          # die 10 groessten RAM-Verbraucher
    py skripte/ram_prozesse.py --top 5  # nur die 5 groessten

Voraussetzung: pip install psutil
"""
import argparse
import socket
from datetime import datetime

import psutil


def ram_je_prozess(anzahl=10):
    """Gibt die Prozesse mit dem groessten RAM-Anteil zurueck: Liste aus (Name, PID, Prozent, MB)."""
    liste = []
    for prozess in psutil.process_iter(["name", "pid", "memory_percent", "memory_info"]):
        info = prozess.info
        if info["memory_percent"] is None or info["memory_info"] is None:
            continue  # kein Zugriff (z. B. Systemprozess ohne Rechte)
        mb = info["memory_info"].rss / 1024**2
        liste.append((info["name"] or "(unbekannt)", info["pid"], info["memory_percent"], mb))
    liste.sort(key=lambda eintrag: eintrag[2], reverse=True)
    return liste[:anzahl]


def main():
    parser = argparse.ArgumentParser(description="Zeigt, welche Prozesse wie viel RAM belegen (Messwert 3).")
    parser.add_argument("--top", type=int, default=10, help="wie viele Prozesse angezeigt werden")
    args = parser.parse_args()

    ram = psutil.virtual_memory()
    zeit = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{zeit}] Host: {socket.gethostname()}")
    print(f"RAM gesamt: {ram.total / 1024**3:.1f} GB, belegt: {ram.percent} %\n")
    print(f"Top {args.top} Prozesse nach RAM-Anteil:")
    print(f"  {'RAM %':>6}  {'MB':>8}  {'PID':>7}  Name")
    for name, pid, prozent, mb in ram_je_prozess(args.top):
        print(f"  {prozent:6.1f}  {mb:8.0f}  {pid:7}  {name}")


if __name__ == "__main__":
    main()
