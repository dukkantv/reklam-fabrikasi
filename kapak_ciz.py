# -*- coding: utf-8 -*-
"""Konuyu anlatan kapaklar (16 Ara 2026, Levent: "kapak fotoğrafı konunun ne olduğunu anlatsın; içeriği göstermediği
için bütün kapaklar birbirine benziyor").

Eski neon kapak videodan bir kareyi bulanıklaştırıp üstüne 2 kelime yazıyordu → konu görünmüyordu. Yeni kapakta:
  1) konunun NESNESİ dev boy (simgeler/*.webp — Microsoft Fluent Emoji, MIT lisansı, ticari kullanım serbest)
  2) konunun ADI (etiket: "TELEFON PİLİ", "TERLEYEN ŞİŞE", "VAN")
  3) merak kancası (1-3 kelime: "PATLAR MI?")
Her kanalın kendi sahnesi var; zemin rengi ve nesne her videoda değişir (kapak_seo.py son kapaklara bakıp tekrar etmez).

plan = {"konu": "ŞARJDA TELEFON", "kanca": "PATLAR MI?", "nesneler": ["mobile-phone", "fire"], "zemin": 0-5,
        "rozet": "soru|unlem|carpi|tik|yok", "balon": "drama: ilk cümle", "yil": "1651", "sehirler": ["VAN","SAKARYA"]}
"""
import json
import math
import os

KOK = os.path.dirname(os.path.abspath(__file__))
SIMGE = os.path.join(KOK, "simgeler")
F = os.path.join(KOK, "yeni_format", "fontlar", "InterDisplay-Black.otf")
SARI, BEYAZ, SIYAH, KIRMIZI = (255, 214, 0), (255, 255, 255), (12, 12, 18), (222, 28, 40)
ZEMIN = {   # (üst renk, alt renk)
    "dukkantv": [((0, 150, 255), (0, 62, 170)), ((255, 92, 60), (170, 20, 40)), ((0, 190, 140), (0, 92, 90)),
                 ((150, 84, 255), (64, 22, 150)), ((255, 160, 20), (196, 74, 0)), ((255, 70, 140), (140, 10, 84))],
    "dramabite": [((255, 150, 110), (120, 34, 74)), ((120, 130, 220), (44, 34, 96)), ((250, 190, 110), (150, 64, 40)),
                  ((110, 180, 190), (24, 66, 88)), ((226, 130, 170), (92, 30, 84)), ((160, 190, 130), (48, 80, 56))],
    "kasakurgu": [((74, 84, 110), (14, 16, 26)), ((104, 62, 66), (22, 10, 14)), ((54, 96, 96), (8, 20, 24)),
                  ((98, 84, 56), (20, 16, 8)), ((84, 66, 112), (16, 10, 26)), ((56, 88, 124), (8, 16, 30))],
    "gizlitarih": [((232, 206, 156), (156, 112, 62)), ((214, 190, 170), (124, 82, 70)), ((206, 208, 170), (106, 112, 70)),
                   ((226, 196, 136), (134, 84, 34)), ((204, 204, 206), (96, 98, 112)), ((236, 190, 160), (150, 70, 50))],
    "ilturnuva": [((226, 30, 50), (24, 92, 220)), ((255, 140, 0), (110, 40, 190)), ((0, 160, 110), (200, 30, 90)),
                  ((20, 130, 230), (240, 160, 0)), ((150, 40, 200), (0, 160, 150)), ((210, 40, 110), (20, 60, 160))],
}


def _f(b):
    from PIL import ImageFont
    return ImageFont.truetype(F, max(8, int(b)))


def ust(s):
    return str(s).replace("i", "İ").replace("ı", "I").upper()


def _eskit(im):
    """Gizli Tarih: canlı simgeyi eski gravür/sepya tonuna yaklaştırır (idam, suikast konularında oyuncak gibi durmasın)."""
    import numpy as np
    from PIL import Image
    a = np.asarray(im, "float32").copy()
    g = a[..., :3] @ np.array([.3, .59, .11], "float32")
    sep = np.stack([g * 1.02 + 14, g * .82 + 4, g * .58], -1)
    a[..., :3] = np.clip((sep * .68 + a[..., :3] * .32 - 128) * 1.18 + 112, 0, 255)
    return Image.fromarray(a.astype("uint8"), "RGBA")


