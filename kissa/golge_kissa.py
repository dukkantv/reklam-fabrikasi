# Kıssadan Hisse — GÖLGE tarzı (22 Ara 2026, Levent: "Drama Bite kıssalarını da gölge dedektif tarzı yapalım, kukla çizgi film pek olmadı").
# Kasa Kurgu'daki Dedektif Gölge çizim araçlarını (golge/) kullanır: siyah-beyaz sahne, renk yalnız kıssanın kilit eşyasında (sarı) ve kırılma anında (kırmızı).
# kissalar.json'da "golge": {"kadro": {...}, "satirlar": [...], "kapak": [...]} olan kıssaları çizer; anlatıcı Levent'in klonu, karakterler kendi sesiyle.
#   python kissa/golge_kissa.py                          → sıradaki kıssa (KISSA=id ile seçilir), kissa/out/kissa.mp4 + kapak.jpg + yayin.json
#   SESSIZ_TEST=1 KISSA=fener python kissa/golge_kissa.py kare [saniye ...]   → test kareleri (saniye yoksa her satırdan bir kare)
import functools, json, math, os, subprocess, sys
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURA); OUT = os.path.join(BURA, "out")
sys.path[:0] = [os.path.join(KOK, "golge"), KOK, BURA]
import cv2, numpy as np
import motor as M
from motor import *
from motor import _isik, _ciz, _zem
from kisi import insan

YUZ = (.43, .42, .40); KEN = (.27, .27, .34)      # siluet kenar ışığı


class ters(tr):
    """tr gibi, ama eksi ölçekle yön çevirebilir"""
    def __enter__(s):
        x, y, r, a, b = s.p
        for c in (s.cv.c, s.cv.g): c.save(); c.translate(x, y); c.rotate(r); c.scale(a, b)


# ---------- mekânlar ----------
def _agac(cv, x, y, s, col=SY):
    line(cv, [(x, y), (x + 6 * s, y - 230 * s)], 34 * s, col); line(cv, [(x, y - 150 * s), (x - 80 * s, y - 260 * s)], 15 * s, col); line(cv, [(x, y - 170 * s), (x + 90 * s, y - 290 * s)], 15 * s, col)
    [circ(cv, x + dx * s, y + dy * s, r * s, col) for dx, dy, r in ((-90, -300, 88), (0, -370, 112), (92, -310, 90), (-30, -270, 80), (50, -260, 78))]
def _ay(cv, x, y, r): circ(cv, x, y, r, (.93, .93, .90)); [circ(cv, x + a * r, y + b * r, c * r, (.80, .80, .78), .8) for a, b, c in ((-.35, -.2, .2), (.3, .25, .26), (.15, -.45, .12))]
def m_bahce():
    def f(cv):
        _ay(cv, 560, 610, 190); _agac(cv, 150, 1150, 1.35); _agac(cv, 1010, 1150, .8)
        [yol(cv, lambda c: (c.move_to(x, 1150), c.line_to(x, 930), c.line_to(x + 23, 900), c.line_to(x + 46, 930), c.line_to(x + 46, 1150), c.close_path()), (.09, .09, .12)) for x in range(-20, 1100, 70)]
        box(cv, -10, 985, W + 20, 20, 0, (.09, .09, .12)); _zem(cv)
    return _ciz(f, _isik(560, 640, 520, 560, 150, 26, 1.14), 1.3)
def m_koy():
    def f(cv):
        _ay(cv, 800, 470, 105); yol(cv, lambda c: (c.move_to(-10, 900), c.curve_to(250, 760, 420, 860, 640, 780), c.curve_to(820, 720, 980, 830, 1090, 780), c.line_to(1090, 1160), c.line_to(-10, 1160), c.close_path()), (.13, .13, .17))
        for i, (x, w, h) in enumerate(((-30, 260, 300), (250, 190, 220), (640, 210, 250), (870, 250, 330))):
            box(cv, x, 1150 - h, w, h, 0, (.075, .075, .10)); yol(cv, lambda c: (c.move_to(x - 26, 1150 - h), c.line_to(x + w / 2, 1150 - h - 120), c.line_to(x + w + 26, 1150 - h), c.close_path()), (.05, .05, .07)); box(cv, x + w * .56, 1150 - h * .7, 46, 56, 3, (.86, .80, .62) if i in (0, 2) else (.03, .03, .04)); box(cv, x + w * .2, 1050, 52, 100, 3, SY)
        _zem(cv)
    return _ciz(f, _isik(640, 720, 640, 520, 138, 24, 1.15), 1.3)
def m_yol():      # sisli uçurum yolu
    def f(cv):
        yol(cv, lambda c: (c.move_to(-10, 760), c.line_to(170, 620), c.line_to(330, 830), c.line_to(400, 1160), c.line_to(-10, 1160), c.close_path()), (.20, .20, .25), .8); yol(cv, lambda c: (c.move_to(1090, 520), c.line_to(960, 640), c.line_to(900, 900), c.line_to(840, 1160), c.line_to(1090, 1160), c.close_path()), (.15, .15, .19), .9); _zem(cv, 1150, (.05, .05, .07))
        for i in range(7): g = cairo.LinearGradient(0, 700 + 70 * i, 0, 790 + 70 * i); g.add_color_stop_rgba(0, .75, .77, .82, 0); g.add_color_stop_rgba(.5, .75, .77, .82, .10); g.add_color_stop_rgba(1, .75, .77, .82, 0); cv.c.set_source(g); cv.c.rectangle(0, 700 + 70 * i, W, 90); cv.c.fill()
    return _ciz(f, _isik(560, 760, 620, 520, 128, 30, 1.1), 3)
def m_dugun():
    def f(cv):
        for x in (90, 540, 990): yol(cv, lambda c: (c.move_to(x - 130, 1150), c.line_to(x - 130, 700), c.curve_to(x - 130, 500, x + 130, 500, x + 130, 700), c.line_to(x + 130, 1150), c.close_path()), (.62, .63, .68), .45); 
        for x in (-40, 315, 765, 1120): box(cv, x - 42, 560, 84, 600, 4, (.11, .11, .15)); box(cv, x - 60, 540, 120, 34, 5, (.22, .22, .28))
        for k in (0, 1):
            P = [(q * 60 - 30, 380 + 70 * k + 60 * math.sin(q / 18 * math.pi * 3 + k * 1.6) ** 2) for q in range(20)]; line(cv, P, 4, SY); [circ(cv, x, y + 15, 10, (1., .86, .55)) for x, y in P]
        _zem(cv)
    return _ciz(f, _isik(540, 700, 600, 600, 138, 24), 1.4)
