#!/usr/bin/env python3
"""Bot telefonlardan gelen habarlaryň yzynda galýarmy (relay «m» nobaty) — ana VPS-de, diňe okaýar.
Ulanylyşy: python3 diag_lag.py"""
import json, os, time, glob, collections

now = time.time()
a = json.load(open("/root/subbot.json", encoding="utf-8")).get("app") or {}
since = str(a.get("msg_since") or "")
for fn in glob.glob("/var/lib/tvrelay/tvpn*.json"):
    t = os.path.basename(fn)[:-5]
    if len(t) <= 20 or t[20] != "m": continue
    L = json.load(open(fn))
    if not L: continue
    ids = [m["id"] for m in L]
    i = ids.index(since) + 1 if since in ids else None
    print(f"konu …{t[16:21]}: jemi {len(L)} habar · iň täzesi {int(now - L[-1]['time'])} sn öň")
    if i is None:
        print(f"  bot belligi ({since}) nobatda ýok — köne / täze konu")
        continue
    rest = L[i:]
    print(f"  bot okamadyk: {len(rest)} habar" + (f" · iň köne garaşýany {int(now - rest[0]['time'])} sn" if rest else " · hemmesi okaldy ✅"))
    last5 = [m["time"] for m in L if now - m["time"] < 300]
    print(f"  soňky 5 minutda gelen: {len(last5)} habar ({len(last5) / 5:.0f}/min)")
