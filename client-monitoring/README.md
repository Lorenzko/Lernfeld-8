# LF8 Szenario B – Monitoring-Anwendung

Unsere Monitoring-Anwendung überwacht Clients und schlägt Alarm, wenn ein Soft- oder Hardlimit überschritten wird.
Die Messwerte kommen von **psutil**. Jeder Alarm landet in einer **Log-Datei**, bei einem Hardlimit geht zusätzlich eine **E-Mail per SMTP** raus, und sobald es vorbei ist, eine **Entwarnung**.
Alle Clients schicken ihre Werte außerdem an eine **Zentrale**, die den Stand aller Clients an einer Stelle zeigt.
**Zabbix** läuft als optionale Ergänzung (Could-have) und zeigt alle Clients in einer zweiten Weboberfläche.

Stand: 10.12.2026, alles lokal auf einem Windows-11-Laptop getestet.

## Aufbau

```
 Windows-Laptop (Host)
 ├── monitor.py  (Aufgabenplanung, jede Minute)  ──► monitor.log
 │
 ├── Docker Desktop
 │   ├── zabbix-server      :10051   ◄── Agents melden ihre Werte
 │   ├── zabbix-web         :8080    Weboberfläche
 │   ├── postgres-server             Datenbank für Zabbix
 │   ├── lf8-client-1                simulierter Client (Zabbix-Agent)
 │   ├── mailpit            :1025    Test-Mailserver (SMTP)
 │   │                      :8025    Postfach im Browser
 │   └── zentrale           :8000    sammelt die Werte aller Clients (SQLite), Übersicht im Browser
 │
 └── Hyper-V / Multipass (Netz 10.97.0.0/24, Host = 10.97.0.1)
     ├── lf8-vm1  Ubuntu 24.04: Zabbix-Agent 7.0 + monitor.py (cron, jede Minute)
     ├── lf8-vm2  Ubuntu 24.04: Zabbix-Agent 7.0 + monitor.py (cron, jede Minute)
     └── lf8-vm3  Ubuntu 24.04: Zabbix-Agent 7.0 + monitor.py (cron, jede Minute)

 monitor.py jede Runde       ──HTTP (JSON)──► zentrale (localhost:8000 bzw. 10.97.0.1:8000)
 monitor.py bei Hardlimit    ──SMTP──►        mailpit  (localhost:1025 bzw. 10.97.0.1:1025)
```

## Alarmlogik

| Situation | Log-Eintrag | E-Mail | Exit-Code |
|---|---|---|---|
| alle Werte unter dem Softlimit | INFO | – | 0 |
| Softlimit überschritten | WARNING | – | 1 |
| Hardlimit überschritten | CRITICAL | Alarm-Mail „HARDLIMIT auf …“ | 2 |
| Wert fällt wieder unter das Hardlimit | INFO „Entwarnung“ | Entwarnungs-Mail „ENTWARNUNG auf …“ | 0 oder 1 |

**Sperrzeit gegen Mail-Flut:** Für jeden Wert geht nur **eine** Mail raus, solange er über dem Hardlimit bleibt.
Eine weitere Mail kommt erst, wenn die Sperrzeit abgelaufen ist (Standard: 60 Minuten).
Fällt der Wert wieder unter das Hardlimit, kommt die Entwarnungs-Mail, und beim nächsten Hardlimit kommt sofort wieder eine Alarm-Mail.
Welcher Wert gerade gesperrt ist, merkt sich monitor.py in `alarm_status.json`.
Simulierte Alarme (`--simuliere`) für die Vorführung ignorieren die Sperrzeit.

**Zentrale:** Jede Prüfrunde schickt monitor.py alle Werte samt Status als JSON per HTTP an die Zentrale (`zentrale/zentrale.py`).
Die Zentrale speichert sie 7 Tage lang in einer SQLite-Datenbank und zeigt unter http://localhost:8000 den letzten Stand aller Clients
(grün/gelb/rot, grau = seit 3 Minuten keine Meldung) und die letzten Warnungen und Alarme.
Ist die Zentrale nicht erreichbar, läuft das Monitoring weiter. Das lokale Log bleibt als Rückfallebene, und im Log steht eine Warnung.
JSON-Schnittstelle: `GET /api/hosts` (letzter Stand) und `GET /api/verlauf?host=lf8-vm1` (Verlauf eines Clients).

Die Limits und die Sperrzeit stehen in `monitor.ini` und können ohne Code-Änderung angepasst werden:

