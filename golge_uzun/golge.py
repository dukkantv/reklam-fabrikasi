# Kasa Kurgu - "Dedektif Golge" denemesi. Siyah-beyaz golge oyunu; renk yalniz ipucunda (mum) ve katilde (kirmizi).
import sys, os, math, subprocess, json
import numpy as np, cv2, cairocffi as cairo
import cizgi as Z
from cizgi import *
SY = (.035, .035, .05); KAG = (.94, .92, .86); AMB = (1., .70, .22); KIR = (1., .16, .20); GRI = (.62, .64, .70); TEN = (.80, .79, .76)
F = "Inter Display Black"; F2 = "Inter Display ExtraBold"
IN = 4; 

def yol(cv, f, col=SY, a=1.0, kenar=None, kw=4):
    c = cv.c; c.new_path(); f(c); c.set_source_rgba(*col, a); c.fill_preserve()
    if kenar: c.set_source_rgba(*kenar, a); c.set_line_width(kw); c.stroke()
    c.new_path()
def ell(cv, x, y, rx, ry, col=SY, a=1.0):
    with tr(cv, x, y, 0, rx / 100, ry / 100): circ(cv, 0, 0, 100, col, a)

def mum(cv, x, y, L, t, s=1.0, yan=1.0, tabak=True, vurgu=None, tohum=0):
    """y = mumun tabani. L = boy (yeni mum 130)"""
    with tr(cv, x, y, 0, s):
        if tabak:
            ell(cv, 0, 6, 40, 10); box(cv, -20, -10, 40, 16, 5, SY)
        box(cv, -15, -L, 30, L, 6, KAG)
        box(cv, 5, -L + 3, 9, L - 4, 4, (.70, .67, .60))
        if L < 100:    # erimis: damlalar
            for dx, l in ((-15, 34), (10, 46), (-4, 22)): box(cv, dx - 4, -L - 2, 11, l, 5, KAG)
            ell(cv, 0, -2, 27, 7, KAG)
        if vurgu: box(cv, -23, -L - 8, 46, L + 14, 12, (0, 0, 0), 0.001); box(cv, -23, -L - 8, 46, L + 14, 12, vurgu, .0, None); 
        line(cv, [(0, -L), (0, -L - 12)], 4, (.1, .08, .08))
        if yan > 0:
            w = math.sin(t * 9 + tohum * 2) * .10 + math.sin(t * 23 + tohum) * .05; h = (44 + 4 * math.sin(t * 17 + tohum)) * yan
            with tr(cv, 0, -L - 8, w):
                for k, col in ((1, AMB), (.55, (1, .95, .7))):
                    def f(c, m):
                        c.new_path(); c.move_to(0, 4); c.curve_to(17 * k, -h * .25 * k, 9 * k, -h * .6 * k, 0, -h * k); c.curve_to(-9 * k, -h * .6 * k, -17 * k, -h * .25 * k, 0, 4)
                        c.set_source_rgba(*col, m); c.fill()
                    cv.both(f, .9 if k == 1 else 0)
            circ(cv, 0, -L - 24, 62, AMB, .0001); gr = cairo.RadialGradient(0, -L - 24, 4, 0, -L - 24, 92); gr.add_color_stop_rgba(0, *AMB, .55 * yan); gr.add_color_stop_rgba(.45, *AMB, .20 * yan); gr.add_color_stop_rgba(1, *AMB, 0); cv.g.set_source(gr); cv.g.new_path(); cv.g.arc(0, -L - 24, 92, 0, 7); cv.g.fill()

def gozler(cv, x, y, ara, t, bx=0, by=0, k=1.0, kas=0, col=(1, 1, 1), tohum=0, r=13, acik=True):
    q = (t + tohum * .9) % 3.1; kp = max(.1, abs(q - .07) / .07) if q < .14 else 1
    for s in (-1, 1):
        with tr(cv, x + s * ara, y, 0, 1, max(.1, k * kp)):
            if acik: circ(cv, 0, 0, r + 3.5, SY)
            circ(cv, 0, 0, r, col, isik=0 if acik else .25); circ(cv, bx * r * .5, by * r * .45, r * .48, SY)
        if kas or acik: line(cv, [(x + s * (ara - 13), y - 25 + kas * 7), (x + s * (ara + 13), y - 25 - kas * 7)], 6, SY if acik else col)

def kol(cv, a, b, w=30, yon=1, l=118, col=SY, el=TEN):
    k, u = ik(a[0], a[1], b[0], b[1], l, l, yon); line(cv, [a, k, u], w, col); circ(cv, u[0], u[1], w * .52, el)

