# Legt die LF8-VMs an (falls noch nicht vorhanden) und richtet monitor.py darin ein.
# Aufruf:  powershell -ExecutionPolicy Bypass -File vms\setup-vms.ps1
$mp     = "C:\Program Files\Multipass\bin\multipass.exe"
$ordner = Split-Path $PSScriptRoot -Parent
$vms    = "lf8-vm1", "lf8-vm2", "lf8-vm3"

$vorhanden = (& $mp list --format csv | ConvertFrom-Csv).Name
foreach ($vm in $vms) {
    if ($vorhanden -notcontains $vm) {
        Write-Host "Lege $vm an ..."
        & $mp launch 24.04 --name $vm --cpus 1 --memory 1536M --disk 8G --cloud-init "$PSScriptRoot\cloud-init.yaml" --timeout 1200
    }
    Write-Host "Richte monitor.py in $vm ein ..."
    & $mp exec $vm -- cloud-init status --wait | Out-Null
    & $mp exec $vm -- mkdir -p /tmp/lf8
    foreach ($datei in "client_check.py", "monitor.py", "monitor.ini") {
        & $mp transfer "$ordner\$datei" "${vm}:/tmp/lf8/$datei"
    }
    & $mp transfer "$PSScriptRoot\setup-monitor.sh" "${vm}:/tmp/lf8/setup-monitor.sh"
    & $mp exec $vm -- sed -i 's/\r$//' /tmp/lf8/setup-monitor.sh   # Windows-Zeilenenden entfernen
    & $mp exec $vm -- sudo sh /tmp/lf8/setup-monitor.sh
}
& $mp list