| Wert | Softlimit | Hardlimit |
|---|---|---|
| CPU-Auslastung | 80 % | 95 % |
| Arbeitsspeicher belegt | 80 % | 95 % |
| Plattenplatz belegt | 85 % | 95 % |
| Laufende Prozesse | 400 | 600 |

Die Limits sind Vorschläge und sollten im Team abgestimmt werden. Sperrzeit: `sperrzeit_minuten = 60` im Abschnitt `[alarm]`.

## Adressen und Zugänge (nur Testumgebung)

| Was | Adresse | Login |
|---|---|---|
| Zabbix-Weboberfläche | http://localhost:8080 | `Admin` (großes A) / `zabbix` |
| Mailpit-Postfach | http://localhost:8025 | keiner |
| Zentrale (eigene Übersicht) | http://localhost:8000 | keiner |

## Bedienung

Alle Befehle laufen in PowerShell im Ordner `client-monitoring`.

| Zweck | Befehl |
|---|---|
| Alles starten und Webseiten öffnen | `powershell -ExecutionPolicy Bypass -File .\demo.ps1 start` |
| Überblick (Container, VMs, Logs, Zentrale, Mails) | `powershell -ExecutionPolicy Bypass -File .\demo.ps1 status` |
| Echte CPU-Last auf einer VM | `powershell -ExecutionPolicy Bypass -File .\demo.ps1 last lf8-vm3` |
| Simulierter Alarm (RAM 97 %) | `powershell -ExecutionPolicy Bypass -File .\demo.ps1 alarm lf8-vm2` |
| Alles anhalten (Daten bleiben) | `powershell -ExecutionPolicy Bypass -File .\demo.ps1 stopp` |
| monitor.py einmal von Hand | `py monitor.py` |
| Alarm auf dem Laptop simulieren | `py monitor.py --simuliere ram=97` |

Voraussetzung: Docker Desktop ist geöffnet und zeigt „Engine running“.

## Ablauf für die Vorführung (ca. 10 Minuten)

