#!/bin/sh
# Täze ÖŇDÄKI VPS — bir buýruk bilen (root):
#   curl -fsSL https://raw.githubusercontent.com/Atabay77/vpn/claude/inceleme-aagn5q/tools/on_vps_kur.sh | sh
# 13.12.2026 (eýesiniň islegi): öňdäki VPS DIŇE APK ýüklemek (saýt we programmanyň içinden «Hawa») üçin.
# Kodlar, Global chat, DM — hiç zat bu VPS-den geçmeýär (telefonlar göni baza / Google). Öňki geçiriji (8090) bar bolsa aýrylýar.
# 1) köne geçirijini aýyr  2) iň täze APK /root/apk-a (SHA barlagy bilen)  3) APK paýlaýjy 8091 we 80  4) barlag. Gaýtadan işletse bolýar.
set -e
R=https://raw.githubusercontent.com/Atabay77/vpn/claude/inceleme-aagn5q
A=https://raw.githubusercontent.com/Atabay77/vpn/apk
[ "$(id -u)" = 0 ] || { echo "❌ root gerek: öňürti «sudo -i» ýazyň"; exit 1; }
command -v curl >/dev/null 2>&1 || { apt-get update -y -q && apt-get install -y -q curl; }

echo "━━ 1/4 Köne habar geçirijini aýyrmak (8090)"
if [ -f /root/subbot.py ] || systemctl cat subbot >/dev/null 2>&1; then
  echo "❌ Bu BAZA VPS (bot şu ýerde) — öňdäki VPS däl. Bazada habar serweri galmaly: hiç zat üýtgedilmedi."; exit 1
fi
if [ -f /etc/systemd/system/tvfwd.service ] || [ -x /usr/local/sbin/tvfwd.sh ]; then
  [ -x /usr/local/sbin/tvfwd.sh ] && /usr/local/sbin/tvfwd.sh stop || true
  systemctl disable --now tvfwd >/dev/null 2>&1 || true
  rm -f /etc/systemd/system/tvfwd.service /usr/local/sbin/tvfwd.sh
  echo "   tvfwd (ýadro geçirişi) aýryldy"
fi
if systemctl cat tvrelay >/dev/null 2>&1; then
  systemctl disable --now tvrelay >/dev/null 2>&1 || true
  echo "   tvrelay (Python geçiriji) öçürildi"
fi
systemctl daemon-reload
echo "   8090: $(ss -ltn 'sport = :8090' 2>/dev/null | tail -n +2 | grep -q . && echo 'heniz açyk ⚠️' || echo 'ýapyk ✅')"

echo "━━ 2/4 Iň täze APK"
mkdir -p /root/apk
L=$(curl -fsSL $A/SHA256.txt | head -1); SUM=$(echo "$L" | awk '{print $1}'); F=$(echo "$L" | awk '{print $2}')
if ! echo "$SUM  /root/apk/$F" | sha256sum -c --status 2>/dev/null; then curl -fL -s -o /root/apk/$F $A/$F; fi
echo "$SUM  /root/apk/$F" | sha256sum -c

echo "━━ 3/4 APK paýlaýjy (8091 we 80)"
curl -fsSL $R/relay/apk_kur.sh | sh >/dev/null
BUSY=$(ss -ltnp 'sport = :80' 2>/dev/null | tail -n +2 | grep -v python || true)
if [ -n "$BUSY" ]; then
  echo "⚠️ 80 port başga programmada (nginx / apache / caddy?) — tvapk80 goýulmady:"; echo "$BUSY"
else
  cat > /etc/systemd/system/tvapk80.service <<'UNIT'
[Unit]
Description=Turkmen VPN APK paylayjy (80)
After=network.target

[Service]
ExecStart=/usr/bin/env python3 /opt/tvapk/apk_srv.py 80
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
UNIT
  systemctl daemon-reload; systemctl enable tvapk80 >/dev/null 2>&1; systemctl restart tvapk80
fi
for P in 80 8091; do
  (command -v ufw >/dev/null 2>&1 && ufw allow $P/tcp >/dev/null 2>&1) || true
  iptables -C INPUT -p tcp --dport $P -j ACCEPT 2>/dev/null || iptables -I INPUT -p tcp --dport $P -j ACCEPT 2>/dev/null || true
done

echo "━━ 4/4 Barlag"
sleep 3
IP=$(curl -fsS -4 -m 8 https://api.ipify.org 2>/dev/null || hostname -I | awk '{print $1}')
ok() { if eval "$2" >/dev/null 2>&1; then echo "✅ $1"; else echo "❌ $1"; fi; }
ok "APK 8091 ($F)" "curl -fsSI -m 10 http://127.0.0.1:8091/$F | grep -qi 200"
ok "APK 80 ($F)" "curl -fsSI -m 10 http://127.0.0.1/$F | grep -qi 200"
ok "Saýt 80 (/)" "curl -fsSI -m 10 http://127.0.0.1/ | grep -qi 200"
echo ""
echo "IP: $IP"
echo "1) Termux-da (VPN ÖÇÜK) barlaň:  curl -sI -m 10 http://$IP/$F | head -1"
echo "2) Botda APK salgysy:  /vpsip $IP"