def kisi(cv, kim, x, y, s, t, L=60, bx=0., by=0., goz=1., kas=0., tut=True, sag=None, sol=None, yan=1., kenar=None, isil=True):
    """kim: 0 Selma, 1 Kerem, 2 Doktor Vedat. Sag elinde mum (tut). kenar: renkli arka isik"""
    ne = .004 * math.sin(t * 1.9 + kim)
    with tr(cv, x, y, 0, s, s * (1 + ne)):
        c = cv.c
        ell(cv, 0, 4, 135, 16, (0, 0, 0), .45)
        el = sag or (128, -318); kalan = sol
        if kenar:   # siluetin etrafinda isik
            g = cv.g; g.set_source_rgba(*kenar, .55); g.new_path(); g.arc(0, -470, 125, 0, 7); g.fill(); g.rectangle(-120, -420, 240, 400); g.fill()
        if kim == 0:
            def et(c): c.move_to(-46, -432); c.curve_to(-58, -380, -50, -340, -42, -318); c.curve_to(-70, -200, -120, -90, -134, 0); c.line_to(134, 0); c.curve_to(120, -90, 70, -200, 42, -318); c.curve_to(50, -340, 58, -380, 46, -432); c.close_path()
            kol(cv, (-42, -412), kalan or (-96, -235), 24, 1); yol(cv, et)
            line(cv, [(-40, -316), (40, -316)], 5, GRI); [line(cv, [(q * .35, -290), (q, -18)], 3, GRI, .35) for q in (-80, -28, 28, 80)]
            box(cv, -13, -474, 26, 54, 6, TEN); circ(cv, 0, -606, 34, SY); ell(cv, 0, -532, 68, 66); ell(cv, 0, -514, 50, 57, TEN); yol(cv, lambda c: (c.move_to(-54, -520), c.curve_to(-40, -560, 10, -556, 22, -568), c.curve_to(40, -552, 50, -540, 54, -520), c.curve_to(60, -600, -60, -600, -54, -520), c.close_path()))
            line(cv, [(-30, -590), (30, -598)], 5, KAG); circ(cv, -56, -478, 6, KAG); circ(cv, 56, -478, 6, KAG)
            for i in range(-3, 4): circ(cv, i * 11, -428 + 9 - abs(i) * 4, 5, KAG)
            gozler(cv, 0, -514, 21, t, bx, by, goz, kas, tohum=0); line(cv, [(-9, -482), (9, -482)], 6, SY)
            oz = (42, -412)
        elif kim == 1:
            for q in (-1, 1): line(cv, [(q * 26, -250), (q * 32, -8)], 42, SY); box(cv, q * 32 - 24 + q * 8, -18, 52, 20, 9, SY)
            def et(c): c.move_to(-76, -425); c.curve_to(-40, -452, 40, -452, 76, -425); c.line_to(58, -220); c.line_to(-58, -220); c.close_path()
            kol(cv, (-64, -408), kalan or (-98, -205), 28, 1); yol(cv, et)
            yol(cv, lambda c: (c.move_to(-20, -440), c.line_to(0, -330), c.line_to(20, -440), c.close_path()), KAG)
            yol(cv, lambda c: (c.move_to(0, -424), c.line_to(-24, -438), c.line_to(-24, -410), c.close_path(), c.move_to(0, -424), c.line_to(24, -438), c.line_to(24, -410), c.close_path()), SY)
            box(cv, -14, -484, 28, 50, 6, TEN); ell(cv, 0, -532, 52, 64, TEN); circ(cv, -52, -528, 11, TEN); circ(cv, 52, -528, 11, TEN)
            yol(cv, lambda c: (c.move_to(-56, -540), c.curve_to(-74, -640, 20, -650, 70, -622), c.curve_to(58, -614, 66, -580, 56, -540), c.curve_to(48, -566, 30, -574, 6, -572), c.curve_to(-20, -570, -44, -580, -48, -548), c.close_path()))
            gozler(cv, 0, -528, 20, t, bx, by, goz, kas, tohum=1.3); line(cv, [(-10, -492), (12, -495)], 6, SY)
            oz = (64, -408)
        else:
            for q in (-1, 1): line(cv, [(q * 36, -150), (q * 38, -8)], 46, SY); box(cv, q * 38 - 28 + q * 8, -18, 58, 20, 9, SY)
            def et(c): c.move_to(-70, -412); c.curve_to(-40, -440, 40, -440, 70, -412); c.curve_to(128, -330, 130, -210, 106, -105); c.line_to(-106, -105); c.curve_to(-130, -210, -128, -330, -70, -412); c.close_path()
            kol(cv, (-72, -388), kalan or (-134, -215), 32, 1); yol(cv, et)
            line(cv, [(0, -395), (0, -115)], 3, GRI, .6); [circ(cv, 12, q, 4.5, GRI) for q in (-330, -270, -210)]
            c.new_path(); c.move_to(-34, -428); c.curve_to(-44, -330, -10, -320, -6, -290); c.move_to(34, -428); c.curve_to(40, -370, 10, -330, -6, -290); c.set_source_rgba(*KAG, 1); c.set_line_width(6); c.stroke(); circ(cv, -6, -280, 12, KAG)
            circ(cv, -66, -486, 17, TEN); circ(cv, 66, -486, 17, TEN); ell(cv, 0, -488, 66, 68, TEN); [line(cv, [(q * 62, -512), (q * 58, -532)], 20, SY) for q in (-1, 1)]
            gozler(cv, 0, -494, 27, t, bx, by, goz, kas, tohum=2.1)
            for q in (-1, 1): circ(cv, q * 27, -494, 25, SY, 1, 5)
            line(cv, [(-4, -496), (4, -496)], 5, SY)
            yol(cv, lambda c: (c.move_to(0, -460), c.curve_to(-18, -474, -38, -462, -46, -446), c.curve_to(-28, -448, -12, -444, 0, -452), c.curve_to(12, -444, 28, -448, 46, -446), c.curve_to(38, -462, 18, -474, 0, -460), c.close_path()), SY)
            oz = (72, -388)
        if tut or sag:
            k, u = ik(oz[0], oz[1], el[0], el[1], 118, 118, -1); 
            line(cv, [oz, k, u], 26 + 3 * kim, SY)
            if tut: mum(cv, u[0], u[1] - 14, L, t, 1, yan, tohum=kim)
            circ(cv, u[0], u[1], 17, TEN)