def m_saray():
    def f(cv):
        yol(cv, lambda c: (c.move_to(250, 1150), c.line_to(250, 640), c.curve_to(250, 420, 460, 400, 540, 320), c.curve_to(620, 400, 830, 420, 830, 640), c.line_to(830, 1150), c.close_path()), (.70, .71, .76), .42)
        [box(cv, x, 330, 90, 830, 6, (.10, .10, .14)) for x in (40, 180, 810, 950)]; [box(cv, x - 14, 310, 118, 36, 6, (.24, .24, .30)) for x in (40, 180, 810, 950)]
        [(line(cv, [(x, 260), (x, 470)], 4, SY), yol(cv, lambda c: (c.move_to(x - 26, 470), c.line_to(x + 26, 470), c.line_to(x + 16, 530), c.line_to(x - 16, 530), c.close_path()), (1., .84, .5))) for x in (155, 925)]
        box(cv, 200, 1090, 680, 70, 6, (.08, .08, .11)); _zem(cv)
    return _ciz(f, _isik(540, 680, 540, 600, 160, 22), 1.4)
def m_tepe():
    def f(cv):
        _ay(cv, 700, 560, 170); yol(cv, lambda c: (c.move_to(-10, 1160), c.curve_to(200, 1110, 330, 990, 560, 985), c.curve_to(760, 985, 900, 1100, 1090, 1130), c.line_to(1090, 1200), c.line_to(-10, 1200), c.close_path()), (.05, .05, .07)); _zem(cv, 1155)
    return _ciz(f, _isik(640, 640, 640, 560, 155, 26, 1.14), 1.3)
M.MEKAN.update(bahce=m_bahce, koy=m_koy, yol=m_yol, dugun=m_dugun, saray=m_saray, tepe=m_tepe)


# ---------- elle çizilen eşyalar (çap ≈ 200, merkez 0,0) ----------
def _ren(r): return {"s": AMB, "k": KIR}.get(r, KAG)
def koyult(c, k): return tuple(q * k for q in c)
def e_tabak(cv, c, t, u): ell(cv, 0, 6, 104, 40, SY, .5); ell(cv, 0, 0, 100, 36, c); ell(cv, 0, -3, 66, 21, koyult(c, .72))
def e_kirik(cv, c, t, u):
    q = eo(pr(u, 0, .4))
    for i, (x, y, r) in enumerate(((-78, 8, .3), (-30, -8, -.5), (22, 10, .9), (74, -4, -.2), (-4, 26, 2.), (50, 28, 1.4), (-56, 30, 2.6))):
        with tr(cv, x * (.4 + .9 * q), y - 90 * math.sin(math.pi * q) * (.5 + rnd(i)), r + 4 * (1 - q)): yol(cv, lambda k: (k.move_to(-30, 10), k.line_to(-8, -22), k.line_to(28, -8), k.line_to(16, 16), k.close_path()), c, 1, koyult(c, .5), 4)
def e_tahta(cv, c, t, u):
    ell(cv, 0, 8, 106, 44, SY, .5); ell(cv, 0, 0, 102, 40, koyult(c, .75)); ell(cv, 0, -5, 94, 34, c); ell(cv, 0, -3, 66, 21, koyult(c, .62))
    [line(cv, [(-52 + 6 * abs(q), -3 + 7 * q), (52 - 6 * abs(q), -3 + 7 * q)], 3, koyult(c, .42), .8) for q in (-1, 0, 1)]
def e_oyma(cv, c, t, u):      # oyulan tahta + bıçak + talaş
    box(cv, -96, -26, 192, 58, 14, koyult(c, .8)); ell(cv, 0, -24, 92, 20, c); ell(cv, 0, -22, 54, 11, koyult(c, .5)); [line(cv, [(-80, 6 + 10 * q), (80, 4 + 10 * q)], 3, koyult(c, .45), .8) for q in (0, 1)]
    k = math.sin(t * 7); [circ(cv, 20 + 26 * k + 50 * ((t * 1.4 + i / 5) % 1), -40 - 70 * ((t * 1.4 + i / 5) % 1) * (1 - (t * 1.4 + i / 5) % 1) * 4 * .6, 6, c, 1 - (t * 1.4 + i / 5) % 1) for i in range(5)]
    with tr(cv, 14 + 26 * k, -34, .6): box(cv, -7, -104, 18, 58, 7, SY, 1, GRI, 3); yol(cv, lambda q: (q.move_to(-6, -48), q.line_to(10, -48), q.line_to(4, 8), q.close_path()), KAG)
def e_fener(cv, c, t, u):
    gr = cairo.RadialGradient(0, 0, 8, 0, 0, 330 + 14 * math.sin(t * 9)); gr.add_color_stop_rgba(0, *AMB, .75); gr.add_color_stop_rgba(.35, *AMB, .26); gr.add_color_stop_rgba(1, *AMB, 0); cv.g.set_source(gr); cv.g.new_path(); cv.g.arc(0, 0, 345, 0, 7); cv.g.fill()
    circ(cv, 0, -88, 26, SY, 1, 8); yol(cv, lambda k: (k.move_to(-46, -54), k.line_to(0, -92), k.line_to(46, -54), k.close_path())); box(cv, -42, -54, 84, 108, 8, (1., .80, .38)); ell(cv, 0, 8, 17, 30 + 3 * math.sin(t * 13), (1., .96, .78)); [line(cv, [(x, -54), (x, 54)], 8, SY) for x in (-42, 0, 42) if x]; box(cv, -52, 52, 104, 17, 5, SY)
def e_yastik(cv, c, t, u):
    yol(cv, lambda k: (k.move_to(-104, -52), k.curve_to(-60, -40, 60, -40, 104, -52), k.curve_to(92, -20, 92, 20, 104, 52), k.curve_to(60, 42, -60, 42, -104, 52), k.curve_to(-92, 20, -92, -20, -104, -52), k.close_path()), c, 1, koyult(c, .55), 5); [line(cv, [(x, -30), (x * .9, 28)], 4, koyult(c, .6), .7) for x in (-60, -20, 20, 60)]
