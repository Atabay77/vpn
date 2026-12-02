#!/bin/sh
# Türkmenistanda haýsy VPS merkezine (data-center) VPN-siz ýetip bolýar — Termux, VPN ÖÇÜK.
# Her merkezde firmanyň öz synag serweri bar; 3 gezek TCP birikme wagty ölçülýär (iň gowusy), TLS hem barlanýar.
# Netije: ~/vps_netije.txt (iň çaltdan haýala). «ÝOK» — ýapyk / bloklanan.
OUT=~/vps_netije.txt
cat > ~/.vps_list <<'L'
HAZIRKI-ON-VPS(Yandex) http://81.26.177.63:8090/health
HAZIRKI-ANA-VPS(ABS) http://23.95.197.251:8090/health
Yandex-Cloud-Moskwa storage.yandexcloud.net
Selectel-Russiya speedtest.selectel.ru
RegRu-Russiya speedtest.reg.ru
PS.kz-Gazagystan speedtest.ps.kz
PS.kz-Gazagystan-2 lg.ps.kz
Hetzner-Helsinki hel1-speed.hetzner.com
Hetzner-Falkenstein fsn1-speed.hetzner.com
Hetzner-Nurnberg nbg1-speed.hetzner.com
OVH-Fransiya proof.ovh.net
OVH-Gravelines gra.proof.ovh.net
Vultr-Frankfurt fra-de-ping.vultr.com
Vultr-Amsterdam ams-nl-ping.vultr.com
Vultr-TelAviv tlv-il-ping.vultr.com
Vultr-Stockholm sto-se-ping.vultr.com
Vultr-Madrid mad-es-ping.vultr.com
Vultr-Mumbai bom-in-ping.vultr.com
Vultr-Delhi del-in-ping.vultr.com
Vultr-Bangalore blr-in-ping.vultr.com
Vultr-Singapur sgp-ping.vultr.com
Vultr-Seul sel-kor-ping.vultr.com
Linode-Frankfurt speedtest.frankfurt.linode.com
Linode-London speedtest.london.linode.com
Linode-Stockholm speedtest.stockholm.linode.com
Linode-Mumbai speedtest.mumbai1.linode.com
AWS-Frankfurt ec2.eu-central-1.amazonaws.com
AWS-Surih ec2.eu-central-2.amazonaws.com
AWS-Milan ec2.eu-south-1.amazonaws.com
AWS-Stockholm ec2.eu-north-1.amazonaws.com
AWS-BAE(Dubai) ec2.me-central-1.amazonaws.com
AWS-Bahreyn ec2.me-south-1.amazonaws.com
AWS-Israil ec2.il-central-1.amazonaws.com
AWS-Mumbai ec2.ap-south-1.amazonaws.com
AWS-Haydarabad ec2.ap-south-2.amazonaws.com
AWS-Lightsail-Frankfurt lightsail.eu-central-1.amazonaws.com
AWS-Lightsail-Mumbai lightsail.ap-south-1.amazonaws.com
Oracle-Frankfurt objectstorage.eu-frankfurt-1.oraclecloud.com
Oracle-Stockholm objectstorage.eu-stockholm-1.oraclecloud.com
Oracle-Milan objectstorage.eu-milan-1.oraclecloud.com
Oracle-London objectstorage.uk-london-1.oraclecloud.com
Oracle-Dubai objectstorage.me-dubai-1.oraclecloud.com
Oracle-Jidda objectstorage.me-jeddah-1.oraclecloud.com
Oracle-Iyerusalim objectstorage.il-jerusalem-1.oraclecloud.com
Oracle-Mumbai objectstorage.ap-mumbai-1.oraclecloud.com
BuyVM-LasVegas speedtest.lv.buyvm.net
BuyVM-NewYork speedtest.ny.buyvm.net
BuyVM-Luksemburg speedtest.lu.buyvm.net
L
echo "Barlanýar (1–2 minut)…"
xargs -P 12 -L 1 sh -c '
  case "$1" in *://*) u=$1;; *) u="https://$1/";; esac
  best=""; tls=""
  for i in 1 2 3; do
    r=$(curl -sk -o /dev/null -m 6 -w "%{time_connect} %{time_appconnect}" "$u" 2>/dev/null)
    ms=$(echo "$r" | awk "{printf \"%d\", \$1*1000}"); ta=$(echo "$r" | awk "{printf \"%d\", \$2*1000}")
    [ "${ms:-0}" -gt 0 ] || continue
    if [ -z "$best" ] || [ "$ms" -lt "$best" ]; then best=$ms; fi
    [ "${ta:-0}" -gt 0 ] && tls=ok
  done
  case "$u" in http://*) tls=ok;; esac
  if [ -n "$best" ]; then printf "%5s ms  %-3s %s\n" "$best" "${tls:-x}" "$0"; else printf "  ÝOK         %s\n" "$0"; fi
' < ~/.vps_list > "$OUT.tmp"
{ grep -v "ÝOK" "$OUT.tmp" | sort -n; grep "ÝOK" "$OUT.tmp"; } > "$OUT"; rm -f "$OUT.tmp"
cat "$OUT"
echo "ok = TLS hem geçdi · x = diňe birikdi (TLS kesildi) · ÝOK = ýapyk. Netije: $OUT"
