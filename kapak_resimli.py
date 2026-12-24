# -*- coding: utf-8 -*-
"""Çizilmiş sahneden kapak (24 Ara 2026). Rakiplerde tıklanan kapaklar: tek büyük yüz ya da nesne + 2-3 kelime + koyu zemin.
Eski şablon (taç, mezar simgesi) bütün videoları birbirine benzetiyordu.

plan = {"resim": "gorseller/x/03.jpg", "satirlar": [["ZEHİR", "beyaz"], ["Mİ İÇTİ?", "sari"]], "yan": "sol|sag|alt",
        "kaydir": [0, 0], "yakin": 1.0, "ayna": false, "etiket": "FATİH'İN OĞLU",
        "it": [260, 0]  (resmi sağa/aşağı it, açılan boşluğu koyu kenarla doldur: yüz ortadaysa yazıya yer açar), "tek": true (tek satır)}
Komut: python kapak_resimli.py plan.json cikti.jpg
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

KOK = os.path.dirname(os.path.abspath(__file__)); W, H = 1280, 720
F = os.path.join(KOK, "yeni_format", "fontlar", "InterDisplay-Black.otf")
RENK = {"beyaz": (255, 255, 255), "sari": (255, 212, 0), "kirmizi": (255, 58, 48), "turkuaz": (92, 226, 214), "turuncu": (255, 150, 40)}
ust = lambda s: str(s).replace("i", "İ").replace("ı", "I").upper()


def _font(metin, en, boy):
    b = boy
    while b > 40:
        f = ImageFont.truetype(F, b)
        if f.getlength(metin) <= en: return f
        b -= 4
    return ImageFont.truetype(F, 40)


def _it(im, dx, dy):
    """resmi iter; açılan yer resmin kenar renginden koyuya geçer (kenar zaten karanlıksa iz kalmaz)"""
    import cv2, numpy as np
    a = np.asarray(im); h, w = a.shape[:2]; M = np.float32([[1, 0, dx], [0, 1, dy]]); b = cv2.warpAffine(a, M, (w, h), borderMode=cv2.BORDER_REPLICATE); y = cv2.GaussianBlur(b, (0, 0), 38)
    m = np.zeros((h, w), np.float32); x0, y0 = max(0, int(dx)), max(0, int(dy)); f = 90
    if dx > 0: m[:, :x0] = 1; m[:, x0:x0 + f] = np.maximum(m[:, x0:x0 + f], np.linspace(1, 0, f)[None])
    if dx < 0: x1 = w + int(dx); m[:, x1:] = 1; m[:, x1 - f:x1] = np.maximum(m[:, x1 - f:x1], np.linspace(0, 1, f)[None])
    if dy > 0: m[:y0] = 1; m[y0:y0 + f] = np.maximum(m[y0:y0 + f], np.linspace(1, 0, f)[:, None])
    m = m[..., None]; k = 1 - .55 * m; return Image.fromarray(np.clip((b * (1 - m) + y * m) * k, 0, 255).astype("uint8"))


def zemin(resim, yakin=1.0, kaydir=(0, 0), ayna=False, it=(0, 0)):
    im = ImageOps.exif_transpose(Image.open(resim)).convert("RGB")
    if ayna: im = ImageOps.mirror(im)
    o = max(W / im.width, H / im.height) * yakin; im = im.resize((round(im.width * o), round(im.height * o)), Image.LANCZOS)
    x = min(max((im.width - W) // 2 + int(kaydir[0]), 0), im.width - W); y = min(max((im.height - H) // 2 + int(kaydir[1]), 0), im.height - H)
    im = im.crop((x, y, x + W, y + H)).filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    if any(it): im = _it(im, *it)
    return ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.10)).enhance(1.08)).enhance(1.18)


def _perde(im, yan):
    """yazının arkasını koyultur, yüzün olduğu tarafa dokunmaz"""
    dik = yan in ("alt", "ust"); g = Image.new("L", (1, H) if dik else (W, 1)); n = H if dik else W
    for i in range(n):
        u = i / n; u = 1 - u if yan in ("sag", "ust") else u
        v = max(0, min(1, (u - .60) / .34)) if dik else max(0, min(1, (.60 - u) / .40))
        g.putpixel((0, i) if dik else (i, 0), int(215 * v ** .9))
    return Image.composite(Image.new("RGB", (W, H), (6, 5, 10)), im, g.resize((W, H)))


def ciz(p, cikti):
    r = p["resim"] if os.path.isabs(p["resim"]) else os.path.join(KOK, p["resim"]); yan = p.get("yan", "sol")
    im = _perde(zemin(r, p.get("yakin", 1.0), p.get("kaydir", (0, 0)), p.get("ayna", False), p.get("it", (0, 0))), yan)
    en = int(p.get("en", 1190 if yan in ("alt", "ust") else 690)); L = [(ust(a), RENK[b]) for a, b in p["satirlar"]]; buyuk = int(p.get("boy", 190))
    if p.get("tek"):      # iki renk, tek satır (altta bant gibi): resmin ortası görünür kalır
        b = buyuk; bos = .26
        while sum(ImageFont.truetype(F, b).getlength(a) for a, _ in L) + bos * b * (len(L) - 1) > en: b -= 3
        f = ImageFont.truetype(F, b); h = f.getbbox("Ş")[3] - f.getbbox("İ")[1]; o = f.getbbox("İ")[1]; x = (W - sum(f.getlength(a) for a, _ in L) - bos * b * (len(L) - 1)) / 2; y = 34 if yan == "ust" else H - 34 - h
        kat = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(kat)
        for a, renk in L: d.text((x, y - o), a, font=f, fill=renk + (255,), stroke_width=max(5, b // 17), stroke_fill=(8, 6, 10, 255)); x += f.getlength(a) + bos * b
        return _bitir(im, kat, cikti)
    F_ = [_font(a, en, buyuk) for a, _ in L]
    if p.get("esit"): k = min(f.size for f in F_); F_ = [ImageFont.truetype(F, k) for _ in L]
    yuk = [f.getbbox("Ş")[3] - f.getbbox("İ")[1] for f in F_]; ara = 16; top = sum(yuk) + ara * (len(L) - 1); et = ust(p.get("etiket", "")); ek = 78 if et else 0
    y = (H - 44 - top) if yan == "alt" else 40 if yan == "ust" else (H - top + ek) // 2 + int(p.get("y", 0)); kat = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(kat)
    X = lambda g: 52 if yan == "sol" else (W - 52 - g if yan == "sag" else (W - g) / 2)
    if et:
        f = ImageFont.truetype(F, 42); g = f.getlength(et); x = X(g + 36); b = f.getbbox(et)
        d.rounded_rectangle((x, y - ek, x + g + 36, y - ek + 58), 10, fill=(196, 24, 34, 255)); d.text((x + 18, y - ek + 29 - (b[1] + b[3]) / 2), et, font=f, fill=(255, 255, 255, 255))
    for (a, renk), f, h in zip(L, F_, yuk):
        x = X(f.getlength(a)); o = f.getbbox("İ")[1]; d.text((x, y - o), a, font=f, fill=renk + (255,), stroke_width=max(5, f.size // 17), stroke_fill=(8, 6, 10, 255)); y += h + ara
    return _bitir(im, kat, cikti)


def _bitir(im, kat, cikti):
    g = Image.new("RGBA", (W, H)); g.paste((0, 0, 0, 255), (0, 8), kat.getchannel("A")); g = g.filter(ImageFilter.GaussianBlur(14))
    im = Image.alpha_composite(Image.alpha_composite(im.convert("RGBA"), g), kat).convert("RGB"); q = 92
    while True:
        im.save(cikti, quality=q, subsampling=0)
        if os.path.getsize(cikti) < 1_950_000 or q < 60: break      # YouTube sınırı 2 MB
        q -= 6
    return cikti


if __name__ == "__main__": print(ciz(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2]))
