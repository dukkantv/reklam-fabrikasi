# Kasa Kurgu - Dedektif Golge 3: "Tunel". Buharli tren; ipucu yuzdeki komur tozu.
import golge as G, cizgi as Z, golge2 as M
from golge import *
from golge2 import baslik
G.SAY = 8
AD3 = {"kemal": "KEMAL", "nuri": "NURİ BEY", "suna": "SUNA", "orhan": "ORHAN"}; HR = {"kemal": "A", "suna": "B", "orhan": "C"}
XP = {"kemal": 158, "nuri": 372, "suna": 708, "orhan": 922}; YP = 985
LEKE = {"kemal": ((-33, -42, 10, 7), (-25, -34, 6, 4), (-39, -52, 4, 4)), "suna": ((-30, -42, 17, 11), (28, -38, 15, 10), (-6, -88, 14, 6), (16, -84, 8, 5), (4, -48, 8, 6), (-38, -62, 7, 7)),
        "nuri": ((30, -44, 16, 10), (-26, -40, 12, 8), (36, -62, 7, 8), (4, -50, 8, 6))}

def yuz3(cv, kim, t, bx=0., by=0., goz=1., kas=0., hal="", leke=0., vurgu=0.):
    c = cv.c; R = TEN; gen = {"kemal": 96, "nuri": 112, "suna": 82, "orhan": 108}[kim]; a, gy, m, rb = 21, -66, -24, 53
    if kim == "suna": yol(cv, lambda c: (c.move_to(-62, -100), c.curve_to(-78, -30, -70, -8, -56, -6), c.line_to(56, -6), c.curve_to(70, -8, 78, -30, 62, -100), c.close_path()))
    yol(cv, lambda c: (c.move_to(-gen, 135), c.curve_to(-gen, 40, -gen * .6, 22, -24, 14), c.line_to(24, 14), c.curve_to(gen * .6, 22, gen, 40, gen, 135), c.close_path()))
    box(cv, -15, -20, 30, 44, 6, R); ell(cv, 0, -62, rb, 61, R)
    if kim != "suna": circ(cv, -rb, -58, 12, R); circ(cv, rb, -58, 12, R)
    if leke > 0:
        for i, (x, y, u, v) in enumerate(LEKE.get(kim, ())):
            with tr(cv, x, y, .4 * (-1) ** i): ell(cv, 0, 0, u, v, (.10, .09, .10), .80 * leke); ell(cv, u * .5, v * .6, u * .5, v * .5, (.10, .09, .10), .55 * leke)
    if kim == "kemal":      # kasket + ince biyik
        yol(cv, lambda c: (c.move_to(-24, 14), c.line_to(0, 60), c.line_to(24, 14), c.close_path()), KAG); yol(cv, lambda c: (c.move_to(-18, 18), c.line_to(18, 34), c.line_to(18, 18), c.line_to(-18, 34), c.close_path()))
        [line(cv, [(q * 52, -86), (q * 51, -66)], 9, SY) for q in (-1, 1)]
        yol(cv, lambda c: (c.move_to(-66, -92), c.curve_to(-84, -140, -30, -158, 10, -148), c.curve_to(66, -146, 78, -112, 62, -94), c.close_path()), (.20, .20, .25)); yol(cv, lambda c: (c.move_to(-66, -96), c.curve_to(-30, -84, 30, -84, 64, -96), c.curve_to(86, -88, 60, -78, 0, -80), c.curve_to(-60, -78, -84, -88, -66, -96), c.close_path()))
        line(cv, [(-18, -36), (0, -41), (18, -36)], 6, SY)
    elif kim == "nuri":     # silindir sapka + favori
        yol(cv, lambda c: (c.move_to(-26, 14), c.line_to(0, 88), c.line_to(26, 14), c.close_path()), KAG); circ(cv, 0, 24, 9, SY)
        [line(cv, [(q * 50, -80), (q * 47, -34)], 17, (.55, .55, .58)) for q in (-1, 1)]
        box(cv, -46, -190, 92, 96, 6, SY); box(cv, -46, -118, 92, 16, 2, GRI); box(cv, -74, -104, 148, 13, 6, SY)
    elif kim == "suna":     # cloche sapka + tuy
        yol(cv, lambda c: (c.move_to(-70, -82), c.curve_to(-72, -158, 72, -158, 70, -82), c.curve_to(40, -98, -40, -98, -70, -82), c.close_path()), (.22, .22, .28)); line(cv, [(-64, -96), (0, -106), (64, -96)], 9, GRI)
        line(cv, [(46, -106), (74, -150), (66, -186)], 7, KAG); line(cv, [(60, -128), (84, -156)], 5, KAG)
        yol(cv, lambda c: (c.move_to(-60, 26), c.curve_to(-20, 60, 20, 60, 60, 26), c.curve_to(30, 10, -30, 10, -60, 26), c.close_path()), (.5, .5, .55)); m = -26
    else:                   # kel + kocaman sakal + melon
        yol(cv, lambda c: (c.move_to(-54, -54), c.curve_to(-66, 60, 66, 60, 54, -54), c.curve_to(40, -36, 24, -42, 0, -42), c.curve_to(-24, -42, -40, -36, -54, -54), c.close_path()), (.42, .42, .46))
        yol(cv, lambda c: (c.move_to(-54, -98), c.curve_to(-56, -170, 56, -170, 54, -98), c.close_path())); box(cv, -76, -106, 152, 13, 6, SY); m = -22
    if hal == "olu":
        for q in (-1, 1): line(cv, [(q * a - 10, gy - 10), (q * a + 10, gy + 10)], 7, SY); line(cv, [(q * a + 10, gy - 10), (q * a - 10, gy + 10)], 7, SY)
        ell(cv, 0, m + 4, 9, 11, SY)
    else:
        if hal == "uyku":
            for q in (-1, 1): circ(cv, q * a, gy - 4, 13, SY, 1, 6, 0, .35, 2.8)
        else: gozler(cv, 0, gy, a, t, bx, by, goz, kas, tohum=ord(kim[0]) * .3, r=12)
        if hal == "sok": ell(cv, 0, m + 2, 9, 12, SY if kim != "orhan" else KAG)
        else: line(cv, [(-10, m + 2), (0, m), (11, m - 2)], 6, KAG if kim == "orhan" else SY)
    if vurgu > 0: circ(cv, -32, -42, 25 + 3 * math.sin(t * 9), KIR, vurgu, 6, .9)

