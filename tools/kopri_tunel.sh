#!/bin/sh
# 13.12.2026: VPN-siz köpri — baza (relay :8090) → srv.us tüneli. Bazada bir gezek: sh kopri_tunel.sh
# Hemişe işleýär (systemd), kesilse 10 sn-da täzeden birikýär, VPS gaýtadan açylanda hem özi başlaýar.
# Salgy SSH açara bagly — üýtgemeýär. Görmek: journalctl -u tmkopri -n 30 | grep -o 'https://[a-z0-9.-]*srv.us'
set -e
[ -f /root/.ssh/id_ed25519 ] || ssh-keygen -t ed25519 -N "" -f /root/.ssh/id_ed25519
cat > /etc/systemd/system/tmkopri.service <<'U'
[Unit]
Description=TM kopri tuneli (srv.us -> relay 8090)
After=network-online.target
Wants=network-online.target
[Service]
ExecStart=/bin/bash -c 'ssh -T -i /root/.ssh/id_ed25519 -o StrictHostKeyChecking=accept-new -o ServerAliveInterval=30 -o ServerAliveCountMax=3 -o ExitOnForwardFailure=yes srv.us -R 1:127.0.0.1:8090 < <(sleep infinity)'
Restart=always
LimitNOFILE=65536
RestartSec=10
[Install]
WantedBy=multi-user.target
U
systemctl daemon-reload
systemctl enable tmkopri
systemctl restart tmkopri   # işläp duran köne sazlama hem täzelensin
sleep 8
systemctl --no-pager -l status tmkopri | head -5
echo "--- salgy:"
journalctl -u tmkopri -n 30 --no-pager | grep -o 'https://[a-z0-9.-]*srv\.us' | tail -1