def e_yirtik(cv, c, t, u): e_yastik(cv, c, t, u); yol(cv, lambda k: (k.move_to(-46, -44), k.line_to(-20, 6), k.line_to(-4, -14), k.line_to(14, 16), k.line_to(44, -44), k.close_path()), SY)
def e_saksi(cv, c, t, u):
    yol(cv, lambda k: (k.move_to(-70, -34), k.line_to(70, -34), k.line_to(48, 92), k.line_to(-48, 92), k.close_path()), koyult(c, .8)); box(cv, -84, -62, 168, 36, 8, c); ell(cv, 0, -60, 74, 12, SY)
def e_tohum(cv, c, t, u): yol(cv, lambda k: (k.move_to(0, -90), k.curve_to(70, -40, 66, 70, 0, 84), k.curve_to(-66, 70, -70, -40, 0, -90), k.close_path()), c); line(cv, [(-14, -40), (-22, 34)], 9, (1, .95, .8), .7)
def e_kese(cv, c, t, u):
    yol(cv, lambda k: (k.move_to(-24, -52), k.curve_to(-110, 10, -96, 92, 0, 92), k.curve_to(96, 92, 110, 10, 24, -52), k.close_path()), c, 1, koyult(c, .5), 5); yol(cv, lambda k: (k.move_to(-24, -56), k.line_to(-44, -92), k.line_to(-14, -78), k.line_to(0, -98), k.line_to(14, -78), k.line_to(44, -92), k.line_to(24, -56), k.close_path()), koyult(c, .85)); line(cv, [(-28, -54), (28, -54)], 11, SY); [circ(cv, x, y, 15, koyult(c, .62)) for x, y in ((-26, 24), (24, 40), (4, -4))]
CIVI = [(x + 9 * (rnd(i) - .5), y + 12 * (rnd(i + 40) - .5)) for i, (x, y) in enumerate((bx + dx, by) for by in (-52, -18, 12, 50, 66) for bx in (-84, -42, 0, 42, 84) for dx in (-7, 8))][:37]
def _cit(cv, c, n=0, delik=0):      # tahta çit: n çivi, delik = çivi izi sayısı
    KO, AC = (.27, .27, .30), (.40, .40, .44)
    for i, x in enumerate((-84, -42, 0, 42, 84)): yol(cv, lambda k: (k.move_to(x - 19, 84), k.line_to(x - 19, -64), k.line_to(x, -86), k.line_to(x + 19, -64), k.line_to(x + 19, 84), k.close_path()), (.33 + .02 * (i % 2), .33 + .02 * (i % 2), .37), 1, (.10, .10, .13), 2.4); line(cv, [(x - 8, -56), (x - 7, 76)], 1.2, KO, .8); line(cv, [(x + 7, -50), (x + 8, 70)], 1., KO, .6)
    for y in (-36, 32): box(cv, -108, y - 6, 216, 12, 2, KO, 1, (.10, .10, .13), 2)
    for x, y in CIVI[:delik]: circ(cv, x, y, 3.1, (.02, .02, .03)); circ(cv, x, y, 4.2, c, .95, 1.3, isik=.5); line(cv, [(x, y + 3), (x + 1.5, y + 11)], 1., (.05, .05, .07)); line(cv, [(x, y - 3), (x - 1.5, y - 9)], .8, (.05, .05, .07))
    for x, y in CIVI[:n]: circ(cv, x, y, 3.6, SY); circ(cv, x - .5, y - .7, 2.7, c, isik=.6)
def e_citbos(cv, c, t, u): _cit(cv, c)
def e_citbir(cv, c, t, u): _cit(cv, c, 1 if u > .3 else 0)
def e_citdolu(cv, c, t, u): _cit(cv, c, int(37 * pr(u, .15, 2.3)))
def e_cityari(cv, c, t, u): _cit(cv, c, 24)
def e_cittam(cv, c, t, u): _cit(cv, c, 37)
def e_citsok(cv, c, t, u): n = int(37 * (1 - pr(u, .3, 3.2))); _cit(cv, c, n)
def e_citdelik(cv, c, t, u): _cit(cv, c, 0, int(37 * pr(u, 0, .7)))
def e_cekic(cv, c, t, u):
    with tr(cv, 0, 0, .35): box(cv, -8, -20, 17, 122, 6, koyult(c, .62)); box(cv, -44, -52, 88, 36, 6, c, 1, koyult(c, .5), 3); yol(cv, lambda k: (k.move_to(-44, -50), k.line_to(-74, -34), k.line_to(-44, -20), k.close_path()), c)
def e_kerpeten(cv, c, t, u):
    a = .12 + .10 * abs(math.sin(t * 3))
    for q in (-1, 1):
        with tr(cv, 0, 0, q * a): yol(cv, lambda k: (k.move_to(-7, 0), k.line_to(q * 26 - 8, 98), k.line_to(q * 26 + 10, 98), k.line_to(9, -4), k.close_path()), koyult(c, .62)); yol(cv, lambda k: (k.move_to(0, 4), k.curve_to(q * 48, -18, q * 46, -66, q * 5, -78), k.curve_to(q * 20, -50, q * 20, -30, 0, -14), k.close_path()), c)
    circ(cv, 0, 0, 10, SY)
def e_civi(cv, c, t, u):
    with tr(cv, 0, 0, .25): yol(cv, lambda k: (k.move_to(-7, -78), k.line_to(7, -78), k.line_to(6, 70), k.line_to(0, 98), k.line_to(-6, 70), k.close_path()), c); box(cv, -26, -92, 52, 16, 5, c, 1, koyult(c, .5), 3)
def _testi(cv, c, t, u, catlak=0, hal="", goz=1):      # yüzü olan toprak testi; çatlak olan yandan damlatır (24 Ara 2026, Çatlak Testi kıssası)
    KO = koyult(c, .55); [line(cv, [(q * 30, -66), (q * 84, -52), (q * 78, -4), (q * 60, 2)], 13, KO) for q in (-1, 1)]
    yol(cv, lambda k: (k.move_to(-26, -86), k.line_to(26, -86), k.curve_to(24, -58, 84, -44, 80, 12), k.curve_to(76, 58, 48, 84, 40, 96), k.line_to(-40, 96), k.curve_to(-48, 84, -76, 58, -80, 12), k.curve_to(-84, -44, -24, -58, -26, -86), k.close_path()), c, 1, KO, 4)
    box(cv, -37, -102, 74, 18, 7, c, 1, KO, 4); line(cv, [(-62, 62), (0, 70), (62, 62)], 5, KO, .7)
    if goz:
        gozler(cv, 0, -4, 25, t, math.sin(t * .9) * .5, .35 if hal == "uzgun" else 0, 1, {"uzgun": -.9, "ovun": .5}.get(hal, 0), r=13, acik=True)
        g = -8 if hal == "uzgun" else 9; line(cv, [(-15, 40), (-8, 40 + g * .8), (0, 40 + g), (8, 40 + g * .8), (15, 40)], 6, SY)
    if catlak:
        line(cv, [(74, -20), (58, -2), (68, 14), (52, 32), (60, 50)], 6, SY); line(cv, [(58, -2), (44, -8)], 4, SY)
        for i in range(3): q = (t * .8 + i / 3) % 1; ell(cv, 76 + 6 * q, 22 + 96 * q * q, 6, 9, (.55, .80, 1.), 1 - .7 * q)