def dedektif(cv, x, y, s, t, yur=0., bx=0., sapka=0.):
    with tr(cv, x, y - abs(math.sin(yur)) * 8 * s, 0, s):
        ell(cv, 0, 4, 130, 15, (0, 0, 0), .5)
        f = math.sin(yur) * 34
        line(cv, [(-18, -170), (-26 + f, -8)], 40, SY); line(cv, [(18, -170), (26 - f, -8)], 40, SY)
        yol(cv, lambda c: (c.move_to(-70, -440), c.curve_to(-92, -300, -104, -180, -112 - f * .3, -95), c.line_to(112 - f * .3, -95), c.curve_to(104, -180, 92, -300, 70, -440), c.close_path()))
        line(cv, [(-84, -285), (84, -285)], 7, GRI, .8); box(cv, -14, -299, 28, 28, 4, SY, 1, GRI, 5)
        kol(cv, (-66, -415), (-70, -235), 34, 1, el=SY); kol(cv, (66, -415), (46, -552) if sapka > .5 else (74, -235), 34, -1, el=SY)
        ell(cv, 0, -500, 54, 60)
        yol(cv, lambda c: (c.move_to(-30, -410), c.line_to(-104, -500), c.line_to(-58, -405), c.close_path(), c.move_to(30, -410), c.line_to(104, -500), c.line_to(58, -405), c.close_path()))   # kalkik yaka
        gozler(cv, 0, -508, 21, t, bx, 0, .62, .6, tohum=.7, r=14, acik=False)
        with tr(cv, 0, -540 - sapka * 10, -.05):
            ell(cv, 0, 0, 118, 17); yol(cv, lambda c: (c.move_to(-62, 0), c.curve_to(-60, -60, -44, -92, -18, -84), c.curve_to(0, -78, 8, -84, 22, -86), c.curve_to(46, -88, 60, -56, 62, 0), c.close_path()))
            line(cv, [(-60, -12), (60, -12)], 11, GRI)

# ---------- arka planlar ----------
def _isik(cx, cy, rx, ry, ic, dis, mavi=1.07):
    y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); r = ((x * 8 - cx) / rx) ** 2 + ((y * 8 - cy) / ry) ** 2
    g = dis + (ic - dis) * np.exp(-r); im = np.stack([g * mavi, g * 1.0, g * .97], -1)
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
def _ciz(f, im, bulan=0):
    cv = C(); f(cv); cv.sf.flush(); a = np.frombuffer(cv.sf.get_data(), np.uint8).reshape(H, W, 4).astype(np.float32)
    if bulan: a = cv2.GaussianBlur(a, (0, 0), bulan)
    return im * (1 - a[..., 3:] / 255) + a[..., :3]
def perde():
    def f(cv):
        for x in range(-20, 1120, 120): line(cv, [(x, 0), (x + 14, 1170)], 20, (0, 0, 0), .10)
        box(cv, 0, 1150, W, 800, 0, (.02, .02, .03), .82)
    return _ciz(f, _isik(540, 760, 620, 620, 178, 22), 7)