# ---------- tren ----------
def manzara(cv, x, y, w, h, t, hiz=1., tunel=0.):
    """hareketli gece; (x,y,w,h) kirpma"""
    c = cv.c; c.save(); c.new_path(); c.rectangle(x, y, w, h); c.clip()
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgba(0, .30, .33, .44, 1); g.add_color_stop_rgba(1, .62, .66, .76, 1); c.set_source(g); c.paint()
    circ(cv, x + w * (.72 if h < 600 else .80), y + h * (.20 if h < 600 else .34), min(w, h) * .085, (.95, .96, .98))
    for k, (hz_, yk, col, amp) in enumerate(((60, .60, (.36, .39, .48), 70), (150, .74, (.20, .22, .28), 55), (330, .88, (.09, .10, .13), 34))):
        s = t * hz_ * hiz; c.new_path(); c.move_to(x - 10, y + h + 10)
        for q in range(-1, int(w / 24) + 3): px = x + q * 24; u = (px + s) * .006 * (1 + k * .5); c.line_to(px, y + h * yk - amp * (math.sin(u) + .5 * math.sin(u * 2.3 + k)))
        c.line_to(x + w + 30, y + h + 10); c.close_path(); c.set_source_rgba(*col, 1); c.fill()
    for i in range(4): px = x + w + 200 - ((t * 900 * hiz + i * 420) % 1680); line(cv, [(px, y + h), (px, y + h * .30)], 9, SY); line(cv, [(px - 26, y + h * .36), (px + 26, y + h * .36)], 6, SY)
    if tunel > 0: c.set_source_rgba(.01, .01, .015, tunel); c.paint()
    c.restore()
def tekerlek(cv, x, y, r, t, hiz=9.):
    circ(cv, x, y, r, SY); circ(cv, x, y, r - 5, GRI, 1, 6)
    for i in range(6): a = t * hiz + i * math.pi / 3; line(cv, [(x, y), (x + (r - 9) * math.cos(a), y + (r - 9) * math.sin(a))], 5, GRI)
    circ(cv, x, y, r * .22, KAG)
