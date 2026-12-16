# Kasa Kurgu - Dedektif Golge 2: "Karanlikta 5 Saniye". Donen tepsi bulmacasi (kus bakisi masa).
import golge as G, cizgi as Z
from golge import *
G.SAY = 7
R3 = 130; AC = {"cemal": -90, "aylin": 0, "tarik": 90, "nermin": 180}; KO = (540, 735); ROT = 395
HARF = {"aylin": "A", "tarik": "B", "nermin": "C"}; ADI = {"cemal": "CEMAL BEY", "aylin": "AYLİN", "tarik": "TARIK", "nermin": "NERMİN"}

def yuz(cv, kim, t, bx=0., by=0., goz=1., kas=0., hal="", renk=TEN):
    """omuz + bas; (0,0) = cene alti / boyun. Yukseklik ~190"""
    th = {"cemal": 0, "aylin": 1, "tarik": 2, "nermin": 3}[kim]; c = cv.c
    gen = {"cemal": 112, "aylin": 78, "tarik": 104, "nermin": 88}[kim]
    if kim == "aylin": yol(cv, lambda c: (c.move_to(-70, -120), c.curve_to(-84, -20, -66, 10, -50, 12), c.line_to(50, 12), c.curve_to(66, 10, 84, -20, 70, -120), c.close_path()))
    yol(cv, lambda c: (c.move_to(-gen, 130), c.curve_to(-gen, 40, -gen * .6, 22, -24, 14), c.line_to(24, 14), c.curve_to(gen * .6, 22, gen, 40, gen, 130), c.close_path()))
    box(cv, -15, -20, 30, 44, 6, renk)
    if kim == "cemal":
        yol(cv, lambda c: (c.move_to(-24, 14), c.line_to(0, 92), c.line_to(24, 14), c.close_path()), KAG); yol(cv, lambda c: (c.move_to(-7, 22), c.line_to(7, 22), c.line_to(10, 74), c.line_to(0, 88), c.line_to(-10, 74), c.close_path()))
        ell(cv, 0, -62, 64, 64, renk); circ(cv, -64, -60, 14, renk); circ(cv, 64, -60, 14, renk)
        for q in (-1, 1): line(cv, [(q * 60, -86), (q * 63, -70), (q * 58, -104)], 18, (.60, .60, .63))
        [line(cv, [(q * 2 + x_, -118 + abs(x_) * .14), (q * 2 + x_ + 8, -126 + abs(x_) * .14)], 4, (.60, .60, .63)) for q, x_ in ((1, -18), (1, 0), (1, 18))]
        yol(cv, lambda c: (c.move_to(0, -36), c.curve_to(-14, -46, -34, -38, -46, -46), c.curve_to(-42, -24, -18, -20, 0, -27), c.curve_to(18, -20, 42, -24, 46, -46), c.curve_to(34, -38, 14, -46, 0, -36), c.close_path()), (.40, .40, .43))
        m = -17; a = 24; gy = -72
    elif kim == "aylin":
        ell(cv, 0, -62, 51, 58, renk)
        yol(cv, lambda c: (c.move_to(-72, -50), c.curve_to(-86, -150, 86, -150, 72, -50), c.curve_to(60, -70, 54, -84, 52, -92), c.line_to(-52, -92), c.curve_to(-54, -84, -60, -70, -72, -50), c.close_path()))
        [circ(cv, q * 56, -24, 7, KAG) for q in (-1, 1)]; m = -26; a = 21; gy = -62
    elif kim == "tarik":
        yol(cv, lambda c: (c.move_to(-40, 16), c.line_to(0, 70), c.line_to(40, 16), c.line_to(24, 10), c.line_to(0, 40), c.line_to(-24, 10), c.close_path()), KAG)
        ell(cv, 0, -62, 56, 62, renk); circ(cv, -56, -58, 12, renk); circ(cv, 56, -58, 12, renk)
        yol(cv, lambda c: (c.move_to(-57, -56), c.curve_to(-56, 18, 56, 18, 57, -56), c.curve_to(48, -42, 34, -46, 0, -46), c.curve_to(-34, -46, -48, -42, -57, -56), c.close_path()))
        yol(cv, lambda c: (c.move_to(-60, -72), c.curve_to(-70, -150, 66, -152, 60, -72), c.curve_to(46, -106, -10, -112, -46, -104), c.curve_to(-54, -96, -58, -84, -60, -72), c.close_path()))
        line(cv, [(34, -112), (44, -86)], 4, GRI, .8); m = -22; a = 22; gy = -70
    else:
        ell(cv, 0, -62, 53, 60, renk); gr = (.72, .72, .74)
        circ(cv, 0, -142, 30, gr); yol(cv, lambda c: (c.move_to(-60, -56), c.curve_to(-74, -142, 74, -142, 60, -56), c.curve_to(46, -100, 20, -108, 0, -108), c.curve_to(-20, -108, -46, -100, -60, -56), c.close_path()), gr)
        [line(cv, [(q * 30, -126), (q * 12, -112)], 3, SY, .4) for q in (-1, 1)]
        for i in range(-4, 5): circ(cv, i * 12, 26 - abs(i) * 3, 6, KAG)
        line(cv, [(-34, -38), (-28, -30)], 3, SY, .5); line(cv, [(34, -38), (28, -30)], 3, SY, .5); m = -28; a = 24; gy = -64
    if hal == "olu":
        for q in (-1, 1): line(cv, [(q * a - 11, gy - 11), (q * a + 11, gy + 11)], 7, SY); line(cv, [(q * a + 11, gy - 11), (q * a - 11, gy + 11)], 7, SY)
    else: gozler(cv, 0, gy, a, t, bx, by, goz, kas, tohum=th * 1.1, r=12)
    if kim == "nermin": [circ(cv, q * a, gy, 22, SY, 1, 4) for q in (-1, 1)]
    agz = KAG if kim == "tarik" else SY
    if hal in ("olu", "sok"): ell(cv, 0, m + (12 if kim == "cemal" else 2), 10, 13, SY)
    elif kim == "cemal": line(cv, [(-12, m + 4), (12, m + 4)], 6, SY)
    else: line(cv, [(-11, m + (2 if hal != "sirit" else -3)), (0, m + (0 if hal != "sirit" else 3)), (11, m - 3)], 6, agz)

