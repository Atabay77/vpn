#!/bin/sh
# 13.12.2026: ikinji VPN-siz köpri — localhost.run (hasapsyz, kartsyz). Bazada (23.95.197.251) root bolup bir gezek:
#   sh kopri_lhr.sh
# Salgysy (x.lhr.life) wagtal-wagtal üýtgeýär: hyzmat täze salgyny /var/lib/tvrelay/kopri_lhr.url-a ýazýar,
# bot ony her minut okaýar we barlaýar (/kopri). Esasy köpri (srv.us, tmkopri) Türkmenistanda bloklansa
# telefon (täze wersiýa) özi barlap şuňa geçýär. Aýyrmak: systemctl disable --now tmkopri-lhr
set -e
[ -f /root/.ssh/id_ed25519 ] || ssh-keygen -t ed25519 -N "" -f /root/.ssh/id_ed25519 -q
mkdir -p /var/lib/tvrelay
cat > /usr/local/bin/tmkopri-lhr <<'EOF'
#!/bin/bash
F=/var/lib/tvrelay/kopri_lhr.url   # köne salgy täzesi gelýänçä galýar (bot SID bilen barlaýar, öleni 3 minutda çykarýar)
ssh -T -i /root/.ssh/id_ed25519 -o StrictHostKeyChecking=accept-new -o ServerAliveInterval=30 -o ServerAliveCountMax=3 \
    -o ExitOnForwardFailure=yes -R 80:127.0.0.1:8090 localhost.run < <(sleep infinity) 2>&1 |
while IFS= read -r l; do
  echo "$l"
  u=$(printf '%s' "$l" | grep -o 'https://[a-z0-9.-]*\.lhr\.life' | head -1)
  [ -n "$u" ] && echo "$u" > "$F"
done
EOF
chmod +x /usr/local/bin/tmkopri-lhr
cat > /etc/systemd/system/tmkopri-lhr.service <<'EOF'
[Unit]
Description=VPN-siz köpri 2 (localhost.run -> relay :8090)
After=network-online.target
Wants=network-online.target

[Service]
ExecStart=/usr/local/bin/tmkopri-lhr
Restart=always
LimitNOFILE=65536
RestartSec=15

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable tmkopri-lhr
systemctl restart tmkopri-lhr
sleep 20
echo "== salgy:"; cat /var/lib/tvrelay/kopri_lhr.url
U=$(cat /var/lib/tvrelay/kopri_lhr.url)
[ -n "$U" ] && { echo "== barlag:"; curl -s -m 15 "$U/health"; echo; }
systemctl is-active tmkopri-lhr