def e_testi(cv, c, t, u): _testi(cv, c, t, u)
def e_testiovun(cv, c, t, u): _testi(cv, c, t, u, 0, "ovun")
def e_catlak(cv, c, t, u): _testi(cv, c, t, u, 1, "uzgun")
def e_catlakgul(cv, c, t, u): _testi(cv, c, t, u, 1, "")
def e_cicekler(cv, c, t, u):      # yol kenarında sırayla açan çiçekler
    R = (AMB, KIR, KAG)
    for i in range(11):
        g = back(pr(u, .10 * i, .45)); h = (34 + 20 * rnd(i + 5)) * g; x = -100 + 20 * i + 7 * (rnd(i) - .5); e = 3 * math.sin(t * 1.6 + i); k = R[i % 3]
        if g <= 0: continue
        line(cv, [(x, 40), (x + e * .5, 40 - h * .5), (x + e, 40 - h)], 2.2, (.30, .42, .30)); ell(cv, x + 5, 40 - h * .45, 5, 2.2, (.30, .42, .30))
        [circ(cv, x + e + 4.6 * math.cos(q * 1.257 + i), 40 - h + 4.6 * math.sin(q * 1.257 + i), 3.7 * g, k, isik=.5) for q in range(5)]; circ(cv, x + e, 40 - h, 2.7 * g, SY if i % 3 == 2 else KAG)
def e_kuru(cv, c, t, u):      # kupkuru toprak
    [line(cv, [(-100 + 40 * i, 30), (-90 + 40 * i, 37), (-96 + 40 * i, 44)], 2, (.36, .33, .30)) for i in range(6)]; [ell(cv, -84 + 34 * i, 34 + 8 * rnd(i), 5 + 4 * rnd(i + 3), 3, (.27, .25, .23)) for i in range(6)]
def e_omuzluk(cv, c, t, u):      # iki ucunda testi asılı omuzluk
    a = .03 * math.sin(t * 4)
    with tr(cv, 0, 0, a):
        line(cv, [(-150, 0), (150, 0)], 11, (.34, .30, .27))
        for q in (-1, 1):
            line(cv, [(q * 142, 0), (q * 142, 46)], 4, GRI)
            with tr(cv, q * 142, 92, -a * 2, .52): _testi(cv, (.72, .66, .60) if q < 0 else AMB, t, u, q > 0, "", goz=0)
def e_sandalye(cv, c, t, u):      # boş sandalye + kasket (yokluk)
    box(cv, -52, -100, 12, 196, 4, SY, 1, KEN, 3); box(cv, 40, 4, 12, 92, 4, SY, 1, KEN, 3); box(cv, -56, -6, 112, 16, 5, SY, 1, KEN, 3); [box(cv, -46, y, 8, 8, 2, KEN) for y in (-70, -40)]; box(cv, -52, -92, 60, 12, 4, SY, 1, KEN, 2); ell(cv, 0, -20, 40, 15, c); yol(cv, lambda k: (k.move_to(20, -16), k.line_to(58, -10), k.line_to(24, -6), k.close_path()), koyult(c, .7))
def tuy(cv, x, y, s, r, c=KAG, a=1.):
    with tr(cv, x, y, r, s): yol(cv, lambda k: (k.move_to(-46, 6), k.curve_to(-20, -26, 34, -24, 54, -2), k.curve_to(30, 18, -16, 20, -46, 6), k.close_path()), c, a); line(cv, [(-64, 12), (44, -2)], 3.5, GRI, a)
ESYA = {k[2:]: f for k, f in list(globals().items()) if k.startswith("e_")}
def esya(cv, S, n, t):
    """n: {"n": ad, "x","y","b": boy, "r": ''|'s'|'k', "ef": efekt, "z": beliren kelime, "zb": kaybolan kelime}"""
    z = an(S, n["z"]) if n.get("z") else -1; u = t - z
    if u < 0 or (n.get("zb") and t >= an(S, n["zb"])): return
    x, y, b, r, ef = n["x"], n["y"], n.get("b", 260), n.get("r", ""), n.get("ef", ""); k = back(pr(u, 0, .3)) if n.get("z") else 1.; rot = n.get("don", 0.); dy = 0
    if ef == "titre": rot += .06 * math.sin(t * 31); x += 5 * math.sin(t * 27)
    elif ef == "dus": q = pr(u, 0, n.get("sure", .55)); dy = -(1 - q * q) * n.get("yuk", 420); rot += 2.4 * (1 - q); k = 1.
    elif ef == "yuz": dy = 9 * math.sin(t * 2.2); rot += .04 * math.sin(t * 1.7)
    elif ef == "git": q = eio(pr(u, .1, n.get("sure", 1.2))); x = mix(x, n["x2"], q); y = mix(y, n.get("y2", y), q)
    if n["n"] in ESYA:
        if r and n["n"] != "fener": gr = cairo.RadialGradient(x, y + dy, 10, x, y + dy, b); gr.add_color_stop_rgba(0, *_ren(r), .42); gr.add_color_stop_rgba(1, *_ren(r), 0); cv.g.set_source(gr); cv.g.new_path(); cv.g.arc(x, y + dy, b, 0, 7); cv.g.fill()
        with tr(cv, x, y + dy, rot, b / 200 * k): ESYA[n["n"]](cv, _ren(r), t, u)
    else: nesne(cv, n["n"], x, y + dy, b * k, r, rot, isik=.8 if r else 0)