def kadeh(cv, x, y, s, dolu=.6, sarap=(.60, .61, .66), a=1.0, rot=0):
    with tr(cv, x, y, rot, s):
        line(cv, [(0, -8), (0, -44)], 7, KAG, a); ell(cv, 0, -5, 27, 6, KAG, a)
        yol(cv, lambda c: (c.move_to(-30, -112), c.curve_to(-32, -62, -16, -46, 0, -44), c.curve_to(16, -46, 32, -62, 30, -112), c.close_path()), (.16, .16, .21), a, KAG, 5)
        if dolu > 0: yol(cv, lambda c: (c.move_to(-27, -92), c.curve_to(-27, -64, -14, -51, 0, -49), c.curve_to(14, -51, 27, -64, 27, -92), c.close_path()), sarap, a)
def gul(cv, x, y, s, col=KAG, isik=0., rot=0.):
    """ustten gul: ic ice yapraklar + iki yaprak"""
    with tr(cv, x, y, rot, s):
        for q in (.6, 2.6): 
            with tr(cv, 34 * math.cos(q), 34 * math.sin(q), q): ell(cv, 8, 0, 26, 11, (.36, .37, .42))
        for i in range(6): an = i * math.pi / 3; circ(cv, 19 * math.cos(an), 19 * math.sin(an), 18, SY); circ(cv, 19 * math.cos(an), 19 * math.sin(an), 15, col, isik=isik)
        circ(cv, 0, 0, 17, SY); circ(cv, 0, 0, 14, col, isik=isik); circ(cv, 1, 0, 8, SY, 1, 4, 0, 0, 4.4)