def ray(cv, t, y):
    line(cv, [(-10, y), (1090, y)], 9, GRI)
    for i in range(16): x = 1140 - ((t * 900 + i * 80) % 1280); box(cv, x, y + 8, 40, 16, 3, (.16, .16, .2))

def vagon(cv, t, tunel=0., k=lambda j: 1., hal={}, leke={}, goz={}, etiket=0., perde_=1., harfler=True, dx={}, vurgu={}, bayrak=True):
    sal = 3 * math.sin(t * 13) + 2 * math.sin(t * 21)
    ray(cv, t, 1262)
    for x in (170, 300, 780, 910): tekerlek(cv, x, 1226, 34, t)
    with tr(cv, 0, sal):
        yol(cv, lambda c: (c.move_to(24, 400), c.curve_to(60, 318, 1020, 318, 1056, 400), c.close_path())); box(cv, 24, 392, 1032, 806, 16, (.30, .31, .37), 1, SY, 14)
        for x in range(70, 1040, 74): line(cv, [(x, 410), (x, 1150)], 3, SY, .35)
        # pencere (acik)
        manzara(cv, 432, 452, 216, 330, t, 1., tunel); box(cv, 424, 444, 232, 346, 10, (0, 0, 0), .0, SY, 14); line(cv, [(540, 452), (540, 520)], 6, SY); box(cv, 432, 452, 216, 66, 2, (.75, .80, .9), .25, SY, 6)
        for s_, x in ((1, 420), (-1, 660)):
            w_ = [math.sin(t * 8 + i) * 12 * perde_ for i in range(3)]
            yol(cv, lambda c: (c.move_to(x - s_ * 34, 436), c.line_to(x + s_ * 36, 436), c.curve_to(x + s_ * (40 + w_[0]), 560, x + s_ * (2 + w_[1]), 650, x + s_ * (22 + w_[2] * 1.6), 800), c.line_to(x - s_ * 34, 800), c.close_path()), (.13, .13, .17))
        # kapilar
        # lamba
        line(cv, [(540, 350), (540, 392)], 6, SY); li = 1 - tunel
        circ(cv, 540, 410, 20, AMB if li > .5 else (.2, .2, .22), isik=.9 * li)
        # koltuklar
        for x in (50, 606): box(cv, x, 810, 424, 330, 34, (.16, .16, .21), 1, SY, 6); [circ(cv, x + 70 + 95 * q, 860, 6, GRI, .7) for q in range(4)]
        for j, kim in enumerate(("kemal", "nuri", "suna", "orhan")):
            z = k(j)
            if z <= 0: continue
            y = YP + (1 - z) * 260; h_ = hal.get(kim, ""); eg = .34 if h_ == "olu" else (.10 * math.sin(t * 1.5) + .12 if h_ == "uyku" else .02 * math.sin(t * 2 + j))
            b = goz.get(kim) or {"kemal": (.6, 0), "nuri": (0, 0), "suna": (-.4, -.2), "orhan": (-.6, 0)}[kim]
            with tr(cv, XP[kim] + dx.get(kim, 0), y + 4 * abs(math.sin(t * 6.5 + j)), eg, 1.12): yuz3(cv, kim, t, *b, hal=h_, leke=leke.get(kim, 0), vurgu=vurgu.get(kim, 0))
            if h_ == "uyku":
                for q in range(3): u = (t * .6 + q / 3) % 1; text(cv, "z", XP[kim] + 50 + 40 * u, y - 190 - 80 * u, 34 + 22 * u, KAG, 1 - u)
        box(cv, 24, 1122, 1032, 76, 8, (.11, .11, .15), 1, SY, 8); line(cv, [(40, 1140), (1040, 1140)], 4, AMB, .55)
        if harfler:
            for j, kim in enumerate(("kemal", "nuri", "suna", "orhan")):
                if k(j) > .5: g = tw(cv, AD3[kim], 32) + 28; box(cv, XP[kim] - g / 2, 1142, g, 46, 22, KAG, 1, SY, 3); text(cv, AD3[kim], XP[kim], 1165, 32, SY)
                if kim in HR and k(j) > .5: harf(cv, XP[kim] + (84 if kim == "orhan" else -84), 820, HR[kim], 1, r=26)
        if etiket > 0:
            for x1, x2, s_, col in ((290, 790, "PENCERE", AMB), (60, 260, "KAPI", KAG), (822, 1022, "KAPI", KAG)):
                e = back(etiket); box(cv, (x1 + x2) / 2 - (x2 - x1) / 2 * e, 596, (x2 - x1) * e, 62, 31, SY, .9, col, 5); text(cv, s_, (x1 + x2) / 2, 627, 38, col, cl(etiket))

