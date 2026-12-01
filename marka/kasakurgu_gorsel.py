# Kasa Kurgu dedektif teması: YouTube banner (2560x1440), Facebook kapak (1640x624), profil (800x800).
# Çalıştır: python3 marka/kasakurgu_gorsel.py  → bannerlar/kasakurgu.png, fb_kasakurgu.jpg, kasakurgu-profil.png
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = os.path.join(KOK, "yeni_format", "fontlar")
SARI, KIRMIZI, BEYAZ, ZEMIN = (255, 196, 61), (214, 48, 49), (245, 245, 240), (11, 14, 20)
S = 2  # süper örnekleme (yumuşak kenar)


def f(ad, boy):
    return ImageFont.truetype(os.path.join(FD, ad), int(boy * S))


def zemin(w, h, odak):
    """Koyu noir zemin + sıcak masa lambası ışığı + hafif parmak izi dokusu."""
    im = Image.new("RGB", (w, h), ZEMIN)
    isik = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(isik)
    ox, oy = odak
    r = int(max(w, h) * 0.55)
    d.ellipse([ox - r, oy - r * 0.8, ox + r, oy + r * 0.8], fill=120)
    isik = isik.filter(ImageFilter.GaussianBlur(r * 0.45))
    im = Image.composite(Image.new("RGB", (w, h), (52, 44, 34)), im, isik)
    # parmak izi: iç içe yaylar, çok soluk
    doku = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(doku)
    cx, cy = int(w * 0.84), int(h * 0.5)
    for i in range(26):
        rr = (40 + i * 22) * S
        dd.arc([cx - rr * 0.8, cy - rr, cx + rr * 0.8, cy + rr], 200 + i % 5 * 4, 520 - i % 7 * 6,
               fill=(255, 255, 255, 14), width=3 * S)
    im.paste(doku, (0, 0), doku)
    return im


def bant(im, y_merkez, aci, yazi="SUÇ MAHALLİ  ·  GİRMEYİNİZ  ·  KASA KURGU  ·  "):
    """Sarı polis şeridi."""
    w, h = im.size
    uzun, kal = int(math.hypot(w, h) * 1.3), 64 * S
    serit = Image.new("RGBA", (uzun, kal), SARI + (255,))
    d = ImageDraw.Draw(serit)
    ft = f("InterDisplay-Black.otf", 30)
    x = 0
    while x < uzun:
        d.text((x, kal / 2), yazi, font=ft, fill=(20, 20, 20), anchor="lm")
        x += int(d.textlength(yazi, font=ft))
    d.rectangle([0, 0, uzun, 5 * S], fill=(20, 20, 20))
    d.rectangle([0, kal - 5 * S, uzun, kal], fill=(20, 20, 20))
    serit = serit.rotate(aci, expand=True, resample=Image.BICUBIC)
    golge = Image.new("RGBA", serit.size, (0, 0, 0, 0))
    golge.putalpha(serit.split()[3].point(lambda a: int(a * 0.55)))
    golge = golge.filter(ImageFilter.GaussianBlur(10 * S))
    px, py = (w - serit.width) // 2, int(y_merkez - serit.height / 2)
    im.paste(golge, (px + 8 * S, py + 12 * S), golge)
    im.paste(serit, (px, py), serit)


def buyutec(im, cx, cy, r, soru=True):
    """Sarı büyüteç, içinde kırmızı soru işareti."""
    d = ImageDraw.Draw(im, "RGBA")
    kal = int(r * 0.16)
    # sap
    a = math.radians(45)
    x1, y1 = cx + math.cos(a) * r * 0.98, cy + math.sin(a) * r * 0.98
    x2, y2 = cx + math.cos(a) * r * 1.85, cy + math.sin(a) * r * 1.85
    d.line([(x1, y1), (x2, y2)], fill=(30, 24, 18), width=int(r * 0.34))
    d.line([(x1, y1), (x2, y2)], fill=(120, 72, 40), width=int(r * 0.26))
    # cam
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 22))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=SARI, width=kal)
    d.arc([cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72], 200, 250,
          fill=(255, 255, 255, 110), width=int(kal * 0.45))
    if soru:
        ft = ImageFont.truetype(os.path.join(FD, "InterDisplay-Black.otf"), int(r * 1.15))
        d.text((cx, cy + r * 0.04), "?", font=ft, fill=KIRMIZI, anchor="mm")