def ustbardak(cv, x, y, s=1., sarap=(.50, .51, .57), vur=None):
    if vur: circ(cv, x, y, 45 * s, vur, 1, 9, .9)
    circ(cv, x + 4, y + 7, 33 * s, (0, 0, 0), .4); circ(cv, x, y, 32 * s, KAG); circ(cv, x, y, 26 * s, sarap); circ(cv, x, y, 20 * s, KAG, .55, 4, 0, 3.6, 4.7)

def masa(cv, t, don=0., k=lambda q: 1., sol=1., yoklar=(), hal={}, goz={}, vur={}, gulc=KAG, guli=0., gulh=0., bardak=lambda q: 1.):
    """don: tepsi donusu (derece). Ilk duzen: gul Nermin (C) onunde."""
    ox, oy = KO
    circ(cv, ox + 8, oy + 18, 306, (0, 0, 0), .5); circ(cv, ox, oy, 300, (.10, .10, .13)); circ(cv, ox, oy, 300, GRI, .7, 5)
    circ(cv, ox, oy, 264, GRI, .22, 3)
    circ(cv, ox + 4, oy + 9, 206, (0, 0, 0), .5); circ(cv, ox, oy, 202, (.22, .22, .27)); circ(cv, ox, oy, 202, KAG, .85, 6); circ(cv, ox, oy, 172, GRI, .35, 3)
    rd = math.radians(don)
    for i in range(24): an = rd + i * math.pi / 12; line(cv, [(ox + 182 * math.cos(an), oy + 182 * math.sin(an)), (ox + 191 * math.cos(an), oy + 191 * math.sin(an))], 4, GRI, .55)
    circ(cv, ox, oy, 24, GRI); circ(cv, ox, oy, 12, SY)
    for j, kim in enumerate(("cemal", "aylin", "tarik", "nermin")):     # kim = bardagin ILK sahibi
        an = math.radians(AC[kim]) + rd; b = bardak(j)
        if kim in yoklar or b <= 0: continue
        ustbardak(cv, ox + R3 * math.cos(an), oy + R3 * math.sin(an), b, vur=vur.get(kim), sarap=KIR if vur.get(kim) == KIR else (.50, .51, .57))
    an = math.radians(180 + 26) + rd; gx, gy = ox + 152 * math.cos(an), oy + 152 * math.sin(an)
    if bardak(3) > 0: gul(cv, gx, gy, .80 * bardak(3), gulc, guli, rd)
    if gulh > 0: circ(cv, gx, gy, 62 + 5 * math.sin(t * 9), KIR, gulh, 9, .9)
    for j, kim in enumerate(("cemal", "aylin", "tarik", "nermin")):
        an = math.radians(AC[kim]); z = k(j)
        if z <= 0: continue
        with tr(cv, ox + ROT * math.cos(an), oy + ROT * math.sin(an), 0, z):
            kr = KIR if vur.get("yuz") == kim else KAG
            circ(cv, 0, 6, 98, (0, 0, 0), .5); circ(cv, 0, 0, 94, (.46, .48, .54)); c = cv.c
            c.save(); cv.g.save()
            for q in (c, cv.g): q.new_path(); q.arc(0, 0, 92, 0, 7); q.clip()
            bak = {"cemal": (0, .9), "aylin": (-.9, 0), "tarik": (0, -.9), "nermin": (.9, 0)}[kim]
            with tr(cv, 0, 52, 0, .80): yuz(cv, kim, t, *(goz.get(kim) or bak), hal=hal.get(kim, ""))
            c.restore(); cv.g.restore(); circ(cv, 0, 0, 94, kr, 1, 8, .9 if kr == KIR else 0)
            ad = ADI[kim]; g = tw(cv, ad, 34) + 34
            box(cv, -g / 2, 72, g, 50, 25, kr, 1, SY, 4); text(cv, ad, 0, 97, 34, KAG if kr == KIR else SY)
            if kim in HARF: harf(cv, -78, -66, HARF[kim], 1, KAG, SY, 27)
    return G.KOY