def simge(ad, boy, aci=0, kenar=True, eski=False):
    """Nesne: beyaz çıkartma kenarı + yumuşak gölge ile RGBA katman."""
    from PIL import Image, ImageFilter
    im = Image.open(os.path.join(SIMGE, ad + ".webp")).convert("RGBA")
    kutu = im.getbbox()
    im = im.crop(kutu) if kutu else im
    o = boy / max(im.size)
    im = im.resize((max(1, int(im.width * o)), max(1, int(im.height * o))), Image.LANCZOS)
    if eski:
        im = _eskit(im)
    if aci:
        im = im.rotate(aci, Image.BICUBIC, expand=True)
    p = int(boy * .12) + 8
    t = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0))
    a = Image.new("L", t.size, 0)
    a.paste(im.getchannel("A"), (p, p))
    g = a.filter(ImageFilter.GaussianBlur(boy * .035))
    golge = Image.new("RGBA", t.size, (0, 0, 0, 0))
    golge.paste((0, 0, 0, 255), (int(boy * .015), int(boy * .035)), g.point(lambda v: int(v * .55)))
    t = Image.alpha_composite(t, golge)
    if kenar:
        r = max(5, int(boy * .018))
        k = a.filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, max(0, (v - 26) * 9)))
        t = Image.alpha_composite(t, Image.composite(Image.new("RGBA", t.size, BEYAZ + (255,)), Image.new("RGBA", t.size, (0, 0, 0, 0)), k))
    kat = Image.new("RGBA", t.size, (0, 0, 0, 0))
    kat.paste(im, (p, p))
    return Image.alpha_composite(t, kat)


def koy(im, ad, cx, cy, boy, aci=0, kenar=True, eski=False):
    s = simge(ad, boy, aci, kenar, eski)
    im.alpha_composite(s, (max(0, int(cx - s.width / 2)), max(0, int(cy - s.height / 2)))) if _icinde(im, s, cx, cy) else _tas(im, s, cx, cy)


def _icinde(im, s, cx, cy):
    x, y = cx - s.width / 2, cy - s.height / 2
    return x >= 0 and y >= 0 and x + s.width <= im.width and y + s.height <= im.height


def _tas(im, s, cx, cy):
    from PIL import Image
    k = Image.new("RGBA", im.size, (0, 0, 0, 0))
    k.paste(s, (int(cx - s.width / 2), int(cy - s.height / 2)))
    im.alpha_composite(k)


def gecis(W, H, c1, c2, merkez=None):
    import numpy as np
    from PIL import Image
    yy, xx = np.mgrid[0:H, 0:W].astype("float32")
    if merkez:
        t = np.clip(np.hypot((xx - merkez[0]) / W, (yy - merkez[1]) / H) / .85, 0, 1)
    else:
        t = yy / H
    a = np.array(c1, "float32") * (1 - t[..., None]) + np.array(c2, "float32") * t[..., None]
    return Image.fromarray(a.clip(0, 255).astype("uint8")).convert("RGBA")


def satirla(yazi, en=3):
    k = ust(yazi).split()
    if len(k) <= 1:
        return k
    iyi, puan = [" ".join(k)], 9999
    for n in range(1, min(en, len(k)) + 1):
        for b in _bol(k, n):
            s = [" ".join(x) for x in b]
            p = max(map(len, s)) + n * 2.2
            if p < puan:
                iyi, puan = s, p
    return iyi


def _bol(k, n):
    if n == 1:
        yield [k]
        return
    for i in range(1, len(k) - n + 2):
        for r in _bol(k[i:], n - 1):
            yield [k[:i]] + r


def yaz(im, satirlar, kutu, renkler=(BEYAZ,), kontur=SIYAH, en_boy=330, oran=.075, hiza="orta", golge=True):
    """Yazıyı kutuya sığan en büyük boyda basar; (x0,y0,x1,y1) döndürür."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = kutu
    boy = en_boy
    while boy > 24:
        f = _f(boy)
        k = int(boy * oran)
        if max(d.textlength(s, font=f) for s in satirlar) + 2 * k <= x1 - x0 and len(satirlar) * boy * 1.06 <= y1 - y0:
            break
        boy -= 4
    f = _f(boy)
    k = int(boy * oran)
    top = len(satirlar) * boy * 1.06
    y = y0 + (y1 - y0 - top) / 2
    b0 = y
    for i, s in enumerate(satirlar):
        g = d.textlength(s, font=f)
        x = x0 + k if hiza == "sol" else (x0 + x1 - g) / 2
        r = renkler[i % len(renkler)]
        o = {"font": f, "anchor": "lm"}
        ym = y + boy * .55
        if golge:
            d.text((x + boy * .03, ym + boy * .06), s, fill=kontur, stroke_width=k, stroke_fill=kontur, **o)
        d.text((x, ym), s, fill=r, stroke_width=k, stroke_fill=kontur, **o)
        y += boy * 1.06
    return x0, b0, x1, y


def etiket(im, yazi, cx, cy, en, boy=92, zemin=SIYAH, renk=BEYAZ, sol=False):
    """Konu adı: yuvarlak köşeli şerit."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    s = ust(yazi)
    while boy > 26 and d.textlength(s, font=_f(boy)) > en - boy * .9:
        boy -= 2
    g = d.textlength(s, font=_f(boy)) + boy * .9
    h = boy * 1.5
    x = cx if sol else cx - g / 2
    d.rounded_rectangle([x, cy - h / 2, x + g, cy + h / 2], radius=h * .28, fill=zemin)
    d.text((x + g / 2, cy + boy * .02), s, font=_f(boy), fill=renk, anchor="mm")
    return g, h


