# Kıssadan Hisse çizgi film çizim kütüphanesi (Drama Bite, 18 Ara 2026).
# Her şey kodla, cairo ile çizilir: dışarıdan görsel, model ya da ücretli araç yok.
# Dünya koordinatı 1080x1920 (dikey Shorts). Ayak hizası YER, ufuk UFUK.
import math
from functools import lru_cache
import cairocffi as cairo

W, H = 1080, 1920
UFUK = 1180          # gökyüzü / çimen sınırı
YER = 1430           # karakterlerin ayak hizası
KONTUR = (0.13, 0.11, 0.15)   # çizgi film dış çizgisi (koyu mor-siyah)


def hx(renk):
    renk = renk.lstrip("#")
    return tuple(int(renk[i:i + 2], 16) / 255 for i in (0, 2, 4))


def karis(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def yumusak(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def doldur_kontur(c, renk, kalin=6, alfa=1.0):
    c.set_source_rgba(*renk, alfa)
    c.fill_preserve()
    c.set_source_rgba(*KONTUR, alfa)
    c.set_line_width(kalin)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()


def yuvarlak_dikdortgen(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()


def daire(c, x, y, r):
    c.new_sub_path()
    c.arc(x, y, r, 0, 2 * math.pi)


# ---------------------------------------------------------------- zeminler
GOK = {
    "gunduz": ("#7cc7f2", "#d9f1fb", "#7fc45a", "#5ea845"),
    "aksam":  ("#f08a5d", "#ffd59e", "#8fae4f", "#6d8f3c"),
    "gece":   ("#14203f", "#34507e", "#2f5a3a", "#22432c"),
    "sabah":  ("#9fd3f0", "#fff2d0", "#8cc95f", "#6cb04a"),
}


def zemin(c, tur, t, isik="gunduz"):
    if tur in ("salon", "mutfak"):
        return ic_mekan(c, tur, t, isik)
    g1, g2, c1, c2 = (hx(x) for x in GOK[isik])
    p = cairo.LinearGradient(0, 0, 0, UFUK)
    p.add_color_stop_rgb(0, *g1)
    p.add_color_stop_rgb(1, *g2)
    c.rectangle(0, 0, W, UFUK + 5)
    c.set_source(p)
    c.fill()
    # güneş / ay
    if isik == "gece":
        c.set_source_rgba(1, 1, 1, 0.85)
        for i in range(40):
            sx, sy = (i * 263) % W, (i * 137) % 900 + 40
            parla = 0.5 + 0.5 * math.sin(t * 2 + i)
            c.set_source_rgba(1, 1, 0.9, 0.35 + 0.5 * parla)
            daire(c, sx, sy, 2.5 + (i % 3))
            c.fill()
        c.set_source_rgb(*hx("#fff6d5"))
        daire(c, 820, 300, 70)
        c.fill()
        c.set_source_rgb(*hx("#14203f"))
        daire(c, 850, 280, 62)
        c.fill()
    else:
        gx, gy = (840, 330) if isik != "aksam" else (760, 960)
        renk = hx("#fff3a8") if isik != "aksam" else hx("#ffb36b")
        for r, a in ((190, 0.12), (140, 0.2)):
            c.set_source_rgba(*renk, a)
            daire(c, gx, gy, r)
            c.fill()
        c.set_source_rgb(*renk)
        daire(c, gx, gy, 95)
        c.fill()
    # bulutlar (yavaşça kayar)
    if isik != "gece":
        for i, (bx, by, s) in enumerate(((150, 260, 1.0), (620, 170, 0.8), (980, 470, 1.15), (380, 560, 0.7))):
            x = (bx + t * (12 + 4 * i)) % (W + 400) - 200
            bulut(c, x, by, s, 0.92 if isik == "gunduz" else 0.6)
    # tepeler
    for i, (renk, ty, gen) in enumerate(((karis(c1, g2, 0.45), UFUK - 120, 260), (karis(c1, g2, 0.2), UFUK - 50, 330))):
        c.move_to(0, UFUK + 5)
        for x in range(0, W + 40, 40):
            y = ty + math.sin(x / gen + i * 2.1) * 55 + math.sin(x / 97 + i) * 12
            c.line_to(x, y)
        c.line_to(W, UFUK + 5)
        c.close_path()
        c.set_source_rgb(*renk)
        c.fill()
    # çimen
    p = cairo.LinearGradient(0, UFUK, 0, H)
    p.add_color_stop_rgb(0, *c1)
    p.add_color_stop_rgb(1, *c2)
    c.rectangle(0, UFUK, W, H - UFUK)
    c.set_source(p)
    c.fill()
    if tur == "yol":
        c.move_to(-50, H)
        c.curve_to(250, 1500, 420, 1300, 520, UFUK)
        c.line_to(600, UFUK)
        c.curve_to(700, 1300, 900, 1500, 1200, H)
        c.close_path()
        c.set_source_rgb(*karis(hx("#d8b47a"), c2, 0.25 if isik != "gece" else 0.6))
        c.fill()
    # çimen tutamları
    c.set_source_rgba(*karis(c2, (0, 0, 0), 0.25), 0.6)
    c.set_line_width(4)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(70):
        x, y = (i * 157) % W, UFUK + 40 + (i * 89) % (H - UFUK - 60)
        if tur == "yol" and abs(x - 560 - (y - UFUK) * 0.0) < 60 + (y - UFUK) * 0.8:
            continue
        for d in (-8, 0, 8):
            c.move_to(x + d, y)
            c.line_to(x + d * 1.6 + math.sin(t * 1.5 + i) * 3, y - 18)
        c.stroke()
    if tur in ("bahce", "ev"):
        ev(c, 165, UFUK + 60, isik)
    if tur == "tarla":
        for i in range(5):
            agac(c, 60 + i * 250, UFUK + 10, 0.35, t, isik=isik)
    if tur == "yol":
        agac(c, 80, UFUK + 120, 0.55, t, isik=isik)
        agac(c, 990, UFUK + 60, 0.45, t, isik=isik)


def gece_karartma(c, isik):
    if isik == "gece":
        c.set_source_rgba(0.05, 0.08, 0.2, 0.28)
        c.paint()


def bulut(c, x, y, s, alfa):
    c.set_source_rgba(1, 1, 1, alfa)
    for dx, dy, r in ((0, 0, 55), (60, -25, 65), (125, 0, 55), (60, 15, 55)):
        daire(c, x + dx * s, y + dy * s, r * s)
        c.fill()


def ev(c, x, yer, isik):
    """x: evin ortası, yer: tabanı"""
    w, h = 300, 230
    c.rectangle(x - w / 2, yer - h, w, h)
    doldur_kontur(c, hx("#f3e2c3"))
    c.move_to(x - w / 2 - 30, yer - h + 4)
    c.line_to(x, yer - h - 150)
    c.line_to(x + w / 2 + 30, yer - h + 4)
    c.close_path()
    doldur_kontur(c, hx("#c0392b"))
    c.rectangle(x - 30, yer - 120, 60, 120)
    doldur_kontur(c, hx("#8a5a3b"))
    pencere = hx("#ffe58a") if isik in ("gece", "aksam") else hx("#a9dcf5")
    for px in (x - 105, x + 60):
        c.rectangle(px, yer - 175, 50, 50)
        doldur_kontur(c, pencere, 5)


# ---------------------------------------------------------------- nesneler
def agac(c, x, yer, s, t, meyve=False, isik="gunduz"):
    koyu = isik == "gece"
    gov = hx("#7a4e2d") if not koyu else hx("#4a3424")
    c.move_to(x - 28 * s, yer)
    c.line_to(x - 18 * s, yer - 260 * s)
    c.line_to(x + 18 * s, yer - 260 * s)
    c.line_to(x + 28 * s, yer)
    c.close_path()
    doldur_kontur(c, gov, 6 * s + 2)
    yap = hx("#3f9a45") if not koyu else hx("#24502c")
    sal = math.sin(t * 1.3 + x) * 4 * s
    for dx, dy, r in ((-75, -280, 95), (75, -290, 95), (0, -380, 115), (-30, -250, 80), (40, -250, 80)):
        daire(c, x + dx * s + sal, yer + dy * s, r * s)
        doldur_kontur(c, yap, 6 * s + 2)
    c.set_source_rgba(1, 1, 1, 0.12)
    daire(c, x - 30 * s + sal, yer - 400 * s, 45 * s)
    c.fill()
    if meyve:
        for i, (dx, dy) in enumerate(((-90, -300), (60, -330), (-20, -420), (95, -260), (-50, -230), (20, -280))):
            daire(c, x + dx * s + sal, yer + dy * s, 16 * s)
            doldur_kontur(c, hx("#8b6b3d"), 3)


def fidan(c, x, yer, s, t):
    sal = math.sin(t * 2 + x) * 6 * s
    c.move_to(x, yer)
    c.curve_to(x, yer - 60 * s, x + sal, yer - 120 * s, x + sal, yer - 170 * s)
    c.set_source_rgb(*hx("#6b4a2b"))
    c.set_line_width(10 * s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()
    for i, (dy, yon) in enumerate(((-100, -1), (-130, 1), (-165, -1), (-175, 1))):
        cx, cy = x + sal * (abs(dy) / 170), yer + dy * s
        c.save()
        c.translate(cx, cy)
        c.rotate(yon * 0.7 + math.sin(t * 2.5 + i) * 0.08)
        c.scale(1, 0.5)
        daire(c, yon * 30 * s, 0, 30 * s)
        c.restore()
        doldur_kontur(c, hx("#5cbf4f"), 4)
    # toprak tümseği
    c.save()
    c.translate(x, yer)
    c.scale(1, 0.3)
    daire(c, 0, 0, 70 * s)
    c.restore()
    doldur_kontur(c, hx("#8a5a34"), 4)


def kaya(c, x, yer, s):
    c.move_to(x - 170 * s, yer)
    c.curve_to(x - 190 * s, yer - 120 * s, x - 90 * s, yer - 230 * s, x + 10 * s, yer - 220 * s)
    c.curve_to(x + 130 * s, yer - 215 * s, x + 200 * s, yer - 110 * s, x + 175 * s, yer)
    c.close_path()
    doldur_kontur(c, hx("#8e8a86"), 7)
    c.set_source_rgba(1, 1, 1, 0.18)
    c.move_to(x - 110 * s, yer - 120 * s)
    c.curve_to(x - 90 * s, yer - 180 * s, x - 20 * s, yer - 200 * s, x + 30 * s, yer - 195 * s)
    c.set_line_width(16 * s)
    c.stroke()
    c.set_source_rgba(*KONTUR, 0.5)
    c.set_line_width(4)
    c.move_to(x + 40 * s, yer - 60 * s)
    c.line_to(x + 80 * s, yer - 100 * s)
    c.line_to(x + 70 * s, yer - 140 * s)
    c.stroke()


def kese(c, x, yer, s, t, parilti=True):
    c.move_to(x - 55 * s, yer)
    c.curve_to(x - 75 * s, yer - 60 * s, x - 35 * s, yer - 95 * s, x - 15 * s, yer - 100 * s)
    c.line_to(x + 15 * s, yer - 100 * s)
    c.curve_to(x + 35 * s, yer - 95 * s, x + 75 * s, yer - 60 * s, x + 55 * s, yer)
    c.close_path()
    doldur_kontur(c, hx("#b5813f"), 5)
    c.rectangle(x - 22 * s, yer - 112 * s, 44 * s, 14 * s)
    doldur_kontur(c, hx("#7a4e2d"), 4)
    for i, dx in enumerate((-30, 5, 38)):
        daire(c, x + dx * s, yer - 108 * s - 10 * s, 14 * s)
        doldur_kontur(c, hx("#ffcf3a"), 3)
    if parilti:
        for i in range(4):
            a = t * 3 + i * 1.6
            px, py = x + math.cos(a) * 80 * s, yer - 70 * s + math.sin(a * 1.3) * 60 * s
            parilti_ciz(c, px, py, 10 + 6 * math.sin(t * 6 + i))


def parilti_ciz(c, x, y, r):
    c.set_source_rgba(1, 0.95, 0.6, 0.9)
    c.move_to(x, y - r)
    c.line_to(x + r * 0.25, y - r * 0.25)
    c.line_to(x + r, y)
    c.line_to(x + r * 0.25, y + r * 0.25)
    c.line_to(x, y + r)
    c.line_to(x - r * 0.25, y + r * 0.25)
    c.line_to(x - r, y)
    c.line_to(x - r * 0.25, y - r * 0.25)
    c.close_path()
    c.fill()


# Çitteki çivi yuvaları: sabit sırayla (her video aynı düzen), ilk n'si çivi, sökülenler delik
@lru_cache(maxsize=16)
def _civi_yerleri(sol, sag, ust):
    yer = []
    i = 0
    while len(yer) < 60 and i < 5000:
        x = sol + 40 + ((i * 97) % int(sag - sol - 80))
        ray = i % 4
        y = (ust + 72, ust + 192, ust + 132, ust + 250)[ray] + ((i * 31) % 18) - 9
        if all(abs(x - a) > 24 or abs(y - b) > 20 for a, b in yer):
            yer.append((x, y))
        i += 1
    return yer


def cit(c, x0, x1, yer, civi=0, delik=0, isik="gunduz", vurgu=0.0):
    """x0..x1 arası tahta çit. civi: çakılı çivi sayısı, delik: sökülmüş (delik kalan) sayısı.
    Sıra: yuvalar 0..delik-1 delik, delik..delik+civi-1 çivi."""
    ust = yer - 300
    tahta = hx("#c98d55") if isik != "gece" else hx("#7d5a3a")
    # yatay raylar
    for ry in (ust + 60, ust + 170):
        c.rectangle(x0 - 20, ry, x1 - x0 + 40, 50)
        doldur_kontur(c, karis(tahta, (0, 0, 0), 0.1), 5)
    # dikey tahtalar
    n = int((x1 - x0) / 95)
    for i in range(n + 1):
        px = x0 + i * (x1 - x0) / n
        c.move_to(px - 30, yer)
        c.line_to(px - 30, ust + 25)
        c.line_to(px, ust - 5)
        c.line_to(px + 30, ust + 25)
        c.line_to(px + 30, yer)
        c.close_path()
        doldur_kontur(c, tahta, 5)
        c.set_source_rgba(0, 0, 0, 0.12)
        c.set_line_width(3)
        c.move_to(px - 8, ust + 60)
        c.line_to(px - 6, yer - 30)
        c.stroke()
    yuvalar = _civi_yerleri(x0, x1, ust)
    for k, (cx, cy) in enumerate(yuvalar):
        if k < delik:
            c.set_source_rgba(0.12, 0.08, 0.06, 0.95)
            daire(c, cx, cy, 7)
            c.fill()
            if vurgu > 0:
                c.set_source_rgba(1, 0.3, 0.2, 0.75 * vurgu)
                c.set_line_width(4)
                daire(c, cx, cy, 16 + 4 * vurgu)
                c.stroke()
        elif k < delik + civi:
            c.set_source_rgba(0, 0, 0, 0.25)
            daire(c, cx + 3, cy + 4, 10)
            c.fill()
            daire(c, cx, cy, 10)
            doldur_kontur(c, hx("#b9c0c7"), 3)
            c.set_source_rgba(1, 1, 1, 0.6)
            daire(c, cx - 3, cy - 3, 3)
            c.fill()


# ---------------------------------------------------------------- karakterler
TIPLER = {
    "cocuk": dict(boy=0.68, ten="#f2c69b", sac="#4a2c1a", sac_tur="kisa", giysi="#e8553e", alt="#3b5b8f"),
    "kiz":   dict(boy=0.62, ten="#f2c69b", sac="#6b3a1e", sac_tur="uzun", giysi="#9b59b6", alt="#9b59b6"),
    "adam":  dict(boy=1.0, ten="#e8b88a", sac="#2e1f17", sac_tur="kisa", biyik=True, giysi="#3c8d6e", alt="#4a3b32"),
    "kadin": dict(boy=0.93, ten="#efc19a", sac="#3a2418", sac_tur="basortu", giysi="#d35d8a", alt="#d35d8a", kaftan=True),
    "yasli": dict(boy=0.92, ten="#e3b48c", sac="#e6e6e6", sac_tur="kel", sakal="uzun", giysi="#8c6d4f", alt="#5b4a3a",
                  kaftan=True, kambur=True, sapka="takke"),
    "padisah": dict(boy=1.02, ten="#e8b88a", sac="#2e1f17", sac_tur="kisa", sakal="kisa", giysi="#7b2d8e", alt="#7b2d8e",
                    kaftan=True, sapka="kavuk", kusak="#f1c40f"),
    "hoca":  dict(boy=0.96, ten="#e8b88a", sac="#cfcfcf", sac_tur="kel", sakal="uzun", giysi="#2f6f8f", alt="#2f6f8f",
                  kaftan=True, sapka="sarik"),
    "tuccar": dict(boy=1.0, ten="#e8b88a", sac="#2e1f17", sac_tur="kisa", biyik=True, giysi="#c0392b", alt="#c0392b",
                   kaftan=True, sapka="fes", gobek=True),
    "asker": dict(boy=1.02, ten="#e3b48c", sac="#2e1f17", sac_tur="kisa", biyik=True, giysi="#2c5aa0", alt="#2b2b2b",
                  sapka="kalpak"),
    "koylu": dict(boy=0.98, ten="#dfa97a", sac="#3a2418", sac_tur="kisa", biyik=True, giysi="#8a9a3a", alt="#5b4a3a",
                  sapka="kasket"),
}


def _uzuv(c, x1, y1, x2, y2, renk, kalin):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x1, y1)
    c.line_to(x2, y2)
    c.set_source_rgb(*KONTUR)
    c.set_line_width(kalin + 10)
    c.stroke_preserve()
    c.set_source_rgb(*renk)
    c.set_line_width(kalin)
    c.stroke()


def kisi(c, ozel, x, t, poz="dur", duygu="notr", yon=1, yuru_hiz=0.0, olcek=1.0, konus=False, nesne=None):
    """ozel: TIPLER'den tip + üzerine yazılan renkler. x: ayak ortası. yon: 1 sağa, -1 sola bakar."""
    k = dict(TIPLER[ozel.get("tip", "adam")])
    k.update({a: b for a, b in ozel.items() if a != "tip"})
    s = k["boy"] * olcek
    ten, giysi, alt = hx(k["ten"]), hx(k["giysi"]), hx(k["alt"])
    c.save()
    c.translate(x, YER)
    c.scale(yon * s, s)
    # zemin gölgesi
    c.save()
    c.scale(1, 0.18)
    daire(c, 0, 0, 90)
    c.restore()
    c.set_source_rgba(0, 0, 0, 0.18)
    c.fill()

    yuruyor = yuru_hiz > 0.01 or poz == "yuru"
    faz = t * (7.0 if yuruyor else 0)
    sek = abs(math.sin(faz)) * 10 if yuruyor else math.sin(t * 2.2) * 2.5
    egik = {"egil": 0.32, "itme": 0.25, "uzgun": 0.06}.get(poz, 0) + (0.14 if k.get("kambur") else 0)
    if poz == "egil":
        egik += math.sin(t * 5) * 0.04
    bacak = 150
    kalca_y = -bacak - sek
    # bacaklar
    aci = math.sin(faz) * 0.45 if yuruyor else 0
    for i, a in enumerate((aci, -aci)):
        ax, ay = math.sin(a) * bacak, -kalca_y - math.cos(a) * bacak
        bx = (-18 if i == 0 else 18)
        _uzuv(c, bx * 0.6, kalca_y, bx * 0.6 + ax, kalca_y + bacak * math.cos(a), alt, 34)
        # ayakkabı
        c.save()
        c.translate(bx * 0.6 + ax + 12, kalca_y + bacak * math.cos(a))
        c.scale(1, 0.55)
        daire(c, 0, 0, 26)
        c.restore()
        doldur_kontur(c, hx("#3a2a22"), 5)
    # gövde (kalçadan dönerek eğilir)
    c.save()
    c.translate(0, kalca_y)
    c.rotate(egik)
    gov = 190
    gw = 62 + (16 if k.get("gobek") else 0)
    if k.get("kaftan"):
        c.move_to(-gw - 14, 40 + bacak * 0.55)
        c.curve_to(-gw - 6, -40, -gw + 8, -gov + 30, -gw + 18, -gov)
        c.line_to(gw - 18, -gov)
        c.curve_to(gw - 8, -gov + 30, gw + 6, -40, gw + 14, 40 + bacak * 0.55)
        c.close_path()
    else:
        c.move_to(-gw + 4, 14)
        c.curve_to(-gw - 4, -60, -gw + 6, -gov + 30, -gw + 18, -gov)
        c.line_to(gw - 18, -gov)
        c.curve_to(gw - 6, -gov + 30, gw + 4, -60, gw - 4, 14)
        c.close_path()
    doldur_kontur(c, giysi, 7)
    if k.get("kusak"):
        c.rectangle(-gw + 2, -55, 2 * gw - 4, 26)
        doldur_kontur(c, hx(k["kusak"]), 5)
    elif not k.get("kaftan"):
        c.set_source_rgba(0, 0, 0, 0.15)
        c.rectangle(-gw + 6, -18, 2 * gw - 12, 14)
        c.fill()
    omuz_y = -gov + 22
    # kollar: (arka kol açısı, ön kol açısı) dikeyden, + öne doğru
    salla = math.sin(t * 1.8) * 0.05
    if poz in ("kucak", "itme"):
        kol = (1.3 + salla, 1.5 + salla)
    elif yuruyor:
        kol = (-math.sin(faz) * 0.5, math.sin(faz) * 0.5)
    elif poz == "cekic":
        vur = (t * 2.2) % 1.0
        kalk = 2.6 - 1.9 * yumusak(min(1, vur / 0.25)) if vur < 0.25 else 0.7 + 1.9 * yumusak((vur - 0.25) / 0.75)
        kol = (1.2, kalk)
    elif poz == "isaret":
        kol = (0.1 + salla, 1.55 + math.sin(t * 3) * 0.05)
    elif poz == "sevin":
        kol = (-2.5 + math.sin(t * 8) * 0.25, 2.5 + math.sin(t * 8 + 1) * 0.25)
    elif poz in ("kucak", "itme"):
        kol = (1.3 + salla, 1.5 + salla)
    elif poz == "egil":
        kol = (0.9 + math.sin(t * 5) * 0.15, 1.0 + math.sin(t * 5 + 0.5) * 0.15)
    elif poz == "uzgun":
        kol = (0.05, 0.1)
    elif poz == "dusun":
        kol = (0.15, 2.6)
    elif poz == "uzat":
        kol = (0.15 + salla, 1.2)
    else:
        kol = (-0.12 + salla, 0.12 - salla)
    kol_boy = 150
    el = []
    for i, a in enumerate(kol):
        ox = -gw + 26 if i == 0 else gw - 26
        if poz == "dusun" and i == 1:
            ex, ey = ox - 40, omuz_y - 30
        else:
            ex, ey = ox + math.sin(a) * kol_boy, omuz_y + math.cos(a) * kol_boy
        el.append((ex, ey, a))
        if i == 0:
            _uzuv(c, ox, omuz_y, ex, ey, karis(giysi, (0, 0, 0), 0.15), 30)
            daire(c, ex, ey, 17)
            doldur_kontur(c, ten, 5)
    # boyun + kafa
    c.save()
    bas_egik = {"uzgun": 0.25, "egil": 0.15, "dusun": -0.08}.get(poz, 0) + math.sin(t * 1.5) * 0.02
    c.translate(0, -gov - 6)
    c.rotate(bas_egik)
    _bas(c, k, t, duygu, konus)
    c.restore()
    # ön kol (kafanın önünde) + elde nesne
    ox = gw - 26
    ex, ey, a = el[1]
    _uzuv(c, ox, omuz_y, ex, ey, giysi, 30)
    if nesne == "cekic" or poz == "cekic":
        c.save()
        c.translate(ex, ey)
        c.rotate(-a + math.pi)
        c.rectangle(-7, -10, 14, 110)
        doldur_kontur(c, hx("#8a5a34"), 4)
        c.rectangle(-30, 92, 60, 30)
        doldur_kontur(c, hx("#6e7780"), 4)
        c.restore()
    elif nesne == "kese":
        c.save()
        c.translate(ex, ey + 70)
        c.scale(1 / s * 0.9, 1 / s * 0.9)
        kese(c, 0, 0, 0.7, t, parilti=False)
        c.restore()
    elif nesne == "fidan":
        c.save()
        c.translate(ex + 10, ey + 40)
        fidan(c, 0, 0, 0.6, t)
        c.restore()
    daire(c, ex, ey, 17)
    doldur_kontur(c, ten, 5)
    c.restore()  # gövde
    c.restore()  # kişi


def _bas(c, k, t, duygu, konus):
    ten, sac = hx(k["ten"]), hx(k["sac"])
    r = 64
    cy = -r + 6
    # boyun
    c.rectangle(-16, -14, 32, 26)
    doldur_kontur(c, karis(ten, (0, 0, 0), 0.08), 5)
    if k["sac_tur"] == "uzun":
        c.move_to(-r - 6, cy - 10)
        c.curve_to(-r - 20, cy + 70, -r + 4, cy + 110, -r + 30, cy + 120)
        c.line_to(r - 30, cy + 120)
        c.curve_to(r - 4, cy + 110, r + 20, cy + 70, r + 6, cy - 10)
        c.close_path()
        doldur_kontur(c, sac, 6)
    if k["sac_tur"] == "basortu":
        c.move_to(-r - 14, cy + 10)
        c.curve_to(-r - 20, cy + 90, -30, cy + 110, 0, cy + 112)
        c.curve_to(30, cy + 110, r + 20, cy + 90, r + 14, cy + 10)
        c.close_path()
        doldur_kontur(c, hx(k.get("ortu", "#e9d8a6")), 6)
    daire(c, 0, cy, r)
    doldur_kontur(c, ten, 7)
    # kulak
    daire(c, -r + 4, cy + 6, 14)
    doldur_kontur(c, ten, 5)
    if k["sac_tur"] in ("kisa", "uzun"):
        c.move_to(-r - 2, cy + 4)
        c.curve_to(-r - 8, cy - r - 10, r + 8, cy - r - 18, r + 4, cy - 6)
        c.curve_to(r - 10, cy - 30, 20, cy - 40, -10, cy - 34)
        c.curve_to(-30, cy - 30, -45, cy - 20, -r - 2, cy + 4)
        c.close_path()
        doldur_kontur(c, sac, 6)
    elif k["sac_tur"] == "basortu":
        c.move_to(-r - 10, cy + 18)
        c.curve_to(-r - 18, cy - r - 30, r + 18, cy - r - 30, r + 10, cy + 18)
        c.curve_to(r - 8, cy - 26, -r + 8, cy - 26, -r - 10, cy + 18)
        c.close_path()
        doldur_kontur(c, hx(k.get("ortu", "#e9d8a6")), 6)
    elif k["sac_tur"] == "kel":
        c.move_to(-r + 2, cy + 12)
        c.curve_to(-r - 6, cy - 6, -r + 6, cy - 22, -r + 14, cy - 18)
        c.set_source_rgb(*sac)
        c.set_line_width(14)
        c.stroke()
    # sakal / bıyık
    if k.get("sakal"):
        uzun = 60 if k["sakal"] == "uzun" else 26
        c.move_to(-r + 12, cy + 8)
        c.curve_to(-r + 16, cy + r + uzun * 0.6, -16, cy + r + uzun, 18, cy + r + uzun * 0.9)
        c.curve_to(40, cy + r + uzun * 0.6, r - 4, cy + 30, r - 6, cy + 8)
        c.curve_to(30, cy + 40, 0, cy + 44, -r + 12, cy + 8)
        c.close_path()
        doldur_kontur(c, sac, 5)
    # yüz (yon'a doğru: sağ yarıya kaymış)
    gx = 18
    goz_y = cy - 2
    kirp = (t * 0.31 + k["boy"]) % 1.0 < 0.035
    bak = 4
    for dx in (-14, 30):
        if kirp:
            c.move_to(gx + dx - 11, goz_y)
            c.line_to(gx + dx + 11, goz_y)
            c.set_source_rgb(*KONTUR)
            c.set_line_width(5)
            c.stroke()
        else:
            c.save()
            c.translate(gx + dx, goz_y)
            c.scale(1, 1.25)
            daire(c, 0, 0, 12)
            c.restore()
            doldur_kontur(c, (1, 1, 1), 3.5)
            c.set_source_rgb(*KONTUR)
            daire(c, gx + dx + bak, goz_y + 1, 6.5)
            c.fill()
            c.set_source_rgb(1, 1, 1)
            daire(c, gx + dx + bak + 2, goz_y - 2, 2)
            c.fill()
    # kaşlar
    c.set_source_rgb(*karis(sac, KONTUR, 0.5) if k["sac_tur"] != "kel" else KONTUR)
    c.set_line_width(6)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    kas = {"kizgin": (8, -6), "uzgun": (-8, 6), "saskin": (-6, -6), "mutlu": (-2, -2), "dusunceli": (4, -2)}.get(duygu, (0, 0))
    for i, dx in enumerate((-14, 30)):
        ic, dis = (kas[0], kas[1]) if i == 0 else (kas[0], kas[1])
        sol_y, sag_y = (goz_y - 22 + kas[1], goz_y - 22 + kas[0]) if i == 0 else (goz_y - 22 + kas[0], goz_y - 22 + kas[1])
        if duygu == "saskin":
            sol_y = sag_y = goz_y - 30
        c.move_to(gx + dx - 12, sol_y)
        c.line_to(gx + dx + 12, sag_y)
        c.stroke()
    # burun
    c.move_to(gx + 12, goz_y + 8)
    c.curve_to(gx + 30, goz_y + 22, gx + 26, goz_y + 30, gx + 12, goz_y + 30)
    c.set_source_rgba(*karis(ten, KONTUR, 0.55), 1)
    c.set_line_width(4)
    c.stroke()
    if k.get("biyik"):
        c.move_to(gx - 8, goz_y + 40)
        c.curve_to(gx + 5, goz_y + 30, gx + 25, goz_y + 30, gx + 40, goz_y + 40)
        c.curve_to(gx + 25, goz_y + 44, gx + 5, goz_y + 44, gx - 8, goz_y + 40)
        c.close_path()
        doldur_kontur(c, sac, 3)
    # yanaklar
    if k["boy"] < 0.8 or duygu == "mutlu":
        c.set_source_rgba(1, 0.45, 0.45, 0.28)
        daire(c, gx - 26, goz_y + 28, 11)
        daire(c, gx + 44, goz_y + 28, 9)
        c.fill()
    # ağız
    my = goz_y + 50
    acik = konus and (math.sin(t * 17) > -0.2)
    c.set_source_rgb(*KONTUR)
    c.set_line_width(5)
    if duygu == "saskin":
        c.save()
        c.translate(gx + 10, my)
        c.scale(1, 1.3)
        daire(c, 0, 0, 8)
        c.restore()
        doldur_kontur(c, hx("#7a2020"), 3)
    elif duygu in ("mutlu",) or (duygu == "notr" and not acik):
        c.move_to(gx - 8, my - 4)
        c.curve_to(gx, my + (12 if duygu == "mutlu" else 5), gx + 22, my + (12 if duygu == "mutlu" else 5), gx + 30, my - 4)
        if duygu == "mutlu":
            c.close_path()
            doldur_kontur(c, hx("#7a2020"), 4)
        else:
            c.stroke()
    elif duygu == "uzgun":
        c.move_to(gx - 4, my + 6)
        c.curve_to(gx + 4, my - 6, gx + 18, my - 6, gx + 26, my + 6)
        c.stroke()
    elif duygu == "kizgin":
        c.move_to(gx - 6, my + 2)
        c.line_to(gx + 28, my - 2)
        c.stroke()
        if acik:
            c.rectangle(gx - 4, my - 4, 30, 12)
            doldur_kontur(c, hx("#7a2020"), 3)
    else:
        c.move_to(gx - 4, my)
        c.line_to(gx + 26, my)
        c.stroke()
    if acik and duygu not in ("saskin", "kizgin", "mutlu"):
        c.save()
        c.translate(gx + 11, my + 2)
        c.scale(1, 0.7)
        daire(c, 0, 0, 10)
        c.restore()
        doldur_kontur(c, hx("#7a2020"), 3)
    # şapkalar
    sap = k.get("sapka")
    if sap == "takke":
        c.move_to(-r + 4, cy - 30)
        c.curve_to(-r + 4, cy - r - 20, r - 4, cy - r - 20, r - 4, cy - 30)
        c.close_path()
        doldur_kontur(c, hx("#f4efe3"), 5)
    elif sap == "kavuk":
        c.save()
        c.translate(0, cy - r + 4)
        c.scale(1.15, 0.85)
        daire(c, 0, -26, r)
        c.restore()
        doldur_kontur(c, hx("#fbf7ee"), 6)
        c.rectangle(-22, cy - r - 70, 44, 50)
        doldur_kontur(c, hx("#c0392b"), 5)
        daire(c, 0, cy - r - 20, 12)
        doldur_kontur(c, hx("#f1c40f"), 4)
    elif sap == "sarik":
        c.save()
        c.translate(0, cy - r + 14)
        c.scale(1.1, 0.6)
        daire(c, 0, -20, r)
        c.restore()
        doldur_kontur(c, hx("#fbf7ee"), 6)
    elif sap == "fes":
        c.move_to(-40, cy - r + 16)
        c.line_to(-32, cy - r - 50)
        c.line_to(32, cy - r - 50)
        c.line_to(40, cy - r + 16)
        c.close_path()
        doldur_kontur(c, hx("#b22222"), 5)
    elif sap == "kalpak":
        yuvarlak_dikdortgen(c, -r + 2, cy - r - 46, 2 * r - 4, 70, 18)
        doldur_kontur(c, hx("#3b2f2f"), 5)
    elif sap == "kasket":
        c.move_to(-r - 4, cy - 22)
        c.curve_to(-r, cy - r - 24, r, cy - r - 24, r + 4, cy - 22)
        c.close_path()
        doldur_kontur(c, hx("#5d5a52"), 5)
        c.move_to(r - 10, cy - 24)
        c.line_to(r + 40, cy - 16)
        c.line_to(r - 6, cy - 12)
        c.close_path()
        doldur_kontur(c, hx("#4a4740"), 4)


def sofra(c, x, yer, s, t):
    """Yer sofrası: pirinç tepsi, çorba kâsesi, ekmek; kâseden buhar yükselir."""
    c.save()
    c.translate(x, yer)
    c.scale(s, s)
    c.rectangle(-150, -70, 22, 70)
    doldur_kontur(c, hx("#8a5a34"), 5)
    c.rectangle(128, -70, 22, 70)
    doldur_kontur(c, hx("#8a5a34"), 5)
    c.save()
    c.scale(1, 0.28)
    daire(c, 0, -260, 190)
    c.restore()
    doldur_kontur(c, hx("#d4a537"), 6)
    c.save()
    c.scale(1, 0.28)
    daire(c, 0, -260, 160)
    c.restore()
    c.set_source_rgba(1, 1, 1, 0.18)
    c.fill()
    # kâse
    c.move_to(-60, -95)
    c.curve_to(-55, -40, 55, -40, 60, -95)
    c.close_path()
    doldur_kontur(c, hx("#f4efe3"), 5)
    c.save()
    c.scale(1, 0.3)
    daire(c, 0, -316, 58)
    c.restore()
    doldur_kontur(c, hx("#e67e22"), 4)
    # ekmek
    c.save()
    c.translate(100, -80)
    c.scale(1, 0.55)
    daire(c, 0, 0, 34)
    c.restore()
    doldur_kontur(c, hx("#d9a35b"), 4)
    # buhar
    c.set_line_width(5)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(3):
        faz = (t * 0.6 + i / 3) % 1.0
        c.set_source_rgba(1, 1, 1, 0.7 * (1 - faz))
        bx = -25 + i * 25
        c.move_to(bx, -110 - faz * 90)
        c.curve_to(bx + 15, -130 - faz * 90, bx - 15, -150 - faz * 90, bx, -170 - faz * 90)
        c.stroke()
    c.restore()


# ---------------------------------------------------------------- iç mekân (18 Ara 2026: aile dramları — gelin, kayınvalide)
DUVAR = {"gunduz": "#f3dfc1", "sabah": "#f6e4c8", "aksam": "#e9c39a", "gece": "#8a7a8f"}


def ic_mekan(c, tur, t, isik="gunduz"):
    """Ev içi: desenli duvar, pencere (dışarısı ışığa göre), perde, çerçeve, halı. Ayak hizası YER."""
    duvar = hx(DUVAR.get(isik, "#f3dfc1"))
    taban = YER - 60
    c.rectangle(0, 0, W, taban)
    c.set_source_rgb(*duvar)
    c.fill()
    # duvar kâğıdı: ince dikey çizgi + küçük çiçek noktaları
    c.set_source_rgba(*karis(duvar, (0.55, 0.3, 0.2), 0.18), 1)
    for x in range(0, W, 90):
        c.rectangle(x, 0, 6, taban)
        c.fill()
        for y in range(60, int(taban), 150):
            daire(c, x + 45, y + (x // 90 % 2) * 75, 7)
            c.fill()
    # lambri (alt duvar tahtası)
    c.rectangle(0, taban - 260, W, 260)
    doldur_kontur(c, karis(hx("#a0673c"), duvar, 0.15 if isik != "gece" else 0.0), 5)
    for x in range(40, W, 180):
        yuvarlak_dikdortgen(c, x, taban - 230, 130, 190, 10)
        c.set_source_rgba(0, 0, 0, 0.12)
        c.fill()
    # pencere
    px, py, pw, ph = 610, 600, 320, 400
    g1, g2 = hx(GOK[isik][0]), hx(GOK[isik][1])
    yuvarlak_dikdortgen(c, px, py, pw, ph, 14)
    gr = cairo.LinearGradient(0, py, 0, py + ph)
    gr.add_color_stop_rgb(0, *g1)
    gr.add_color_stop_rgb(1, *g2)
    c.set_source(gr)
    c.fill_preserve()
    c.set_source_rgb(*KONTUR)
    c.set_line_width(10)
    c.stroke()
    if isik == "gece":
        c.set_source_rgb(*hx("#fff6d5"))
        daire(c, px + 230, py + 110, 40)
        c.fill()
        c.set_source_rgb(*g1)
        daire(c, px + 248, py + 98, 36)
        c.fill()
    else:
        bulut(c, (px + 40 + t * 10) % (pw - 60) + px - 40, py + 120, 0.55, 0.9)
    c.set_source_rgb(*hx("#f4efe3"))
    c.rectangle(px + pw / 2 - 8, py, 16, ph)
    c.rectangle(px, py + ph / 2 - 8, pw, 16)
    c.fill()
    # perdeler (hafifçe dalgalanır)
    for yon in (-1, 1):
        x0 = px - 30 if yon < 0 else px + pw + 30
        c.move_to(x0, py - 40)
        dal = math.sin(t * 1.3) * 8
        c.line_to(x0 - yon * 110, py - 40)
        c.curve_to(x0 - yon * (60 + dal), py + 200, x0 - yon * (120 - dal), py + 360, x0 - yon * 70, py + ph + 40)
        c.line_to(x0, py + ph + 40)
        c.close_path()
        doldur_kontur(c, hx("#b8344a") if tur == "salon" else hx("#3e8e7e"), 5)
    c.rectangle(px - 70, py - 52, pw + 140, 18)
    doldur_kontur(c, hx("#6b4226"), 4)
    # çerçeve (aile fotoğrafı) / mutfakta raf + çaydanlık
    if tur == "salon":
        yuvarlak_dikdortgen(c, 200, 690, 210, 250, 10)
        doldur_kontur(c, hx("#c9973f"), 8)
        yuvarlak_dikdortgen(c, 225, 715, 160, 200, 6)
        c.set_source_rgb(*hx("#cfe3e8"))
        c.fill()
        for dx, boy in ((-35, 70), (35, 85)):
            c.set_source_rgb(*hx("#5a4a42"))
            daire(c, 305 + dx, 860 - boy, 20)
            c.fill()
            c.rectangle(305 + dx - 22, 880 - boy, 44, boy + 35)
            c.fill()
    else:
        c.rectangle(150, 860, 330, 22)
        doldur_kontur(c, hx("#6b4226"), 5)
        for i, renk in enumerate(("#c0392b", "#e6b33a", "#2f6f8f")):
            yuvarlak_dikdortgen(c, 175 + i * 100, 780, 70, 80, 12)
            doldur_kontur(c, hx(renk), 5)
    # zemin: tahta + halı
    c.rectangle(0, taban, W, H - taban)
    c.set_source_rgb(*hx("#9c6a43") if isik != "gece" else hx("#5e4433"))
    c.fill()
    c.set_source_rgba(0, 0, 0, 0.15)
    c.set_line_width(4)
    for y in range(int(taban) + 50, H, 70):
        c.move_to(0, y)
        c.line_to(W, y)
        c.stroke()
    c.save()
    c.translate(W / 2, YER + 40)
    c.scale(1, 0.32)
    daire(c, 0, 0, 470)
    c.restore()
    doldur_kontur(c, hx("#a8323e"), 6)
    c.save()
    c.translate(W / 2, YER + 40)
    c.scale(1, 0.32)
    daire(c, 0, 0, 380)
    c.restore()
    c.set_source_rgba(*hx("#e8b04b"), 0.55)
    c.set_line_width(8)
    c.stroke()
    if isik == "gece":   # tavandan sarı lamba ışığı
        r = cairo.RadialGradient(W / 2, 300, 20, W / 2, 300, 900)
        r.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.35)
        r.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
        c.rectangle(0, 0, W, H)
        c.set_source(r)
        c.fill()


def kirik_tabak(c, x, yer, s, t):
    """Yere düşüp kırılmış tabak parçaları."""
    c.save()
    c.translate(x, yer)
    c.scale(s, s)
    parca = ((-70, -8, 0.3), (-20, -2, -0.6), (35, -10, 1.1), (80, 0, -0.2), (5, 12, 0.7))
    for px, py, a in parca:
        c.save()
        c.translate(px, py)
        c.rotate(a)
        c.move_to(-26, 0)
        c.line_to(4, -16)
        c.line_to(28, 4)
        c.line_to(-6, 14)
        c.close_path()
        doldur_kontur(c, hx("#f4efe3"), 4)
        c.move_to(-18, 2)
        c.line_to(16, 2)
        c.set_source_rgb(*hx("#2f6f8f"))
        c.set_line_width(4)
        c.stroke()
        c.restore()
    c.restore()


def tahta_tabak(c, x, yer, s, t):
    """Oyulmuş tahta kâse (yerde)."""
    c.save()
    c.translate(x, yer)
    c.scale(s, s)
    c.move_to(-75, -55)
    c.curve_to(-70, 5, 70, 5, 75, -55)
    c.close_path()
    doldur_kontur(c, hx("#b07a45"), 6)
    c.save()
    c.scale(1, 0.25)
    daire(c, 0, -220, 75)
    c.restore()
    doldur_kontur(c, hx("#8a5a34"), 5)
    c.set_source_rgba(0, 0, 0, 0.18)
    c.set_line_width(3)
    for i in range(3):
        c.move_to(-50 + i * 15, -40 + i * 12)
        c.curve_to(-20, -30 + i * 12, 20, -30 + i * 12, 50 - i * 15, -40 + i * 12)
        c.stroke()
    # talaş
    for i in range(6):
        c.set_source_rgb(*hx("#d9b07a"))
        daire(c, -110 + i * 45 + math.sin(i * 3) * 10, 12 + (i % 2) * 8, 7)
        c.fill()
    c.restore()