def baslik(cv, s, t, z, col=KAG, size=118, y=175, **k):
    with tr(cv, 540, y, 0, back(pr(t, z, .28))): text(cv, s, 0, 0, size, col, isik=.0 if col == KAG else .6, ol=15, maxw=980, **k)

def h0(cv, t, d, g):
    z = wt(0, 4) - .05; m = wt(0, 5)
    sars = 10 * math.sin(t * 46) if .32 < t < z else 0
    dus = eio(pr(t, z - .05, .28)); yk = t < z
    # sofra: onden
    if t < m:
        with tr(cv, 540 + sars, 900 + 250 * dus, .5 * dus, 2.15):
            yuz(cv, "cemal", t, 0, -.9 if t > .3 else .5, goz=1 + .4 * pr(t, .25, .15), kas=-.8, hal="" if t < .3 else ("sok" if yk else "olu"))
        bl = eo(pr(t, 0, .28)); kd = pr(t, .55, .35)
        kadeh(cv, mix(640, 770, kd * .9), mix(905, 1120, kd * kd), 1.9, dolu=.6 if kd <= 0 else 0, sarap=AMB, rot=-.75 * bl + 2.2 * kd)
        if 0 < kd < 1:
            for i in range(14): q = pr(t, .5, .5); circ(cv, 650 + 190 * (rnd(i) - .3) * q, 820 + 320 * q * q - 60 * math.sin(q * 3) * rnd(i + 4), 10 * (1 - q), AMB, isik=.4)
        box(cv, -20, 1110, 1120, 60, 12, (.80, .79, .76)); box(cv, -20, 1160, 1120, 800, 0, (.10, .10, .13)); [line(cv, [(x, 1172), (x - 14, 1330)], 4, GRI, .25) for x in range(40, 1080, 120)]
        for x in (130, 950):
            line(cv, [(x, 1110), (x, 900)], 14, SY); [mum(cv, x + q, 905 - (20 if q == 0 else 0), 70, t, .9, tabak=False, tohum=q) for q in (-58, 0, 58)]; line(cv, [(x - 58, 905), (x + 58, 905)], 12, SY); box(cv, x - 40, 1094, 80, 18, 8, SY)
        if t > z: baslik(cv, "ZEHİRLENDİ", t, z, AMB, 150, 270)
        return G.PER, simsek(t, z)
    for j, (kim, x) in enumerate((("aylin", 200), ("tarik", 540), ("nermin", 880))):
        k_ = back(pr(t, m + .05 + j * .16, .32))
        with tr(cv, x, 1010 + (1 - k_) * 500, 0, 1.45): yuz(cv, kim, t, (.9, 0, -.9)[j], 0, kas=.3)
        harf(cv, x, 1245, "ABC"[j], k_)
    box(cv, 0, 1182, W, 10, 0, SY)
    baslik(cv, "3 ŞÜPHELİ", t, m, KAG, 140, 270)
    return G.PER, 0

def h1(cv, t, d, g):
    b = wt(1, 4) - .1; s = wt(1, 9) - .1
    don = -360 * (1 - eio(pr(t, s, min(1.25, d - s - .1)))) if t > s else 0
    a = masa(cv, t, don, lambda j: back(pr(t, .05 + j * .10, .3)), bardak=lambda j: back(pr(t, b + .1 + j * .13, .28)))
    baslik(cv, "BU MASAYA İYİ BAK" if t < s else "TEPSİ DÖNÜYOR", t, .05 if t < s else s, KAG if t < s else AMB, 96, 178)
    return a, 0

