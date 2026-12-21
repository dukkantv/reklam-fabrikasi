# Dedektif Gölge çizim araçları (cairo): siyah-beyaz gölge oyunu; renk yalnız ipucunda (sarı) ve suçluda (kırmızı).
# 16 Ara 2026'daki elle çizilen Üç Mum / 5 Saniye Karanlık / Tünel videolarının ortak parçaları.
import math
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
SY = (.035, .035, .05); KAG = (.94, .92, .86); AMB = (1., .70, .22); KIR = (1., .16, .20); GRI = (.62, .64, .70); TEN = (.80, .79, .76)
F = "Inter Display Black"; F2 = "Inter Display ExtraBold"


# ---------- yardimci ----------
def cl(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def pr(t, a, d): return cl((t - a) / d) if d > 0 else float(t >= a)
def eo(x): return 1 - (1 - x) ** 3
def eio(x): return x * x * (3 - 2 * x)
def back(x): c = 1.9; return 0 if x <= 0 else 1 if x >= 1 else 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def mix(a, b, k): return a + (b - a) * k
def mixc(a, b, k): return tuple(mix(x, y, k) for x, y in zip(a, b))
def rnd(n): return (math.sin(n * 127.1 + 311.7) * 43758.5453) % 1


class C:
    """tam boy yuzey + ceyrek boy isik yuzeyi; ayni cizim ikisine de gider (isik=True ise)"""
    def __init__(s):
        s.sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); s.c = cairo.Context(s.sf)
        s.gs = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 4, H // 4); s.g = cairo.Context(s.gs); s.g.scale(.25, .25)
        for c in (s.c, s.g): c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    def both(s, f, isik=0.0):
        f(s.c, 1.0)
        if isik > 0: f(s.g, isik)


def line(cv, pts, w, col, a=1.0, isik=0.0):
    def f(c, m):
        c.set_source_rgba(*col, a * m); c.set_line_width(w); c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.stroke()
    cv.both(f, isik)
def circ(cv, x, y, r, col, a=1.0, w=0, isik=0.0, a0=0, a1=2 * math.pi):
    if r <= 0: return
    def f(c, m):
        c.new_path(); c.set_source_rgba(*col, a * m); c.arc(x, y, r, a0, a1)
        if w: c.set_line_width(w); c.stroke()
        else: c.fill()
    cv.both(f, isik)
def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2); c.new_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def box(cv, x, y, w, h, r, col, a=1.0, kenar=None, kw=5, isik=0.0):
    if w <= 1 or h <= 1: return
    def f(c, m):
        rr(c, x, y, w, h, r); c.set_source_rgba(*col, a * m); c.fill_preserve()
        if kenar: c.set_source_rgba(*kenar, a * m); c.set_line_width(kw); c.stroke()
        c.new_path()
    cv.both(f, 0.0)
    if isik and kenar:
        rr(cv.g, x, y, w, h, r); cv.g.set_source_rgba(*kenar, a * isik); cv.g.set_line_width(kw * 2.2); cv.g.stroke()
def tw(cv, s, size, font="Inter Display Black"):
    cv.c.select_font_face(font); cv.c.set_font_size(size); return cv.c.text_extents(s)[4]
def text(cv, s, x, y, size, col, a=1.0, font="Inter Display Black", anchor=.5, isik=0.0, golge=True, maxw=None, ol=0):
    """y = dikey orta (buyuk harf yuksekligine gore)"""
    if a <= 0: return
    if maxw:
        g = tw(cv, s, size, font)
        if g > maxw: size *= maxw / g
    g = tw(cv, s, size, font)
    def f(c, m):
        c.select_font_face(font); c.set_font_size(size)
        bx, by = x - g * anchor, y + size * .35
        if ol and c is cv.c:
            c.move_to(bx, by); c.text_path(s); c.set_source_rgba(.03, .025, .05, a); c.set_line_width(ol); c.stroke()
        c.move_to(bx, by); c.set_source_rgba(*col, a * m); c.show_text(s); c.new_path()
    cv.both(f, isik)


class tr:
    """iki yuzeye birden donusum"""
    def __init__(s, cv, x=0, y=0, rot=0, sx=1, sy=None): s.cv, s.p = cv, (x, y, rot, sx, sy or sx)
    def __enter__(s):
        x, y, r, a, b = s.p
        for c in (s.cv.c, s.cv.g): c.save(); c.translate(x, y); c.rotate(r); c.scale(max(a, 1e-4), max(b, 1e-4))
    def __exit__(s, *e):
        for c in (s.cv.c, s.cv.g): c.restore()


def ik(ax, ay, bx, by, l1, l2, yon):
    d = math.hypot(bx - ax, by - ay) or 1e-6; D = cl(d, abs(l1 - l2) + .5, l1 + l2 - .5)
    ux, uy = (bx - ax) / d, (by - ay) / d
    k = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = math.sqrt(max(0, l1 * l1 - k * k))
    return (ax + ux * k - uy * h * yon, ay + uy * k + ux * h * yon), (ax + ux * D, ay + uy * D)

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

def simsek(t, z): u = t - z; return 0 if u < 0 or u > .55 else (1 if u < .06 else .25 if u < .12 else .85 if u < .18 else .85 * (1 - (u - .18) / .37))
def harf(cv, x, y, h, k=1., col=KAG, yz=SY, r=46):
    with tr(cv, x, y, 0, k): circ(cv, 0, 0, r, col); text(cv, h, 0, 0, r * 1.25, yz)

