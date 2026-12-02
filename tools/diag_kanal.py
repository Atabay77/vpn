#!/usr/bin/env python3
"""Kanal kodlary (happvpn, supervpntm) näme üçin sanawda ýok — VPS-de barlag. Diňe okaýar, hiç zat üýtgetmeýär.
Ulanylyşy (VPS, root): python3 diag_kanal.py   (abuna salgylary / açarlar çap edilmeýär)"""
import json, time, re, html, base64, urllib.request, collections

DB = "/root/subbot.json"
now = time.time()
a = (json.load(open(DB, encoding="utf-8")).get("app") or {})


def hp_of(c):
    try:
        body = c.split("#", 1)[0].split("://", 1)[1]
        hp = re.split(r"[/?]", body.rsplit("@", 1)[1] if "@" in body else body)[0]
        h, p = hp.rsplit(":", 1)
        return f"{h.strip('[]')}:{int(p)}"
    except Exception:
        return ""


print("== 1. Kanal sazlamasy")
print("tgsrc (okalýan kanallar):", a.get("tgsrc", "(adaty: supervpntm, happvpn)"), "· tgs_hv:", a.get("tgs_hv"))
print("adaty abuna:", len(a.get("subs") or []), "· Premium abuna (psubs):", len(a.get("psubs") or []))
print("soňky sanaw:", int((now - (a.get("ts") or 0)) / 60), "min öň · jemi", a.get("n"), "kod")

print("\n== 2. Bazadaky kanal kodlary (xcodes)")
xs = a.get("xcodes") or {}
grp = collections.defaultdict(lambda: [0, 0, 0])
for v in xs.values():
    g = grp[(v.get("src"), str(v.get("ch") or "-").lower())]
    g[0] += 1; g[1] += 1 if v.get("ok") else 0; g[2] += 1 if v.get("bf") else 0
for (src, ch), (n, ok, bf) in sorted(grp.items(), key=lambda kv: str(kv[0])):
    print(f"  src={src} kanal={ch}: {n} kod · telefonda işlän={ok} · n/a diýilen={bf}")
if not grp: print("  (boş)")
dead6 = sum(1 for t in (a.get("xdead") or {}).values() if now - float(t) < 6 * 3600)
print("soňky 6 sagatda 5 telefonda işlemän aýrylan (xdead):", dead6)

print("\n== 3. Kanal serwerleri (host:port) ýagdaýy")
hm = a.get("hp_ms") or {}; hd = a.get("hp_df") or {}
st = collections.Counter(); rows = []
for v in xs.values():
    if v.get("src") not in ("tg", "tgs"): continue
    hp = hp_of(v.get("c") or "")
    if not hp or hp in [r[0] for r in rows]: continue
    m = hm.get(hp)
    df = sum(1 for t in (hd.get(hp) or {}).values() if now - float(t) < 7200)
    if not m: s = "ölçeg ýok"
    elif int(m[0]) > 0: s = f"işleýär {int(m[0])} ms"
    elif len(m) > 4 and now - float(m[2] or 0) >= 600 and len(m[4]) >= 2: s = "10 min n/a → Free-den aýryldy (dead10)"
    else: s = "soňky ölçeg n/a"
    if df >= 5: s += " · «hiç zat açylmaýar» → gizlenen"
    st[s.split(" ")[0] if s.startswith("işleýär") else s] += 1
    rows.append((hp, str(v.get("ch")), s))
for k, n in st.most_common(): print(f"  {n} × {k}")
for hp, ch, s in rows[:40]: print(f"    {ch:12} {hp:28} {s}")

print("\n== 4. VPS-den happvpn kanalyna we abunasyna ýetip bolýarmy")
try:
    req = urllib.request.Request("https://t.me/s/happvpn", headers={"User-Agent": "Mozilla/5.0"})
    page = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
    links = re.findall(r"https?://[^\s\"'<>]*/exec\?url=[^\s\"'<>]+", html.unescape(page))
    print("  t.me/s/happvpn: OK,", len(page), "baýt ·", len(links), "abuna salgysy")
    if links:
        u = links[-1].rstrip(".,;)»")
        u0 = u[:-5] if u.endswith("/auto") else u
        print("  abuna hosty:", u0.split("/")[2])
        try:
            r = urllib.request.urlopen(urllib.request.Request(u0, headers={"User-Agent": "v2rayNG/1.9.0"}), timeout=25)
            b = r.read().decode("utf-8", "ignore").strip()
            try: b = base64.b64decode(b + "=" * (-len(b) % 4)).decode("utf-8", "ignore")
            except Exception: pass
            print("  abuna: OK,", len(b), "baýt ·", len(re.findall(r"(?:vless|ss|hysteria2|hy2)://", b)), "kod")
        except Exception as e:
            print("  abuna: ÝETIP BOLMADY →", type(e).__name__, str(e)[:120])
except Exception as e:
    print("  t.me: ÝETIP BOLMADY →", type(e).__name__, str(e)[:120])

print("\n== 5. Soňky ýazgylar (/root/vip.log)")
try:
    ls = [l.rstrip() for l in open("/root/vip.log", encoding="utf-8", errors="ignore")
          if re.search(r"Kanal abunasyndan|Telegram kanalyndan|telefonda işlemedi|sanawdan gizlendi", l)]
    print("\n".join("  " + l[:150] for l in ls[-15:]) or "  (ýok)")
except Exception as e:
    print("  okalmady:", e)