def h2(cv, t, d, g):
    z = wt(2, 2) - .05; u = t - z
    if u < 0 or (.10 < u < .17): masa(cv, t); return G.KOY, 0
    cv.c.set_source_rgba(0, 0, 0, .985); cv.c.paint()
    n = 5; kalan = d - z - .2; i = int(cl(u / kalan) * n * .9999); ox, oy = KO
    for j, kim in enumerate(("cemal", "aylin", "tarik", "nermin")):
        an = math.radians(AC[kim]); bk = {"cemal": (math.sin(t * 5), 0), "aylin": (math.sin(t * 4 + 1), 0), "tarik": (0, -.9), "nermin": (.8, .6)}[kim]
        with tr(cv, ox + ROT * math.cos(an), oy + ROT * math.sin(an) - 4, 0, 1.0): gozler(cv, 0, 0, 23, t, *bk, goz_ac(kim, u), .45 if kim == "tarik" else 0, tohum=j * .7, r=13, acik=False)
    f = (u / kalan * n) % 1
    with tr(cv, ox, oy, 0, 1.35 - .35 * eo(pr(f, 0, .3))): text(cv, str(n - i), 0, 0, 330, KAG, .95 - .6 * f)
    baslik(cv, "IŞIKLAR SÖNDÜ", t, z + .1, KAG, 108, 178)
    return G.SIY, 0
def goz_ac(kim, u): return 1.2 if u < .5 or kim != "tarik" else .62
G.SIY = np.full_like(G.KOY, 4)

def h3(cv, t, d, g):
    ic = wt(3, 5) - .25; ol = wt(3, 8) - .15
    al = t > ic
    a = masa(cv, t, 180, yoklar=("tarik",) if al else (), hal={"cemal": "olu" if t > ol else ""})
    if al:
        ox, oy = KO; k = eio(pr(t, ic, .4)); du = pr(t, ol, .3)
        ustbardak(cv, ox + 62 * k + 70 * du, mix(oy - R3, oy - ROT + 78, k) + 60 * du, 1.1, sarap=AMB if du < .5 else (.22, .22, .27))
    baslik(cv, "IŞIK GELDİ" if t < ol else "ÖLDÜ", t, 0 if t < ol else ol, KAG if t < ol else KIR, 104, 180)
    return a, simsek(t, 0) * .8 if t < .6 else simsek(t, ol)

def ifd(n, kim, soz, kelime):
    def f(cv, t, d, g):
        ga = eo(pr(t, 0, .3)); dx = (1 - ga) * (-420 if kim != "tarik" else 420)
        son = t > d * .55
        bk = {"aylin": (math.sin(t * 3.4) * .9, 0), "tarik": (0, 0 if not son else .9), "nermin": (.9, -.5)}[kim]
        with tr(cv, 540 + dx + (5 * math.sin(t * 30) if kim == "aylin" and son else 0), 985 + 7 * math.sin(t * 2.6), .02 * math.sin(t * 2.1), 2.35): yuz(cv, kim, t, *bk, kas=-.7 if kim == "aylin" else (.6 if kim == "tarik" else -.2), goz=1.15 if kim != "tarik" else .85)
        box(cv, -20, 1168, 1120, 24, 8, (.80, .79, .76)); box(cv, -20, 1190, 1120, 760, 0, (.10, .10, .13))
        kadeh(cv, 890, 1172, 1.35)
        if kim == "nermin":     # gicirti dalgalari
            q = wt(n, 4)
            for j in range(3):
                e = ((t - q) * 1.5 - j * .33)
                if 0 < e < 1.4: [circ(cv, 540 + s_ * 150, 830, 60 + 190 * (e % 1), KAG, .8 * (1 - e % 1), 8, 0, *((-.6, .6) if s_ > 0 else (math.pi - .6, math.pi + .6))) for s_ in (-1, 1)]
        harf(cv, 190, 205, HARF[kim], back(pr(t, 0, .3)), r=60); text(cv, ADI[kim], 280, 205, 116, KAG, ga, anchor=0, ol=14)
        a = eo(pr(t, wt(n, kelime), .3)); text(cv, soz, 540, 345, 62, GRI if 0 else KAG, a, F2, ol=12, maxw=960)
        return G.PER, 0
    return f