# ---------- tam boy gölge figürler (ayak 0,0; boy ≈ 560) ----------
def siluet(cv, o, x, y, s, t, yur=0., yon=1, poz="", bas=0., el=None, goz=True, k=None):
    """ters ışıkta gölge oyunu figürü. poz: ''|otur|egil|isaret|uzat|dusun ; el: elde taşınan eşya adı"""
    tip = o.get("siluet", "etek" if o["cins"] == "k" else "pantolon"); kam = o.get("kambur", 0.) + (.38 if poz == "egil" else 0) + .20 * float(poz == "uzgun")
    G = o.get("govde") or SY; KG = koyult(G, .6) if o.get("govde") else KEN; adim = math.sin(yur) * 34; hop = abs(math.sin(yur)) * 7
    with ters(cv, x, y - hop * s, 0, s * yon, s):
        with tr(cv, 0, hop + 3, 0, 1): ell(cv, 0, 0, 120, 13, (0, 0, 0), .5)
        otur = poz == "otur"; ky = -95 if otur else -195     # kalça
        if otur: line(cv, [(0, ky), (92, ky - 6), (96, -10)], 46, SY); box(cv, -78, -66, 128, 66, 6, SY, 1, KEN, 3)
        elif tip == "pantolon": line(cv, [(-16, ky), (-22 + adim, -8)], 42, SY); line(cv, [(16, ky), (22 - adim, -8)], 42, SY); [line(cv, [(q, -8), (q + 18, -6)], 20, SY) for q in (-22 + adim, 22 - adim)]
        else: [line(cv, [(q, -30), (q + 14, -7)], 22, SY) for q in (-24 + adim * .6, 24 - adim * .6)]; yol(cv, lambda c: (c.move_to(-52, ky - 10), c.curve_to(-70, -120, -92, -60, -100 - adim * .25, -22), c.line_to(100 - adim * .25, -22), c.curve_to(92, -60, 70, -120, 52, ky - 10), c.close_path()), G, 1, KG, 3)
        with tr(cv, 0, ky, kam):
            kol(cv, (-46, -196), (-58 - adim * .5, -30) if poz != "uzat" else (136, -128), 30, 1, 88, SY, SY)
            yol(cv, lambda c: (c.move_to(-54, 14), c.curve_to(-60, -80, -74, -150, -58, -200), c.curve_to(-40, -226, 40, -226, 58, -200), c.curve_to(74, -150, 60, -80, 54, 14), c.close_path()), G, 1, KG, 3)
            with tr(cv, 6 * kam, -262, -kam * .7 + bas):
                sp = o.get("sapka"); line(cv, [(0, 0), (0, 44)], 30, SY)
                if o["cins"] == "k" and sp != "ortu": circ(cv, -16, -66, 26, SY) if o["sac"] == "topuz" else yol(cv, lambda c: (c.move_to(30, -56), c.curve_to(-60, -84, -76, 0, -62, 66), c.curve_to(-40, 74, -20, 60, -10, 30), c.close_path()))
                ell(cv, 0, -6, 48, 54); ell(cv, 9, 2, 37, 44, YUZ)
                if sp == "ortu": yol(cv, lambda c: (c.move_to(30, -58), c.curve_to(-40, -86, -72, -20, -62, 40), c.curve_to(-66, 66, -44, 76, 40, 60), c.line_to(16, 44), c.curve_to(-34, 30, -34, -30, 30, -44), c.close_path()), (.24, .24, .29))
                elif sp in ("sarik", "kavuk"): ell(cv, 0, -52, 62 if sp == "sarik" else 72, 30 if sp == "sarik" else 46, (.62, .61, .58)); ell(cv, 0, -74 if sp == "sarik" else -96, 30, 18, (.42, .41, .40))
                elif sp == "fes": box(cv, -32, -104, 64, 60, 6, SY); line(cv, [(-34, -48), (34, -48)], 5, GRI, .7)
                elif sp == "takke": ell(cv, 0, -42, 46, 24, (.62, .61, .58))
                elif sp == "kasket": ell(cv, 0, -42, 54, 24); line(cv, [(20, -34), (74, -30)], 12, SY)
                elif o["sac"] == "dik": yol(cv, lambda c: (c.move_to(-48, -20), [c.line_to(-48 + 16 * q, -78 if q % 2 else -56) for q in range(7)], c.line_to(48, -20), c.close_path()))
                if o.get("yuz") == "uzunsakal": yol(cv, lambda c: (c.move_to(-34, 20), c.curve_to(-10, 110, 30, 110, 46, 14), c.curve_to(24, 26, -10, 28, -34, 20), c.close_path()), (.60, .60, .62))
                if goz and not o.get("kor"): gozler(cv, 14, -10, 16, t, .5, .1, .62, 0, tohum=o["to"], r=11, acik=False)
                elif o.get("kor"): [line(cv, [(14 + q * 16 - 8, -10), (14 + q * 16 + 8, -10)], 6, GRI) for q in (-1, 1)]
            u = {"isaret": (128, -196), "uzat": (152, -138), "dusun": (34, -196), "egil": (96, -60), "otur": (92, -84), "cak": (112, -176 + 74 * abs(math.sin(t * 5.2)))}.get(poz, (62 + adim * .5, -34) if not el else (112, -112))
            kol(cv, (46, -196), u, 30, 1, 88, koyult(G, .8) if o.get('govde') else SY, YUZ)
            if el:
                line(cv, [(u[0], u[1]), (u[0], u[1] + 12)], 6, SY)
                with tr(cv, u[0], u[1] + (70 if el == "fener" else -10), .05 * math.sin(t * 3), .62): ESYA[el](cv, AMB, t, 1.)
        if o.get("omuzluk"):
            with tr(cv, 0, ky - 198, 0, 1.12): e_omuzluk(cv, AMB, t, 1.)
        if o.get("baston") and not otur: a = .10 * math.sin(yur * .5); line(cv, [(118 + 60 * a, -210), (124 - 90 * a, 0)], 11, SY); circ(cv, 112 + 60 * a, -214, 12, SY)


# ---------- sahne ----------
def zamanla_op(S, o, t):
    """"sonra": [[kelime, {değişiklik}], ...] → kelime söylenince ifade değişir"""
    o = dict(o); z = -9
    for k, d in o.get("sonra", []):
        if t >= an(S, k): o.update(d); z = an(S, k)
    o["_z"] = z; return o