def gece():
    im = _isik(770, 430, 560, 620, 120, 16, 1.18)
    def f(cv):
        circ(cv, 800, 400, 125, (.93, .94, .97)); circ(cv, 765, 375, 22, (.8, .81, .85)); circ(cv, 840, 440, 30, (.82, .83, .87)); 
    im = _ciz(f, im, 1.5)
    def b(cv):
        for i in range(9): ell(cv, 90 + i * 130, 560 + 70 * math.sin(i * 2.1), 190, 38, (.06, .07, .10), .55)
    return _ciz(b, im, 14)
def oda():
    def f(cv):
        box(cv, 190, 420, 560, 640, 16, (.74, .77, .84), .75)
        for x in (190, 377, 563, 750): line(cv, [(x, 410), (x, 1065)], 16, (.03, .03, .05))
        for y in (420, 740, 1060): line(cv, [(180, y), (760, y)], 16, (.03, .03, .05))
        for s, x in ((1, 150), (-1, 790)):
            c = cv.c; c.new_path(); c.move_to(x - s * 90, 370); c.line_to(x + s * 120, 370); c.curve_to(x + s * 90, 650, x - s * 20, 800, x + s * 20, 1130); c.line_to(x - s * 90, 1130); c.close_path(); c.set_source_rgba(.05, .05, .07, 1); c.fill()
        box(cv, 0, 1150, W, 800, 0, (.02, .02, .03), .85)
    return _ciz(f, _isik(480, 740, 520, 560, 118, 20), 4)
def kapi():
    def f(cv):
        c = cv.c; c.new_path(); c.move_to(330, 430); c.line_to(750, 430); c.line_to(750, 1170); c.line_to(1010, 1920); c.line_to(70, 1920); c.line_to(330, 1170); c.close_path()
        g = cairo.LinearGradient(0, 430, 0, 1800); g.add_color_stop_rgba(0, .95, .96, 1, 1); g.add_color_stop_rgba(.55, .85, .87, .92, .95); g.add_color_stop_rgba(1, .5, .52, .6, 0); c.set_source(g); c.fill()
    return _ciz(f, _isik(540, 800, 480, 620, 60, 10), 6)
def salon():
    def f(cv):
        box(cv, 620, 330, 330, 560, 10, (.70, .73, .80), .7)
        for x in (620, 785, 950): line(cv, [(x, 325), (x, 895)], 14, (.03, .03, .05))
        for y in (330, 610, 890): line(cv, [(612, y), (958, y)], 14, (.03, .03, .05))
        box(cv, 150, 420, 250, 320, 8, (.05, .05, .07), .95); box(cv, 172, 442, 206, 276, 4, (.2, .2, .24)); ell(cv, 275, 540, 45, 55, (.05, .05, .07)); ell(cv, 275, 690, 85, 70, (.05, .05, .07)); box(cv, 150, 718, 250, 24, 4, (.05, .05, .07))
        box(cv, 0, 1150, W, 800, 0, (.02, .02, .03), .85)
    return _ciz(f, _isik(700, 700, 560, 600, 120, 18), 3)