def h7(cv, t, d, g):
    q = wt(7, 6) - .1; sn = KEL[7][-1][2] + .15
    if t < q:
        z = wt(7, 1) - .1; ox = 560
        kadeh(cv, ox, 1165, 3.9, sarap=mixc((.50, .51, .57), KIR, eo(pr(t, z + .55, .6))))
        e = eo(pr(t, .0, .4)); hx = mix(1300, ox + 60, e); hy = 560 + 6 * math.sin(t * 12)
        line(cv, [(hx + 60, hy - 10), (1180, hy - 190)], 120, SY); line(cv, [(hx + 120, hy - 32), (hx + 148, hy - 92)], 16, KAG); circ(cv, hx + 50, hy, 62, SY)     # eldivenli el
        with tr(cv, hx, hy + 10, -.5 * pr(t, z, .3) - 1.2): box(cv, -24, -30, 48, 92, 14, KAG, 1, SY, 6); box(cv, -14, -62, 28, 36, 6, KAG, 1, SY, 6); circ(cv, 0, 18, 13, SY)
        if t > z + .2:
            for i in range(26):
                u = (t - z - .2) * 1.7 - i * .05
                if 0 < u < 1: circ(cv, hx - 70 + 24 * (rnd(i) - .5) - 8 * u, hy + 20 + 200 * u * u, 7 - 3 * rnd(i + 3), KIR, 1, isik=.5)
        box(cv, -20, 1162, 1120, 24, 8, (.80, .79, .76)); box(cv, -20, 1184, 1120, 760, 0, (.10, .10, .13))
        baslik(cv, "KENDİ BARDAĞINA!", t, wt(7, 2), KIR, 104, 260)
        return G.PER, 0
    u = t - q; p = 1.35; i = int(u / p); son = i % 2 == 1
    a = masa(cv, t, 180 if son else 0, goz={k: (0, 0) for k in AC})
    fl = 1 - pr(u - i * p, 0, .14)
    with tr(cv, 540, KO[1], 0, 1.4 - .4 * eo(pr(u - i * p, 0, .16))): pass
    col = AMB if son else KAG
    baslik(cv, "KARANLIKTAN SONRA" if son else "KARANLIKTAN ÖNCE", u - i * p, 0, col, 92, 178)
    if t > sn: halkasay(cv, t, sn, 5, KO[1])
    return a, .45 * fl

def h8(cv, t, d, g):
    a = wt(8, 4) + .45; b = wt(8, 7) - .1
    son = t > b
    r = masa(cv, t, 180 if son else 0, gulc=KIR, guli=.7, gulh=eo(pr(t, .1, .25)), goz={("aylin" if son else "nermin"): (0, 0)})
    if t < a - .5: baslik(cv, "GÜLE BAK!", t, 0, KIR, 110, 180)
    else: baslik(cv, "SONRA: AYLİN" if son else "ÖNCE: NERMİN", t, b if son else a - .5, AMB if son else KAG, 110, 178)
    return r, .5 * (1 - pr(t, b, .16)) if son else 0

def h9(cv, t, d, g):
    s = wt(9, 2) - .15; c_ = wt(9, 5) - .1; e = wt(9, 9) - .1
    don = 180 * (1 - eio(pr(t, c_ + .55, max(.9, e - c_ - .55)))) if t > c_ else 180 * eio(pr(t, s, .85))
    bel = t > c_
    r = masa(cv, t, don, vur={"tarik": KIR, "yuz": "tarik" if t > e else ("cemal" if bel and t < c_ + .6 else "")} if bel else {}, gulc=KIR if not bel else KAG, guli=.6 if not bel else 0, hal={"tarik": "sok"} if t > e else {}, goz={"tarik": (0, 0)} if t > e else {})
    ox, oy = KO
    if not bel or t < e:     # donus oku
        an0 = don if not bel else don; c = cv.c
        for yy in (0, math.pi): ac = math.radians(don) + yy; circ(cv, ox, oy, 232, AMB, .9, 10, .6, ac - 1.1, ac - .25); tx, ty = ox + 232 * math.cos(ac - .25), oy + 232 * math.sin(ac - .25); circ(cv, tx, ty, 17, AMB, .95, isik=.6)
    if not bel: baslik(cv, "YARIM TUR!", t, s, AMB, 110, 180)
    elif t < e: baslik(cv, "BARDAĞI GERİ SAR", t, c_, KAG, 104, 178)
    else: baslik(cv, "TARIK'IN BARDAĞI", t, e, KIR, 104, 178)
    return r, simsek(t, e) * .7

