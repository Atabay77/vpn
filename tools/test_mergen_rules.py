"""API-siz Mergen (/apikapat) — gündelik niýetler we skrinşot ýagdaýlary (14.12.2026).
Ulanylyşy: python3 tools/test_mergen_rules.py <boş iş katalogy>"""
import os, sys, random
os.chdir(sys.argv[1]); sys.argv = ["x"]; os.environ.setdefault("BOT_TOKEN", "1:x")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import subbot as S

ok = bad = 0
def check(name, cond, got=None):
    global ok, bad
    if cond: ok += 1; print("✅", name)
    else: bad += 1; print("❌", name, "→", repr(got))

CTX = [("Mergen", "📜 Global chatyň düzgünleri — suratda. Biri-biriňize hormat goýuň 🤝")]
ME = {"i": "ai", "t": "How"}
def ans(q, tag, rp=None, ctx=CTX, rules=True):
    S.RUN.pop("gai_w_at", None)
    o = {"t": q, "i": "x", "id": "1", **({"rp": rp} if rp else {})}
    return S.gai_rule(o, tag, "Mergen", 0, ctx, rules)

random.seed(1)
# skrinşotlar: «Mergen» → jogap; «Yokarkyň näme» (Mergene alynty) → düzgünler (öň dymýardy)
r = ans("Mergen", True); check("Mergen çagyryldy", r in S.GAI_R_ANS["call"][0], r)
r = ans("Yokarkyň näme", True, ME); check("Yokarkyň näme → düzgünler", r in S.GAI_R_ANS["rules"][0], r)
r = ans("ýokardaky näme", "q", ctx=[], rules=False); check("düzgün ýok bolsa dymýar (q)", r is None, r)
r = ans("ýokardaky serwer näçe ms", "q"); check("serwer soragy düzgün däl", r is None, r)
# salam / ýagdaý
r = ans("Mergen salam", True); check("salam", r in S.GAI_R_ANS["hi"][0], r)
r = ans("Salamaleýkum", "q"); check("salamaleýkum", r in S.GAI_R_ANS["aleyk"][0], r)
r = ans("Mergen gowmy", True); check("gowmy", r in S.GAI_R_ANS["howru"][0], r)
r = ans("Gowy sen gowmy", True, ME); check("gowy sen gowmy", r in S.GAI_R_ANS["fine_how"][0], r)
r = ans("şükür", True, ME); check("şükür", r in S.GAI_R_ANS["fine"][0], r)
r = ans("как дела", True, ME); check("orsça", r in S.GAI_R_ANS["howru"][1], r)
# şahsy — diňe Mergene ýüzlenende
r = ans("nm edyan", True, ME); check("näme edýäň (Mergene)", r in S.GAI_R_ANS["doing"][0], r)
r = ans("nm edyan", "q"); check("näme edýäň (chata) — dymýar", r is None, r)
r = ans("Mergen sen kim", True); check("sen kim", r in [x.replace("{nm}", "Mergen") for x in S.GAI_R_ANS["name"][0]], r)
r = ans("näçe ýaşyň", True, ME); check("ýaş", r == "21 yasymda", r)
r = ans("gyzyň barmy", True, ME); check("gyz", r in S.GAI_R_ANS["marry"][0], r)
r = ans("Mergen bir zat aýt", True); check("degişme", r in S.GAI_R_ANS["joke"][0], r)
r = ans("hahaha", True, ME); check("gülki → 😂 tepki", r == "😂", r)
r = ans("howa", True, ME); check("howa → 👍", r == "👍", r)
r = ans("Messi ýa Ronaldo", True, ME); check("Ronaldo", r in S.GAI_R_ANS["goat"][0], r)
r = ans("pubg oýnaýaňmy", True, ME); check("pubg oýnaýaňmy", r in S.GAI_R_ANS["play"][0], r)
r = ans("pubg oýnap bolanok lag", True, ME); check("pubg şikaýaty — VPN kömegi", r == "Pubg duwmesine bas, ozi tapya", r)
# Mergene ýüzlenip, düşünmese — dymmaýar
r = ans("Mergen Türkmenistanyň paýtagty näme", True); check("bilmeýän soragy", r in S.GAI_R_ANS["dunno"][0], r)
r = ans("men bu gün geldim", True, ME); check("bilmeýän habary → 👍", r == "👍", r)
# umumy habar (wait) — salam / gijäň rahat, 3 minutda bir gezek
r = ans("Salam hemmä", "wait"); check("salam hemmä", r in S.GAI_R_ANS["hi_all"][0], r)
r2 = S.gai_rule({"t": "salam", "i": "y", "id": "2"}, "wait", "Mergen", 0, CTX, True); check("3 minutda ikinji salam — dymýar", r2 is None, r2)
r = ans("men gidýän", "wait"); check("adaty habar — dymýar", r is None, r)
r = ans("ok", "wait"); check("ok — dymýar", r is None, r)
# 14.12.2026 maslahatçy: chatda iki adamyň gürrüňine her gezek goşulmasyn; VPN soragyna şahsy jogap bolmasyn
for q in ("yokarda kim yazdy", "bahasy yokary dalmi", "gowy sen gowmy"):
    r = ans(q, "q"); check(f"chatda «{q}» — dymýar", r is None, r)
