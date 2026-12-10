"""
prozess_anzahl.py - ermittelt die Anzahl der laufenden Prozesse und gibt sie aus.

Aufruf:
    py prozess_anzahl.py          # Anzahl + die 5 Programme mit den meisten Prozessen
    py prozess_anzahl.py --top 10 # die 10 haeufigsten Programme anzeigen

Voraussetzung: pip install psutil
"""
import argparse
import socket
from collections import Counter
from datetime import datetime

import psutil


def anzahl_prozesse():
    """Gibt zurueck, wie viele Prozesse gerade laufen."""
    return len(psutil.pids())


def haeufigste_programme(anzahl=5):
    """Zaehlt, wie oft jeder Programmname vorkommt, und gibt die haeufigsten zurueck."""
    namen = Counter()
    for prozess in psutil.process_iter(["name"]):
        name = prozess.info["name"] or "(unbekannt)"
        namen[name] += 1
    return namen.most_common(anzahl)


def main():
    parser = argparse.ArgumentParser(description="Zeigt die Anzahl laufender Prozesse an.")
    parser.add_argument("--top", type=int, default=5, help="wie viele Programme gelistet werden")
    args = parser.parse_args()

    zeit = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{zeit}] Host: {socket.gethostname()}")
    print(f"Laufende Prozesse: {anzahl_prozesse()}")

    if args.top > 0:
        print(f"\nTop {args.top} Programme nach Anzahl der Prozesse:")
        for name, menge in haeufigste_programme(args.top):
            print(f"  {menge:>4} x {name}")


if __name__ == "__main__":
    main()
