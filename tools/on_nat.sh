#!/bin/sh
# ÖŇDÄKI VPS: Python geçirijiniň (tvrelay UPSTREAM) ýerine Linux ýadrosynyň özi geçirýär (iptables DNAT).
# Näme üçin: Python geçiriji her birikmä 2 sapak açýar — 1 ýadroly VPS-de CPU 98%, Recv-Q 498, /health 12 sn
# (telefon → relay 10–20 sn). Ýadro geçirişi CPU-syz, müňlerçe birikmäni çekýär; baza üçin hiç zat üýtgemeýär
# (baza öňküsi ýaly öňdäki VPS-iň IP-sini görýär). APK gerek däl.
#   Goýmak (root):  curl -fsSL https://raw.githubusercontent.com/Atabay77/vpn/claude/inceleme-aagn5q/tools/on_nat.sh | sh
#   Yzyna (köne Python geçirijä):  curl -fsSL .../tools/on_nat.sh | sh -s geri
set -e
[ "$(id -u)" = 0 ] || { echo "❌ root gerek: öňürti «sudo -i» ýazyň"; exit 1; }
PORT=8090
U=/etc/systemd/system/tvfwd.service
S=/usr/local/sbin/tvfwd.sh

if [ "$1" = geri ]; then
  [ -x $S ] && $S stop || true
  systemctl disable --now tvfwd >/dev/null 2>&1 || true
  rm -f $U $S; systemctl daemon-reload
  systemctl enable --now tvrelay
  echo "↩️ Köne Python geçiriji (tvrelay) yzyna goýuldy."; exit 0
fi

# baza salgysy: öňdäki tvrelay-yň UPSTREAM-y (ýa-da BASE=IP:PORT)
BASE=${BASE:-$(systemctl show -p Environment tvrelay 2>/dev/null | tr ' ' '\n' | sed -n 's/^UPSTREAM=//p')}
BASE=$(echo "$BASE" | sed 's#^http://##; s#/$##')
[ -n "$BASE" ] || { echo "❌ Bu VPS öňdäki VPS däl (tvrelay-da UPSTREAM ýok) — baza VPS-de işletmäň!"; exit 1; }
BH=${BASE%:*}; BP=${BASE##*:}; [ "$BP" = "$BASE" ] && BP=8090
echo "$BH" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$' || { echo "❌ Baza IP däl: $BH"; exit 1; }
command -v iptables >/dev/null 2>&1 || { apt-get update -y -q && apt-get install -y -q iptables; }
curl -fsS -m 10 -o /dev/null http://$BH:$BP/health || { echo "❌ Baza ($BH:$BP) jogap bermeýär — hiç zat üýtgedilmedi."; exit 1; }

cat > $S <<EOF
#!/bin/sh
# tvfwd: $PORT → $BH:$BP (ýadro DNAT). «stop» — düzgünleri aýyrýar.
A=-A; I=-I; [ "\$1" = stop ] && { A=-D; I=-D; }
r() { t=\$1; shift; c=\$1; shift
  if [ "\$c" = -D ]; then while iptables -t \$t -C "\$@" 2>/dev/null; do iptables -t \$t -D "\$@"; done
  else iptables -t \$t -C "\$@" 2>/dev/null || iptables -t \$t \$c "\$@"; fi; }
[ "\$1" = stop ] || sysctl -qw net.ipv4.ip_forward=1
r nat \$A PREROUTING -p tcp --dport $PORT -j DNAT --to-destination $BH:$BP
r nat \$A POSTROUTING -p tcp -d $BH --dport $BP -j MASQUERADE
r filter \$I FORWARD -p tcp -d $BH --dport $BP -j ACCEPT
r filter \$I FORWARD -p tcp -s $BH --sport $BP -j ACCEPT
EOF
chmod 755 $S
cat > $U <<EOF
[Unit]
Description=Turkmen VPN on VPS: $PORT -> $BH:$BP (iptables)
After=network-online.target
Conflicts=tvrelay.service

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=$S
ExecStop=$S stop

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl disable --now tvrelay >/dev/null 2>&1 || true
systemctl enable --now tvfwd >/dev/null 2>&1
sysctl -qw net.netfilter.nf_conntrack_max=262144 2>/dev/null || true
sleep 1
echo "✅ Öňdäki VPS indi ýadro bilen geçirýär: :$PORT → $BH:$BP"
echo "   Python geçiriji (tvrelay) öçürildi. Yzyna: ... on_nat.sh | sh -s geri"
iptables -t nat -L PREROUTING -n | grep -q "$BH:$BP" && echo "   düzgün: bar" || echo "   ⚠️ düzgün görünmeýär"
echo "   conntrack: $(cat /proc/sys/net/netfilter/nf_conntrack_count 2>/dev/null || echo '?')"
echo "Barlag: Termux-da (VPN öçük) şu VPS-iň /health-i ~0.1 sn bolmaly."
