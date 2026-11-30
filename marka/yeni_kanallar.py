"""Gizli Tarih | History Maps ve Ring Out Race için logo (1080x1080) ve banner (2560x1440) üretir.
Banner'da her cihazda görünen güvenli alan ortadaki 1546x423 kutu; yazılar oraya sığar."""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KOK, "harita"))
sys.path.insert(0, os.path.join(KOK, "marble"))
import harita  # noqa: E402
import yaris   # noqa: E402

CIKTI = sys.argv[1] if len(sys.argv) > 1 else "/tmp/marka"
os.makedirs(CIKTI, exist_ok=True)
INTER = os.path.join(KOK, "arena", "fonts", "InterDisplay-{}.otf")
SERIF = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-Bold.ttf"
ALTIN = (214, 175, 92)
LACIVERT = (10, 16, 28)


def f(yol, boy):
    return ImageFont.truetype(yol, boy)


def ortala(d, y, metin, font, renk, x=None, genislik=None, kenar=0):
    w = d.textlength(metin, font=font)
    x0 = (genislik - w) / 2 if x is None else x - w / 2
    d.text((x0, y), metin, font=font, fill=renk, stroke_width=kenar, stroke_fill=(0, 0, 0))


def harita_resmi(yil, renk, bolge, kutu, boyut):
    """harita.py ile seçilen bölgenin, imparatorluğu boyanmış haritası."""
    seri = {"adlar": ["Ottoman Empire"], "vasallar": True}
    eski_w, eski_h = harita.W, harita.H
    harita.W, harita.H = boyut
    izd = harita.Izdusum(bolge, kutu)
    taban, maske, vasal = harita.katman(yil, seri, izd)
    im = harita.boyali(taban, maske, vasal, renk, (120, 52, 60))
    harita.W, harita.H = eski_w, eski_h
    return im


# ---------------- Gizli Tarih | History Maps ----------------
def gt_logo():
    S = 1080
    im = Image.new("RGB", (S, S), LACIVERT)
    m = harita_resmi(1600, (178, 34, 46), [5, 55, 18, 52], (60, 60, S - 60, S - 60), (S, S))
    yuvarlak = Image.new("L", (S, S), 0)
    ImageDraw.Draw(yuvarlak).ellipse([40, 40, S - 40, S - 40], fill=255)
    im.paste(m, (0, 0), yuvarlak)
    d = ImageDraw.Draw(im, "RGBA")
    # alt bant + yazı
    d.rectangle([0, 600, S, 860], fill=(8, 12, 20, 225))
    ortala(d, 612, "GİZLİ TARİH", f(SERIF, 122), (255, 255, 255), genislik=S)
    ortala(d, 765, "HISTORY MAPS", f(INTER.format("Black"), 62), ALTIN, genislik=S)
    son = Image.new("RGB", (S, S), LACIVERT)
    son.paste(im, (0, 0), yuvarlak)
    d = ImageDraw.Draw(son)
    d.ellipse([40, 40, S - 40, S - 40], outline=ALTIN, width=22)
    son.save(os.path.join(CIKTI, "gizli_tarih_history_maps_logo.png"))


def gt_banner():
    BW, BH = 2560, 1440
    im = harita_resmi(1600, (178, 34, 46), [-25, 75, 5, 60], (0, 0, BW, BH), (BW, BH))
    im = Image.blend(im, Image.new("RGB", (BW, BH), LACIVERT), 0.35)
    d = ImageDraw.Draw(im, "RGBA")
    gx0, gy0, gx1, gy1 = (BW - 1546) // 2, (BH - 423) // 2, (BW + 1546) // 2, (BH + 423) // 2
    d.rounded_rectangle([gx0 - 30, gy0 - 10, gx1 + 30, gy1 + 10], 30, fill=(8, 12, 20, 215), outline=ALTIN + (255,), width=5)
    ortala(d, gy0 + 20, "GİZLİ TARİH  |  HISTORY MAPS", f(SERIF, 100), (255, 255, 255), genislik=BW)
    ortala(d, gy0 + 200, "İmparatorluklar yıl yıl  ·  Empires, year by year", f(INTER.format("Bold"), 58), ALTIN, genislik=BW)
    ortala(d, gy0 + 315, "Osmanlı · Roma · Selçuklu · Moğol · Bizans", f(INTER.format("Bold"), 50), (210, 214, 222), genislik=BW)
    im.save(os.path.join(CIKTI, "gizli_tarih_history_maps_banner.png"))