def koyu(): return _isik(540, 760, 620, 620, 74, 12)
PER, GEC, ODA, KAP, SAL, KOY = [np.clip(f(), 0, 255).astype(np.uint8) for f in (perde, gece, oda, kapi, salon, koyu)]
_r = np.random.default_rng(5); GREN = [cv2.resize(_r.integers(0, 10, (H // 2, W // 2), np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)[..., None].repeat(3, 2) for _ in range(6)]

# ---------- sahneler: (cizer, arka plani dondurur, simsek 0-1) ----------
SAY = 6
BOY = (62, 58, 122); AD = ("SELMA", "KEREM", "DR. VEDAT"); HRF = "ABC"
def yagmur(cv, t, a=.35):
    for i in range(60):
        y = (rnd(i) * 1500 + t * (1300 + 500 * rnd(i + 7))) % 1500 - 60; x = rnd(i + 30) * 1180 - 30; line(cv, [(x, y), (x - 9, y + 52)], 3, (.75, .8, .9), a)
def simsek(t, z): u = t - z; return 0 if u < 0 or u > .55 else (1 if u < .06 else .25 if u < .12 else .85 if u < .18 else .85 * (1 - (u - .18) / .37))
def sira(cv, t, bx=0, by=0, s=.96, y=1165, kas=0, isaret=True, goz=1.):
    for i, x in enumerate((178, 508, 838)):
        kisi(cv, i, x, y, s, t, BOY[i], bx if not callable(bx) else bx(i), by, goz=goz, kas=kas)
def harf(cv, x, y, h, k=1., col=KAG, yz=SY, r=46):
    with tr(cv, x, y, 0, k): circ(cv, 0, 0, r, col); text(cv, h, 0, 0, r * 1.25, yz)

def g0(cv, t, d, g):
    z = wt(0, 4) - .05; k = wt(0, 6) - .1
    sira(cv, t, (lambda i: 0) if t < z else (lambda i: (.9, (-.9 if t < k else .9), -.9)[i]), 0, goz=1 if t < z else 1.15)
    if t < k + .15:
        text(cv, "3 ŞÜPHELİ", 540, 235, 118, KAG, ol=14)
        if t > z:
            with tr(cv, 540, 375, 0, back(pr(t, z, .25))): text(cv, "1 KATİL", 0, 0, 150, KIR, isik=.7, ol=14)
    else:
        with tr(cv, 540, 300, 0, back(pr(t, k + .15, .3))): text(cv, "KANIT EKRANDA", 0, 0, 122, AMB, isik=.5, ol=14, maxw=960)
    return PER, simsek(t, z)

def kosk(cv, t, isik, mumlar):
    with tr(cv, 520, 1190, 0, 1.0):
        yol(cv, lambda c: (c.move_to(-560, 40), c.curve_to(-300, -50, 300, -60, 620, 40), c.line_to(620, 760), c.line_to(-560, 760), c.close_path()))
        box(cv, -300, -400, 600, 400, 0, SY)
        for x, w, h in ((-330, 170, 560), (160, 170, 560)):
            box(cv, x, -h, w, h, 0, SY); yol(cv, lambda c: (c.move_to(x - 26, -h + 4), c.line_to(x + w / 2, -h - 170), c.line_to(x + w + 26, -h + 4), c.close_path()))
        yol(cv, lambda c: (c.move_to(-190, -396), c.line_to(0, -520), c.line_to(190, -396), c.close_path()))
        box(cv, -60, -560, 34, 150, 0, SY)
        P = [(-285, -470), (205, -470), (-285, -300), (-120, -300), (40, -300), (205, -300), (-285, -140), (205, -140)]
        M = {0: 0, 4: 1, 5: 2}
        for i, (x, y) in enumerate(P):
            a = isik if rnd(i) > .2 else isik * .85
            box(cv, x, y, 78, 104, 8, (.10, .10, .14)); 
            if a > 0: box(cv, x, y, 78, 104, 8, (.95, .96, 1), a, None)
            line(cv, [(x + 39, y), (x + 39, y + 104)], 6, SY); line(cv, [(x, y + 52), (x + 78, y + 52)], 6, SY)
        box(cv, -46, -130, 92, 134, 40, (.16, .16, .2))
def g1(cv, t, d, g):
    kz = wt(1, 4) - .05; m = wt(1, 5) - .1
    if t < m:
        u = t - kz; isik = 1 if u < 0 else (0 if int(u * 22) % 2 == 0 or u > .4 else .8)
        kosk(cv, t, isik, 0); yagmur(cv, t)
        with tr(cv, 300, 300, 0, back(pr(t, 0, .3))): text(cv, "22:00", 0, 0, 175, KAG, ol=16)
        return GEC, simsek(t, kz)
    u = t - m; k = eo(pr(u, 0, .45)); oy = (1 - k) * 700
    z = [wt(1, 6) - .05, wt(1, 7) - .05, wt(1, 9) - .05]
    with tr(cv, 540, 1075 + oy):
        ell(cv, 0, 40, 420, 48); box(cv, -420, 16, 840, 26, 13, GRI); ell(cv, 0, 14, 400, 26, (.14, .14, .18))
        yol(cv, lambda c: (c.move_to(-60, 60), c.line_to(60, 60), c.line_to(96, 900), c.line_to(-96, 900), c.close_path())); box(cv, -78, 82, 156, 60, 20, KAG)
    for i, x in enumerate((290, 540, 790)): mum(cv, x, 1075 + oy, 130, t, 2.6, eo(pr(t, z[0] + i * .22, .2)), tohum=i)
    a = pr(t, z[2] - .1, .25)
    if a > 0:
        for j in range(int(34 * a)): line(cv, [(150 + j * 23, 737), (161 + j * 23, 737)], 6, KAG)
        with tr(cv, 540, 330, 0, back(pr(t, z[2] - .1, .3))): text(cv, "3 AYNI MUM", 0, 0, 130, AMB, isik=.5, ol=14)
    return KOY, 0

def g2(cv, t, d, g):
    o = wt(2, 6) - .1
    with tr(cv, 400, 1165):     # koltuk + sarkan kol
        for x in (-190, 190): line(cv, [(x, -30), (x * 1.06, 0)], 24, SY)
        yol(cv, lambda c: (c.move_to(-215, -40), c.line_to(-230, -300), c.curve_to(-225, -350, -170, -350, -165, -300), c.curve_to(-190, -480, -170, -640, -110, -655), c.curve_to(-40, -690, 40, -690, 110, -655), c.curve_to(170, -640, 190, -480, 165, -300), c.curve_to(170, -350, 225, -350, 230, -300), c.line_to(215, -40), c.close_path()))
        for q in (-80, 0, 80):
            for p in (-560, -470, -380): circ(cv, q + (40 if p == -470 else 0) - (20 if p == -470 else 0), p, 7, GRI, .7)
        line(cv, [(196, -318), (262, -260), (268, -120)], 30, SY); box(cv, 252, -152, 34, 18, 4, KAG); line(cv, [(268, -118), (262, -76)], 13, TEN); line(cv, [(274, -118), (280, -72)], 13, TEN)
    u = t - o; dus = cl((t - o + .25) / .25)      # kadeh
    gx, gy = mix(672, 735, dus), mix(1080, 1150, dus * dus)
    with tr(cv, gx, gy, 1.5 * dus, 1.2): yol(cv, lambda c: (c.move_to(-26, -70), c.curve_to(-26, -30, -8, -26, -4, -22), c.line_to(-4, -4), c.line_to(-22, 0), c.line_to(22, 0), c.line_to(4, -4), c.line_to(4, -22), c.curve_to(8, -26, 26, -30, 26, -70), c.close_path()), KAG)
    if u > 0:
        for i in range(9): x = 735 + (rnd(i) - .4) * 260 * eo(pr(u, 0, .4)); y = 1158 - 60 * math.sin(math.pi * pr(u, 0, .4)) * rnd(i + 5); yol(cv, lambda c: (c.move_to(x, y), c.line_to(x + 14, y - 12), c.line_to(x + 18, y + 4), c.close_path()), KAG)
    with tr(cv, 540, 220, 0, back(pr(t, 0, .3))): text(cv, "23:00", 0, 0, 175, KAG, ol=16)
    if u > 0:
        with tr(cv, 800, 1010, -.12, 1.5 - .5 * eo(pr(u, 0, .16))): 
            c = cv.c; rr(c, -190, -62, 380, 124, 10); c.set_source_rgba(.03, .03, .05, .9); c.fill_preserve(); c.set_source_rgba(*KIR, 1); c.set_line_width(9); c.stroke(); text(cv, "CİNAYET", 0, 0, 76, KIR, isik=.5)
    return SAL, simsek(t, o)

def ifade(i, soz):
    def f(cv, t, d, g):
        n = 3 + i; ga = eo(pr(t, 0, .35)); dx = (1 - ga) * -260
        son = i == 2 and t > d * .62
        el = {0: dict(sol=(-40, -300), sag=(62, -300)), 1: dict(sol=(-90, -215), sag=(80 + 12 * math.sin(t * 15), -268 + 5 * math.sin(t * 21))), 2: dict(sol=(-134, -215), sag=(92, -330))}[i]
        kisi(cv, i, 370 + dx, 1165, 1.18, t, 60, (.5 if i < 2 else (-.9 if son else .2)), (.8 if i < 2 and (t % 1.9) < 1.1 else 0), tut=False, kas=(.8 if son else 0), goz=1.2 if son else 1, **el)
        with tr(cv, 370 + dx, 1165, 0, 1.18):
            if i == 0: yol(cv, lambda c: (c.move_to(10, -292), c.line_to(-62, -318), c.line_to(-62, -372), c.line_to(10, -346), c.line_to(82, -372), c.line_to(82, -318), c.close_path()), KAG, 1, SY, 5); line(cv, [(10, -346), (10, -292)], 5, SY)
            if i == 1:
                with tr(cv, 40, -262, -.08): box(cv, -62, 0, 120, 14, 3, KAG)
                with tr(cv, 80 + 12 * math.sin(t * 15), -276 + 5 * math.sin(t * 21), .5): line(cv, [(0, 0), (10, -70)], 9, KAG)
            if i == 2 and son:
                q = (t * 1.6) % 1; ell(cv, 52, -540 + 50 * q, 8, 13, (.45, .72, 1), 1 - q)
        # sehpa + mum
        box(cv, 690, 985, 300, 26, 8, SY); line(cv, [(730, 1005), (715, 1165)], 20, SY); line(cv, [(950, 1005), (965, 1165)], 20, SY)
        mum(cv, 840, 980, BOY[i], t, 2.1, tohum=i)
        harf(cv, 190, 225, HRF[i], back(pr(t, 0, .3)), r=62)
        text(cv, AD[i], 280, 225, 112, KAG, ga, anchor=0, ol=14)
        a = eo(pr(t, wt(n, 1 if i < 2 else 3), .3))
        if a > 0: text(cv, soz, 540, 350, 62, GRI, a, F2, ol=10, maxw=940)
        return ODA, 0
    return f

def halkasay(cv, t, z, n=3, y=432):
    u = t - z
    if 0 <= u < n:
        k = n - int(u); f = u % 1
        circ(cv, 540, y, 76, SY, .85); circ(cv, 540, y, 76, (.3, .3, .36), 1, 15); circ(cv, 540, y, 76, AMB, 1, 15, .6, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - f)); text(cv, str(k), 540, y, 96 * (1.25 - .25 * eo(pr(f, 0, .2))), KAG)
def g6(cv, t, d, g):
    q = wt(6, 4) - .12; sn = KEL[6][-1][2] + .15
    if t < q:
        k = eio(pr(t, 0, q * .72)); dedektif(cv, 540, mix(1080, 1185, k), mix(.72, 1.32, k), t, (t * 11 if k < 1 else 0), bx=0 if t < q * .7 else .8)
        z = wt(6, 2) - .05
        if t > z:
            with tr(cv, 540, 250, 0, back(pr(t, z, .25))): text(cv, "1 YALANCI", 0, 0, 150, KAG, ol=16)
        return KAP, 0
    sira(cv, t, lambda i: (.5, .0, -.9)[i], 0, kas=0)
    for i, x in enumerate((178, 508, 838)): harf(cv, x, 1245, HRF[i], back(pr(t, q + .1 + i * .1, .25)))
    with tr(cv, 540, 265, 0, back(pr(t, q, .3))): text(cv, "KATİL KİM?", 0, 0, 158, KAG, ol=16)
    halkasay(cv, t, sn)
    return PER, 0

def g7(cv, t, d, g):
    b = wt(7, 2) - .12
    if t < b:
        k = eo(pr(t, 0, .4))
        for i, x in ((0, 178), (1, 508)): kisi(cv, i, x - 500 * k, 1165, .96, t, BOY[i])
        kisi(cv, 2, mix(838, 500, k), 1175, mix(.96, 1.28, k), t, BOY[2], 0, 0, goz=1.35, kas=-.9, kenar=KIR)
        with tr(cv, 540, 250, 0, back(pr(t, .05, .3))): text(cv, "DR. VEDAT", 0, 0, 160, KIR, isik=.8, ol=16)
        return PER, simsek(t, 0)
    u = t - b; e = wt(7, 5) - .1; o = wt(7, 7) - .1; er = eio(pr(t, b + .15, max(.5, e - b)))
    for i, x in enumerate((240, 540, 840)):
        L = mix(130, BOY[i], er if i < 2 else er); kt = i == 2
        if kt and t > o: cv.g.set_source_rgba(*KIR, .5 + .2 * math.sin(t * 12)); cv.g.rectangle(x - 80, 1060 - 430, 160, 440); cv.g.fill()
        ell(cv, x, 1064, 135, 24); mum(cv, x, 1050, L, t, 3.0, tohum=i); harf(cv, x, 1160, HRF[i], 1, KIR if kt and t > o else KAG, KAG if kt and t > o else SY, 54)
        if i < 2 and er > .3:
            line(cv, [(x + 92, 668), (x + 92, 668 + 190 * er)], 9, KAG); line(cv, [(x + 70, 640 + 190 * er), (x + 92, 668 + 190 * er), (x + 114, 640 + 190 * er)], 9, KAG)
    for j in range(38): line(cv, [(110 + j * 23, 648), (121 + j * 23, 648)], 6, KAG, .9)
    text(cv, "22:00'deki boy", 540, 560, 46, GRI, 1, F2, ol=8)
    with tr(cv, 540, 300, 0, back(pr(u, 0, .3))):
        if t < o: text(cv, "1 SAAT YANDI", 0, 0, 132, AMB, isik=.5, ol=14)
        else: text(cv, "BU ERİMEMİŞ!", 0, 0, 136, KIR, isik=.7, ol=14)
    return KOY, 0

def g8(cv, t, d, g):
    q = wt(8, 3) - .1; p = wt(8, 2)
    kisi(cv, 2, 360, 1165, 1.08, t, BOY[2], .9 if t < p else 0, 0 if t < p else .7, tut=True, yan=1 - eo(pr(t, p + .05, .15)), kas=-.8 if t > p else 0, goz=1.2, kenar=KIR if t > p else None)
    dedektif(cv, mix(1300, 815, eo(pr(t, .0, .5))), 1172, 1.08, t, t * 11 if t < .5 else 0, bx=-.9 if t < q else 0, sapka=float(t > q))
    u = cl((t - p) / .16); y = -1350 + 1350 * u * u
    for x in range(110, 620, 88): box(cv, x, 520 + y, 24, 655, 8, (.09, .09, .12), 1, GRI, 3)
    if t > p - .05: box(cv, 80, 505 + y, 560, 34, 8, SY, 1, GRI, 3); box(cv, 80, 1152 + y, 560, 30, 8, SY, 1, GRI, 3)
    if t < q:
        with tr(cv, 540, 260, 0, back(pr(t, .05, .3))): text(cv, "YALAN SÖYLEDİ", 0, 0, 122, KIR, isik=.7, ol=14, maxw=960)
    else:
        with tr(cv, 540, 250, 0, back(pr(t, q, .3))): text(cv, "KAÇ SANİYEDE", 0, 0, 122, KAG, ol=14); text(cv, "BULDUN?", 0, 135, 140, AMB, isik=.5, ol=14)
    return PER, 0

Z.ALT[:] = ["Bu üç kişiden biri *katil. | Ve *kanıt, şu an | *gözünün *önünde.",
 "Saat *22:00'de, köşkün | elektriği *kesildi. | Kâhya, üç misafire de | *aynı *mumdan verdi.",
 "Saat *23:00'te ise, | ev sahibi salonda | *ölü *bulundu.",
 "Selma, | bir saattir odamda, | *mum *ışığında kitap | okuyorum dedi.",
 "Kerem, | ben de odamdaydım, | *mektup yazıyordum dedi.",
 "Doktor Vedat ise, | mumu yaktım, | *odamdan *hiç | *çıkmadım dedi.",
 "Ama biri *yalan söylüyor. | *Dikkatli bak. | *Katil *kim?",
 "*Doktor *Vedat! | Bir saat yanan | mum *erir. | Onunki neredeyse | *hiç *erimemiş.",
 "Yani odasında *değildi. | Sen *kaç *saniyede buldun?"]
SAHNE = [g0, g1, g2, ifade(0, "“Kitap okuyordum.”"), ifade(1, "“Mektup yazıyordum.”"), ifade(2, "“Odamdan hiç çıkmadım.”"), g6, g7, g8]
Z.YEL = AMB

def frame(t, alt=True):
    i = max(k for k in range(len(BAS)) if BAS[k] <= t + 1e-6); lt = t - BAS[i]; cv = C()
    arka, sm = SAHNE[i](cv, lt, SURE[i], t)
    text(cv, "KASA KURGU", 540, 92, 34, GRI, .9, F2)
    if alt and not (i == SAY and lt > KEL[SAY][-1][2] + .4): Z.altyazi(cv, i, lt)
    cv.c.set_source_rgb(*AMB); cv.c.rectangle(0, H - 10, W * t / DUR, 10); cv.c.fill()
    cv.sf.flush(); cv.gs.flush()
    fg = np.frombuffer(cv.sf.get_data(), np.uint8).reshape(H, W, 4); gl = np.frombuffer(cv.gs.get_data(), np.uint8).reshape(H // 4, W // 4, 4)[..., :3]
    gl = cv2.add(cv2.GaussianBlur(gl, (0, 0), 5), cv2.GaussianBlur(gl, (0, 0), 20)); gl = cv2.resize(gl, (W, H), interpolation=cv2.INTER_LINEAR)
    out = cv2.convertScaleAbs(arka, alpha=1 + .9 * sm, beta=55 * sm) if sm > 0 else arka
    out = cv2.add(out, gl); ia = cv2.cvtColor(255 - fg[..., 3], cv2.COLOR_GRAY2BGR)
    out = cv2.add(cv2.multiply(out, ia, scale=1 / 255), fg[..., :3])
    out = cv2.addWeighted(out, 1, gl, .30, 0)
    return cv2.add(out, GREN[int(t * 15) % 6])

def parca(i):
    a, b = round(BAS[i] * FPS), round((BAS[i] + SURE[i]) * FPS); ad = f"out/p{i}.mp4"; g = f"out/p{i}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-crf", "24", "-preset", "veryfast", "-threads", "2", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-pix_fmt", "yuv420p", g], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.rename(g, ad)
if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    if sys.argv[1] == "kare":
        for t in map(float, sys.argv[2:]): cv2.imwrite(f"out/k_{t:05.2f}.jpg", frame(t), [1, 90])
    else:
        from multiprocessing import Pool
        S = [int(x) for x in sys.argv[2:]] or list(range(len(BAS)))
        with Pool(2) as h: h.map(parca, S, chunksize=1)
        open("out/l.txt", "w").writelines(f"file 'p{i}.mp4'\n" for i in range(len(BAS)))
        subprocess.run("ffmpeg -v error -y -f concat -i out/l.txt -c copy out/v.mp4", shell=True, check=True)