def rozet(im, tur, cx, cy, r):
    from PIL import ImageDraw
    if tur not in ("soru", "unlem", "carpi", "tik"):
        return
    d = ImageDraw.Draw(im)
    renk = {"soru": SARI, "unlem": KIRMIZI, "carpi": KIRMIZI, "tik": (24, 170, 84)}[tur]
    d.ellipse([cx - r + 6, cy - r + 12, cx + r + 6, cy + r + 12], fill=(0, 0, 0, 255))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=renk, outline=BEYAZ, width=max(5, int(r * .1)))
    if tur == "carpi":
        a = r * .42
        for s in (1, -1):
            d.line([(cx - a, cy - a * s), (cx + a, cy + a * s)], fill=BEYAZ, width=int(r * .26))
    elif tur == "tik":
        d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .38)], fill=BEYAZ, width=int(r * .24), joint="curve")
    else:
        d.text((cx, cy), "?" if tur == "soru" else "!", font=_f(r * 1.5), fill=SIYAH if tur == "soru" else BEYAZ, anchor="mm")


# ------------------------------------------------ kanal sahneleri
def s_dukkan(W, H, p, c):
    from PIL import Image, ImageDraw, ImageFilter
    dik = H > W
    mx, my = (W / 2, 830) if dik else (W * .74, H * .52)
    im = gecis(W, H, c[0], c[1], (mx, my))
    isin = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(isin)
    for i in range(0, 24, 2):
        a, b = math.radians(i * 15 + 4), math.radians(i * 15 + 19)
        d.polygon([(mx, my), (mx + 2400 * math.cos(a), my + 2400 * math.sin(a)), (mx + 2400 * math.cos(b), my + 2400 * math.sin(b))],
                  fill=(255, 255, 255, 30))
    im.alpha_composite(isin)
    n = p["nesneler"]
    iki = len(n) > 1
    if dik:
        koy(im, n[0], W / 2 - (70 if iki else 0), 800, 640, -6)
        if iki:
            koy(im, n[1], W - 285, 1040, 360, 10)
        rozet(im, p.get("rozet"), 190, 560, 96)
        etiket(im, p["konu"], W / 2, 365, W - 110, 104)
        yaz(im, satirla(p["kanca"], 2), (50, 1225, W - 50, 1640), (BEYAZ, SARI), en_boy=250)
    else:
        koy(im, n[0], mx - (50 if iki else 0), my - 20, 450, -6)
        if iki:
            koy(im, n[1], W - 170, H - 190, 270, 10)
        rozet(im, p.get("rozet"), W - 100, 100, 66)
        etiket(im, p["konu"], 45, 105, W * .60, 66, sol=True)
        yaz(im, satirla(p["kanca"], 3), (40, 180, W * .55, H - 50), (BEYAZ, SARI), en_boy=200, hiza="sol")
    return im


