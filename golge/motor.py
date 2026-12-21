# Dedektif Gölge motoru (21 Ara 2026, Levent: "Kasa Kurgu için gölge dedektif sistemini kullanalım").
# Vaka metnini sahnelere çevirir ve siyah-beyaz gölge oyunu olarak çizer. Kısa (kisa.py) ve uzun (uzun.py) videonun ortak kalbi.
import math, os, re, sys
import numpy as np, cv2
from PIL import Image
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), KOK]
from cizgi import *
from kisi import kisiler, insan
import cizgi as Z

RENK = {"": KAG, "s": AMB, "k": KIR, "g": GRI}
SORU = {"katil": "KATİL KİM?", "hirsiz": "HIRSIZ KİM?"}; SUC = {"katil": "KATİL", "hirsiz": "HIRSIZ"}
def buyuk(s): return s.replace("i", "İ").replace("ı", "I").upper()
def sade(s): return re.sub(r"[^\wçğıöşü%]", "", s.replace("I", "ı").replace("İ", "i").lower())


# ---------- nesneler (simgeler/, MIT lisanslı Fluent Emoji) siyah-beyaz; ipucu sarı, suç kırmızı ----------
_n = {}
def _nesne(ad, renk):
    if (ad, renk) not in _n:
        im = Image.open(os.path.join(KOK, "simgeler", ad + ".webp")).convert("RGBA"); im = im.crop(im.getbbox()); q = 420 / max(im.size)
        a = np.asarray(im.resize((round(im.width * q), round(im.height * q)), Image.LANCZOS), np.float32) / 255; al = a[..., 3:]; g = (a[..., :3] @ np.array([.30, .59, .11], np.float32))
        lo, hi = np.percentile(g[al[..., 0] > .5], (3, 97)); g = np.clip((g - lo) / max(.12, hi - lo), 0, 1)
        if renk == "sil": rgb = np.full(g.shape + (3,), .03, np.float32)
        elif renk in ("s", "k"): c1 = np.array(AMB if renk == "s" else KIR, np.float32); u = g[..., None]; rgb = np.where(u < .6, c1 * (.22 + 1.3 * u), c1 + (1 - c1) * (u - .6) * 1.3)
        else: rgb = (.10 + .80 * g)[..., None] * np.array([1., 1., 1.03], np.float32)
        b = np.concatenate([np.clip(rgb, 0, 1)[..., ::-1] * al, al], -1); b = (b * 255).astype(np.uint8).copy(order="C")
        _n[ad, renk] = (cairo.ImageSurface.create_for_data(memoryview(b.reshape(-1)), cairo.FORMAT_ARGB32, b.shape[1], b.shape[0]), b)
    return _n[ad, renk]
def nesne(cv, ad, x, y, boy, renk="", rot=0., a=1., sx=1., sy=1., isik=0.):
    if boy < 1: return
    sf, b = _nesne(ad, renk); h, w = b.shape[:2]; q = boy / 420
    if isik:
        gr = cairo.RadialGradient(x, y, 10, x, y, boy * .85); col = AMB if renk != "k" else KIR; gr.add_color_stop_rgba(0, *col, .55 * isik); gr.add_color_stop_rgba(1, *col, 0); cv.g.set_source(gr); cv.g.new_path(); cv.g.arc(x, y, boy * .85, 0, 7); cv.g.fill()
    c = cv.c; c.save(); c.translate(x, y); c.rotate(rot); c.scale(q * sx, q * sy); c.set_source_surface(sf, -w / 2, -h / 2); c.paint_with_alpha(max(0., min(1., a))); c.restore()


# ---------- mekânlar (bir kez çizilir) ----------
def _isik(cx, cy, rx, ry, ic, dis, mavi=1.07):
    y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); r = ((x * 8 - cx) / rx) ** 2 + ((y * 8 - cy) / ry) ** 2; g = dis + (ic - dis) * np.exp(-r)
    return cv2.resize(np.stack([g * mavi, g, g * .97], -1), (W, H), interpolation=cv2.INTER_CUBIC)
def _ciz(f, im, bulan=0):
    cv = C(); f(cv); cv.sf.flush(); a = np.frombuffer(cv.sf.get_data(), np.uint8).reshape(H, W, 4).astype(np.float32)
    if bulan: a = cv2.GaussianBlur(a, (0, 0), bulan)
    return np.clip(im * (1 - a[..., 3:] / 255) + a[..., :3], 0, 255).astype(np.uint8)
def _zem(cv, y=1150, col=(.03, .03, .045)): box(cv, -10, y, W + 20, 900, 0, col, .94); line(cv, [(0, y), (W, y)], 6, GRI, .35)
def _pencere(cv, x, y, w, h, n=2, m=2):
    box(cv, x, y, w, h, 8, (.70, .74, .82), .72)
    for q in range(n + 1): line(cv, [(x + w * q / n, y), (x + w * q / n, y + h)], 13, SY)
    for q in range(m + 1): line(cv, [(x, y + h * q / m), (x + w, y + h * q / m)], 13, SY)
def m_perde():
    def f(cv): [line(cv, [(x, 0), (x + 14, 1170)], 20, (0, 0, 0), .10) for x in range(-20, 1120, 120)]; _zem(cv)
    return _ciz(f, _isik(540, 760, 620, 620, 178, 22), 5)
def m_koyu(): return np.clip(_isik(540, 760, 620, 620, 74, 12), 0, 255).astype(np.uint8)
def m_salon():
    def f(cv):
        _pencere(cv, 640, 380, 330, 480); box(cv, 110, 430, 260, 210, 8, SY); box(cv, 134, 454, 212, 162, 4, (.24, .24, .29)); ell(cv, 240, 560, 60, 56, SY); circ(cv, 240, 500, 28, SY)
        line(cv, [(470, 700), (470, 1150)], 14, SY); yol(cv, lambda c: (c.move_to(400, 700), c.line_to(540, 700), c.line_to(506, 600), c.line_to(434, 600), c.close_path()), (.55, .53, .46)); _zem(cv)
    return _ciz(f, _isik(640, 700, 560, 600, 125, 18), 2)