# ---------------- Ring Out Race (global ülke yarışı) ----------------
def mn_logo():
    S = 1080
    im = Image.new("RGB", (S, S), (14, 16, 40))
    d = ImageDraw.Draw(im)
    for y in range(S):
        k = y / S
        d.line([(0, y), (S, y)], fill=(int(12 + 16 * k), int(14 + 10 * k), int(34 + 30 * k)))
    # halka (boşluklu) ve üç bilye
    d.arc([190, 110, S - 190, S - 370], -60, 250, fill=(255, 208, 70), width=30)
    for kod, (x, y, r) in zip(["tr", "br", "jp"], [(420, 350, 100), (640, 330, 100), (530, 510, 100)]):
        top = yaris.bayrak(kod, r)
        im.paste(top, (x - r, y - r), top)
    d = ImageDraw.Draw(im)
    ortala(d, 690, "RING OUT", f(INTER.format("Black"), 118), (255, 208, 70), genislik=S, kenar=8)
    ortala(d, 835, "RACE", f(INTER.format("Black"), 80), (255, 255, 255), genislik=S, kenar=6)
    yuv = Image.new("L", (S, S), 0)
    ImageDraw.Draw(yuv).ellipse([0, 0, S, S], fill=255)
    son = Image.new("RGB", (S, S), (14, 16, 40))
    son.paste(im, (0, 0), yuv)
    son.save(os.path.join(CIKTI, "ring_out_race_logo.png"))


def mn_banner():
    BW, BH = 2560, 1440
    im = Image.new("RGB", (BW, BH))
    d = ImageDraw.Draw(im)
    for y in range(BH):
        k = y / BH
        d.line([(0, y), (BW, y)], fill=(int(10 + 16 * k), int(12 + 12 * k), int(30 + 34 * k)))
    kodlar = ["tr", "br", "us", "de", "fr", "jp", "gb", "it", "es", "ar", "mx", "kr", "in", "ca", "ng", "eg",
              "pt", "nl", "ma", "id"]
    import random
    rnd = random.Random(4)
    for i, kod in enumerate(kodlar):          # arka planda dağınık bayrak bilyeleri (güvenli alanın dışında da)
        r = rnd.randint(60, 95)
        x = 120 + i * 122 + rnd.randint(-20, 20)
        y = rnd.choice([rnd.randint(140, 420), rnd.randint(1020, 1300)])
        top = yaris.bayrak(kod, r)
        im.paste(top, (x - r, y - r), top)
    d = ImageDraw.Draw(im, "RGBA")
    gx0, gy0, gx1, gy1 = (BW - 1546) // 2, (BH - 423) // 2, (BW + 1546) // 2, (BH + 423) // 2
    d.rounded_rectangle([gx0 - 30, gy0 - 10, gx1 + 30, gy1 + 10], 34, fill=(8, 10, 26, 230), outline=(255, 208, 70, 255), width=6)
    ortala(d, gy0 + 15, "RING OUT RACE", f(INTER.format("Black"), 165), (255, 208, 70), genislik=BW, kenar=8)
    ortala(d, gy0 + 225, "Escape the ring = OUT. Last country wins.", f(INTER.format("Bold"), 62), (255, 255, 255), genislik=BW)
    ortala(d, gy0 + 345, "New race every day", f(INTER.format("Bold"), 48), (190, 200, 240), genislik=BW)
    im.save(os.path.join(CIKTI, "ring_out_race_banner.png"))


def kontrol(yol):
    """Banner'ın masaüstü/TV/telefon kırpmalarını gösteren kontrol resmi."""
    im = Image.open(yol).convert("RGB")
    d = ImageDraw.Draw(im)
    d.rectangle([(2560 - 1546) // 2, (1440 - 423) // 2, (2560 + 1546) // 2, (1440 + 423) // 2], outline=(0, 255, 0), width=6)
    d.rectangle([0, (1440 - 423) // 2, 2560, (1440 + 423) // 2], outline=(255, 0, 255), width=4)
    im.resize((1280, 720)).save(yol.replace(".png", "_kontrol.jpg"), quality=85)


if __name__ == "__main__":
    gt_logo(); gt_banner(); mn_logo(); mn_banner()
    for ad in ("gizli_tarih_history_maps_banner.png", "ring_out_race_banner.png"):
        kontrol(os.path.join(CIKTI, ad))
    print("hazır:", CIKTI)