def kisi_ciz(cv, V, S, o, t):
    o = zamanla_op(S, o, t); k = V.kadro[o["k"]]; konus = S.get("kim") == o["k"] and S["kel"][0][1] - .05 < t < S["kel"][-1][2]; s = o.get("s", 1.8) * k.get("boy", 1.); x, y = o.get("x", 540), o.get("y", 1030)
    if o.get("gel"): x += o["gel"] * 700 * (1 - eo(pr(t, o.get("gz", 0), .4)))
    if o.get("titre"): x += 3 * math.sin(t * 33)
    zip_ = .10 * math.sin(math.pi * pr(t, o["_z"], .25)) if o["_z"] > 0 else 0; hal = "konus" if konus else o.get("hal", ""); bak = o.get("bak", 0.) + .12 * math.sin(t * 1.3 + x)
    supheli(cv, k, x, y, s * (1 + zip_), t, bx=bak, by=o.get("by", 0.), kas=o.get("kas", 0.), goz=o.get("goz", 1.) * (1 + (.12 * abs(math.sin(t * 6)) if konus and o.get("kas", 0) > .6 else 0)), hal="uyku" if k.get("kor") and hal in ("", "gul") and 0 else hal)
    if k.get("kor"): [(circ(cv, x + q * 21 * s, y - 64 * s, 17 * s, TEN), line(cv, [(x + q * 21 * s - 11 * s, y - 63 * s), (x + q * 21 * s + 11 * s, y - 63 * s)], 5 * s, SY)) for q in (-1, 1)]
    if o.get("yas"):
        for q in range(4): u = (t * .55 + q / 4) % 1; c_ = (-1, 1, -1, 1)[q]; ell(cv, x + c_ * (24 + 5 * u) * s, y + (-46 + 74 * u) * s, 5.5 * s, 8 * s, (.55, .80, 1.), math.sin(math.pi * u))
    for e in o.get("el", []):
        a = (x + (72 if e[0] > x else -72) * s, y + 46 * s); ti = (6 * math.sin(t * 29), 5 * math.sin(t * 35)) if o.get("eltitre") else (0, 0); b = (e[0] + ti[0], e[1] + ti[1]); l = max(60 * s, math.hypot(b[0] - a[0], b[1] - a[1]) * .54)
        for w, c, el in ((50, KEN, KEN), (42, SY, TEN)): kol(cv, a, b, w * s / 1.6, 1 if e[0] < x else -1, l, c, el)
def tuyler(cv, t, n=60, r=1.):
    for i in range(int(n)):
        v = .16 + .22 * rnd(i + 3); q = (rnd(i) + t * v) % 1; x = -80 + 1240 * q; y = 1050 - 700 * rnd(i + 11) * (.25 + q) + 50 * math.sin(t * 2 + i); tuy(cv, x, y, .45 + .75 * rnd(i + 7), math.sin(t * 2.2 + i * 1.7) * .9, AMB if i % 9 == 0 else KAG, r)
def sis(cv, t, a=1.):
    for i in range(6):
        x = (i * 310 + t * (30 + 12 * i)) % 1700 - 300; y = 760 + 90 * (i % 5); gr = cairo.RadialGradient(0, 0, 10, 0, 0, 340); gr.add_color_stop_rgba(0, .78, .80, .85, .26 * a); gr.add_color_stop_rgba(1, .78, .80, .85, 0)
        with tr(cv, x, y, 0, 1.3, .42): cv.c.set_source(gr); cv.c.new_path(); cv.c.arc(0, 0, 340, 0, 7); cv.c.fill()

def sahne(cv, V, S, t, d):
    p = t / max(.1, d); kz = S.get("zoom", .07); z = 1 + kz * p if kz >= 0 else 1 - kz * (1 - p); fx, fy = S.get("odak", (540, 860)); sm = 0; sars = 0
    if S.get("sars"): q = t - an(S, S["sars"]); sars = 16 * math.exp(-6 * q) * math.sin(q * 60) if q >= 0 else 0
    if S.get("simsek") is not None: sm = simsek(t, an(S, S["simsek"])) * S.get("guc", .7)
    with tr(cv, fx + sars, fy, 0, z), tr(cv, -fx, -fy):
        if S.get("kis"): kis = S["kis"]
        if S.get("isik"): x, y, r = S["isik"]; gr = cairo.RadialGradient(x, y, 20, x, y, r); gr.add_color_stop_rgba(0, 1, .93, .8, .17); gr.add_color_stop_rgba(1, 1, .93, .8, 0); cv.g.set_source(gr); cv.g.paint()
        if S.get("hava"): hava(cv, S["hava"], t)
        [esya(cv, S, n, t) for n in S.get("arka", [])]
        for f in S.get("fig", []):
            f = zamanla_op(S, f, t); x = f["x"]; yur = 0; q = pr(t, f.get("t0", 0), f.get("sure", d * .8))
            if "x2" in f and q < 1: yur = t * 8.5
            if "x2" in f: x = mix(x, f["x2"], q)
            siluet(cv, V.kadro[f["k"]], x, f.get("y", 1190), f.get("s", 1.) * V.kadro[f["k"]].get("boy", 1.), t, yur, f.get("yon", 1 if f.get("x2", x + 1) >= f["x"] else -1), f.get("poz", ""), f.get("bas", 0.), f.get("el"), k=f.get("kas"))
        if S.get("sis"): sis(cv, t, S["sis"])
        if S.get("tuy") and S.get("kisi"): tuyler(cv, t, S["tuy"], pr(t, an(S, S.get("tuyz", "")), .4))
        for o in S.get("kisi", []): kisi_ciz(cv, V, S, o, t)
        if S.get("kisi") or S.get("masa"): zemin_kapat(cv, S.get("masa", 1190))
        else: box(cv, -300, 1230, W + 600, 1000, 0, (.045, .045, .06), .93)
        [esya(cv, S, n, t) for n in S.get("esya", [])]
        if S.get("tuy") and not S.get("kisi"): tuyler(cv, t, S["tuy"], pr(t, an(S, S.get("tuyz", "")), .4))
    if S.get("damga"): k, x, y = S["damga"][1:4]; damga(cv, x, y, t - an(S, k), S["damga"][0], boy=S["damga"][4] if len(S["damga"]) > 4 else 92)
    baslik(cv, S, t); return S.get("mekan", "koyu"), S.get("kis", .8 if S.get("kisi") else 1.), z, (fx + sars, fy), sm