def duman(cv, t, t0, yog=1., renk=(.05, .05, .06), sinir=True, n=90):
    """pencereden dolan komur tozu: yalniz pencere kenarindakilere (x 300-780) ulasir"""
    for i in range(n):
        u = ((t - t0) * (.55 + .4 * rnd(i)) + rnd(i + 11)) % 1
        if t - t0 < rnd(i + 11) * .8: continue
        y_ = 1 if i % 2 else -1; x = 540 + y_ * (20 + 215 * eo(u) * (.4 + .6 * rnd(i + 3))); y = 500 + 400 * u * (.6 + .5 * rnd(i + 5)) + 12 * math.sin(t * 5 + i)
        circ(cv, x, y, 5 + 16 * u * rnd(i + 8), renk, yog * .5 * math.sin(math.pi * u))

def lokomotif(cv, x, y, s, t):
    for i in range(34):    # duman
        u = (t * .75 + i / 34) % 1; circ(cv, x + (-560 - 0) * 0 + s * (330 - 1150 * u), y - s * (470 + 190 * u + 34 * math.sin(i * 2.1)), s * (26 + 120 * u), (.72, .73, .78) if i % 3 else (.34, .35, .4), .42 * (1 - u))
    with tr(cv, x, y + 3 * math.sin(t * 17), 0, s):
        box(cv, -260, -250, 620, 170, 70, SY); box(cv, 300, -270, 78, 210, 12, SY); box(cv, -430, -420, 210, 350, 10, SY); box(cv, -456, -440, 262, 34, 12, SY); box(cv, -390, -380, 110, 110, 8, AMB, .9, None); circ(cv, -335, -325, 50, AMB, .01, 0, .6)
        yol(cv, lambda c: (c.move_to(296, -250), c.line_to(278, -420), c.line_to(250, -452), c.line_to(402, -452), c.line_to(374, -420), c.line_to(356, -250), c.close_path()))
        for q in (-60, 100): yol(cv, lambda c: (c.move_to(q - 42, -246), c.curve_to(q - 42, -312, q + 42, -312, q + 42, -246), c.close_path()))
        [line(cv, [(q, -248), (q, -84)], 7, GRI, .7) for q in (-180, -20, 140, 290)]
        box(cv, -460, -92, 860, 36, 6, SY); yol(cv, lambda c: (c.move_to(380, -90), c.line_to(500, 0), c.line_to(340, 0), c.close_path())); circ(cv, 392, -175, 24, KAG, isik=.9)
        c = cv.g; c.new_path(); c.move_to(400, -185); c.line_to(1000, -300); c.line_to(1000, 30); c.close_path(); c.set_source_rgba(1, .95, .8, .22); c.fill()
        for q in (-340, -140, 60): tekerlek(cv, q, -62, 74, t, 11)
        tekerlek(cv, 250, -40, 46, t, 14); a = t * 11; line(cv, [(-340 + 46 * math.cos(a), -62 + 46 * math.sin(a)), (60 + 46 * math.cos(a), -62 + 46 * math.sin(a))], 15, KAG)
        for v in (1, 2): box(cv, -460 - 640 * v, -330, 600, 250, 18, SY); [box(cv, -430 - 640 * v + 112 * q, -280, 76, 92, 8, AMB, .85) for q in range(5)]; [tekerlek(cv, -460 - 640 * v + q, -40, 46, t, 14) for q in (90, 200, 400, 510)]; line(cv, [(-470 - 640 * (v - 1), -80), (-500 - 640 * (v - 1), -80)], 14, SY)