def _supheli(im, cx, taban, o, harf, ad, tip, bak):
    """Işık altındaki siyah siluet: göz akı + harf rozeti."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    R = 92 * o
    koyu = (16, 16, 22)
    gv = [cx - 150 * o, taban - 190 * o, cx + 150 * o, taban + 200 * o]
    d.rounded_rectangle(gv, radius=90 * o, fill=koyu, outline=(120, 124, 140), width=int(5 * o))
    d.rectangle([cx - 160 * o, taban, cx + 160 * o, taban + 210 * o], fill=koyu)
    cy = taban - 275 * o
    if tip == 1:      # uzun saç
        d.ellipse([cx - R * 1.28, cy - R * 1.38, cx + R * 1.28, cy + R * .9], fill=(112, 62, 40))
        for q in (-1, 1):
            d.rounded_rectangle([cx + q * R * .95 - R * .36, cy - R * .4, cx + q * R * .95 + R * .36, cy + R * 1.45], radius=R * .34, fill=(112, 62, 40))
    d.ellipse([cx - R, cy - R * 1.1, cx + R, cy + R * 1.1], fill=(206, 202, 196), outline=koyu, width=int(5 * o))
    if tip == 0:      # kısa saç
        d.pieslice([cx - R * 1.08, cy - R * 1.25, cx + R * 1.08, cy + R * .75], 180, 360, fill=koyu)
    elif tip == 1:
        d.pieslice([cx - R * 1.06, cy - R * 1.25, cx + R * 1.06, cy + R * .62], 180, 318, fill=(112, 62, 40))
    else:             # şapka
        d.rectangle([cx - R * .85, cy - R * 1.7, cx + R * .85, cy - R * .62], fill=koyu)
        d.ellipse([cx - R * 1.45, cy - R * .86, cx + R * 1.45, cy - R * .42], fill=koyu)
    for s in (-1, 1):
        ex, ey, er = cx + s * R * .4, cy + R * .06, R * .30
        d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=BEYAZ, outline=koyu, width=int(5 * o))
        q = er * .5
        d.ellipse([ex - q + bak * er * .4, ey - q, ex + q + bak * er * .4, ey + q], fill=koyu)
    d.line([(cx - R * .25, cy + R * .68), (cx + R * .25, cy + R * .62)], fill=koyu, width=int(9 * o))
    r = 48 * o
    d.ellipse([cx - r, taban - 80 * o - r, cx + r, taban - 80 * o + r], fill=BEYAZ)
    d.text((cx, taban - 80 * o), harf, font=_f(62 * o), fill=SIYAH, anchor="mm")


def s_kasa(W, H, p, c):
    from PIL import Image, ImageDraw, ImageFilter
    dik = H > W
    mx, my, r = (W / 2, 800, 470) if dik else (W * .76, 300, 330)
    im = gecis(W, H, c[0], c[1], (mx, my))
    isik = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(isik)
    d.polygon([(mx - 60, -20), (mx + 60, -20), (mx + r, my + r * .6), (mx - r, my + r * .6)], fill=(255, 236, 170, 105))
    d.ellipse([mx - r, my + r * .42, mx + r, my + r * .80], fill=(255, 236, 170, 120))
    im.alpha_composite(isik.filter(ImageFilter.GaussianBlur(22)))
    n = p["nesneler"]
    koy(im, n[0], mx - (60 if len(n) > 1 else 0), my - 5, 520 if dik else 360, -5)
    if len(n) > 1:
        koy(im, n[1], mx + (290 if dik else 190), my + (150 if dik else 95), 270 if dik else 190, 9)
    d = ImageDraw.Draw(im)
    if dik:
        kx, ky, o = 205, 640, 1.0
    else:
        kx, ky, o = mx - 220, 140, .72
    d.polygon([(kx - 70 * o, ky + 70 * o), (kx + 70 * o, ky + 70 * o), (kx + 46 * o, ky - 74 * o), (kx - 46 * o, ky - 74 * o)], fill=SARI, outline=SIYAH, width=6)
    d.text((kx, ky + 2), "1", font=_f(96 * o), fill=SIYAH, anchor="mm")
    if dik:
        for i in range(3):
            _supheli(im, W * (.19 + .31 * i), 1500, .98, "ABC"[i], "", (0, 1, 2)[(i + p.get("zemin", 0)) % 3], (1, 0, -1)[i])
        yaz(im, satirla(p["konu"], 2), (45, 255, W - 45, 520), (BEYAZ,), en_boy=170)
        d.rectangle([0, 1480, W, H], fill=(10, 10, 14))
        yaz(im, [ust(p["kanca"])], (40, 1500, W - 40, 1665), (SARI,), en_boy=170)
    else:
        for i in range(3):
            _supheli(im, 105 + 190 * i, H + 10, .62, "ABC"[i], "", (0, 1, 2)[(i + p.get("zemin", 0)) % 3], (1, 1, 1)[i])
        etiket(im, p["konu"], 40, 85, W * .55, 58, sol=True)
        yaz(im, satirla(p["kanca"], 2), (34, 140, W * .55, 425), (SARI, BEYAZ), en_boy=150, hiza="sol")
    return im


def s_drama(W, H, p, c):
    from PIL import Image, ImageDraw, ImageFilter
    dik = H > W
    mx, my = W / 2, 1000
    im = gecis(W, H, c[0], c[1], (mx, my - 150))
    b = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    for i in range(14):
        x, y, r = (i * 397 + 90) % W, (i * 611 + 130) % H, 40 + (i * 53) % 90
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 244, 220, 46))
    im.alpha_composite(b.filter(ImageFilter.GaussianBlur(34)))
    n = p["nesneler"]
    koy(im, n[0], W / 2 - (110 if len(n) > 1 else 0), 985, 560, -4)
    if len(n) > 1:
        koy(im, n[1], W - 265, 1090, 360, 8)
    # mesaj balonu: hikâyenin ilk cümlesi (başlıktan, uydurma yok)
    d = ImageDraw.Draw(im)
    s, boy = [], 84
    while boy > 40:
        s = _sar(d, p.get("balon") or p["konu"], _f(boy), W - 250)
        if len(s) <= 3:
            break
        boy -= 4
    g = max(d.textlength(x, font=_f(boy)) for x in s) + 110
    h = len(s) * boy * 1.2 + 80
    x0, y0 = (W - g) / 2, 290
    d.rounded_rectangle([x0 + 8, y0 + 14, x0 + g + 8, y0 + h + 14], radius=56, fill=(0, 0, 0, 255))
    d.polygon([(x0 + 90, y0 + h - 6), (x0 + 190, y0 + h - 6), (x0 + 70, y0 + h + 78)], fill=BEYAZ)
    d.rounded_rectangle([x0, y0, x0 + g, y0 + h], radius=56, fill=BEYAZ)
    for i, x in enumerate(s):
        d.text((W / 2, y0 + 40 + boy * 1.2 * (i + .5)), x, font=_f(boy), fill=(34, 26, 44), anchor="mm")
    yaz(im, satirla(p["kanca"], 2), (50, 1300, W - 50, 1655), (BEYAZ, (255, 222, 120)), en_boy=215)
    return im


def _sar(d, metin, f, en):
    o, s = [], ""
    for k in metin.split():
        y = (s + " " + k).strip()
        if d.textlength(y, font=f) <= en or not s:
            s = y
        else:
            o.append(s)
            s = k
    return o + [s]


def s_tarih(W, H, p, c):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    dik = H > W
    im = gecis(W, H, c[0], c[1], (W / 2, H * .45) if dik else (W * .7, H * .5))
    rg = np.random.default_rng(7)
    kat = lambda q: np.asarray(Image.fromarray(rg.integers(0, 255, (H // q + 2, W // q + 2), "uint8")).resize((W + q, H + q), Image.BICUBIC).filter(ImageFilter.GaussianBlur(q * .45)), "float32")[:H, :W] - 128
    leke = kat(170) * 1.5 + kat(60) * 1.1
    g = leke * .22 + rg.normal(0, 4, (H, W))
    yy, xx = np.mgrid[0:H, 0:W].astype("float32")
    k = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) + leke * .55 + kat(16) * .5
    yanik = np.clip(1 - k / (120 if dik else 70), 0, 1)
    a = np.asarray(im.convert("RGB"), "float32") + g[..., None]
    a = a * (1 - .8 * yanik[..., None]) + np.array([40, 20, 8]) * .8 * yanik[..., None]
    im = Image.fromarray(a.clip(0, 255).astype("uint8")).convert("RGBA")
    n = p["nesneler"]
    kah = (70, 26, 12)
    d = ImageDraw.Draw(im)
    if dik:
        yaz(im, satirla(p["konu"], 2), (80, 270, W - 80, 560), (kah,), kontur=(246, 228, 190), en_boy=165, oran=.04, golge=False)
        koy(im, n[0], W / 2 - (70 if len(n) > 1 else 0), 875, 600, -4, eski=True)
        if len(n) > 1:
            koy(im, n[1], W - 270, 1070, 340, 10, eski=True)
        yc, r = (195, 1130), 118
        d.rectangle([0, 1285, W, 1650], fill=(120, 14, 22))
        d.rectangle([0, 1297, W, 1303], fill=(232, 190, 92))
        d.rectangle([0, 1632, W, 1638], fill=(232, 190, 92))
        yaz(im, satirla(p["kanca"], 2), (50, 1312, W - 50, 1624), (BEYAZ, (255, 214, 110)), en_boy=200)
    else:
        koy(im, n[0], W * .75 - (30 if len(n) > 1 else 0), H * .48, 440, -4, eski=True)
        if len(n) > 1:
            koy(im, n[1], W - 165, H - 175, 250, 10, eski=True)
        yc, r = (W - 120, 115), 78
        yaz(im, satirla(p["konu"], 2), (50, 45, W * .57, 300), (kah,), kontur=(246, 228, 190), en_boy=120, oran=.04, hiza="sol", golge=False)
        d.rectangle([0, 330, W * .57, H - 60], fill=(120, 14, 22))
        yaz(im, satirla(p["kanca"], 2), (44, 345, W * .55, H - 75), (BEYAZ, (255, 214, 110)), en_boy=150, hiza="sol")
    if p.get("yil"):
        d.ellipse([yc[0] - r, yc[1] - r, yc[0] + r, yc[1] + r], fill=(246, 228, 190), outline=(150, 20, 26), width=int(r * .1))
        d.text(yc, str(p["yil"]), font=_f(r * .68), fill=(150, 20, 26), anchor="mm")
    return im


def s_iller(W, H, p, c):
    from PIL import Image, ImageDraw
    im = gecis(W, H, tuple(min(255, int(v * 1.1)) for v in c[0]), tuple(int(v * .62) for v in c[0]))
    alt = gecis(W, H, tuple(min(255, int(v * 1.1)) for v in c[1]), tuple(int(v * .62) for v in c[1]))
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(0, 1060), (W, 860), (W, H), (0, H)], fill=255)
    im.paste(alt, (0, 0), m)
    d = ImageDraw.Draw(im)
    d.line([(-20, 1064), (W + 20, 856)], fill=BEYAZ, width=16)
    s, n = p["sehirler"], p["nesneler"]
    koy(im, n[0], 325, 705, 365, -6)
    koy(im, n[1], W - 325, 1225, 365, 6)
    yaz(im, [ust(s[0])], (50, 285, W - 50, 500), (BEYAZ,), en_boy=230)
    yaz(im, [ust(s[1])], (50, 1430, W - 50, 1645), (BEYAZ,), en_boy=230)
    for pl, x, y in zip(p.get("plakalar") or (), (W - 250, 250), (690, 1235)):
        d.rounded_rectangle([x - 150, y - 92, x + 150, y + 92], radius=24, fill=BEYAZ, outline=SIYAH, width=8)
        d.rounded_rectangle([x - 150, y - 92, x - 102, y + 92], radius=20, fill=(0, 70, 180))
        d.text((x + 24, y), str(pl), font=_f(142), fill=SIYAH, anchor="mm")
    d.ellipse([W / 2 - 112, 960 - 112, W / 2 + 112, 960 + 112], fill=SIYAH, outline=BEYAZ, width=12)
    d.text((W / 2, 962), "VS", font=_f(124), fill=SARI, anchor="mm")
    return im


SAHNE = {"dukkantv": s_dukkan, "kasakurgu": s_kasa, "dramabite": s_drama, "gizlitarih": s_tarih, "ilturnuva": s_iller}


def ciz(kanal, plan, hedef, dikey=True):
    W, H = (1080, 1920) if dikey else (1280, 720)
    p = dict(plan)
    p["nesneler"] = [a for a in p.get("nesneler", []) if os.path.exists(os.path.join(SIMGE, a + ".webp"))][:2]
    if not p["nesneler"]:
        raise ValueError("konuya uygun nesne yok")
    z = ZEMIN[kanal]
    sahne = SAHNE[kanal]
    if kanal == "ilturnuva" and not (p.get("sehirler") and len(p["nesneler"]) > 1 and dikey):
        sahne = s_dukkan      # final gibi iki şehirli olmayan videolar
    if kanal == "dramabite" and not dikey:
        sahne = s_dukkan
    im = sahne(W, H, p, z[int(p.get("zemin", 0)) % len(z)]).convert("RGB")
    q = 92
    im.save(hedef, quality=q, optimize=True)
    while os.path.getsize(hedef) > 1_900_000 and q > 60:
        q -= 8
        im.save(hedef, quality=q, optimize=True)
    return hedef


if __name__ == "__main__":
    import sys   # python kapak_ciz.py <kanal> '<plan json>' cikti.jpg [0=yatay]
    ciz(sys.argv[1], json.loads(sys.argv[2]), sys.argv[3], (sys.argv[4] if len(sys.argv) > 4 else "1") == "1")