S.RUN["gai_w_at"] = __import__("time").time()
r = S.gai_rule({"t": "salam gowmy", "i": "z", "id": "9"}, "q", "Mergen", 0, CTX, True); check("chatdaky «salam gowmy» — çäkde dymýar", r is None, r)
for q in ("gowy serwer haysy", "satyjy nirde", "kod nirde", "nira gidyan", "sen gowy dal"):
    r = ans(q, True, ME); check(f"«{q}» — şahsy jogap däl", r not in sum((S.GAI_R_ANS[k][0] for k in ("fine", "where", "bye", "love")), []), r)
r = ans("telefonym döwüldi", True, ME); check("ýaramaz habara 👍 ýok", r != "👍", r)
r = S.gai_rule({"t": "futbol gorýänmi", "i": "x", "id": "1", "rp": ME}, True, "Mergen", 0, CTX, True, False); check("başga keşp — futbol jogaby ýok", r not in S.GAI_R_ANS["sport"][0], r)
# alyntysyz dowam: Mergen ýaňy jogap berdi
S.RUN["gai_to"] = {"u7": __import__("time").time()}
r = S.gai_rule({"t": "nm edyan", "i": "u7", "id": "7"}, "q", "Mergen", 0, CTX, True); check("alyntysyz dowam — jogap", r in S.GAI_R_ANS["doing"][0], r)
r = S.gai_rule({"t": "nm edyan", "i": "u8", "id": "8"}, "q", "Mergen", 0, CTX, True); check("başga adam — dymýar", r is None, r)
r = S.gai_rule({"t": "men bu gun geldim", "i": "u7", "id": "7"}, "wait", "Mergen", 0, CTX, True); check("dowamda 👍 / bilemok ýok", r is None, r)
S.RUN.pop("gai_to", None)
for _ in range(5): S.gai_rpick("aleyk", True)
check("bir jogaply sanaw ösmeýär", len(S.RUN["gai_rlast"]["aleyk_ru"]) <= 1, S.RUN["gai_rlast"]["aleyk_ru"])
# 14.12.2026 skrinşot: «Maryda bolup gördüňmi» → «Düşünmedim», «Mara gidip gördüňmi» → «Bilemok» bolýardy
r = ans("Maryda bolup gördüňmi", True, ME); check("Maryda bolup gördüňmi", r in S.GAI_R_ANS["q_place"][0], r)
r = ans("Mara gidip gördüňmi", True, ME); check("Mara gidip gördüňmi", r in S.GAI_R_ANS["q_place"][0], r)
r = ans("nahar iýdiňmi", True, ME); check("nahar iýdiňmi", r in S.GAI_R_ANS["q_past"][0], r)
r = ans("düşündiňmi", True, ME); check("düşündiňmi", r in S.GAI_R_ANS["q_got"][0], r)
r = ans("ertir zala gitjekmi", True, ME); check("gitjekmi", r in S.GAI_R_ANS["q_fut"][0], r)
r = ans("bilýäňmi", True, ME); check("bilýäňmi — «käwagt» däl", r not in S.GAI_R_ANS["q_now"][0], r)
r = ans("serwer işleýärmi", True, ME); check("serwer işleýärmi — VPN jogaby", r == "Mende isleya, Awtomatik sayla", r)
r = ans("Mergen nireden sen", True); check("nireden sen", r == "Asgabat, Parahat 7", r)
r = ans("Messi gowumy", True, ME); check("Messi gowumy — ýagdaý soragy däl", r in S.GAI_R_ANS["goat"][0], r)
check("«Düşünmedim» jogaby ýok", not any("Dusunmedim" in x for x in S.GAI_R_ANS["dunno"][0]))
# köne düzgünler
r = ans("vpn işlänok", "q"); check("şikaýat", r in S.GAI_BAD_ANS, r)
r = ans("kim bar", "wait"); check("kim bar", r in ("Men bar", "Ba dos", "Men bar nm boldy"), r)
r = ans("Premium nädip almaly", "q"); check("Premium", "Premium" in r, r)
# jogaplarda «» ýok (eýesiniň islegi), gaýtalanmaýar
allr = [x for L in S.GAI_R_ANS.values() for side in L for x in side]
check("jogaplarda «» ýok", not any("«" in x or "»" in x for x in allr))
seen = [ans("Mergen salam", True) for _ in range(3)]
check("yzly-yzyna gaýtalanmaýar", seen[0] != seen[1] and seen[1] != seen[2], seen)
# gai_fix: 👍 / 😂 — tepki, tekst — tekst
check("gai_fix 👍 → tepki", S.gai_fix("howa", "👍", "Mergen") == ("react", "👍"))
check("gai_fix tekst", S.gai_fix("Yokarkyň näme", "Chat duzgunleri 📜 bir okap cyk", "Mergen")[0] == "text")
print(f"\n{ok} ✅ / {bad} ❌")
sys.exit(1 if bad else 0)