def hisse(cv, V, S, t, d):
    n = V.g["simge"]; y = 560; esya(cv, S, dict(n, x=540, y=y, b=n.get("b", 330) * back(pr(t, 0, .4)), ef="yuz"), t)
    a = eo(pr(t, .1, .4)); text(cv, "KISSADAN HİSSE", 540, 262, 104, AMB, a, isik=.4, ol=15, maxw=960); line(cv, [(540 - 190 * a, 352), (540 + 190 * a, 352)], 7, AMB, a, .5)
    return "koyu", 1., 1., (540, 860), simsek(t, 0) * .4
def cta(cv, V, S, t, d):
    L = V.g.get("cta_kisi") or list(V.kadro)[:2]; X = {1: [540], 2: [320, 760], 3: [210, 540, 870]}[len(L)]
    for i, k in enumerate(L): kisi_ciz(cv, V, dict(S, kim=None), dict(k=k, x=X[i], y=1040 + 260 * (1 - eo(pr(t, .06 * i, .3))), s=1.6), t)
    zemin_kapat(cv); b = back(pr(t, an(S, "yorum"), .3)); y = V.g.get("soru_yazi", ["SEN OLSAN", "NE YAPARDIN?"])
    text(cv, y[0], 540, 262, 120, KAG, eo(pr(t, 0, .2)), ol=16, maxw=960); text(cv, y[1], 540, 400, 132, AMB, eo(pr(t, .15, .2)), isik=.4, ol=16, maxw=980)
    if b > 0: etiket(cv, "YORUMLARA YAZ", 540, 600 + 8 * math.sin(t * 6), AMB, b, 62, 700)
    return "perde", 1., 1., (540, 860), 0


class Kissa:
    def __init__(s, k): s.v = k; s.g = k["golge"]; s.kadro = {a: dict(dict(sac="kisa", to=1. + i * .7, cins="e"), **{q: tuple(w) if isinstance(w, list) else w for q, w in o.items()}) for i, (a, o) in enumerate(s.g["kadro"].items())}
def arka_plan(mek, kis, z, odak):
    im = mekan(mek, round(kis, 2)); zb = 1.04 + (z - 1) * .55; m = np.float32([[zb, 0, odak[0] - zb * 540 + (540 - odak[0]) * .0], [0, zb, 860 - zb * 860]]); m[0, 2] = (540 - zb * 540) + (odak[0] - 540) * (1 - zb) * .3
    return cv2.warpAffine(im, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def ciz(V, SL, DUR, T, alt=True):
    S = next((s for s in reversed(SL) if s["bas"] <= T + 1e-6), SL[0]); t = T - S["bas"]; cv = C(); f = {"hisse": hisse, "cta": cta}.get(S.get("s"), sahne)
    mek, kis, z, od, sm = f(cv, V, S, t, S["sure"])
    if alt:
        text(cv, "DRAMA BITE  ·  KISSADAN HİSSE", 540, 92, 34, GRI, .9, F2)
        if S.get("s") == "hisse": altyazi(cv, S, t, 960, 92)
        elif t < S["kel"][-1][2] + .4: altyazi(cv, S, t)
        cv.c.set_source_rgb(*AMB); cv.c.rectangle(0, H - 10, W * T / DUR, 10); cv.c.fill()
    return birles(cv, arka_plan(mek, kis, z, od), sm, gren=M.GREN[int(T * 15) % 6])
def kapak(V, SL, DUR, yol_):
    """videonun kendi sahnesi + 2 satır kanca (kapak konuyu göstersin kuralı)"""
    K = V.g["kapak"]; S = dict(SL[K.get("satir", 0)], yazi=[], damga=None, fig=[], simsek=None, sars=None); S.update(K.get("sahne", {})); t = K.get("t", .85) * S["sure"]; cv = C(); mek, kis, z, od, _ = sahne(cv, V, S, t, S["sure"])
    text(cv, K["yazi"][0], 540, 320, 150, KAG, ol=20, maxw=980); text(cv, K["yazi"][1], 540, 480, 150, _ren(K.get("renk", "s")), isik=.5, ol=20, maxw=980); text(cv, "KISSADAN HİSSE", 540, 1590, 60, GRI, 1, F2, ol=10)
    cv2.imwrite(yol_, birles(cv, arka_plan(mek, min(1., kis + .15), z, od), 0), [1, 92])


# ---------- ses ----------
def satirlar(k):
    g = k["golge"]; L = [dict(s, s=s.get("s", "sahne")) for s in g["satirlar"]]
    L += [dict(s="hisse", m=g["hisse"], ara=1.0), dict(s="cta", m=g["cta"], ara=.9)]
    for S in L:
        kim = S.get("kim"); S["tarz"] = "drama"; S.setdefault("ara", .30)
        if kim and not os.environ.get("SESSIZ_TEST"): S["oku"] = functools.partial(karakter_oku, g["kadro"][kim]["ses"])
    return L
def karakter_oku(ses, metin, yol_):
    import kissa, kit
    kissa._karakter_oku(metin, ses, yol_)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", yol_, "-ac", "1", "-ar", str(kit.SR), yol_ + ".r.wav"], check=True); os.replace(yol_ + ".r.wav", yol_)
    return kit.wav_oku(yol_), ses
def karistir(SL, DUR, yol_, k):
    import kit
    from kit import SR, note, hz, sfx_whoosh, sfx_thud, sfx_pop, sfx_ding
    rg = np.random.default_rng(7); m = kit.Mix(DUR); mz = kit.Mix(DUR); [m.add(S["x"], S["bas"] + S["on"]) for S in SL]
    def gok(d=1.9): x = np.cumsum(rg.standard_normal(int(d * SR))); x = x - np.convolve(x, np.ones(900) / 900, "same"); return (x / np.abs(x).max() * np.exp(-np.linspace(0, 5.5, len(x)))).astype(np.float32)
    def cam():
        n = int(.9 * SR); q = np.arange(n) / SR; x = rg.standard_normal(n) * np.exp(-q * 26) * .7
        for i in range(16): a = int(rg.uniform(0, .28) * SR); f = rg.uniform(2300, 7200); w = np.arange(n - a) / SR; x[a:] += np.sin(2 * np.pi * f * w) * np.exp(-w * rg.uniform(14, 34)) * .28
        return (x / np.abs(x).max()).astype(np.float32)
    def ruzgar(d=2.6): x = rg.standard_normal(int(d * SR)); x = np.convolve(x, np.ones(60) / 60, "same"); q = np.linspace(0, 1, len(x)); return (x / np.abs(x).max() * np.sin(np.pi * q) * (.6 + .4 * np.sin(q * 19))).astype(np.float32)
    def _tak(x): import kissa; w = {"c": kissa.cekic_sesi, "s": kissa.sokme_sesi}[x](); return np.interp(np.arange(0, len(w), kissa.SR / SR), np.arange(len(w)), w).astype(np.float32)
    def _cekicler(n):
        w = _tak("c"); x = np.zeros(int((.42 * n + .4) * SR), np.float32)
        for i in range(n): b = int(.42 * i * SR); x[b:b + len(w)] += w * (.8 + .2 * (i % 2))
        return x
    def _sok(): return _tak("s")
    def adim(): x = np.zeros(int(1.5 * SR), np.float32); [x.__setitem__(slice(int(a * SR), int(a * SR) + len(z)), z) for z in [sfx_thud(.12) * .8] for a in (0, .37, .74, 1.11)]; return x
    # ağır, duygulu piyano + yaylı; hisse/cta kısmında majöre döner
    ac = [(45, 52, 57, 60), (41, 48, 53, 57), (43, 50, 55, 59), (40, 47, 52, 56)]; mj = [(41, 48, 53, 57), (43, 50, 55, 59), (45, 52, 57, 60), (48, 52, 55, 60)]; son = next(S["bas"] for S in SL if S["s"] == "hisse"); tt = 0.; n = 0
    while tt < DUR:
        A = (mj if tt > son - 2 else ac)[n % 4]; [mz.add(note(hz(q), 4.4, "pad", .065, a=.7, r=1.4), tt) for q in A]; mz.add(note(hz(A[0] - 12), 4., "pad", .06, a=.3, r=1.), tt)
        for j, q in enumerate((A[1], A[2], A[3], A[2] + 12, A[3], A[2])): mz.add(note(hz(q + 12), 1.1, "piano", .085 if j else .11, a=.004, r=.9), tt + j * .66)
        tt += 4.; n += 1
    F = {"gok": gok, "cam": cam, "ruzgar": ruzgar, "vur": lambda: sfx_thud(.6), "pop": lambda: sfx_pop(560, .1), "zil": sfx_ding, "adim": adim, "hus": lambda: sfx_whoosh(.5), "cekic": lambda: _cekicler(1), "cekicler": lambda: _cekicler(6), "sok": _sok}; guc = {"gok": .55, "cam": .5, "ruzgar": .55, "vur": .6, "pop": .3, "zil": .3, "adim": .30, "hus": .35, "cekic": .8, "cekicler": .7, "sok": .9}
    for i, S in enumerate(SL):
        if i: m.add(sfx_whoosh(.3) * .14, max(0, S["bas"] - .1))
        for ad, z in S.get("ses", []): m.add(F[ad]() * guc[ad], S["bas"] + (an(S, z) if z else 0))
        if S["s"] == "hisse": m.add(sfx_ding() * .25, S["bas"])
    if os.environ.get("SESSIZ_TEST"): return
    zarf = np.convolve(np.abs(m.buf), np.ones(4800, np.float32) / 4800, "same") if len(m.buf) < 5e6 and 0 else cv2.blur(np.abs(m.buf).reshape(-1, 1), (1, 4801)).ravel()
    m.buf[:len(mz.buf)] += mz.buf * np.where(zarf[:len(mz.buf)] > .012, .34, .60).astype(np.float32); m.save(yol_ + ".ham.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", yol_ + ".ham.wav", "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false,afade=t=out:st={DUR - .8:.2f}:d=0.8", "-ar", "48000", "-ac", "2", yol_], check=True)