def h10(cv, t, d, g):
    p = wt(10, 1); q = wt(10, 2) - .1
    with tr(cv, 365, 985, 0, 1.75): yuz(cv, "tarik", t, .9 if t < p + .2 else 0, 0 if t < p + .2 else .8, goz=1.25, kas=-.9, hal="sok" if t < q else "")
    cv.g.set_source_rgba(*KIR, .35); cv.g.rectangle(170, 700, 390, 460); cv.g.fill()
    dedektif(cv, mix(1320, 842, eo(pr(t, 0, .4))), 1172, 1.02, t, t * 11 if t < .4 else 0, bx=-.9 if t < q else 0, sapka=float(t > q))
    u = cl((t - p - .1) / .16); y = -1350 + 1350 * u * u
    for x in range(120, 630, 82): box(cv, x, 560 + y, 22, 615, 8, (.09, .09, .12), 1, GRI, 3)
    box(cv, 90, 545 + y, 552, 34, 8, SY, 1, GRI, 3); box(cv, 90, 1152 + y, 552, 30, 8, SY, 1, GRI, 3)
    if t < q: baslik(cv, "KATİL TARIK", t, 0, KIR, 140, 260)
    else: baslik(cv, "İLK İZLEYİŞTE", t, q, KAG, 120, 235); baslik(cv, "BULDUN MU?", t, q + .1, AMB, 132, 375)
    return G.PER, 0

Z.ALT[:] = ["Ev sahibi, | kendi sofrasında | *zehirlendi. | *Katil, masadaki | üç kişiden *biri.",
 "Bu masaya *iyi *bak. | *Dört kişi, | dört *aynı bardak. | Ortadaki tepsi ise | *dönüyor.",
 "Birden ışıklar *söndü. | Tam *5 *saniye.",
 "Işık geldiğinde, | Cemal Bey bardağını | içti. | Ve oracıkta *öldü.",
 "Aylin, | karanlıkta yerimden | *kıpırdamadım dedi.",
 "Tarık, | ben sadece önümdeki | *bardağa *dokundum dedi.",
 "Nermin ise, | karanlıkta bir *gıcırtı | *duydum dedi.",
 "Katil, zehri | *kendi *önündeki bardağa | koydu. | Peki *katil *kim?",
 "Şimdi masadaki | *güle *bak! | Önce *Nermin'in önündeydi. | Sonra *Aylin'in | önüne geçti.",
 "Yani tepsi *yarım *tur | döndü. | Cemal Bey'in içtiği | bardak, aslında | *Tarık'ın *bardağıydı!",
 "*Katil, *Tarık. | İlk izleyişte | *bulabildin mi?"]
G.SAHNE[:] = [h0, h1, h2, h3, ifd(4, "aylin", "“Yerimden kıpırdamadım.”", 1), ifd(5, "tarik", "“Önümdeki bardağa dokundum.”", 2), ifd(6, "nermin", "“Bir gıcırtı duydum.”", 2), h7, h8, h9, h10]
if __name__ == "__main__":
    if sys.argv[1] == "kare":
        for t in map(float, sys.argv[2:]): cv2.imwrite(f"out/k_{t:05.2f}.jpg", G.frame(t), [1, 90])
    else:
        from multiprocessing import Pool
        S = [int(x) for x in sys.argv[2:]] or list(range(len(BAS)))
        with Pool(2) as h: h.map(G.parca, S, chunksize=1)
        open("out/l.txt", "w").writelines(f"file 'p{i}.mp4'\n" for i in range(len(BAS)))
        subprocess.run("ffmpeg -v error -y -f concat -i out/l.txt -c copy out/v.mp4", shell=True, check=True)