def k0(cv, t, d, g):
    s = wt(0, 3); gir = s - .35; e = wt(0, 7) - .05
    if t < s + .25:
        manzara(cv, 0, 0, W, 1262, t, 1.4); box(cv, 0, 1250, W, 700, 0, (.05, .05, .07)); ray(cv, t, 1240)
        lokomotif(cv, mix(380, 560, eio(pr(t, 0, gir))) + 1500 * eio(pr(t, gir, .6)) ** 1, 1236, .86, t)
        mx = mix(1600, 560, eio(pr(t, .25, gir - .1)))      # dag + tunel
        yol(cv, lambda c: (c.move_to(mx - 40, 1250), c.curve_to(mx + 10, 800, mx + 120, 420, mx + 420, 330), c.line_to(mx + 1400, 300), c.line_to(mx + 1400, 1250), c.close_path()), (.10, .10, .13), 1, (.3, .31, .37), 8)
        yol(cv, lambda c: (c.move_to(mx + 110, 1250), c.line_to(mx + 110, 900), c.curve_to(mx + 120, 690, mx + 480, 690, mx + 490, 900), c.line_to(mx + 490, 1250), c.close_path()), (0, 0, 0), 1, GRI, 16)
        kr = pr(t, s - .1, .3)
        if kr > 0: cv.c.set_source_rgba(0, 0, 0, kr); cv.c.paint()
        baslik(cv, "TÜNEL", t, wt(0, 1), KAG, 150, 225)
        return G.KOY, 0
    vagon(cv, t, 0, hal={"nuri": "olu", "orhan": "uyku"}, leke=LK, harfler=False, goz={"nuri": (0, 0)})
    if t < e: cv.c.set_source_rgba(0, 0, 0, 1 - pr(t, s + .25, .12)); cv.c.paint()
    if t > e: baslik(cv, "1 ÖLÜ", t, e, KIR, 140, 222)
    return G.KOY, simsek(t, e)

def k1(cv, t, d, g):
    a = wt(1, 4) - .1; b = wt(1, 7) - .1
    vagon(cv, t, 0, k=lambda j: back(pr(t, .05 + j * .14, .32)), etiket=0)
    for z, L in ((a, ((290, 790, "PENCERE", AMB),)), (b, ((60, 262, "KAPI", KAG), (820, 1022, "KAPI", KAG)))):
        e = back(pr(t, z, .28))
        if e > 0:
            for x1, x2, s_, col in L: cx = (x1 + x2) / 2; w_ = (x2 - x1) * e; box(cv, cx - w_ / 2, 700, w_, 66, 33, SY, .92, col, 6); text(cv, s_, cx, 733, 42, col, cl(e))
    baslik(cv, "4 YOLCU" if t < a else "YERLERE BAK", t, 0 if t < a else a, KAG, 130, 215)
    return G.KOY, 0

def k2(cv, t, d, g):
    q = wt(2, 2) - .1
    if t < q:    # acik pencere yakin
        manzara(cv, 140, 330, 800, 870, t, 1.6); box(cv, 120, 310, 840, 910, 18, (0, 0, 0), 0, SY, 46); ac = eo(pr(t, .05, .5)); box(cv, 150, 330, 780, mix(860, 230, ac), 4, (.75, .8, .9), .28, SY, 22)
        for s_, x in ((1, 60), (-1, 1020)):
            w_ = [math.sin(t * 9 + i) * 60 * ac for i in range(3)]
            yol(cv, lambda c: (c.move_to(x - s_ * 140, 250), c.line_to(x + s_ * 190, 250), c.curve_to(x + s_ * (170 + w_[0]), 600, x + s_ * (90 + w_[1]), 850, x + s_ * (210 + w_[2] * 1.5), 1260), c.line_to(x - s_ * 140, 1260), c.close_path()), (.12, .12, .16))
        for i in range(12): u = (t * 2.2 + rnd(i)) % 1; y = 620 + 520 * rnd(i + 4); line(cv, [(900 - 760 * u, y), (820 - 760 * u, y)], 5, KAG, .5 * math.sin(u * math.pi))
        baslik(cv, "PENCERE AÇIK", t, .05, AMB, 120, 190); return G.KOY, 0
    manzara(cv, 0, 0, W, 1262, t, 1.4); box(cv, 0, 1250, W, 700, 0, (.05, .05, .07)); ray(cv, t, 1240)
    lokomotif(cv, mix(120, 330, eo(pr(t, q, 1.6))), 1236, 1.22, t)
    baslik(cv, "KÖMÜRLÜ TREN", t, q + .1, KAG, 118, 190); return G.KOY, 0