def m_dag():
    def f(cv):
        yol(cv, lambda c: (c.move_to(-20, 960), c.line_to(230, 560), c.line_to(400, 800), c.line_to(620, 500), c.line_to(860, 820), c.line_to(1000, 690), c.line_to(1100, 900), c.line_to(1100, 1200), c.line_to(-20, 1200), c.close_path()), (.20, .21, .27))
        for x, y in ((230, 560), (620, 500)): yol(cv, lambda c: (c.move_to(x, y), c.line_to(x + 62, y + 88), c.line_to(x + 18, y + 72), c.line_to(x - 12, y + 104), c.line_to(x - 54, y + 86), c.close_path()), KAG, .85)
        for i in range(9): x = 30 + 128 * i; h = 170 + 70 * rnd(i); [yol(cv, lambda c: (c.move_to(x, 1140 - h + q * h * .24), c.line_to(x + 44 + 14 * q, 1140 - h * .55 + q * h * .24), c.line_to(x - 44 - 14 * q, 1140 - h * .55 + q * h * .24), c.close_path())) for q in range(3)]
        box(cv, -10, 1120, W + 20, 900, 0, (.60, .62, .68)); 
        g = cairo.LinearGradient(0, 1120, 0, 1500); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, .02, .02, .03, .96); cv.c.set_source(g); cv.c.rectangle(0, 1120, W, 900); cv.c.fill()
    return _ciz(f, _isik(700, 460, 760, 620, 128, 24, 1.18), 1.2)      # ay hava() içinde: gündüz vakalarında görünmesin
def m_gol():
    im = mekan("dag").copy(); y0 = 1010; n = 330; ust = im[y0 - n:y0][::-1]; im[y0:y0 + n] = cv2.convertScaleAbs(ust, alpha=.62); im[y0 + n:] = (np.linspace(1, .25, H - y0 - n)[:, None, None] * im[y0 + n - 1:y0 + n].mean((0, 1)) * .5).astype(np.uint8)
    im[y0 - 3:y0 + 3] = 150; return im
def m_fener():
    def f(cv):
        c = cv.c; c.new_path(); c.move_to(300, 560); c.line_to(1100, 400); c.line_to(1100, 760); c.close_path(); c.set_source_rgba(1, .93, .70, .30); c.fill()
        box(cv, -10, 940, W + 20, 900, 0, (.10, .11, .16)); [line(cv, [(x, 975 + 34 * r), (x + 90, 975 + 34 * r)], 5, GRI, .30) for r in range(6) for x in range(-40 + 70 * (r % 2), W, 190)]
        yol(cv, lambda c: (c.move_to(-20, 1200), c.line_to(-20, 960), c.curve_to(120, 900, 420, 900, 560, 1010), c.line_to(640, 1200), c.close_path()))
        yol(cv, lambda c: (c.move_to(200, 950), c.line_to(240, 620), c.line_to(330, 620), c.line_to(370, 950), c.close_path()), (.78, .77, .74)); [yol(cv, lambda c: (c.move_to(233 - 11 * q, 680 + 90 * q), c.line_to(337 + 11 * q, 680 + 90 * q), c.line_to(342 + 11 * q, 725 + 90 * q), c.line_to(228 - 11 * q, 725 + 90 * q), c.close_path()), (.16, .16, .21)) for q in range(3)]
        box(cv, 216, 598, 138, 24, 5, SY); box(cv, 246, 520, 78, 80, 6, (1., .88, .5)); yol(cv, lambda c: (c.move_to(228, 522), c.line_to(285, 462), c.line_to(342, 522), c.close_path())); _zem(cv, 1200)
    return _ciz(f, _isik(620, 520, 760, 620, 92, 20, 1.2), 1.2)
def m_kulube():
    def f(cv):
        [line(cv, [(0, y), (W, y)], 5, SY, .55) for y in range(330, 1150, 82)]; _pencere(cv, 90, 420, 270, 300)
        box(cv, 690, 560, 300, 590, 14, (.07, .07, .09)); box(cv, 735, 760, 210, 230, 14, (.05, .05, .06)); line(cv, [(840, 560), (840, 250)], 70, (.07, .07, .09))
        [yol(cv, lambda c: (c.move_to(840 + dx - w, 985), c.curve_to(840 + dx - w, 900, 840 + dx, 900, 840 + dx, 985 - h), c.curve_to(840 + dx + w * .4, 900, 840 + dx + w, 930, 840 + dx + w, 985), c.close_path()), AMB, .9) for dx, w, h in ((-45, 38, 130), (40, 42, 160), (0, 40, 190))]; _zem(cv)
    return _ciz(f, _isik(780, 860, 560, 560, 120, 20), 1.5)
def m_sokak():
    def f(cv):
        for i, (x, w, h) in enumerate(((-20, 250, 660), (215, 210, 560), (700, 200, 610), (885, 240, 720))):
            box(cv, x, 1150 - h, w, h, 0, (.11, .11, .145)); [box(cv, x + 32 + q * 66, 1150 - h + 46 + r * 96, 38, 54, 3, (.85, .82, .70) if rnd(i * 31 + q * 7 + r) > .62 else (.05, .05, .07)) for q in range(int((w - 40) / 66)) for r in range(int((h - 60) / 96))]
        box(cv, 330, 770, 440, 380, 6, (.15, .15, .19)); box(cv, 362, 870, 236, 230, 4, (.72, .74, .80), .8); box(cv, 630, 860, 110, 290, 4, SY)
        [yol(cv, lambda c: (c.move_to(316 + q * 78, 770), c.line_to(394 + q * 78, 770), c.line_to(394 + q * 78, 830), c.curve_to(394 + q * 78, 862, 316 + q * 78, 862, 316 + q * 78, 830), c.close_path()), KAG if q % 2 else (.30, .30, .36), .9) for q in range(6)]; _zem(cv)
    return _ciz(f, _isik(540, 560, 640, 620, 118, 26, 1.12), 1.2)
