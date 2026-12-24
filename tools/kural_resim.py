"""Global chat düzgünleriniň suraty (subbot.py GCHAT_RULES_IMG).
Ulanylyşy: python3 tools/kural_resim.py <font_bukjasy> <çykyş.webp>
font_bukjasy: Montserrat.ttf + Manrope.ttf (google/fonts ofl: Montserrat[wght].ttf, Manrope[wght].ttf); emoji: NotoColorEmoji.ttf.
Soň: base64 → subbot.py GCHAT_RULES_IMG, GCHAT_RULES_V +1."""
import sys
from PIL import Image, ImageDraw, ImageFont
F = sys.argv[1]; OUT = sys.argv[2]
def font(name, size, w):
    f = ImageFont.truetype(f"{F}/{name}.ttf", size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
def emoji(ch, px):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((80, 80), ch, font=EMO, embedded_color=True, anchor="mm")
    bb = im.getbbox(); im = im.crop(bb) if bb else im
    im.thumbnail((px, px), Image.LANCZOS); return im
W, PAD = 1080, 56
GOLD, TXT, SUB, RED = (236, 190, 92), (240, 244, 250), (170, 184, 210), (255, 110, 110)
T1, T2, T3, T4 = font("Montserrat", 50, 800), font("Manrope", 38, 700), font("Manrope", 33, 500), font("Montserrat", 30, 700)
rules = [("🤬", "Sögünç we kemsitmek"), ("🚫", "Ahlaksyz sözler we degişmeler"), ("🔑", "TM-kodlar (çagyryş kody)"),
         ("🌐", "VPN kody / linki (vless, happ…)"), ("📞", "Telefon belgisi, ID"), ("💰", "VPN ýa-da kod satmak, «liçka ýaz»"),
         ("🖼", "Gelşiksiz surat, başga adamyň suraty"), ("🔁", "Spam we başga linkler")]
H = 2100
img = Image.new("RGB", (W, H)); px = img.load()
for y in range(H):   # garaňky gök gradient
    k = y / H; c = (int(10 + 8 * k), int(18 + 10 * k), int(44 + 18 * k))
    for x in range(W): px[x, y] = c
d = ImageDraw.Draw(img)

y = 70
img.paste(e := emoji("📜", 76), (PAD, y), e)
d.text((PAD + 100, y + 38), "Global chatyň düzgünleri", font=T1, fill=GOLD, anchor="lm")
y += 120
d.text((PAD, y), "Biri-biriňize hormat goýuň. Şu zatlar GADAGAN:", font=T3, fill=SUB); y += 70
for i, (e_, t_) in enumerate(rules):
    d.rounded_rectangle((PAD, y, W - PAD, y + 96), 24, fill=(255, 255, 255, 0) if False else (24, 34, 70), outline=(52, 66, 112), width=2)
    d.rounded_rectangle((PAD + 16, y + 14, PAD + 84, y + 82), 18, fill=(36, 48, 92))
    em = emoji(e_, 48); img.paste(em, (PAD + 50 - em.width // 2, y + 48 - em.height // 2), em)
    d.text((PAD + 108, y + 48), t_, font=T2, fill=TXT, anchor="lm")
    y += 112
y += 14
box = (PAD, y, W - PAD, y + 250)
d.rounded_rectangle(box, 26, fill=(58, 24, 32), outline=(140, 52, 62), width=2)
em = emoji("🔇", 46); img.paste(em, (PAD + 28, y + 26), em)
d.text((PAD + 92, y + 49), "Bozana — ses öçürilýär", font=T4, fill=RED, anchor="lm")
for j, l_ in enumerate(["• Habary pozulýar, 2 sagat ýazyp bilmeýär", "• Sögünç: 2–6 sagat · gelşiksiz surat: 6 sagat", "• Ejä-maşgala degse: 24 sagat"]):
    d.text((PAD + 32, y + 100 + j * 46), l_, font=T3, fill=TXT)
y += 280
box = (PAD, y, W - PAD, y + 206)
d.rounded_rectangle(box, 26, fill=(60, 46, 14), outline=(150, 118, 46), width=2)
em = emoji("👑", 46); img.paste(em, (PAD + 28, y + 26), em)
d.text((PAD + 92, y + 49), "Premium", font=T4, fill=GOLD, anchor="lm")
d.text((PAD + 32, y + 96), "Diňe baş sahypadaky «Premium» → satyjy.", font=T3, fill=TXT)
d.text((PAD + 32, y + 140), "Chatda satyn alma — aldaw bolup biler.", font=T3, fill=TXT)
y += 206 + 50
img = img.crop((0, 0, W, y)); d = ImageDraw.Draw(img)
d.rounded_rectangle((16, 16, W - 16, y - 16), 44, outline=GOLD, width=3)
img.save(OUT, "WEBP", quality=70, method=6)
print(img.size)
