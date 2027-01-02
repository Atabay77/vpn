# 02.01.2027 — /fiyat: Premium-yň adaty bahasyny üýtgetmek (duýduryşsyz) we /indirim bilen bile işlemegi.
# Ulanylyşy: python3 tools/test_fiyat_bot.py /tmp/w_fy   (bukja pozulyp täzeden döredilýär; internet gerek däl)
import os, sys, asyncio, importlib.util, shutil, types, json, base64, io
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY", AI_API_KEY="k"); os.environ.pop("RELAY_URL", None)
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk", HUNT_FILE="hunt.json", HUNT_BAD_FILE="hb.txt").items(): setattr(sb, k, W + "/" + v)
ok = [0, 0]
def check(n, c, x=""): ok[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n + ("" if c else f"   → {x!r}"[:500]))
sb.app_sync = lambda *a, **k: None; SENT = []; sb.app_send = lambda d, o: SENT.append((d, o))
sb.mutate(lambda d: d.setdefault("app", {}).update({"fid": "F" * 33, "news": [{"id": 5, "ts": 1, "t": "Başga habar", "x": "y"}]}))
cfg = lambda: sb.app_cfg(sb.load_db()); pp = lambda: [l for l in sb.app_meta(cfg()) if l.startswith("#tvpp")]; disc = lambda: [n for n in cfg().get("news") or [] if n.get("auto") == sb.APP_DISC_NEWS]
out = []; ANS = []
class Msg:
    text = ""; photo = caption = forward_origin = document = reply_to_message = None; message_id = 7; chat = types.SimpleNamespace(type="private", id=111)
    async def reply_text(self, t, **k): out.append((t, k.get("reply_markup"))); return self
class Q:
    def __init__(s, d, uid=111): s.data = d; s.from_user = types.SimpleNamespace(id=uid, username="o", first_name="E"); s.message = Msg()
    async def answer(s, *a, **k): ANS.append(a)
    async def edit_message_reply_markup(s, *a, **k): pass
async def _edit(q, t, kb=None, **k): out.append((t, kb))
sb.safe_edit = _edit
async def _send(uid, t, **k): out.append((t, k.get("reply_markup")))
C_ = types.SimpleNamespace(bot=types.SimpleNamespace(send_message=_send), args=[], user_data={}, application=None)
btns = lambda kb: [b.callback_data for r in kb.inline_keyboard for b in r] if kb else []
async def tap(d, uid=111): out.clear(); q = Q(d, uid); await sb.cb(types.SimpleNamespace(callback_query=q, effective_user=q.from_user), C_); return out[-1] if out else ("", None)
async def write(t):
    out.clear(); m = Msg(); m.text = t
    try: await sb.support_router(types.SimpleNamespace(message=m, effective_message=m, effective_user=types.SimpleNamespace(id=111, username="o", first_name="o", language_code="tr"), effective_chat=types.SimpleNamespace(id=111, type="private"), callback_query=None), C_)
    except sb.ApplicationHandlerStop: pass
    return out[-1] if out else ("", None)
async def cmd(uid=111): out.clear(); await sb.cmd_indirim(types.SimpleNamespace(effective_user=types.SimpleNamespace(id=uid)), C_); return out[-1] if out else ("", None)
async def put(kind, *v):   # san ýa-da None (0 düwmesi)
    r = await tap("ind:" + kind)
    for x in v: r = await (tap("ind:skip") if x is None else write(str(x)))
    return r