1. Vorher `demo.ps1 start` ausführen. Danach sind Zentrale, Zabbix und Mailpit im Browser offen.
2. **Zentrale zeigen** (http://localhost:8000): Das ist unsere eigene Übersicht. Alle 4 Clients (Laptop + 3 VMs) sind grün, darunter stehen die letzten Alarme.
3. **Zabbix zeigen:** Monitoring → Hosts. Dort stehen 4 Clients mit grünem ZBX: `lf8-client-1`, `lf8-vm1`, `lf8-vm2` und `lf8-vm3`.
   Die VMs haben sich per **Autoregistrierung** selbst angemeldet (Aktion „LF8 Autoregistrierung“, Gruppe „LF8 VMs“).
4. **Messwerte zeigen:** Monitoring → Latest data, Host `lf8-vm3`, z. B. „CPU utilization“ als Graph.
5. **Eigene Anwendung zeigen:** `client_check.py`, `monitor.py` und `zentrale/zentrale.py` kurz erklären, dann `monitor.ini` mit den Limits.
6. **Live-Alarm:** `demo.ps1 last lf8-vm3` ausführen.
   - Nach höchstens einer Minute steht im Log der VM: `CRITICAL ... CPU-Auslastung in %: 100.0 [HARDLIMIT]`.
   - In der Zentrale wird `lf8-vm3` rot (nach dem automatischen Neuladen, spätestens nach 30 s).
   - In Mailpit kommt die Mail „[LF8-Monitoring] HARDLIMIT auf lf8-vm3“ an, und zwar nur eine, obwohl die Last weiterläuft (Sperrzeit).
   - In Zabbix springt der CPU-Graph auf 100 %.
   - Nach dem Ende der Last (2 Minuten) wird die VM wieder grün, und die Mail „ENTWARNUNG auf lf8-vm3“ kommt.
   - Weil die VMs auf dem Laptop laufen, kann auch der Laptop selbst kurz ein CPU-Hardlimit melden. Das ist kein Fehler, sondern echte Last.
7. **Softlimit zeigen:** `py monitor.py --simuliere ram=85` führt zu einer Warnung im Log, aber zu keiner Mail.

## Dateien

| Datei | Inhalt |
|---|---|
| `client_check.py` | Liest CPU, RAM, Plattenplatz, Prozesse und Benutzer mit psutil aus (auch als JSON) |
| `monitor.py` | Alarmlogik: Werte gegen Limits prüfen, Log schreiben, Alarm- und Entwarnungs-Mail senden, Werte an die Zentrale schicken |
| `monitor.ini` | Limits, Sperrzeit, Zentrale, Log-Datei, SMTP-Einstellungen |
| `zentrale/zentrale.py` | Zentrale: nimmt die Werte aller Clients per HTTP an, speichert sie (SQLite) und zeigt sie im Browser |
| `monitor.log` | Log des Laptops (wird automatisch angelegt) |
| `alarm_status.json` | Merkt sich, für welchen Wert schon eine Mail ging (wird automatisch angelegt) |
| `docker-compose.yml` | Zabbix 7.0, PostgreSQL 16, simulierter Client, Mailpit, Zentrale |
| `demo.ps1` | Start, Status, Vorführung, Stopp |
| `vms/cloud-init.yaml` | Automatische Einrichtung der VMs (Zabbix-Agent, psutil, stress-ng, chrony) |
| `vms/setup-vms.ps1` | Legt die 3 VMs an und verteilt monitor.py darauf. Nach jeder Änderung an monitor.py oder monitor.ini erneut ausführen |
| `vms/setup-monitor.sh` | Wird in der VM ausgeführt: kopiert monitor.py nach `/opt/lf8`, trägt die Host-IP ein, richtet cron und den Zeitabgleich ein |
| `doku/Auswertung Aufgabe 3 Client-Monitoring.pdf` | Auswertung der Scrum-Aufgabe #3 |
| `doku/Befehle Praesentation.pdf` | Befehle für die Vorführung in der richtigen Reihenfolge |
| `doku/Offene Fragen ans Team.pdf` | Offene Entscheidungen mit Vorschlägen |

## Automatische Ausführung

- **Laptop:** Aufgabe „LF8 Monitoring“ in der Windows-Aufgabenplanung, jede Minute, ohne Fenster (`pyw.exe`).
  - Pausieren: `Disable-ScheduledTask -TaskName "LF8 Monitoring"`
  - Fortsetzen: `Enable-ScheduledTask -TaskName "LF8 Monitoring"`
- **VMs:** cron-Datei `/etc/cron.d/lf8-monitor`, jede Minute als root. Das Log liegt unter `/opt/lf8/monitor.log`.
  Dieselbe Datei gleicht alle 5 Minuten die Uhr ab (chrony) und trägt beim Start die IP des Laptops neu ein.

## Bekannte Grenzen und Verbesserungsideen

- **Zentrale ohne Anmeldung:** Jeder im Netz kann Werte an die Zentrale schicken und die Übersicht sehen. Für den echten Betrieb bräuchte sie HTTPS und einen Schlüssel pro Client.
- **Alarmlogik auf den Clients:** Jeder Client entscheidet selbst über Alarme. Die Zentrale merkt aber, wenn ein Client verstummt (grau). Eine Mail dafür wäre eine mögliche Erweiterung.
- **Automatische Updates:** Ubuntu installiert in den VMs selbstständig Sicherheitsupdates. Das kann kurz ein echtes CPU-Hardlimit auslösen, das ist so gewollt.
- **Testmailserver:** Mailpit stellt nichts zu. Für den echten Betrieb trägt man in `monitor.ini` den echten Mailserver ein. Das Passwort kommt nur in die Umgebungsvariable `LF8_SMTP_PASSWORT`, nie in die Datei.
- **Zabbix-Agent auf Ubuntu 24.04:** Ubuntu liefert den Agent nicht mehr mit. Er kommt deshalb aus der offiziellen Zabbix-7.0-Paketquelle (repo.zabbix.com).

## Fehlerbehebung

| Problem | Lösung |
|---|---|
| Docker Desktop „unable to start“ | `wsl --update` ausführen, dann Docker Desktop neu starten |
| Zabbix-Login „account is temporarily blocked“ | Benutzername mit großem A schreiben: `Admin` |
| Mail kommt nicht an, im Log steht „Verbindung verweigert“ | Docker läuft nicht, also Docker Desktop öffnen |
| Zentrale zeigt einen Client grau | Der Client meldet sich nicht mehr, also VM bzw. Aufgabe prüfen (`demo.ps1 status`) |
| Zentrale zeigt „Uhr des Clients weicht ab“ | Passiert nach Standby des Laptops. chrony korrigiert die Uhr innerhalb von 5 Minuten |
| VMs fehlen nach einem Neustart | `demo.ps1 start` ausführen (startet Container und VMs) |
| VMs ganz entfernen | `multipass delete --purge lf8-vm1 lf8-vm2 lf8-vm3` |