def cip(d, x, y, yazi, renk, ft, dolu=False):
    tw = d.textlength(yazi, font=ft)
    ph, pw = 20 * S, 30 * S
    yuk = ft.size + ph
    kutu = [x, y, x + tw + pw * 2, y + yuk]
    if dolu:
        d.rounded_rectangle(kutu, yuk // 2, fill=renk)
        d.text((x + pw, y + yuk / 2), yazi, font=ft, fill=ZEMIN, anchor="lm")
    else:
        d.rounded_rectangle(kutu, yuk // 2, outline=renk, width=4 * S)
        d.text((x + pw, y + yuk / 2), yazi, font=ft, fill=renk, anchor="lm")
    return kutu[2]


def logo_blok(im, x, y, olcek=1.0, alt=True):
    """Büyüteç + KASA KURGU + DEDEKTİF DOSYASI + çipler. (x, y) bloğun sol-orta noktası."""
    d = ImageDraw.Draw(im, "RGBA")
    r = int(118 * olcek * S)
    buyutec(im, x + r, y - 18 * olcek * S, r)
    tx = x + int(r * 2.75)
    ust = f("InterDisplay-Black.otf", 150 * olcek)
    d.text((tx, y - 30 * olcek * S), "KASA KURGU", font=ust, fill=BEYAZ, anchor="ls")
    gen = d.textlength("KASA KURGU", font=ust)
    d.rectangle([tx, y - 6 * olcek * S, tx + gen, y + 4 * olcek * S], fill=KIRMIZI)
    mono = ImageFont.truetype(os.path.join(FD, "FreeMonoBold.ttf"), int(50 * olcek * S))
    harf = "D E D E K T İ F   D O S Y A S I"
    d.text((tx, y + 58 * olcek * S), harf, font=mono, fill=SARI, anchor="lm")
    if alt:
        cf = f("InterDisplay-ExtraBold.otf", 36 * olcek)
        cy = y + 110 * olcek * S
        nx = cip(d, tx, cy, "HIRSIZ KİM?", KIRMIZI, cf)
        nx = cip(d, nx + 22 * S, cy, "KATİL KİM?", KIRMIZI, cf)
        cip(d, nx + 22 * S, cy, "HER GÜN YENİ VAKA", SARI, cf, dolu=True)
    return tx + gen


def kucult(im, boyut):
    return im.resize(boyut, Image.LANCZOS)


def youtube():
    w, h = 2560 * S, 1440 * S
    im = zemin(w, h, (w * 0.45, h * 0.5))
    bant(im, h * 0.18, 4)          # güvenli alanın (1546x423 orta) dışında kalır
    bant(im, h * 0.86, -3)
    # güvenli alan: x 507-2053, y 508-931
    logo_blok(im, 560 * S, 700 * S, 0.92)
    d = ImageDraw.Draw(im)
    alt = f("Inter-SemiBold.otf", 34)
    d.text((w / 2, 1060 * S), "Salı & Perşembe 20:43 · Uzun Dedektif Dosyası bölümleri",
           font=alt, fill=(210, 205, 195), anchor="mm")
    kucult(im, (2560, 1440)).save(os.path.join(KOK, "bannerlar", "kasakurgu.png"), optimize=True)


def facebook():
    w, h = 1640 * S, 624 * S
    im = zemin(w, h, (w * 0.42, h * 0.5))
    bant(im, h * 0.06, 2.5)
    bant(im, h * 0.96, -2)
    logo_blok(im, 250 * S, 300 * S, 0.8)
    kucult(im, (1640, 624)).save(os.path.join(KOK, "bannerlar", "fb_kasakurgu.jpg"), quality=93)


def profil():
    w = h = 800 * S
    im = zemin(w, h, (w * 0.5, h * 0.45))
    d = ImageDraw.Draw(im, "RGBA")
    # kırmızı halka (dairesel kırpmada çerçeve gibi görünür)
    d.ellipse([26 * S, 26 * S, w - 26 * S, h - 26 * S], outline=KIRMIZI, width=14 * S)
    buyutec(im, int(w * 0.45), int(h * 0.40), int(175 * S))
    ft = f("InterDisplay-Black.otf", 62)
    d.text((w / 2, h * 0.79), "KASA KURGU", font=ft, fill=BEYAZ, anchor="mm")
    kucult(im, (800, 800)).save(os.path.join(KOK, "bannerlar", "kasakurgu-profil.png"), optimize=True)


if __name__ == "__main__":
    random.seed(7)
    youtube(); facebook(); profil()
    print("tamam")
