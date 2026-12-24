# Dedektif Gölge kanal kimliği: profil resmi (800x800) + kapak fotoğrafı (2560x1440, güvenli alan ortadaki 1546x423).
#   python golge/kimlik.py <klasör>
import os, sys
BURA = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BURA)
import cv2, numpy as np, cairocffi as cairo
import cizgi, motor
from motor import *


class Tuval(C):
    def __init__(s, w, h):
        s.sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); s.c = cairo.Context(s.sf); s.gs = cairo.ImageSurface(cairo.FORMAT_ARGB32, w // 4, h // 4); s.g = cairo.Context(s.gs); s.g.scale(.25, .25)
        for c in (s.c, s.g): c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)


def isik(w, h, cx, cy, rx, ry, ic, dis):
    y, x = np.mgrid[0:h // 8, 0:w // 8].astype(np.float32); r = (((x * 8 - cx) / rx) ** 2 + ((y * 8 - cy) / ry) ** 2)[..., None]
    g = np.float32(dis) + (np.float32(ic) - np.float32(dis)) * np.exp(-r); return np.clip(cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC), 0, 255).astype(np.uint8)


def profil(yol):
    n = 800; cv = Tuval(n, n); ar = isik(n, n, 400, 330, 430, 430, (70, 205, 255), (14, 120, 232))      # sarı-turuncu: küçük boyda bile seçilir
    with tr(cv, 0, 0, 0, 1): dedektif(cv, 400, 2010, 3.12, 1.3, 0, bx=.75)
    cv2.imwrite(yol, birles(cv, ar, 0, n, n), [1, 95])


def afis(yol):
    w, h = 2560, 1440; cv = Tuval(w, h); ar = isik(w, h, 1330, 700, 1150, 620, (150, 142, 138), (26, 22, 21))
    cv.c.set_source_rgba(0, 0, 0, .16)
    for x in range(-40, w + 40, 150): cv.c.rectangle(x, 0, 26, 940); cv.c.fill()
    from kisi import kisiler, insan
    K = kisiler({"baslik": "Kimlik", "supheliler": [dict(ad="Leyla", rol=""), dict(ad="Cevat", rol="şoför"), dict(ad="Nermin", rol="emekli")]})
    for o, x in zip(K, (1510, 1730, 1945)):
        with tr(cv, x, 800, 0, .86): insan(cv, o, 1.3, bx=-.95, by=0, goz=1.12, kas=-.7)
    dedektif(cv, 648, 1052, .84, 1.3, 0, bx=.85)
    box(cv, -20, 900, w + 40, 600, 0, (.035, .035, .05)); line(cv, [(0, 900), (w, 900)], 8, GRI, .45)      # masa: bacakları kapatır, şerit görünümünde kimse kesilmez
    text(cv, "KASA KURGU", 806, 574, 38, KAG, .8, F2, anchor=0); text(cv, "DEDEKTİF GÖLGE", 804, 664, 104, AMB, isik=.55, ol=14, anchor=0, maxw=590); text(cv, "Katili ondan önce bul!", 806, 768, 56, KAG, ol=10, anchor=0, maxw=590)
    im = birles(cv, ar, 0, w, h); cv2.imwrite(yol, im, [1, 92]); g = im[508:931, 507:2053]; cv2.imwrite(yol.replace(".jpg", "_guvenli.jpg"), g, [1, 90])


if __name__ == "__main__":
    k = sys.argv[1]; os.makedirs(k, exist_ok=True); profil(f"{k}/profil.jpg"); afis(f"{k}/afis.jpg")
