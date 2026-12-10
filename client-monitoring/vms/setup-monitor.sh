#!/bin/sh
# Richtet monitor.py in einer LF8-VM ein (wird von setup-vms.ps1 aufgerufen).
# Erwartet client_check.py, monitor.py und monitor.ini in /tmp/lf8.
set -e

# Zeitabgleich: Ohne NTP geht die Uhr der VM nach, wenn der Laptop im Standby war.
# makestep 1 -1 = grosse Abweichungen immer sofort korrigieren (nicht nur beim Start).
if [ ! -f /etc/chrony/conf.d/lf8.conf ]; then
    mkdir -p /etc/chrony/conf.d
    echo "makestep 1 -1" > /etc/chrony/conf.d/lf8.conf
fi
if ! command -v chronyc >/dev/null; then
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq chrony >/dev/null
fi
chronyc -a 'burst 4/4' >/dev/null 2>&1 || true
sleep 12
chronyc -a makestep >/dev/null 2>&1 || true

mkdir -p /opt/lf8
cp /tmp/lf8/client_check.py /tmp/lf8/monitor.py /tmp/lf8/monitor.ini /opt/lf8/

# Skript, das die IP des Windows-Hosts (= Standard-Gateway) ermittelt und eintraegt.
# Laeuft jetzt und bei jedem Start der VM, falls sich das Netz aendert.
cat > /opt/lf8/host-ip-aktualisieren.sh <<'EOF'
#!/bin/sh
GW=$(ip route | awk '/default/ {print $3; exit}')
[ -z "$GW" ] && exit 1
echo "$GW" > /etc/lf8-host-ip
sed -i "s/^host .*/host       = $GW/" /opt/lf8/monitor.ini
sed -i "s#^url .*#url   = http://$GW:8000/api/werte#" /opt/lf8/monitor.ini
if ! grep -q "^ServerActive=$GW:10051$" /etc/zabbix/zabbix_agentd.conf; then
    sed -i "s/^ServerActive=.*/ServerActive=$GW:10051/" /etc/zabbix/zabbix_agentd.conf
    systemctl restart zabbix-agent
fi
EOF
chmod 755 /opt/lf8/host-ip-aktualisieren.sh
/opt/lf8/host-ip-aktualisieren.sh

# cron: Host-IP beim Start pruefen, monitor.py jede Minute
cat > /etc/cron.d/lf8-monitor <<'EOF'
@reboot root sleep 20 && /opt/lf8/host-ip-aktualisieren.sh
* * * * * root cd /opt/lf8 && /usr/bin/python3 monitor.py >/dev/null 2>&1
*/5 * * * * root chronyc -a 'burst 4/4' >/dev/null 2>&1; sleep 15; chronyc -a makestep >/dev/null 2>&1
EOF
chmod 644 /etc/cron.d/lf8-monitor

echo "monitor.py eingerichtet, Host-IP: $(cat /etc/lf8-host-ip)"
