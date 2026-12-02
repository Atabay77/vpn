#!/bin/bash
# Chat / habarlar haýal — VPS barlagy (diňe okaýar, hiç zat üýtgetmeýär). Ulanylyşy (root): bash diag_chat.sh
echo "== 1. Hyzmatlar"; systemctl is-active subbot tvrelay
echo "== 2. Ýük"; uptime; free -m | head -2
P=$(systemctl show -p MainPID --value tvrelay)
echo "== 3. Relay: sapaklar, RAM (MB), CPU%"; ps -o nlwp=,rss=,pcpu= -p "$P" | awk '{print "sapak="$1"  ram="int($2/1024)"  cpu="$3"%"}'
echo "== 4. Relay porty (Recv-Q uly bolsa — birikmeler garaşýar)"; ss -ltn 'sport = :8090'
echo "   açyk birikmeler: $(ss -tn state established '( sport = :8090 )' | tail -n +2 | wc -l)"
echo "== 5. Relay jogap wagty"; curl -s -m 15 -o /dev/null -w "   /health: %{http_code} · %{time_total} sn\n" http://127.0.0.1:8090/health
echo "== 6. Relay wersiýasy (1 bolmaly)"; grep -c SOCK_TIMEOUT /opt/tvrelay/relay.py
P2=$(systemctl show -p MainPID --value subbot)
echo "== 7. Bot: sapaklar, RAM (MB), CPU%"; ps -o nlwp=,rss=,pcpu= -p "$P2" | awk '{print "sapak="$1"  ram="int($2/1024)"  cpu="$3"%"}'
echo "   baza: $(du -h /root/subbot.json | cut -f1)"
echo "== 8. Botuň soňky ýalňyşlyklary (30 min)"
journalctl -u subbot --since "-30min" --no-pager | grep -iE "error|exception|traceback|relay loop|gai loop|app msg|timed out|warning" | tail -15 | cut -c1-200
echo "== 9. Relaýyň soňky ýazgylary"; journalctl -u tvrelay --since "-30min" --no-pager | tail -5 | cut -c1-200