DEF = "1 hepde — 50 TMT · 1 aý — 100 TMT · 1 ýyl — 700 TMT"
async def main():
    check("üýtgedilmedik: öňki setir, AI öňki ýaly", pp() == ["#tvpp: 50 100 700 50 100 700"] and DEF in sb.app_ai_rules_base(cfg()) and "PREMIUM BAHALARY" not in sb.app_ai_rules_base(cfg()), pp())
    t, kb = await cmd(); check("/fiyat ekrany", "ind:base" in btns(kb) and "ind:start" in btns(kb) and "ind:off" not in btns(kb), t); t, _ = await cmd(999); check("başga adama jogap ýok", not t)
    t, kb = await tap("app_v"); check("Programma sahypasynda düwme", "ind:view" in btns(kb)); t, kb = await tap("ind:view"); check("düwme ekrany açýar", "ind:base" in btns(kb), t); t, _ = await tap("ind:base", 999); check("başga adam basyp bilmeýär", not sb.STATE.get(999))
    await tap("ind:base")
    for bad in ("25.5", "-5", "abc", "99999", "50$"): t, _ = await write(bad); check("nädogry san kabul edilmeýär: " + bad, t.startswith("❗") and sb.STATE[111]["i"] == 0, t)
    t, _ = await write("60 TMT"); check("«60 TMT» — san; ikinji sorag aýlyk", "Aylık" in t, t); t, _ = await tap("ind:skip"); t, kb = await write("1 000"); check("özet: köne → täze, çyzylmaýar", "50 → <b>60 TMT</b>" in t and "100 TMT (değişmedi)" in t and "1000 TMT" in t and "<s>" not in t and "⚠️" not in t, t)
    check("tassyklanmanka hiç zat üýtgemeýär", pp() == ["#tvpp: 50 100 700 50 100 700"]); t, kb = await tap("ind:pub")
    check("çap edildi: köne = täze (programmada çyzyk ýok)", pp() == ["#tvpp: 60 100 1000 60 100 1000"], pp()); check("habar / duýduryş ýok", not disc() and len(cfg()["news"]) == 1)
    R = sb.app_ai_rules_base(cfg()); check("AI diňe täze bahany bilýär", DEF not in R and R.count("1 hepde — 60 TMT · 1 aý — 100 TMT · 1 ýyl — 1000 TMT") == 2 and "ARZANLADYŞ (häzir" not in R)
    t, _ = await tap("ind:pub"); check("iki gezek basmak — bir gezek", "Süre" in str(ANS[-1])); check("töleg sahypasy / panel", sb.app_plans() == [(7, 60), (30, 100), (365, 1000)], sb.app_plans())
    t, _ = await put("base", 60, None, None); check("şol bir baha — üýtgeşme ýok", "değişmedi" in t, t)
    t, _ = await put("base", 200, None, None); check("hepdelik aýlykdan gymmat — duýdurýar", "⚠️" in t, t); await tap("t_cancel")
    print("— arzanladyş bilen bile —")
    t, _ = await put("start", 60); check("arzanladyş täze adaty bahadan arzan bolmaly", t.startswith("❗") and "60 TMT" in t, t); t, _ = await write("40"); await tap("ind:skip"); t, _ = await write("800"); await tap("ind:pub")
    check("arzanladyş: çyzylan baha täze adaty baha", pp() == ["#tvpp: 40 100 800 60 100 1000"], pp()); n0 = dict(disc()[0]); check("habarda dogry bahalar", "60 → 40" in n0["x"] and "1000 → 800" in n0["x"], n0)
    t, _ = await put("base", 55, 90, None); check("özet: arzanladyş dowam edýär", "kalkar" not in t, t); await tap("ind:pub"); n1 = disc()[0]
    check("adaty baha üýtgedi — arzanladyş durýar", pp() == ["#tvpp: 40 90 800 55 90 1000"], pp()); check("habaryň ýazgysy täzelendi, täze duýduryş ýok", (n1["id"], n1["ts"]) == (n0["id"], n0["ts"]) and "55 → 40" in n1["x"] and "1 aý: 90 TMT" in n1["x"] and len(cfg()["news"]) == 2, n1)
    t, _ = await put("base", 35, None, None); check("özet: aýrylýan arzanladyşy aýdýar", "kalkar: Haftalık" in t, t); await tap("ind:pub"); check("arzan bolmadyk arzanladyş aýryldy, beýlekisi durýar", pp() == ["#tvpp: 35 90 800 35 90 1000"] and set(cfg()["pdisc"]) == {"y"}, (pp(), cfg().get("pdisc")))
    await put("base", 50, None, None); await tap("ind:pub"); check("baha gaýtarylsa köne arzanladyş direlmeýär", pp() == ["#tvpp: 50 90 800 50 90 1000"], pp())
    await put("base", None, 100, 700); await tap("ind:pub"); check("öňki bahalara gaýtdy — hemme zat arassa", pp() == ["#tvpp: 50 100 700 50 100 700"] and "pbase" not in cfg() and "pdisc" not in cfg() and not disc() and DEF in sb.app_ai_rules_base(cfg()), (pp(), cfg().get("pdisc")))
    await put("start", 35, None, None); await tap("ind:pub"); check("/indirim öňki ýaly", pp() == ["#tvpp: 35 100 700 50 100 700"] and "(öň 50)" in sb.app_ai_rules_base(cfg()) and len(disc()) == 1); await tap("ind:off"); check("arzanladyş gutardy", pp() == ["#tvpp: 50 100 700 50 100 700"] and not disc())
    sb.app_mut(lambda x: x.__setitem__("pbase", {"w": "zyr", "m": -3, "y": 10 ** 9})); check("bazada bozuk baha — adaty baha", pp() == ["#tvpp: 50 100 700 50 100 700"], pp())
    for c in ("fiyat", "indirim"): check("/vpn sanawynda /" + c, c in sb.CMD_HELP)
    from PIL import Image
    im = Image.open(io.BytesIO(base64.b64decode(sb.GAI_PREM_IMG.split(",", 1)[1]))); check("«Premium nädip almaly» suraty açylýar, ýeňil", im.size[0] == 720 and len(sb.GAI_PREM_IMG) < 90000, (im.size, len(sb.GAI_PREM_IMG)))
asyncio.run(main()); print(f"\n{ok[0]} dogry, {ok[1]} ýalňyş"); sys.exit(1 if ok[1] else 0)
