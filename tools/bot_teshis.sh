#!/bin/bash
# Bot cevap vermiyor: sebebini göster, sonra botu yeniden aç. Baza VPS (23.95.197.251), root:
#   curl -fsSL https://raw.githubusercontent.com/Atabay77/vpn/claude/inceleme-aagn5q/tools/bot_teshis.sh | bash
# Hiçbir ayar / veri değişmez. Token, anahtar, mail ve kodlar gizlenir. Çıktı: /root/bot_teshis.txt
S="${SVC:-subbot}"; O="${OUT:-/root/bot_teshis.txt}"
{
echo "== 1. Servis"; systemctl show "$S" -p ActiveState -p SubState -p NRestarts -p ExecMainStartTimestamp -p Result
echo "saat: $(date '+%d.%m %H:%M:%S')"
echo "== 2. RAM / disk / CPU"; free -m | head -3; df -h / | tail -1; echo "çekirdek $(nproc) · yük $(cut -d' ' -f1-3 /proc/loadavg)"
ps -eo pid,pcpu,pmem,rss,etimes,comm --sort=-pcpu | head -6
echo "== 3. RAM yetmediği için öldürülen"; { journalctl -k --since "-6h" --no-pager -o short 2>/dev/null || dmesg -T; } | grep -iE "out of memory|oom-kill|killed process" | tail -5
echo "== 4. Açılış / çökme (son 3 saat)"; journalctl -u "$S" --since "-3h" --no-pager -o short 2>/dev/null | grep -E "Started|Stopped|Main process exited|Failed (with|to)|MemoryError|Killed|döwre saklandy" | tail -15; echo "Telegram zaman aşımı (3 saat): $(journalctl -u "$S" --since "-3h" --no-pager -o cat 2>/dev/null | grep -c "^telegram.error.TimedOut")"
P=$(systemctl show -p MainPID --value "$S"); T=$(date '+%Y-%m-%d %H:%M:%S')
echo "== 5. Bot şu an nerede bekliyor (pid $P)"
if [ "${P:-0}" -gt 0 ]; then kill -USR1 "$P"; sleep 3; fi
journalctl -u "$S" --since "$T" --no-pager -o cat 2>/dev/null | python3 -I -c '
import sys, re, collections
G = collections.OrderedDict(); cur = None; main = None
for l in sys.stdin:
    l = l.rstrip()
    m = re.match(r"(Current thread|Thread) 0x[0-9a-f]+(?: \[([^\]]*)\])?", l)
    if m:
        cur = []; G[len(G)] = cur
        if m.group(1)[0] == "C": main = cur
        continue
    f = re.match(r"\s+File \"([^\"]+)\", line (\d+) in (\S+)", l)
    if f and cur is not None: cur.append((f.group(1).rsplit("/", 1)[-1], f.group(2), f.group(3)))
    elif not l.strip().startswith("..."): cur = None if not f else cur
if not G: print("yığın gelmedi (bot kapalı ya da kayıt boş)")
def short(fr, n): return " < ".join(f"{a}:{b} {c}" for a, b, c in fr[:n])
L = list(G.values()); main = main if main is not None else L[-1] if L else []
print("ANA:", short(main, 14))
C = collections.Counter()
for fr in L:
    if fr is main: continue
    own = [x for x in fr if x[0] == "subbot.py"]
    if own: C[f"{fr[0][0]}:{fr[0][1]} {fr[0][2]} | " + short(own, 5)] += 1
    else: C["boş iş parçacığı"] += 1
for k, v in C.most_common(30): print(f"{v}x {k}")
'
echo "== 6. Son kayıtlar"; journalctl -u "$S" --until "$T" -n 400 --no-pager -o short 2>/dev/null | grep -v " gp lat " | tail -45 | cut -c1-260
} 2>&1 | sed -E 's/bot[0-9]+:[A-Za-z0-9_-]+/bot***/g; s/\b(sk|gsk|glpat|AIza)[-_A-Za-z0-9]{8,}/***/g; s/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+/***@***/g; s#(vless|vmess|trojan|ss|hy2|hysteria2|tuic)://[^ ]+#\1://***#g; s/([?&](key|token)=)[^& ]+/\1***/g' | tee "$O"
if [ -z "$NORESTART" ]; then systemctl restart "$S" && sleep 4 && echo "== 7. Bot yeniden açıldı: $(systemctl is-active "$S")"; fi