def m_ofis():
    def f(cv):
        box(cv, 90, 360, 900, 520, 6, (.30, .32, .40))
        for i in range(8): h = 160 + 260 * rnd(i + 3); box(cv, 100 + i * 112, 880 - h, 96, h, 0, (.10, .10, .14)); [box(cv, 114 + i * 112 + q * 26, 894 - h + r * 36, 13, 18, 1, (.90, .84, .62), .9) for q in range(3) for r in range(int((h - 20) / 36)) if rnd(i * 9 + q * 5 + r) > .45]
        [line(cv, [(x, 360), (x, 880)], 14, SY) for x in (90, 390, 690, 990)]; [line(cv, [(90, y), (990, y)], 5, SY, .35) for y in range(372, 520, 18)]; line(cv, [(80, 880), (1000, 880)], 18, SY)
        box(cv, 130, 1010, 820, 26, 5, SY); [line(cv, [(x, 1030), (x, 1150)], 18, SY) for x in (170, 910)]; _zem(cv)
    return _ciz(f, _isik(540, 640, 620, 560, 92, 16), 1.5)
def m_apartman():
    def f(cv):
        box(cv, 130, 330, 820, 830, 4, (.13, .13, .17))
        for r in range(4):
            for q in range(4): x, y = 176 + q * 192, 372 + r * 176; on = rnd(q * 5 + r * 3 + 2) > .45; box(cv, x, y, 124, 112, 4, (.93, .86, .66) if on else (.05, .05, .07), .92); line(cv, [(x + 62, y), (x + 62, y + 112)], 6, SY); box(cv, x - 10, y + 112, 144, 13, 2, (.26, .26, .32))
        box(cv, 470, 1010, 140, 150, 4, SY); circ(cv, 588, 1090, 6, AMB); _zem(cv)
    return _ciz(f, _isik(540, 560, 660, 620, 100, 20, 1.15), 1.2)
def m_mutfak():
    def f(cv):
        [line(cv, [(x, 340), (x, 900)], 3, SY, .4) for x in range(0, W, 90)]; [line(cv, [(0, y), (W, y)], 3, SY, .4) for y in range(340, 900, 90)]
        box(cv, 60, 480, 420, 18, 3, SY); [box(cv, 90 + 96 * q, 480 - 90 - 18 * (q % 2), 62, 90 + 18 * (q % 2), 12, (.26, .26, .31)) for q in range(4)]
        yol(cv, lambda c: (c.move_to(640, 330), c.line_to(860, 330), c.line_to(960, 560), c.line_to(540, 560), c.close_path()), (.10, .10, .13)); [line(cv, [(x, 600), (x, 690 + 26 * (x % 3))], 11, SY) for x in (130, 210, 290, 370)]
        box(cv, -10, 900, W + 20, 34, 0, (.45, .45, .50)); box(cv, -10, 934, W + 20, 230, 0, (.09, .09, .12)); [box(cv, 40 + 260 * q, 962, 220, 170, 6, (.12, .12, .16), 1, SY, 6) for q in range(4)]; _zem(cv)
    return _ciz(f, _isik(700, 700, 560, 560, 128, 22), 1.4)
