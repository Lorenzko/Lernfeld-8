# Ablauf des Monitorings (#28)

Eine Prüfrunde von `monitor.py`: messen → bewerten → loggen → bei Bedarf Mail → an die Zentrale melden. GitHub zeichnet die beiden Diagramme direkt aus dem Mermaid-Code.

## Aktivitätsdiagramm: eine Prüfrunde

```mermaid
flowchart TD
    Start([monitor.py startet]) --> Config[monitor.ini laden<br/>Limits aus --limit übernehmen]
    Config --> Messen[Messwerte lesen<br/>CPU, RAM, Platte, Prozesse, RAM je Prozess<br/>nur die aus --nur, falls angegeben]
    Messen --> Schleife[Nächsten Messwert nehmen]
    Schleife --> Bewerten{Wert ≥ Hardlimit?}
    Bewerten -- ja --> Hard[Log: CRITICAL]
    Hard --> Sperre{Letzte Alarm-Mail<br/>älter als Sperrzeit?}
    Sperre -- ja --> MailMerken[für Alarm-Mail vormerken]
    Sperre -- nein --> Unterdrueckt[Mail unterdrücken<br/>gegen Mail-Flut]
    Bewerten -- nein --> Soft{Wert ≥ Softlimit?}
    Soft -- ja --> Warn[Log: WARNING]
    Soft -- nein --> Ok[Log: INFO]
    Ok --> War{War vorher Alarm?}
    War -- ja --> Entwarnung[für Entwarnungs-Mail vormerken]
    MailMerken --> Weiter
    Unterdrueckt --> Weiter
    Warn --> Weiter
    War -- nein --> Weiter
    Entwarnung --> Weiter
    Weiter{Weitere Werte?} -- ja --> Schleife
    Weiter -- nein --> Mails[Alarm- bzw. Entwarnungs-Mail senden]
    Mails --> Zentrale[alle Werte als JSON an die Zentrale]
    Zentrale --> Ende([Exit-Code: 0 OK · 1 Softlimit · 2 Hardlimit])
```

## Sequenzdiagramm: Zusammenspiel der Komponenten

```mermaid
sequenceDiagram
    autonumber
    participant Plan as Aufgabenplanung / cron
    participant M as monitor.py
    participant C as client_check.py
    participant L as monitor.log
    participant S as SMTP (Mailpit)
    participant Z as Zentrale :8000
    participant V as gui/verlauf.py

    Plan->>M: start (jede Minute)
    M->>C: Messfunktionen aus CHECKS aufrufen
    C-->>M: Werte (psutil)
    loop für jeden Messwert
        M->>M: bewerte(wert, soft, hard)
        M->>L: INFO / WARNING / CRITICAL
    end
    alt Hardlimit und Sperrzeit abgelaufen
        M->>S: Alarm-Mail (SMTP)
    else Wert wieder normal
        M->>S: Entwarnungs-Mail
    end
    M->>Z: POST /api/werte (JSON)
    Z-->>M: 201 Created
    M-->>Plan: Exit-Code 0 / 1 / 2
    V->>L: alle 10 s lesen
    V->>V: Verlauf zeichnen
    Note over Z: Browser: GET / zeigt alle Clients farbig
```

## Werkzeuge rund um den Ablauf

| Komponente | Datei | Rolle im Ablauf |
|---|---|---|
| Messen | `client-monitoring/client_check.py` | liefert die Werte per psutil |
| Bewerten, Log, Mail | `client-monitoring/monitor.py` | zweistufige Prüfung (#20), Soft-/Hardlimit (#21, #22), Übergabe an Alarm/Mail (#23) |
| Grenzwerte | `client-monitoring/monitor.ini` | Soft-/Hardlimits je Messwert, Sperrzeit, SMTP, Zentrale |
| Sammelstelle | `client-monitoring/zentrale/zentrale.py` | speichert alle Meldungen, Übersicht im Browser |
| Grafik | `gui/verlauf.py` | Verlauf aus `monitor.log` (#30) |
| Automatische Prüfung | `.github/workflows/tests.yml` | testet alles bei jedem Push (#29) |