def k3(cv, t, d, g):
    z = wt(3, 1) - .05; u = t - z; kr = pr(t, z, .22)
    ys = pr(u, 1.1, .5) * (1 - pr(u, d - z - .9, .5))       # Kemal'in gozleri yaklasir
    vagon(cv, t, kr)
    cv.c.set_source_rgba(0, 0, 0, .965 * kr); cv.c.paint()
    if kr >= 1:
        duman(cv, t, z + .2, .5, (.5, .5, .55), n=70)
        kal = d - z - .3; i = int(cl((u - .2) / kal) * 9.999); f = ((u - .2) / kal * 10) % 1
        with tr(cv, 540, 590, 0, 1.3 - .3 * eo(pr(f, 0, .4))): text(cv, str(10 - i), 0, 0, 250, KAG, .95 - .5 * f)
        for j, kim in enumerate(("kemal", "nuri", "suna", "orhan")):
            if kim == "orhan": continue
            x = XP[kim] + (150 * ys if kim == "kemal" else 0); k_ = (.55 if kim == "kemal" else 1.1) * (1 if kim != "nuri" or u < 1.75 else max(0, 1 - pr(u, 1.75, .2)))
            if k_ > .02: gozler(cv, x, YP - 76, 24, t, (.9 if kim == "kemal" else math.sin(t * 5 + j)), 0, k_, .5 if kim == "kemal" else 0, tohum=j, r=14, acik=False)
        baslik(cv, "10 SANİYE", t, wt(3, 3), KAG, 130, 215)
    return G.SIY if kr >= 1 else G.KOY, 0

LK = {"kemal": 1, "suna": 1, "nuri": 1}
def k4(cv, t, d, g):
    o = wt(4, 5) - .1
    vagon(cv, t, 0, leke=LK, hal={"nuri": "olu", "orhan": "uyku"}, goz={"kemal": (.8, 0) if t > o else (0, 0), "suna": (-.9, 0) if t > o else (0, 0)})
    baslik(cv, "HERKES YERİNDE" if t < o else "NURİ BEY ÖLDÜ", t, .05 if t < o else o, KAG if t < o else KIR, 108, 215)
    return G.KOY, simsek(t, 0) * .8 if t < .6 else simsek(t, o) * .7

def ifd3(n, kim, soz, kl):
    def f(cv, t, d, g):
        manzara(cv, 0, 250, W, 960, t, 1.2); box(cv, -30, 250, 1140, 960, 0, (.16, .17, .21), .72)
        for x in (90, 540, 990): line(cv, [(x, 250), (x, 1210)], 22, SY)
        line(cv, [(0, 420), (W, 420)], 18, SY); box(cv, 60, 700, 960, 560, 60, (.15, .15, .20), 1, SY, 8); [circ(cv, 160 + 190 * q, 775, 11, GRI, .7) for q in range(5)]
        ga = eo(pr(t, 0, .3)); s = 5 * math.sin(t * 13)
        bk = {"kemal": (.9 if t % 1.6 < .8 else .2, -.1), "suna": (math.sin(t * 3) * .4, -.3), "orhan": (0, .5)}[kim]
        with tr(cv, 540 + (1 - ga) * -500, 1010 + s, .02 * math.sin(t * 2.1) + (.10 * math.sin(t * 1.6) if kim == "orhan" else 0), 2.35): yuz3(cv, kim, t, *bk, kas={"kemal": .3, "suna": -.6, "orhan": -.1}[kim], goz=.7 if kim == "orhan" else 1.05, leke=LK.get(kim, 0))
        box(cv, -20, 1190, 1120, 760, 0, (.10, .10, .13)); line(cv, [(0, 1196), (W, 1196)], 8, AMB, .5)
        if kim == "orhan":
            for q in range(3): u = (t * .7 + q / 3) % 1; text(cv, "z", 690 + 110 * u, 720 - 190 * u, 70 + 50 * u, KAG, 1 - u)
        box(cv, 0, 0, W, 250, 0, (.03, .03, .05), .0)
        harf(cv, 190, 205, HR[kim], back(pr(t, 0, .3)), r=60); text(cv, AD3[kim], 280, 205, 116, KAG, ga, anchor=0, ol=14)
        text(cv, soz, 540, 338, 60, KAG, eo(pr(t, wt(n, kl), .3)), F2, ol=12, maxw=960)
        return G.KOY, 0
    return f