def m_otel():
    def f(cv):
        for x in (60, 330, 670, 940): box(cv, x - 34, 380, 90, 770, 6, (.17, .17, .22)); box(cv, x - 54, 350, 130, 40, 6, (.26, .26, .32))
        [circ(cv, 540 + q * 62, 420 + 26 * abs(q), 13, AMB, .9) for q in (-2, -1, 0, 1, 2)]; line(cv, [(540, 250), (540, 400)], 7, SY); line(cv, [(410, 440), (540, 400), (670, 440)], 9, SY)
        box(cv, 200, 960, 680, 190, 10, (.08, .08, .11)); box(cv, 180, 940, 720, 30, 6, (.36, .36, .42)); [circ(cv, 420 + 40 * (q % 7), 640 + 48 * (q // 7), 8, GRI, .8) for q in range(21)]; box(cv, 385, 600, 310, 190, 8, (.05, .05, .07), .5, GRI, 4); _zem(cv)
    return _ciz(f, _isik(540, 640, 600, 620, 122, 20), 1.4)
def m_avm():
    def f(cv):
        for q in range(3): box(cv, 40 + q * 345, 640, 310, 510, 8, (.11, .11, .15)); box(cv, 66 + q * 345, 740, 258, 330, 4, (.74, .76, .82), .72); box(cv, 66 + q * 345, 662, 258, 56, 6, (.30, .30, .36))
        yol(cv, lambda c: (c.move_to(-10, 600), c.line_to(1090, 380), c.line_to(1090, 460), c.line_to(-10, 680), c.close_path()), (.08, .08, .11)); [line(cv, [(q * 60, 588 - q * 12), (q * 60, 520 - q * 12)], 6, SY) for q in range(19)]; line(cv, [(-10, 522), (1090, 302)], 13, SY); _zem(cv)
    return _ciz(f, _isik(540, 760, 640, 560, 128, 24), 1.4)
MEKAN = {k[2:]: f for k, f in list(globals().items()) if k.startswith("m_")}
IC = {"salon", "kulube", "ofis", "mutfak", "otel", "avm", "perde", "koyu"}
_m = {}
def mekan(ad, kis=1.):
    if (ad, kis) not in _m: _m[ad, kis] = MEKAN.get(ad, m_salon)() if kis == 1 else cv2.convertScaleAbs(mekan(ad), alpha=kis)
    return _m[ad, kis]
MEK = [("dağ ev", "kulube"), ("kulübe", "kulube"), ("kayak", "dag"), ("yayla", "dag"), ("dağ", "dag"), ("kamp", "dag"), ("ofis", "ofis"), ("şirket", "ofis"), ("yurt", "apartman"), ("apartman", "apartman"), ("site", "apartman"), ("daire", "apartman"),
       ("mutfak", "mutfak"), ("fırın", "mutfak"), ("lokanta", "mutfak"), ("restoran", "mutfak"), ("otel", "otel"), ("lobi", "otel"), ("avm", "avm"), ("mağaza", "avm"), ("market", "avm"), ("müze", "otel"), ("sokak", "sokak"), ("dükkân", "sokak"), ("saatçi", "sokak"), ("kuyumcu", "sokak"), ("kafe", "sokak"), ("pazar", "sokak"), ("konak", "salon"), ("ev", "salon")]
def mekan_bul(v):
    a = " " + (v.get("olay", "") + " " + v.get("detay", "")).replace("I", "ı").replace("İ", "i").lower(); y = [(a.find(" " + k), m) for k, m in MEK if " " + k in a]; return min(y)[1] if y else "salon"
def hava_bul(v):
    a = (v.get("olay", "") + v.get("detay", "")).lower()
    return "kar" if re.search(r"\bkar(lı|ı|ın|da)?\b|kayak", a) else "yagmur" if "yağmur" in a and "yağmur düşmedi" not in a and "damla yağmur" not in a else "gunes" if re.search("güneş|sıcakt|temmuz|ağustos", a) else ""
def hava(cv, tur, t):
    if tur == "kar": [circ(cv, (rnd(i) * 1180 + 40 * math.sin(t * .8 + i) - 30 * t) % 1140 - 30, (rnd(i + 40) * 1000 + t * (90 + 110 * rnd(i + 9))) % 960 + 240, 3 + 6 * rnd(i + 5), KAG, .85) for i in range(70)]
    elif tur == "yagmur": [line(cv, [(x, y), (x - 9, y + 52)], 3, (.75, .8, .9), .35) for i in range(60) for x, y in [(rnd(i + 30) * 1180 - 30, (rnd(i) * 960 + t * (1300 + 500 * rnd(i + 7))) % 960 + 220)]]
    elif tur == "gunes":
        x, y = 905, 480; circ(cv, x, y, 74, AMB, 1, 0, .9); [line(cv, [(x + 108 * math.cos(q), y + 108 * math.sin(q)), (x + (150 + 14 * math.sin(t * 4 + k)) * math.cos(q), y + (150 + 14 * math.sin(t * 4 + k)) * math.sin(q))], 11, AMB) for k in range(12) for q in [k * math.pi / 6 + t * .25]]
def ay(cv, mek, V, a=1.):
    if mek in ("dag", "fener") and not V.gunduz: circ(cv, 830, 430, 70, (.95 * a, .96 * a, .98 * a))
GREN = [cv2.resize(np.random.default_rng(5 + q).integers(0, 10, (H // 2, W // 2), np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)[..., None].repeat(3, 2) for q in range(6)]


# ---------- parçalar ----------
def damga(cv, x, y, t, s, col=KIR, rot=-.12, boy=92):
    if t <= 0: return
    g = tw(cv, s, boy) / 2 + 46
    with tr(cv, x, y, rot, 1.6 - .6 * eo(pr(t, 0, .16))): box(cv, -g, -boy * .82, 2 * g, boy * 1.64, 12, (.03, .03, .05), .92, col, 10, .5); text(cv, s, 0, 0, boy, col, 1, isik=.4)
def bas_(cv, s, t, col=KAG, y=262, boy=132):
    if t < 0: return
    with tr(cv, 540, y, 0, .7 + .3 * back(pr(t, 0, .26))): text(cv, s, 0, 0, boy, col, eo(pr(t, 0, .1)), isik=0 if col in (KAG, GRI) else .5, ol=15, maxw=980)
def supheli(cv, o, x, y, s, t, hv=.08, **k):
    with tr(cv, x, y + 3 * math.sin(t * 2 + x), .014 * math.sin(t * 1.7 + x), s): insan(cv, o, t, **k)
def zemin_kapat(cv, y=1190, col=(.045, .045, .06)): box(cv, -20, y, W + 40, 900, 0, col); line(cv, [(0, y), (W, y)], 8, GRI, .45)
def buyutec(cv, x, y, r=165, a=1.):
    line(cv, [(x + r * .72, y + r * .72), (x + r * 1.75, y + r * 1.75)], 38, SY, a); line(cv, [(x + r * .74, y + r * .74), (x + r * 1.0, y + r * 1.0)], 24, GRI, a); circ(cv, x, y, r, (.8, .88, 1), .10 * a); circ(cv, x, y, r, KAG, a, 17); circ(cv, x, y, r - 26, (1, 1, 1), .5 * a, 8, 0, math.pi * 1.08, math.pi * 1.34)
def eldiven(cv, x, y, sik):
    """sağdan uzanan hırsız eli; (x,y) = parmak ucu"""
    line(cv, [(x + 120, y + 14), (1240, y + 90)], 118, SY); line(cv, [(x + 150, y - 46), (x + 162, y + 88)], 26, GRI); ell(cv, x + 92, y + 12, 66, 58, (.12, .12, .15))
    for q, dy in enumerate((-40, -14, 14)): line(cv, [(x + 70, y + dy), (x + 8 - 22 * (1 - sik), y + dy * (1.5 - .6 * sik))], 28, (.12, .12, .15))
    line(cv, [(x + 82, y + 46), (x + 20, y + 62 - 22 * sik)], 30, (.12, .12, .15))
def yerlesim(n): return {1: [(540, 770, 470)], 2: [(290, 770, 350), (790, 770, 350)], 3: [(200, 780, 270), (540, 740, 300), (880, 780, 270)]}[max(1, min(3, n))]
def etiket(cv, s, x, y, col=KAG, a=1., boy=50, enk=470):
    if a <= 0: return
    b = min(boy, boy * (enk - 50) / max(1, tw(cv, s, boy))); g = tw(cv, s, b)
    with tr(cv, x, y, 0, a): box(cv, -g / 2 - 28, -42, g + 56, 84, 20, (.05, .05, .07), .95, col, 6); text(cv, s, 0, 0, b, col)


class Vaka:
    def __init__(s, v):
        s.v = v; s.k = kisiler(v); g = v.get("golge") or {}; s.mek = g.get("mekan") or mekan_bul(v); s.hava = g.get("hava", hava_bul(v)); s.gunduz = g.get("gunduz", s.hava == "gunes" or bool(re.search(r"sabah|öğle|öğlen|\b(0[6-9]|1[0-6]):\d\d", v.get("olay", "")))); s.tur = v.get("tur", "suclu"); s.suc = v["dogru"]
        s.ad = [buyuk(x["ad"]) for x in v["supheliler"]]; s.nes = [x.get("nesne") for x in v["supheliler"]]


# ---------- sahneler: f(cv, V, S, t, d) -> (arka plan, şimşek) ; S = satır sözlüğü, S["kel"] kelime zamanları ----------
def an(S, k, i=0):
    """k: kelime parçası → o kelimenin başlangıcı; '' → 0; bulunamazsa sahnenin ortası"""
    if not k: return 0.
    if isinstance(k, (int, float)): return S["kel"][min(int(k), len(S["kel"]) - 1)][1] - .05
    a = sade(k); return next((w[1] - .05 for w in S["kel"] if sade(w[0]).startswith(a)), S["sure"] * .5)
def baslik(cv, S, t):
    son = [(an(S, z), y, r) for y, z, *r in S.get("yazi", []) if t >= an(S, z)]
    if son: z, y, r = son[-1]; bas_(cv, y, t - z, RENK[r[0] if r else ""])
def nesneler(cv, S, t, sallan=1.):
    L = S.get("nesne", []); yer = yerlesim(len(L))
    for j, n in enumerate(L):
        ad, z, r, et, ef = (list(n) + ["", "", "", ""])[:5]; z = an(S, z) if z else .05 + .16 * j; x, y, b = yer[j]; e = back(pr(t, z, .32)); u = max(0, t - z)
        if e <= 0: continue
        rot = .035 * math.sin(t * 2.2 + j) * sallan; sx = sy = 1.; dy = 7 * math.sin(t * 2.6 + j * 2)
        if ef == "eri": q = eio(pr(u, .5, 1.6)); sx, sy = 1 + .35 * q, 1 - .55 * q; dy = b * .24 * q; ell(cv, x, y + b * .5, b * .62 * q, b * .10 * q, (.34, .33, .33)); [ell(cv, x + b * dx, y + b * (.2 + .32 * ((u * .7 + dx) % 1)), 11, 17, (.55, .54, .52), q) for dx in (-.32, -.05, .27)]
        elif ef == "patla":
            q = (u % 1.1) / 1.1; rot += .12 * math.sin(t * 40) * float(q < .3); [line(cv, [(x + math.cos(p) * b * (.42 + .35 * q), y + math.sin(p) * b * (.42 + .35 * q)), (x + math.cos(p) * b * (.55 + .45 * q), y + math.sin(p) * b * (.55 + .45 * q))], 14, AMB, 1 - q, .6) for p in np.arange(0, 6.28, .628)]
        elif ef == "uc": dy = -190 * eio(pr(u, .3, 1.4)) + 9 * math.sin(t * 3); 
        elif ef == "dus": dy = -170 + 330 * eio(pr(u, .3, 1.4)) + 6 * math.sin(t * 3)
        elif ef == "titre": rot += .07 * math.sin(t * 34)
        elif ef == "don": rot = t * 1.6
        elif ef == "dagil": [circ(cv, x + b * (rnd(i) - .5) * (1 + .5 * q), y + b * .1 + b * .75 * q, 5 + 7 * rnd(i + 9), KAG, 1 - q) for i in range(26) for q in [(u * .6 + rnd(i + 4)) % 1]]
        nesne(cv, ad, x, y + dy, b * e, r if r in ("s", "k") else "", rot, 1, sx, sy, isik=.8 if r else 0)
        if ef == "carpi": q = pr(u, .45, .3); w = b * .42; [line(cv, [(x - w, y - w * h_), (x - w + 2 * w * cl(q * 2 - k_), y - w * h_ + 2 * w * h_ * cl(q * 2 - k_))], 26, KIR, 1, .8) for k_, h_ in ((0, 1), (1, -1)) if q * 2 > k_]
        if et: etiket(cv, et, x, y + b * .5 + 78, RENK[r] if r else KAG, back(pr(u, .15, .25)), 56, {1: 900, 2: 470, 3: 320}[min(3, len(L))])

def s_kanca(cv, V, S, t, d):
    z = an(S, S.get("vur", "biri"))
    for i, x in enumerate((205, 540, 875)): supheli(cv, V.k[i], x, 1050, 1.42 * back(pr(t, -.2 + .09 * i, .3)), t, bx=(.8, 0, -.8)[i] if t > z else 0, kas=-.5 if t > z else 0, goz=1.2 if t > z else 1)
    zemin_kapat(cv, 1205); L = S.get("nesne")
    if L: nesne(cv, L[0][0], 540, 560, 300 * back(pr(t, .1, .35)), "s", .06 * math.sin(t * 3), isik=1)
    baslik(cv, S, t); return mekan("perde"), simsek(t, z)
def s_yer(cv, V, S, t, d):
    ic = S.get("mekan") or V.mek; ay(cv, ic, V); hava(cv, V.hava if ic not in IC or V.hava == "gunes" and ic == "sokak" else "", t); c = S.get("cal"); L = S.get("nesne", [])
    if ic in IC and V.hava == "kar": pass
    if c and L:
        z = an(S, c); u = t - z; gel = eio(pr(u, -.55, .5)); git = eio(pr(u, .12, .55)); x = 540 + 900 * git
        yol(cv, lambda c: (c.move_to(480, 300), c.line_to(600, 300), c.line_to(860, 1100), c.line_to(220, 1100), c.close_path()), (.95, .95, .88), .13)
        box(cv, 350, 985, 380, 200, 10, (.07, .07, .09), 1, GRI, 4); box(cv, 325, 960, 430, 34, 8, (.30, .30, .35))
        if u > .4: [circ(cv, 540, 780, 150, KAG, .8 * pr(u, .4, .2), 7, 0, q * .42, q * .42 + .22) for q in range(15)]; text(cv, "?", 540, 780, 190, KIR, pr(u, .4, .2), isik=.6)
        nesne(cv, L[0][0], x, 790 - 30 * git, 330 * back(pr(t, 0, .3)), L[0][2] if len(L[0]) > 2 else "s", .05 * math.sin(t * 2), 1 - pr(git, .9, .1), isik=.8 * (1 - git))
        if gel > 0 and git < 1: eldiven(cv, mix(1180, 640, gel) + 900 * git, 790 - 30 * git, pr(u, -.1, .15))
        baslik(cv, S, t); return mekan(ic, .8), simsek(t, z) * .7
    nesneler(cv, S, t); baslik(cv, S, t); return mekan(ic, .62 if L else 1.), 0
def s_ifade(cv, V, S, t, d):
    i = S["i"]; ga = eo(pr(t, 0, .32)); N = S.get("nesne", []); nx = 865 if i != 1 else 215; ter = float(S.get("ter", 0)) * pr(t, d * .5, .4)      # suçluya özel ipucu verme: ter yalnız senaryoda istenirse
    ay(cv, V.mek, V, .5); konus = t < S["kel"][-1][2]; bak = (nx - 540) / 420 if t % 2.2 > 1.3 and N else math.sin(t * 1.3) * .35
    supheli(cv, V.k[i], 540 - 60 * (1 if N and nx > 540 else -1 if N else 0) + (1 - ga) * (-620 if i != 2 else 620), 1010, 2.4, t, bx=bak, by=.4 if N and abs(bak) > .5 else -.05, kas=S.get("kas", (.2, -.4, .3)[i]), hal="konus" if konus else "", ter=ter)
    zemin_kapat(cv)
    for q, n in enumerate(N[:1]): nesne(cv, n[0], nx, 1085, 250 * back(pr(t, an(S, n[1]) if len(n) > 1 and n[1] else .35, .3)), n[2] if len(n) > 2 else "", .03 * math.sin(t * 2))
    harf(cv, 150, 212, "ABC"[i], back(pr(t, 0, .3)), r=60); text(cv, V.ad[i], 236, 200 if S.get("rol") else 212, 112, KAG, ga, anchor=0, ol=14, maxw=790)
    if S.get("rol"): text(cv, S["rol"], 240, 278, 44, GRI, ga, F2, anchor=0, ol=8)
    if S.get("soz"): text(cv, "“" + S["soz"] + "”", 540, 372, 62, KAG, eo(pr(t, min(.7, d * .3), .3)), F2, ol=13, maxw=990)
    return mekan(V.mek, .5), 0
def s_ipucu(cv, V, S, t, d):
    n = len(S.get("nesne", [])); u = t * 1.1; ilk = min([an(S, q[1]) if len(q) > 1 and q[1] else .05 for q in S.get("nesne", [])] or [0])
    if n > 1:       # açılmamış kanıtlar: kesik çizgili "?" kutuları
        for j, q in enumerate(S["nesne"]):
            x, y, b = yerlesim(n)[j]; k = 1 - pr(t, an(S, q[1]) if len(q) > 1 and q[1] else .05, .2)
            if k > 0: [circ(cv, x, y, b * .42, GRI, .75 * k, 6, 0, r_ * .52, r_ * .52 + .28) for r_ in range(12)]; text(cv, "?", x, y, b * .5, GRI, .8 * k)
    nesneler(cv, S, t); Y = yerlesim(max(1, n)); L = S.get("nesne", []); hed = 0
    for j, q in enumerate(L):
        if t > (an(S, q[1]) if len(q) > 1 and q[1] else .3 * j): hed = j
    x, y, b = Y[hed]; q = eo(pr(t, d * .45, .5)); buyutec(cv, x + (1 - q) * 210 * math.cos(u * 1.4) + 14, y + (1 - q) * 110 * math.sin(u * 2.1), b * .5, eo(pr(t, ilk + .15, .3)) * .95)
    if S.get("no"): etiket(cv, f"İPUCU {S['no']}", 540, 402, GRI, back(pr(t, .0, .25)), 44)
    baslik(cv, S, t); return mekan("koyu"), 0
def s_acikla(cv, V, S, t, d): nesneler(cv, S, t); baslik(cv, S, t); return mekan("koyu"), 0
def sayac(cv, u, n, y=470):
    if 0 <= u < n: k = n - int(u); f = u % 1; circ(cv, 540, y, 82, SY, .9); circ(cv, 540, y, 82, (.3, .3, .36), 1, 16); circ(cv, 540, y, 82, AMB, 1, 16, .6, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - f)); text(cv, str(k), 540, y, 104 * (1.25 - .25 * eo(pr(f, 0, .2))), KAG)
def s_soru(cv, V, S, t, d):
    q = an(S, S.get("vur", "kim")) - .1 if S.get("dedektif", 1) else 0; son = S["kel"][-1][2] + .15
    if t < q:
        yol(cv, lambda c: (c.move_to(360, 400), c.line_to(720, 400), c.line_to(720, 1120), c.line_to(960, 1500), c.line_to(120, 1500), c.line_to(360, 1120), c.close_path()), (.80, .82, .88), .55); k = eio(pr(t, 0, q * .7)); dedektif(cv, 540, mix(1090, 1190, k), mix(.8, 1.36, k), t, t * 11 if k < 1 else 0, .8 * float(k >= 1)); baslik(cv, S, t); return mekan("koyu"), 0
    for i, x in enumerate((190, 540, 890)):
        e = back(pr(t, q + .08 * i, .28)); supheli(cv, V.k[i], x, 960, 1.32 * e, t, bx=(.5, 0, -.5)[i])
    zemin_kapat(cv, 1050)
    for i, x in enumerate((190, 540, 890)):
        e = back(pr(t, q + .2 + .08 * i, .28)); g = tw(cv, V.ad[i], 56); b = min(56, 56 * 212 / g); g = min(g, 212); x0 = x - (g + 96) / 2; harf(cv, x0 + 40, 1106, "ABC"[i], e, r=40); text(cv, V.ad[i], x0 + 92, 1106, b, KAG, cl(e), anchor=0, ol=8)
        if V.nes[i]: nesne(cv, V.nes[i], x, 1262, 170 * e, "", .03 * math.sin(t * 2 + i))
    bas_(cv, SORU.get(V.tur, "SUÇLU KİM?"), t - q, KAG, boy=150); sayac(cv, t - son, S.get("say", 5)); return mekan("perde"), 0
def s_suclu(cv, V, S, t, d):
    z = an(S, S.get("vur", 0)); i = V.suc; e = back(pr(t, z, .3))
    for j, x in enumerate((190, 540, 890)):
        k = eo(pr(t, z, .4)); 
        if j != i: supheli(cv, V.k[j], x + (k * -900 if x < 540 or (x == 540 and i == 2) else k * 900), 1010, 1.32, t, hal="sok" if t > z else "")
    x = mix((190, 540, 890)[i], 540, eo(pr(t, z, .4))); s = mix(1.32, 2.55, eo(pr(t, z, .4)))
    if t > z: gr = cairo.RadialGradient(x, 860, 40, x, 860, 520); gr.add_color_stop_rgba(0, *KIR, .46 + .06 * math.sin(t * 9)); gr.add_color_stop_rgba(1, *KIR, 0); cv.g.set_source(gr); cv.g.paint()
    supheli(cv, V.k[i], x, mix(1010, 1030, e), s, t, bx=.9 * math.sin(t * 5) if t > z + .5 else 0, hal="sok" if t > z else "", kas=-.8 if t > z else 0, ter=float(t > z))
    zemin_kapat(cv, 1195); 
    if t > z: bas_(cv, V.ad[i] + "!", t - z, KIR, boy=176)
    elif z > .8: bas_(cv, SORU.get(V.tur, "SUÇLU KİM?"), t, GRI, boy=120)
    if S.get("yazi"): S2 = [y for y in S["yazi"] if t >= an(S, y[1])]; [bas_(cv, y[0], t - an(S, y[1]), RENK[(y + [""])[2]], 420, 78) for y in S2[-1:]]
    return mekan("perde"), simsek(t, z)
def s_masum(cv, V, S, t, d):
    i = S["i"]; z = an(S, S.get("vur", "")) if S.get("vur") else d * .45; N = S.get("nesne", []); ga = eo(pr(t, 0, .3)); x = 540 if not N else 350
    supheli(cv, V.k[i], x - 600 * (1 - ga), 1010, 2.1, t, bx=.6 if N else 0, by=.1, hal="sirit" if t > z else ""); zemin_kapat(cv)
    if N: nesne(cv, N[0][0], 800, 760, 300 * back(pr(t, .2, .3)), "", .04 * math.sin(t * 2)); etiket(cv, N[0][3], 800, 985, KAG, back(pr(t, .4, .3)), 48, 460) if len(N[0]) > 3 and N[0][3] else None
    harf(cv, 150, 212, "ABC"[i], ga, r=60); text(cv, V.ad[i], 236, 212, 112, KAG, ga, anchor=0, ol=14, maxw=790); suc = i == V.suc
    damga(cv, 760 if not N else 780, 480, t - z, "YALAN" if suc else "TEMİZ", KIR if suc else KAG); return mekan(V.mek, .5), 0
def s_kapanis(cv, V, S, t, d):
    p = an(S, S.get("vur", 1)); q = an(S, S.get("vur2", "kaç"))
    supheli(cv, V.k[V.suc], 330, 1040, 1.75, t, bx=.7 if t < p else 0, by=0 if t < p else .7, kas=-.8, hal="sok" if t < p + .6 else ""); zemin_kapat(cv, 1185)
    u = cl((t - p) / .16); y = -1350 + 1350 * u * u; [box(cv, x, 560 + y, 24, 622, 8, (.10, .10, .13), 1, GRI, 3) for x in range(80, 610, 86)]
    if t > p - .05: box(cv, 52, 545 + y, 556, 34, 8, SY, 1, GRI, 3)
    dedektif(cv, mix(1300, 835, eo(pr(t, 0, .5))), 1190, 1.12, t, t * 11 if t < .5 else 0, bx=-.9 if t < q else 0, sapka=float(t > q)); baslik(cv, S, t); return mekan("perde"), 0
def s_kart(cv, V, S, t, d):
    with tr(cv, 540, 760, .015 * math.sin(t * 2), back(pr(t, 0, .35))):
        box(cv, -330, -330, 660, 720, 24, (.42, .09, .12), 1, KIR, 10, .9); text(cv, f"VAKA {S['no']}", 0, -240, 96, KAG); text(cv, S.get("zor", ""), 0, 330, 76, AMB, isik=.4)
    if S.get("nesne"): nesne(cv, S["nesne"][0][0], 540, 770, 330 * back(pr(t, .25, .35)), "", .05 * math.sin(t * 2.4))
    baslik(cv, S, t); return mekan("koyu"), simsek(t, 0) * .6
def s_dedektif(cv, V, S, t, d):
    yol(cv, lambda c: (c.move_to(360, 400), c.line_to(720, 400), c.line_to(720, 1120), c.line_to(960, 1500), c.line_to(120, 1500), c.line_to(360, 1120), c.close_path()), (.80, .82, .88), .55); k = eio(pr(t, 0, 1.2)); dedektif(cv, 540, mix(1090, 1190, k), mix(.8, 1.26, k), t, t * 11 if k < 1 else 0, .8 * math.sin(t * 1.4) * float(k >= 1), sapka=float(t > d * .6)); baslik(cv, S, t); return mekan("koyu"), 0
SAHNE = {k[2:]: f for k, f in list(globals().items()) if k.startswith("s_")}


# ---------- altyazı ----------
def ayikla(m):
    """işaretli metin → (düz konuşma metni, öbekler [(ilk kelime no, [kelime])], vurgular). '*kelime' sarı, '|' öbek sınırı"""
    ws, grup, cur = [], [], []
    def kapat():
        nonlocal cur
        if cur: grup.append((len(ws) - len(cur), cur)); cur = []
    oto = "|" not in m
    for p in m.split():
        if p == "|": kapat(); continue
        ws.append(p); cur.append(p)
        if oto and (p[-1] in ".?!…" or len(cur) >= 3 and p[-1] in ",;:" or len(cur) >= 5 or sum(len(x) for x in cur) > 24): kapat()
    kapat(); g2 = []
    for b, w in grup:       # elle bölünmüş ama telefonda uzun kalan öbeği de böl
        while len(w) > 6 or sum(len(x.lstrip("*")) + 1 for x in w) > 36:
            k = next((q + 1 for q in range(min(6, len(w) - 1)) if q > 0 and w[q][-1] in ".,;:!?"), min(5, max(2, len(w) // 2))); g2.append((b, w[:k])); b += k; w = w[k:]
        g2.append((b, w))
    grup = g2; return " ".join(w.lstrip("*") for w in ws), grup, len(ws)
def altyazi(cv, S, t, y=1400, size=76):
    akt = 0
    for j, (b, ws) in enumerate(S["grup"]):
        if t >= S["kel"][b][1] - .06: akt = j
    b, ws = S["grup"][akt]; t0 = S["kel"][b][1] - .06 if akt else -.3; sp = size * .27; sat, cur, cw = [], [], 0
    for k, w in enumerate(ws):
        s = w.lstrip("*"); g = tw(cv, s, size)
        if cur and cw + sp + g > 940: sat.append((cur, cw)); cur, cw = [], 0
        cw += (sp if cur else 0) + g; cur.append((b + k, s, w[0] == "*", g))
    sat.append((cur, cw))
    with tr(cv, 540, y, 0, .88 + .12 * back(pr(t, t0, .2))):
        for r, (ln, gw) in enumerate(sat):
            x = -gw / 2; yy = (r - (len(sat) - 1) / 2) * size * 1.23
            for k, s, hi, g in ln: text(cv, s, x, yy, size, AMB if hi else WHT, 1 if t >= S["kel"][k][1] - .04 else .38, anchor=0, ol=15); x += g + sp
WHT = (245 / 255, 245 / 255, 250 / 255)


def birles(cv, arka, sm, w=W, h=H, gren=None):
    cv.sf.flush(); cv.gs.flush(); fg = np.frombuffer(cv.sf.get_data(), np.uint8).reshape(h, w, 4); gl = np.frombuffer(cv.gs.get_data(), np.uint8).reshape(h // 4, w // 4, 4)[..., :3]
    gl = cv2.add(cv2.GaussianBlur(gl, (0, 0), 5), cv2.GaussianBlur(gl, (0, 0), 20)); gl = cv2.resize(gl, (w, h), interpolation=cv2.INTER_LINEAR)
    out = cv2.convertScaleAbs(arka, alpha=1 + .9 * sm, beta=55 * sm) if sm > 0 else arka
    out = cv2.add(out, gl); out = cv2.add(cv2.multiply(out, cv2.cvtColor(255 - fg[..., 3], cv2.COLOR_GRAY2BGR), scale=1 / 255), fg[..., :3]); out = cv2.addWeighted(out, 1, gl, .30, 0)
    return cv2.add(out, gren) if gren is not None else out
def ciz_kare(V, S, t, T=0., DUR=0., alt=True):
    cv = C(); arka, sm = SAHNE[S["s"]](cv, V, S, t, S["sure"])
    if alt:
        text(cv, "KASA KURGU", 540, 92, 34, GRI, .9, F2)
        if t < S["kel"][-1][2] + .4: altyazi(cv, S, t)
        cv.c.set_source_rgb(*AMB); cv.c.rectangle(0, H - 10, W * T / DUR, 10); cv.c.fill()
    return birles(cv, arka, sm, gren=GREN[int(T * 15) % 6])
