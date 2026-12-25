# Profil: onlaýn / soňky giren wagty, wersiýa, Premium reňki, «Profilime kim seretdi». Ulanylyşy: python3 tools/test_profil_bot.py /tmp/w_prof
import os, sys, time, asyncio, importlib.util, shutil
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY", AI_API_KEY="k")
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk").items(): setattr(sb, k, W + "/" + v)
ok = [0, 0]
def check(n, c, x=""): ok[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n + ("" if c else f"   → {x!r}"[:400]))
D = lambda i: f"d{i:011d}"; now = int(time.time()); day = 86400; sent = []
sb.app_sync = lambda *a, **k: None; sb.app_send = lambda d, o: sent.append((d, dict(o)))
sb.mutate(lambda d: d.setdefault("app", {}).update({"fid": "f", "devs": {D(i): {"nick": f"N{i}", "ver": "1.49.6", "f": now - 30 * day, "l": now - i * 1000} for i in range(1, 9)},
    "keys": {"P": {"exp": now + 5 * day, "ts": now, "by": "prem:S", "dev": D(1), "prem": 1}, "X": {"exp": now - 60, "ts": now, "by": "prem:S", "dev": D(2), "prem": 1}},
    "apw": {"o1": {"pw": "AAAA-BBBB-CCCC", "role": "f", "name": "E", "dev": D(8), "perm": "all", "uid": 111}}}))
cfg = lambda: sb.app_cfg(sb.load_db())
async def msg(i, **o): sent.clear(); await sb.app_on_msg(None, "f", {"dev": D(i), "ts": time.time(), **o}); return [x for d, x in sent if d == D(i)]
async def main():
    r = (await msg(3, k="lvof", d=[D(1), D(4), D(3)]))[-1]; check("sürüm herkese gider", r["v"].get(D(4)) == "1.49.6", r)
    check("şu an yazan kişi çevrimiçi", r["a"][D(3)] == 0, r["a"]); check("eski kayıt: süre var, çevrimiçi değil", r["a"][D(4)] >= 4000 and r["a"][D(1)] >= 330, r["a"])
    await sb.app_on_msg(None, "f", {"dev": D(5), "k": "pr", "p": {}, "ts": time.time()}); check("arka plan ölçümü çevrimiçi yapmaz", sb.app_seen_age(D(5), cfg()["devs"][D(5)]) != 0)
    sb.app_in_mark({"dev": D(5), "k": "on", "s": "s5"}); check("program açık işareti çevrimiçi yapar", sb.app_seen_age(D(5), {}) == 0)
    sb.RUN["seen"][D(5)] = now - 700; sb.app_in_count([]); await asyncio.sleep(0); sb.app_mut(lambda a: None); time.sleep(.3)
    if not cfg()["devs"][D(5)].get("la"): sb.app_mut_flush() if hasattr(sb, "app_mut_flush") else time.sleep(3)
    check("çıkınca son giriş bazada kalır", cfg()["devs"][D(5)].get("la") == now - 700 and D(5) not in sb.RUN["seen"], cfg()["devs"][D(5)]); check("son giriş süresi", 690 <= sb.app_seen_age(D(5), cfg()["devs"][D(5)]) <= 720)
    check("Mergen hep çevrimiçi", sb.app_seen_age(sb.GAI_DEV) == 0); check("bilinmeyen kişi", sb.app_seen_age("zz", None) is None)
    # Premium reňki
    r = (await msg(1, k="pst", n=3))[-1]; check("Premium renk seçer", r == {"k": "pst", "ok": True, "n": 3} and cfg()["devs"][D(1)]["ps"] == 3, r)
    r = (await msg(2, k="pst", n=3))[-1]; check("süresi dolmuş Premium seçemez", not r["ok"] and "ps" not in cfg()["devs"][D(2)], r)
    r = (await msg(1, k="pst", n=99))[-1]; check("yanlış sayı alınmaz", not r["ok"] and cfg()["devs"][D(1)]["ps"] == 3)
    r = (await msg(3, k="lvof", d=[D(1), D(2)]))[-1]; check("renk herkese gider", r["s"] == {D(1): 3}, r)
    sb.mutate(lambda d: d["app"]["keys"]["P"].update({"exp": now - 5})); r = (await msg(3, k="lvof", d=[D(1)]))[-1]; check("Premium bitince renk gitmez", r["s"] == {}, r)
    sb.mutate(lambda d: d["app"]["keys"]["P"].update({"exp": now + 5 * day})); r = (await msg(1, k="pst", n=0))[-1]; check("adiye dönüş", r["ok"] and "ps" not in cfg()["devs"][D(1)])
    # kim seretdi
    await msg(3, k="lvof", d=[D(1)], p=1); await msg(4, k="lvof", d=[D(1)], p=1); await msg(3, k="lvof", d=[D(1)], p=1); await msg(1, k="lvof", d=[D(1)], p=1); await msg(8, k="lvof", d=[D(1)], p=1); await msg(5, k="lvof", d=[D(1)])
    r = (await msg(1, k="pvq"))[-1]; check("Premium: iki bakan (kendisi, sahip, chat sorgusu sayılmaz)", r["n"] == 2 and r["p"] == 1 and {x[0] for x in r["l"]} == {D(3), D(4)} and r["l"][0][1] in ("N3", "N4"), r)
    await msg(1, k="lvof", d=[D(2)], p=1); r = (await msg(2, k="pvq"))[-1]; check("Premium yok: sadece sayı", r["n"] == 1 and r["p"] == 0 and r["l"] == [], r)
    r = (await msg(7, k="pvq"))[-1]; check("hiç bakan yok", r["n"] == 0 and r["l"] == [])
    await msg(3, k="lvof", d=[D(1), D(2)], p=1); check("toplu sorgu bakış sayılmaz", len(sb.RUN["pviews"][D(2)]) == 1)
    sb.RUN["pviews"][D(1)][D(6)] = now - 10 * day; sb.RUN["pviews"][D(1)][D(7)] = now - 40 * day; r = sb.app_pviews(D(1), True); check("7 günlük sayı, 30 günlük liste", r["n"] == 2 and len(r["l"]) == 3, r)
    sb.RUN["pv_at"] = 0; sb.RUN["pv_dirty"] = True; sb.pv_keep(); sb.RUN["pviews"] = {}; sb.pv_keep(True); check("dosyada kalır, 40 günlük silinir", set(sb.RUN["pviews"][D(1)]) == {D(3), D(4), D(6)}, sb.RUN["pviews"])
    sb.PV_ALL = 3; sb.RUN["pv_at"] = 0; sb.RUN["pv_dirty"] = True; sb.pv_keep(); check("toplam sınır: en eskiler gider", sum(map(len, sb.RUN["pviews"].values())) == 3 and D(6) not in sb.RUN["pviews"][D(1)], sb.RUN["pviews"])
    for i in range(80): sb.RUN["pviews"].setdefault(D(4), {})[f"e{i:011d}"] = now - i - 10
    sb.app_pview(D(3), D(4)); check("kişi başına en çok 60", len(sb.RUN["pviews"][D(4)]) == 60 and D(3) in sb.RUN["pviews"][D(4)])
asyncio.run(main()); print(f"{ok[0]} ✅ / {ok[1]} ❌"); sys.exit(1 if ok[1] else 0)