def k8(cv, t, d, g):
    sn = KEL[8][-1][2] + .15; q = wt(8, 2); p = 1.6
    if t < q: son, u = True, 1
    else: i = int((t - q) / p); son = i % 2 == 1; u = t - q - i * p
    vagon(cv, t, 0, leke=LK if son else {}, hal={"nuri": "olu", "orhan": "uyku"} if son else {}, goz={k: (0, 0) for k in XP})
    baslik(cv, "TÜNELDEN SONRA" if son else "TÜNELDEN ÖNCE", u, 0, AMB if son else KAG, 104, 215)
    if t > sn: halkasay(cv, t, sn, 5, 600)
    return G.KOY, .4 * (1 - pr(u, 0, .14)) if t > q else 0

def k9(cv, t, d, g):
    z = wt(9, 3) - .2; b = wt(9, 8) - .1
    vagon(cv, t, .9 * pr(t, .1, .3), leke={"suna": eio(pr(t, z + .5, 1.2)), "nuri": eio(pr(t, z + .5, 1.2))}, goz={k: (0, 0) for k in XP})
    duman(cv, t, .2, 1.1, n=130)
    if t > b:
        e = eo(pr(t, b, .35))
        for x in (275, 805): line(cv, [(x, 420), (x, mix(420, 1110, e))], 10, AMB, 1, .7)
        for x1, x2, s_, col in ((285, 795, "TOZ BURADA", AMB), (44, 266, "TEMİZ", KAG), (814, 1036, "TEMİZ", KAG)): box(cv, x1 + 8, 690, x2 - x1 - 16, 64, 30, SY, .92 * e, col, 5); text(cv, s_, (x1 + x2) / 2, 722, 38, col, e, maxw=x2 - x1 - 44)
    baslik(cv, "KÖMÜR TOZU" if t < b else "SADECE PENCERE KENARI", t, .05 if t < b else b, KAG if t < b else AMB, 112, 215)
    return G.KOY, 0

def k10(cv, t, d, g):
    q = wt(10, 4) - .1
    if t < q:
        vagon(cv, t, 0, leke=LK, hal={"nuri": "olu", "orhan": "uyku"}, vurgu={"kemal": eo(pr(t, .9, .25))}, goz={"kemal": (0, 0)})
        e = back(pr(t, wt(10, 1), .28)); box(cv, 161 - 110 * e, 690, 220 * e, 66, 33, SY, .92, KAG, 6); text(cv, "KAPI", 161, 723, 42, KAG, cl(e)); baslik(cv, "PEKİ YA KEMAL?", t, .05, KIR, 118, 215); return G.KOY, 0
    manzara(cv, 0, 250, W, 960, t, 1.2); box(cv, -30, 250, 1140, 960, 0, (.16, .17, .21), .8); box(cv, 30, 640, 1020, 620, 60, (.15, .15, .20), 1, SY, 8)
    with tr(cv, 560, 1060, 0, 1.0 + 2.1 * eo(pr(t, q, .4))): yuz3(cv, "kemal", t, math.sin(t * 7) * .8, 0, goz=1.25, kas=-.9, hal="sok", leke=1, vurgu=eo(pr(t, q + .35, .25)))
    box(cv, -20, 1200, 1120, 760, 0, (.10, .10, .13)); baslik(cv, "BU LEKE NE?", t, q, KIR, 124, 215); return G.KOY, simsek(t, q) * .6

