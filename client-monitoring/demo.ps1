# demo.ps1 - Vorfuehrung LF8 Szenario B
#
#   .\demo.ps1 start                  # Docker-Container + VMs starten, Webseiten oeffnen
#   .\demo.ps1 status                 # Ueberblick: Container, VMs, letzte Log-Zeilen, Mails
#   .\demo.ps1 last lf8-vm3           # echte CPU-Last auf einer VM (120 s) -> Hardlimit + Mail
#   .\demo.ps1 alarm lf8-vm2          # simulierter Hardlimit-Alarm (RAM 97 %) -> Mail
#   .\demo.ps1 stopp                  # VMs und Container anhalten (Daten bleiben erhalten)
#
# Falls PowerShell das Skript blockiert:
#   powershell -ExecutionPolicy Bypass -File .\demo.ps1 status
param(
    [Parameter(Position = 0)][ValidateSet("start", "status", "last", "alarm", "stopp")] [string]$Aktion = "status",
    [Parameter(Position = 1)][string]$VM = "lf8-vm3",
    [int]$Sekunden = 120
)
$mp     = "C:\Program Files\Multipass\bin\multipass.exe"
$ordner = $PSScriptRoot
$vms    = "lf8-vm1", "lf8-vm2", "lf8-vm3"

function Show-Mails {
    try {
        $l = Invoke-RestMethod http://localhost:8025/api/v1/messages -TimeoutSec 5
        Write-Host "Mailpit: $($l.total) Mails (http://localhost:8025)"
        $l.messages | Select-Object -First 3 | ForEach-Object { Write-Host "  $($_.Created)  $($_.Subject)" }
    } catch { Write-Host "Mailpit nicht erreichbar - laeuft Docker?" -ForegroundColor Yellow }
}

switch ($Aktion) {
    "start" {
        Push-Location $ordner; docker compose up -d; Pop-Location
        & $mp start $vms
        & $mp list
        Start-Process "http://localhost:8080"   # Zabbix (Admin / zabbix)
        Start-Process "http://localhost:8025"   # Mailpit
        Start-Process "http://localhost:8000"   # Zentrale
    }
    "status" {
        Push-Location $ordner; docker compose ps --format "table {{.Name}}\t{{.State}}"; Pop-Location
        & $mp list
        foreach ($v in $vms) {
            Write-Host "--- $v ---" -ForegroundColor Cyan
            & $mp exec $v -- tail -n 4 /opt/lf8/monitor.log
        }
        try {
            Write-Host "Zentrale (http://localhost:8000):"
            foreach ($h in (Invoke-RestMethod http://localhost:8000/api/hosts -TimeoutSec 5)) {
                Write-Host ("  {0,-15} {1,-10} letzte Meldung vor {2} s" -f $h.host, $h.gesamt, $h.sekunden_her)
            }
        } catch { Write-Host "Zentrale nicht erreichbar - laeuft Docker?" -ForegroundColor Yellow }
        Show-Mails
    }
    "last" {
        Write-Host "Erzeuge $Sekunden s volle CPU-Last auf $VM ..." -ForegroundColor Cyan
        Write-Host "monitor.py (cron) meldet innerhalb einer Minute HARDLIMIT und schickt EINE Mail (Sperrzeit)."
        Write-Host "Nach dem Ende der Last kommt eine ENTWARNUNG-Mail. Die Zentrale (localhost:8000) zeigt den Client rot."
        Write-Host "Zabbix zeigt die Last sofort unter Monitoring -> Latest data / Graphs."
        # setsid + </dev/null: Last laeuft abgekoppelt weiter, der Befehl kommt sofort zurueck
        & $mp exec $VM -- sh -c "setsid stress-ng --cpu 1 --timeout ${Sekunden}s </dev/null >/dev/null 2>&1 &"
        Start-Sleep -Seconds 70
        & $mp exec $VM -- tail -n 5 /opt/lf8/monitor.log
        Show-Mails
    }
    "alarm" {
        & $mp exec $VM -- sudo python3 /opt/lf8/monitor.py --simuliere ram=97
        Show-Mails
    }
    "stopp" {
        & $mp stop $vms
        Push-Location $ordner; docker compose stop; Pop-Location
    }
}