def main():
    import film
    L = json.load(open(f"{BURA}/kissalar.json", encoding="utf-8")); dy = f"{BURA}/durum.json"; kul = json.load(open(dy, encoding="utf-8"))["kullanilan"] if os.path.exists(dy) else []; ist = os.environ.get("KISSA", "").strip()
    if ist and ist != "sirada": k = next(x for x in L if x["id"] == ist)
    else:
        kal = [x for x in L if x["id"] not in kul]
        if not kal: raise SystemExit("Kıssa stoğu bitti: kissa/kissalar.json'a yeni kıssa ekle")
        k = kal[0]
    if not k.get("golge"): raise SystemExit(f"{k['id']}: gölge sahnesi yok, eski çizgi film kullanılacak")
    os.makedirs(OUT, exist_ok=True); V = Kissa(k); SL = satirlar(k); DUR, oran = film.seslendir(SL, "/tmp/kissa_ses"); [S.pop("oku", None) for S in SL]
    print(f"Kıssa: {k['id']} · {DUR:.1f} sn"); cz = functools.partial(ciz, V, SL, DUR)
    if len(sys.argv) > 1 and sys.argv[1] == "kare":
        for i, t in enumerate(map(float, sys.argv[2:]) if len(sys.argv) > 2 else [S["bas"] + S["sure"] * .72 for S in SL]): cv2.imwrite(f"{OUT}/g_{i:02d}.jpg", cz(t), [1, 88])
        kapak(V, SL, DUR, f"{OUT}/g_kapak.jpg"); return
    if sum(oran) / len(oran) < .6: raise SystemExit("Ses metinle uyuşmuyor")
    karistir(SL, DUR, f"{OUT}/a.wav", k); film.render(cz, SL, W, H, f"{OUT}/a.wav", f"{OUT}/kissa.mp4", f"{OUT}/p"); kapak(V, SL, DUR, f"{OUT}/kapak.jpg")
    json.dump({"video": "kissa/out/kissa.mp4", "kapak": "kissa/out/kapak.jpg", "id": k["id"], "baslik": k["yt_baslik"], "tarz": "golge",
               "aciklama": k["aciklama"] + "\n\nBu hikâye halk kıssalarından uyarlanmıştır. 💬 " + k["cta"] + "\n\n#kıssadanhisse #hikaye #ibretlikhikaye #shorts", "etiketler": ",".join(k["etiketler"])}, open(f"{OUT}/yayin.json", "w", encoding="utf-8"), ensure_ascii=False)
    with open(f"{OUT}/altyazi.txt", "w", encoding="utf-8") as f: [f.write(f"{S['bas']:6.2f}-{S['bas'] + S['sure']:6.2f}  {' '.join(w[0] for w in S['kel'])}\n") for S in SL]
    print("Bitti")
if __name__ == "__main__": main()