def k11(cv, t, d, g):
    a = wt(11, 4) - .15; p = wt(11, 5); q = wt(11, 6) - .1
    if t < a:     # karanlikta ne oldu: kirmizi golge
        e = eio(pr(t, .25, .9)); vagon(cv, t, .95, hal={"orhan": "uyku"}, leke={"suna": 1}, dx={"kemal": 130 * e}, goz={"kemal": (.9, 0), "nuri": (-.9, 0)})
        cv.c.set_source_rgba(0, 0, 0, .45); cv.c.paint(); duman(cv, t, -1, .9, (.5, .5, .55), n=80)
        cv.g.set_source_rgba(*KIR, .5); cv.g.new_path(); cv.g.arc(XP["kemal"] + 130 * e, YP - 60, 110, 0, 7); cv.g.fill()
        for j in range(3): x = 200 + 60 * j + 14 * math.sin(t * 9); line(cv, [(x - 14, 760), (x + 10, 784), (x - 14, 808)], 12, KIR, pr(t, .3 + j * .12, .15), .7)
        baslik(cv, "KARANLIKTA KALKTI", t, .05, KIR, 106, 215); return G.KOY, 0
    with tr(cv, 365, 985, 0, 1.75): yuz3(cv, "kemal", t, .9 if t < p + .3 else 0, 0 if t < p + .3 else .8, goz=1.25, kas=-.9, hal="sok" if t < q else "", leke=1)
    cv.g.set_source_rgba(*KIR, .35); cv.g.rectangle(170, 700, 390, 460); cv.g.fill()
    dedektif(cv, mix(1320, 842, eo(pr(t, a, .4))), 1172, 1.02, t, t * 11 if t < a + .4 else 0, bx=-.9 if t < q else 0, sapka=float(t > q))
    u = cl((t - p - .15) / .16); y = -1350 + 1350 * u * u
    for x in range(120, 630, 82): box(cv, x, 560 + y, 22, 615, 8, (.09, .09, .12), 1, GRI, 3)
    box(cv, 90, 545 + y, 552, 34, 8, SY, 1, GRI, 3); box(cv, 90, 1152 + y, 552, 30, 8, SY, 1, GRI, 3)
    if t < q: baslik(cv, "KATİL KEMAL", t, a, KIR, 138, 260)
    else: baslik(cv, "LEKEYİ", t, q, KAG, 130, 235); baslik(cv, "FARK ETTİN Mİ?", t, q + .1, AMB, 122, 375)
    return G.PER, simsek(t, a) * .6

Z.ALT[:] = ["Tren *tünele girdi. | Çıktığında ise, | yolculardan biri | *ölmüştü.",
 "Kompartımanda | *dört *kişi vardı. | İkisi *pencere kenarında, | ikisi *kapı kenarında.",
 "Pencere *açıktı. | Üstelik bu, | *kömürle çalışan | eski bir trendi.",
 "Sonra *tünel geldi. | *10 *saniye boyunca, | her yer *karanlıktı.",
 "Işık geldiğinde | herkes *yerindeydi. | Ama Nuri Bey artık | *nefes *almıyordu.",
 "Kemal, | ben *kapı kenarındaydım, | yerimden hiç | *kalkmadım dedi.",
 "Suna, | ben *pencerenin yanındaydım, | gözüme *duman | kaçtı dedi.",
 "Orhan ise, | ben *uyuyordum, | hiçbir şey *görmedim dedi.",
 "Şimdi bu kareye | *dikkatli bak. | *Katil *kim?",
 "Tünelde, *kömür *tozu | açık pencereden | içeri doldu. | Ve *sadece pencere | kenarına ulaştı.",
 "Peki, *kapı kenarında | oturan Kemal'in | yüzünde, *neden | *kömür *tozu var?",
 "Çünkü karanlıkta | yerinden *kalktı. | *Katil, *Kemal! | Sen *lekeyi | fark ettin mi?"]
G.SAHNE[:] = [k0, k1, k2, k3, k4, ifd3(5, "kemal", "“Yerimden hiç kalkmadım.”", 4), ifd3(6, "suna", "“Gözüme duman kaçtı.”", 4), ifd3(7, "orhan", "“Uyuyordum.”", 2), k8, k9, k10, k11]
if __name__ == "__main__":
    if sys.argv[1] == "kare":
        for t in map(float, sys.argv[2:]): cv2.imwrite(f"out/k_{t:05.2f}.jpg", G.frame(t), [1, 90])
    else:
        from multiprocessing import Pool
        S = [int(x) for x in sys.argv[2:]] or list(range(len(BAS)))
        with Pool(2) as h: h.map(G.parca, S, chunksize=1)
        open("out/l.txt", "w").writelines(f"file 'p{i}.mp4'\n" for i in range(len(BAS)))
        subprocess.run("ffmpeg -v error -y -f concat -i out/l.txt -c copy out/v.mp4", shell=True, check=True)
