#!/bin/bash
# Bot näme bilen CPU iýýär — 60 sekunt ölçeg (py-spy), botuň işine päsgel bermeýär. Ana VPS, root: bash prof_bot.sh
set -e
if [ ! -x /root/pyspy/bin/py-spy ]; then
  rm -rf /root/pyspy
  python3 -m venv /root/pyspy 2>/dev/null || { apt-get install -y -q python3-venv >/dev/null && python3 -m venv /root/pyspy; }
  /root/pyspy/bin/pip -q install py-spy
fi
P=$(systemctl show -p MainPID --value subbot)
echo "Bot PID $P — 60 sn ölçülýär…"
/root/pyspy/bin/py-spy record -p "$P" -d 60 -r 50 -f raw -o /root/prof.txt --nonblocking --threads >/dev/null 2>&1 || true
python3 - <<'E'
import re, collections
inc, leaf, tot = collections.Counter(), collections.Counter(), 0
for line in open("/root/prof.txt", encoding="utf-8", errors="ignore"):
    st, _, n = line.rstrip().rpartition(" ")
    if not n.isdigit(): continue
    n = int(n); tot += n
    fr = st.split(";")
    names = []
    for f in fr:
        m = re.match(r"\s*(\S+) \(([^)]*)\)", f)
        if m: names.append((m.group(1), m.group(2).rsplit("/", 1)[-1].split(":")[0]))
    if any(nm == "select" or nm == "epoll" or nm.startswith("wait") or nm in ("_worker", "accept", "recv_into", "readinto", "sleep") for nm, _ in names[-1:]): idle = True
    else: idle = False
    seen = set()
    for nm, fl in names:
        if fl == "subbot.py" and nm not in seen: seen.add(nm); inc[nm] += n
    if names and not idle: leaf[f"{names[-1][0]} ({names[-1][1]})"] += n
print(f"jemi nusga: {tot}")
print("== subbot.py funksiýalary (wagtyň göterimi, içindäkiler bilen):")
for nm, n in inc.most_common(18): print(f"  {100*n/tot:5.1f}%  {nm}")
print("== iň köp işleýän ýerler (boş garaşmak däl):")
for nm, n in leaf.most_common(10): print(f"  {100*n/tot:5.1f}%  {nm}")
E
