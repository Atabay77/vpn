#!/bin/bash
# Kendi VPS'ine Hysteria2 kurar (kullanıcının kendi komutu, 25.12.2026) ve bota atılacak linki yazar.
# VPS'te root ile: bash <(curl -fsSL https://raw.githubusercontent.com/Atabay77/vpn/claude/inceleme-aagn5q/tools/hysteria_kur.sh)
set -e
SNI="www.google.com"
[ "$(id -u)" = 0 ] || { echo "root ile calistir: sudo -i"; exit 1; }

while :; do
  PORT=$(shuf -i 20000-60000 -n1)
  ss -lnu | grep -q ":$PORT " || break
done
if [ -f /etc/hysteria/config.yaml ]; then
  OLD=$(grep -oP "listen: :\K[0-9]+" /etc/hysteria/config.yaml || true)
  echo "Mevcut port: $OLD"
  read -rp "1 = eski portu kullan, 2 = yeni port ($PORT) [2]: " KEEP || true
  [ "$KEEP" = "1" ] && [ -n "$OLD" ] && PORT=$OLD
fi
echo ">> Kullanilacak port: $PORT"

command -v hysteria >/dev/null || bash <(curl -fsSL https://get.hy2.sh/)

PASS=$(openssl rand -base64 24 | tr -d "=+/" | cut -c1-32)
IP=$(curl -4fsS https://api.ipify.org)

mkdir -p /etc/hysteria
rm -f /etc/hysteria/key.pem /etc/hysteria/cert.pem
openssl req -x509 -nodes -newkey ec:<(openssl ecparam -name prime256v1) \
  -keyout /etc/hysteria/key.pem -out /etc/hysteria/cert.pem \
  -subj "/CN=$SNI" -addext "subjectAltName=DNS:$SNI" -days 3650 2>/dev/null
chown hysteria:hysteria /etc/hysteria/key.pem /etc/hysteria/cert.pem

cat > /etc/hysteria/config.yaml <<YML
listen: :$PORT

tls:
  cert: /etc/hysteria/cert.pem
  key: /etc/hysteria/key.pem

auth:
  type: password
  password: $PASS

masquerade:
  type: proxy
  proxy:
    url: https://$SNI
    rewriteHost: true
YML

iptables -I INPUT -p udp --dport "$PORT" -j ACCEPT 2>/dev/null || true
DEBIAN_FRONTEND=noninteractive apt-get install -y iptables-persistent >/dev/null 2>&1 || true
netfilter-persistent save >/dev/null 2>&1 || true

systemctl enable hysteria-server >/dev/null 2>&1 || true
systemctl restart hysteria-server; sleep 3
systemctl is-active hysteria-server || journalctl -u hysteria-server -n 20 --no-pager
ss -lnup | grep ":$PORT" || echo "!! $PORT portu acilmadi"

PIN=$(openssl x509 -in /etc/hysteria/cert.pem -noout -fingerprint -sha256 | cut -d= -f2 | tr -d ":")
echo
echo "=========== TAYYAR ==========="
echo "Bota at (/hysteria → Link ekle) ve Happ:"
echo "hysteria2://$PASS@$IP:$PORT?security=tls&sni=$SNI&pinSHA256=$PIN#MyHY2"
echo
echo "NPV (insecure — bota atma):"
echo "hysteria2://$PASS@$IP:$PORT?insecure=1&sni=$SNI#MyHY2"
echo "=============================="
