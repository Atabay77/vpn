#!/bin/sh
# Täze ÖŇDÄKI VPS — bir buýruk bilen hemme zat (root):
#   curl -fsSL https://raw.githubusercontent.com/Atabay77/vpn/claude/inceleme-aagn5q/tools/on_vps_kur.sh | sh
# 1) relay geçiriji (8090 → baza 23.95.197.251:8090)  2) iň täze APK /root/apk-a (SHA barlagy bilen)
# 3) APK paýlaýjy 8091 we 80 (/vpsip üçin)  4) barlag  5) çalt geçiriş (ýadro DNAT, on_nat.sh). Gaýtadan işletse bolýar (täzeleýär).
set -e
BASE=${BASE:-23.95.197.251:8090}
R=https://raw.githubusercontent.com/Atabay77/vpn/claude/inceleme-aagn5q
A=https://raw.githubusercontent.com/Atabay77/vpn/apk
[ "$(id -u)" = 0 ] || { echo "❌ root gerek: öňürti «sudo -i» ýazyň"; exit 1; }
command -v curl >/dev/null 2>&1 || { apt-get update -y -q && apt-get install -y -q curl; }

echo "━━ 1/5 Relay geçiriji → $BASE"
curl -fsSL $R/relay/kur.sh | UPSTREAM=$BASE sh

echo "━━ 2/5 Iň täze APK"
mkdir -p /root/apk
L=$(curl -fsSL $A/SHA256.txt | head -1); SUM=$(echo "$L" | awk '{print $1}'); F=$(echo "$L" | awk '{print $2}')
if ! echo "$SUM  /root/apk/$F" | sha256sum -c --status 2>/dev/null; then curl -fL -s -o /root/apk/$F $A/$F; fi
echo "$SUM  /root/apk/$F" | sha256sum -c

echo "━━ 3/5 APK paýlaýjy (8091 we 80)"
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
for P in 80 8090 8091; do
  (command -v ufw >/dev/null 2>&1 && ufw allow $P/tcp >/dev/null 2>&1) || true
  iptables -C INPUT -p tcp --dport $P -j ACCEPT 2>/dev/null || iptables -I INPUT -p tcp --dport $P -j ACCEPT 2>/dev/null || true
done

echo "━━ 4/5 Barlag"
sleep 3
IP=$(curl -fsS -4 -m 8 https://api.ipify.org 2>/dev/null || hostname -I | awk '{print $1}')
ok() { if eval "$2" >/dev/null 2>&1; then echo "✅ $1"; else echo "❌ $1"; fi; }
ok "relay → baza ($BASE)" "curl -fsS -m 10 http://127.0.0.1:8090/health"
ok "APK 8091 ($F)" "curl -fsSI -m 10 http://127.0.0.1:8091/$F | grep -qi 200"
ok "APK 80 ($F)" "curl -fsSI -m 10 http://127.0.0.1/$F | grep -qi 200"

echo "━━ 5/5 Çalt geçiriş (Python ýerine ýadro / iptables)"
if curl -fsS -m 10 http://127.0.0.1:8090/health >/dev/null 2>&1; then
  curl -fsSL $R/tools/on_nat.sh | sh || echo "⚠️ Çalt geçiriş goýulmady — Python geçiriji işleýär (haýal bolup biler)."
else
  echo "⚠️ Relay baza birikmedi — çalt geçiriş goýulmady."
fi
echo ""
echo "IP: $IP"
echo "1) Termux-da (VPN ÖÇÜK) barlaň:  curl -m 10 http://$IP:8090/health ; curl -sI -m 10 http://$IP/$F | head -1"
echo "2) Ikisi hem işlese, botda: 📡 Habar serweri → 🌐 Öňdäki VPS →  http://$IP:8090"
echo "3) APK salgysy:  /vpsip $IP"
