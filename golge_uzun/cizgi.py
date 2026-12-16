# Kanal Deneyi - "Joje" cop adam Short'u. Cizim: cairo, isik: OpenCV. 1080x1920, 30 fps.
import json, math, os, subprocess, sys
import numpy as np, cv2, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
BG = (13, 11, 18)
RED, GREEN, YEL, WHT, GREY, BLUE, PUR = [tuple(c / 255 for c in x) for x in (
    (255, 48, 72), (60, 230, 140), (255, 205, 70), (245, 245, 250), (150, 150, 168), (90, 190, 255), (178, 120, 255))]
DARK = (30 / 255, 28 / 255, 38 / 255)
GROUND = 1190
T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "zaman.json")))
# T = {"bas":[...], "sure":[...], "kelime":[[[w,s,e]...]...], "env":[...]}  (saniye, env 30 fps)
BAS, SURE, KEL, ENV = T["bas"], T["sure"], T["kelime"], T["env"]
DUR = BAS[-1] + SURE[-1]   # ortak cizim kutuphanesi


# ---------- yardimci ----------
def cl(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def pr(t, a, d): return cl((t - a) / d) if d > 0 else float(t >= a)
def eo(x): return 1 - (1 - x) ** 3
def eio(x): return x * x * (3 - 2 * x)
def back(x): c = 1.9; return 0 if x <= 0 else 1 if x >= 1 else 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def mix(a, b, k): return a + (b - a) * k
def mixc(a, b, k): return tuple(mix(x, y, k) for x, y in zip(a, b))
def wt(i, k):
    """i. satirin k. kelimesinin sahne icindeki baslangici"""
    w = KEL[i]; return w[min(k, len(w) - 1)][1]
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


# ---------- Joje ----------
def ik(ax, ay, bx, by, l1, l2, yon):
    d = math.hypot(bx - ax, by - ay) or 1e-6; D = cl(d, abs(l1 - l2) + .5, l1 + l2 - .5)
    ux, uy = (bx - ax) / d, (by - ay) / d
    k = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = math.sqrt(max(0, l1 * l1 - k * k))
    return (ax + ux * k - uy * h * yon, ay + uy * k + ux * h * yon), (ax + ux * D, ay + uy * D)

DUR_POZ = dict(el=(-105, -175), er=(105, -175), al=(-42, 0), ar=(42, 0), hip=(0, -165), egim=0.0, bas=0.0, sev=.55,
               renk=YEL, goz=1.0, bx=0.0, by=0.0, kas=0.0, kasr=None, gul=.7, agiz=0.0, kop=0.0)
def poz(**k): d = dict(DUR_POZ); d.update(k); return d
def pmix(a, b, k):
    r = {}
    for q in a:
        u, v = a[q], b[q]
        if u is None or v is None: r[q] = v if k > .5 else u
        elif isinstance(u, tuple): r[q] = tuple(mix(x, y, k) for x, y in zip(u, v))
        else: r[q] = mix(u, v, k)
    return r
def kare(t, ks):
    """ks: [(zaman, poz, gecis suresi)]"""
    p = ks[0][1]
    for z, q, d in ks[1:]:
        if t >= z: p = pmix(p, q, back(pr(t, z, d)) if d > .16 else eo(pr(t, z, d)))
    return p

def joje(cv, x, y, s, p, t, golge=True, a=1.0):
    INK = WHT; L = 15
    if golge:
        with tr(cv, x, y + 10 * s, 0, s, s * .16):
            circ(cv, 0, 0, 120, (0, 0, 0), .45)
    with tr(cv, x, y, 0, s):
        hx, hy = p["hip"]; e = p["egim"]
        nx, ny = hx + math.sin(e) * 165, hy - math.cos(e) * 165
        sx, sy = mix(hx, nx, .84), mix(hy, ny, .84)
        for q, yon in ((p["al"], 1), (p["ar"], -1)):
            k, u = ik(hx, hy, q[0], q[1], 86, 86, yon)
            line(cv, [(hx, hy), k, u], L, INK); line(cv, [u, (u[0] + (22 if yon < 0 else -22), u[1])], L, INK)
        line(cv, [(hx, hy), (nx, ny)], L, INK)
        # atki
        wv = [math.sin(t * 5.2 + i * .9) * (5 + 5 * i) for i in range(5)]
        pts = [(nx + 8, ny + 6)] + [(nx + 26 + 25 * i, ny + 16 + 13 * i + wv[i]) for i in range(1, 5)]
        line(cv, pts, 20, RED); line(cv, [(nx - 27, ny + 2), (nx + 27, ny + 2)], 24, RED)
        # kafa: balon joje
        with tr(cv, nx, ny, e * .5 + p["bas"]):
            R = 104; cy = -R - 6; c = cv.c
            c.save(); c.new_path()
            # cam govde yolu
            def yol(c):
                c.new_path(); c.arc(0, cy, R, -math.pi / 2 + .30, 1.5 * math.pi - .30)
                c.line_to(-31, cy - R - 46); c.line_to(31, cy - R - 46); c.close_path()
            yol(c); c.set_source_rgba(.17, .17, .25, 1); c.fill_preserve(); c.clip()
            # sivi
            lv = cy + R - 2 * R * cl(p["sev"], 0, 1.3)
            rot = -(e * .5 + p["bas"]) * .9
            c.new_path(); c.move_to(-160, 160)
            for i in range(-8, 9):
                q = i * 18
                c.line_to(q, lv + math.sin(t * 6 + i * .55) * 6 + math.tan(rot) * q)
            c.line_to(160, 160); c.close_path(); c.set_source_rgba(*p["renk"], .95); c.fill()
            for i in range(7):
                z = (t * (.35 + .25 * rnd(i)) + rnd(i + 9)) % 1
                by = mix(cy + R, lv, z); bx_ = (rnd(i + 3) - .5) * 140
                if by > lv + 12: c.new_path(); c.arc(bx_, by, 5 + 6 * rnd(i + 5), 0, 7); c.set_source_rgba(1, 1, 1, .38); c.fill()
            c.restore()
            g = cv.g; yol(g); g.set_source_rgba(*p["renk"], .42); g.fill()
            yol(c); c.set_source_rgba(*INK, 1); c.set_line_width(11); c.stroke()
            line(cv, [(-42, cy - R - 48), (42, cy - R - 48)], 15, INK)
            circ(cv, 0, cy, R - 21, (1, 1, 1), .55, 9, 0, math.pi * 1.08, math.pi * 1.32)   # parlama
            # yuz
            ink = (.07, .06, .10); gx, gy = p["bx"] * 13, p["by"] * 10
            kr = p["kas"] if p["kasr"] is None else p["kasr"]
            kirp = 1.0
            q = t % 2.7
            if q < .13: kirp = abs(q - .065) / .065
            for sgn, kas in ((-1, p["kas"]), (1, kr)):
                ex = sgn * 36 + gx * .6
                with tr(cv, ex, cy - 14, 0, 1, max(.08, min(1.35, p["goz"]) * kirp)):
                    circ(cv, 0, 0, 25, WHT); circ(cv, gx, gy, 12.5, ink)
                kyy = cy - 56 - kas * 16
                line(cv, [(ex - 21, kyy + sgn * p["egkas"] * 12 if "egkas" in p else kyy), (ex + 21, kyy - sgn * p["egkas"] * 12 if "egkas" in p else kyy)], 10, ink if lv < kyy else WHT)
            my = cy + 40; o = p["agiz"]; gl = p["gul"]
            if o > .08:
                c.new_path(); c.move_to(-30, my); c.curve_to(-22, my + 12 + 40 * o, 22, my + 12 + 40 * o, 30, my)
                c.curve_to(16, my - 12 * gl + 3, -16, my - 12 * gl + 3, -30, my); c.close_path()
                c.set_source_rgba(*ink, 1); c.fill()
            else:
                c.new_path(); c.move_to(-30, my - gl * 9); c.curve_to(-16, my + gl * 16, 16, my + gl * 16, 30, my - gl * 9)
                c.set_source_rgba(*(ink if lv < my else WHT), 1); c.set_line_width(10); c.stroke()
        for q, yon in ((p["el"], 1), (p["er"], -1)):
            k, u = ik(sx, sy, q[0], q[1], 102, 102, yon)
            line(cv, [(sx, sy), k, u], L, INK); circ(cv, u[0], u[1], 14, INK)

def konus(p, t, k=1.0):
    i = int(t * FPS); v = ENV[min(i, len(ENV) - 1)]
    p = dict(p); p["agiz"] = cl(v * k); return p


# ---------- ortak parcalar ----------
def halka(cv, x, y, r, oran, col, yazi, a=1.0, size=130, t=0):
    circ(cv, x, y, r, (.2, .19, .26), a, 34)
    if oran > 0: circ(cv, x, y, r, col, a, 34, .8, -math.pi / 2, -math.pi / 2 + 2 * math.pi * oran)
    text(cv, yazi, x, y, size, col, a, isik=.25)
def carpi(cv, x, y, r, k, col=RED):
    a, b = cl(k * 2), cl(k * 2 - 1)
    if a > 0: line(cv, [(x - r, y - r), (x - r + 2 * r * a, y - r + 2 * r * a)], 34, col, isik=.8)
    if b > 0: line(cv, [(x + r, y - r), (x + r - 2 * r * b, y - r + 2 * r * b)], 34, col, isik=.8)
def tik(cv, x, y, r, k, col=GREEN, w=22):
    p1, p2, p3 = (x - r, y), (x - r * .25, y + r * .7), (x + r, y - r * .75); a, b = cl(k * 2.5), cl(k * 1.7 - .7)
    if a > 0: line(cv, [p1, (mix(p1[0], p2[0], a), mix(p1[1], p2[1], a))], w, col, isik=.7)
    if b > 0: line(cv, [p2, (mix(p2[0], p3[0], b), mix(p2[1], p3[1], b))], w, col, isik=.7)
def parmak(cv, x, y, a=1.0):
    """kaydiran parmak: basit isaret parmagi"""
    with tr(cv, x, y, -.35):
        box(cv, -44, 0, 88, 1100, 44, (.96, .78, .62), a, (.07, .06, .1), 8)
        box(cv, -26, 12, 52, 56, 24, (1, .9, .82), a)
        box(cv, -84, 400, 168, 900, 40, RED, a, (.07, .06, .1), 8)
def zemin(cv, a=1.0):
    line(cv, [(90, GROUND + 14), (990, GROUND + 14)], 5, (.32, .30, .40), a)
def goz_ikon(cv, x, y, r, col, a=1.0):
    def f(c, m):
        c.new_path(); c.move_to(x - r, y); c.curve_to(x - r * .5, y - r * .8, x + r * .5, y - r * .8, x + r, y)
        c.curve_to(x + r * .5, y + r * .8, x - r * .5, y + r * .8, x - r, y); c.close_path()
        c.set_source_rgba(*col, a * m); c.set_line_width(9); c.stroke()
    cv.both(f); circ(cv, x, y, r * .3, col, a)


# ---------- sahneler (t: sahne ici, g: genel zaman) ----------
def s0(cv, t, d, g):
    q = wt(0, 4) - .05      # "Peki"
    n = int(mix(612, 1000, eo(pr(t, 0, .85)))); don = eio(pr(t, q, .35))
    col = mixc(YEL, GREY, don); sal = math.sin(t * 40) * 9 * (1 - pr(t, q, .4)) * float(t > q)
    olc = 1 + .12 * (1 - pr(t, .85, .3)) * float(t > .85)
    with tr(cv, 540 + sal, 360, 0, olc):
        text(cv, "1.000" if n >= 1000 else str(n), 0, 0, 300, col, isik=.55 * (1 - don))
    goz_ikon(cv, 322, 550, 46, WHT); text(cv, "İZLENME", 600, 550, 88, WHT)
    if t > q:
        k = back(pr(t, q + .1, .35))
        with tr(cv, 925, 250, .18, k): text(cv, "?", 0, 0, 260, RED, isik=.8, ol=18)
    zemin(cv)
    zip_ = abs(math.sin(t * 7.2)) * 62 * (1 - pr(t, q - .1, .15))
    f = math.sin(t * 14.4)
    A = poz(el=(-178, -400 + 22 * f), er=(178, -400 - 22 * f), al=(-55, -18 * (zip_ > 30)), ar=(55, -18 * (zip_ > 30)), sev=.8, gul=1.2, kas=.7)
    S = poz(el=(-100, -150), er=(100, -150), sev=.45, renk=BLUE, goz=1.3, gul=-.2, kas=1, by=-.9)
    K = poz(el=(-85, -170), er=(150, -428), sev=.38, renk=BLUE, goz=1.0, gul=-.6, kas=-.4, kasr=1.2, bas=.16, bx=.3, by=-.9)
    p = kare(t, [(0, A, 0), (q - .05, S, .22), (q + .55, K, .4)])
    p = konus(p, g, 1.0) if t < q else p
    joje(cv, 540, GROUND - zip_, .86, p, g)
    for i in range(60):     # konfeti
        u = t - .05 - rnd(i) * .5
        if u < 0: continue
        x = 540 + (rnd(i + 50) - .5) * 1300 * min(1, u * 1.3); y = 250 + 900 * (u ** 1.5) * (.5 + rnd(i + 80) * .6) - 330 * math.sin(min(u, 1) * math.pi)
        if y < GROUND:
            with tr(cv, x, y, u * 6 + i, 1, abs(math.cos(u * 8 + i)) + .1): box(cv, -14, -9, 28, 18, 4, [YEL, RED, GREEN, BLUE, PUR][i % 5], 1 - pr(u, 1.4, .5))

def ekran(cv, i, y, g, x, w, h, oyna):
    """telefon icindeki i. video"""
    renk = [(.20, .14, .26), (.10, .22, .26), (.28, .18, .10), (.12, .24, .16), (.27, .11, .17), (.13, .16, .30)][i % 6]
    box(cv, x, y, w, h, 0, renk)
    cx = x + w / 2
    if i == 0:
        p = poz(er=(165 + 18 * math.sin(g * 13), -400), gul=1, sev=.7, kas=.5)
        joje(cv, cx, y + h - 120, .86, p, g)
    else:
        k = i % 5; s_ = math.sin(g * 6 + i) * 14
        if k == 1: circ(cv, cx, y + h * .46 + s_, 92, YEL); circ(cv, cx - 30, y + h * .44 + s_, 11, DARK); circ(cv, cx + 30, y + h * .44 + s_, 11, DARK); circ(cv, cx, y + h * .48 + s_, 42, DARK, 1, 9, 0, .3, 2.8)
        elif k == 2: [box(cv, cx - 150 + j * 78, y + h * .62 - (90 + 60 * math.sin(g * 5 + j)), 56, 90 + 60 * math.sin(g * 5 + j), 10, GREEN) for j in range(4)]
        elif k == 3: [line(cv, [(cx + math.cos(a_ + g) * 50, y + h * .46 + math.sin(a_ + g) * 50), (cx + math.cos(a_ + g) * 130, y + h * .46 + math.sin(a_ + g) * 130)], 18, BLUE) for a_ in [j * math.pi / 4 for j in range(8)]]
        elif k == 4: box(cv, cx - 100, y + h * .46 - 100 + s_, 200, 200, 40, PUR)
        else: [circ(cv, cx, y + h * .46, 40 + j * 38 + s_ * .6, [RED, WHT, YEL][j], 1, 16) for j in range(3)];
        box(cv, x + 34, y + h - 92, w * .55, 20, 10, WHT, .55); box(cv, x + 34, y + h - 58, w * .36, 20, 10, WHT, .3)
    if oyna < 1:
        a = 1 - oyna
        box(cv, x, y, w, h, 0, (0, 0, 0), .45 * a); circ(cv, cx, y + h * .46, 88 * (1 + .4 * oyna), RED, a)
        def f(c, m): c.new_path(); c.move_to(cx - 26, y + h * .46 - 42); c.line_to(cx + 46, y + h * .46); c.line_to(cx - 26, y + h * .46 + 42); c.close_path(); c.set_source_rgba(1, 1, 1, a); c.fill()
        f(cv.c, 1)

def s1(cv, t, d, g):
    an = wt(1, 4); kay = wt(1, 9)
    gir = back(pr(t, 0, .45)); w, h = 480, 820; x, y = 540 - w / 2, 330 + (1 - gir) * 1500
    adim = .32; sw = [kay + .05 + j * adim for j in range(5)]
    ofs = sum(eio(pr(t, z, .24)) for z in sw)
    say = (t > an) + sum(t > z + .2 for z in sw)
    box(cv, x - 22, y - 22, w + 44, h + 44, 74, (.05, .05, .07), 1, WHT, 11, .25)
    c = cv.c; c.save(); rr(c, x, y, w, h, 54); c.clip(); cv.g.save(); rr(cv.g, x, y, w, h, 54); cv.g.clip()
    i = int(ofs); fr = ofs - i
    ekran(cv, i, y - fr * h, g, x, w, h, eo(pr(t, an - .1, .25)))
    if fr > 0: ekran(cv, i + 1, y + (1 - fr) * h, g, x, w, h, 1)
    c.restore(); cv.g.restore()
    box(cv, 540 - 60, y + 18, 120, 24, 12, (.05, .05, .07))
    # sayac
    son = max([an] + [z + .2 for z in sw if t > z + .2]) if t > an else 0
    v = 1 + .35 * (1 - pr(t, son, .22)) if t > an else 1
    with tr(cv, 540, 222, 0, v * back(pr(t, .1, .4))):
        box(cv, -235, -62, 470, 124, 62, (.16, .06, .09), 1, RED, 6, .5); goz_ikon(cv, -168, 0, 38, WHT)
        text(cv, f"{say} izlenme", 38, 0, 58, WHT)
    for z in ([an] + [q + .2 for q in sw]):
        u = t - z
        if 0 < u < .8: text(cv, "+1", 860 + 20 * math.sin(z * 9), 560 - 190 * eo(u / .8), 120, YEL, 1 - pr(u, .45, .35), isik=.5, ol=14)
    # parmak
    if t > kay - .45:
        j = min(4, max(0, int((t - sw[0]) / adim))); u = t - sw[0] - j * adim if t > sw[0] else 0
        py = 1010 - 420 * eio(pr(u, 0, .22)) + 420 * eio(pr(u, .25, .16)); px = 720 + (1 - eo(pr(t, kay - .45, .35))) * 600
        parmak(cv, px, py)

def s2(cv, t, d, g):
    iz = wt(2, 5) - .08
    k = eio(pr(t, .35, iz - .35)); bx = mix(640, 1560, k)
    zemin(cv); kos = math.sin(t * 15)
    # gri kutu
    with tr(cv, bx, GROUND + 8):
        box(cv, -215, -330, 430, 330, 26, (.17, .16, .22), 1, (.42, .41, .5), 8)
        text(cv, "1.000", 0, -205, 140, GREY); text(cv, "izlenme", 0, -95, 62, GREY)
    jx = min(bx - 412, 540) if t < iz else 540
    it = poz(hip=(-30, -150), egim=.5, el=(208, -205), er=(212, -262), al=(-105 + 40 * kos, 0), ar=(-25 - 40 * kos, 0), gul=-.5, kas=-.3, sev=.7, renk=RED, bx=.9)
    bak = poz(el=(-178, -390), er=(178, -390), gul=1.2, kas=1, by=-1.0, sev=.8, renk=GREEN, goz=1.2, bas=-.05)
    zb = .35 + (iz - .35) * .56; f = math.sin(t * 18)
    cirp = poz(el=(-30 + 22 * f, -250), er=(45 - 22 * f, -215), gul=.9, sev=.7, kas=.5, bx=.6)
    p = kare(t, [(0, it, 0), (zb, cirp, .3), (iz + .05, bak, .35)])
    joje(cv, jx, GROUND, .95, konus(p, g, .9) if t > iz else p, g)
    # yesil tabela
    u = t - iz
    if u > 0:
        y = mix(-420, 400, back(cl(u / .5))); ac = .07 * math.sin(u * 6) * math.exp(-u * 1.6)
        with tr(cv, 540, 0, ac):
            line(cv, [(-300, -50), (-300, y - 170)], 8, GREY); line(cv, [(300, -50), (300, y - 170)], 8, GREY)
            box(cv, -430, y - 175, 860, 350, 46, (.05, .16, .12), 1, GREEN, 12, .9)
            text(cv, "İZLEMEYE", 0, y - 75, 118, WHT); text(cv, "DEVAM EDENLER", 0, y + 72, 100, GREEN, isik=.5, maxw=780)

def s3(cv, t, d, g):
    gec = wt(3, 1); kal = wt(3, 5) - .1; yz = wt(3, 6) - .1
    KALAN = {1, 5, 8}
    text(cv, "İLK SANİYELER", 540, 300, 66, RED, 1 - pr(t, yz, .25), isik=.4)
    yk = eo(pr(t, yz, .4))
    if yk > 0: halka(cv, 540, 400, 165 * back(pr(t, yz, .45)), .3 * eio(pr(t, yz + .1, .6)), GREEN, f"%{int(30 * eio(pr(t, yz + .1, .6)))}", yk, 120); text(cv, "örnek oran", 540, 628, 44, GREY, yk, "Inter Display ExtraBold")
    sira = [0, 9, 3, 6, 2, 7, 4]
    for i in range(10):
        c_, r_ = i % 5, i // 5; x = 190 + c_ * 175; y = 900 + r_ * 285
        gk = back(pr(t, .03 * i, .3)); u = 0; col = WHT
        if i not in KALAN: u = eio(pr(t, gec + .1 + sira.index(i) * (kal - gec) / 8, .4))
        else: col = mixc(WHT, GREEN, pr(t, kal, .3))
        zp = abs(math.sin((t - kal) * 8 + i)) * 26 * float(t > kal) if i in KALAN else 0
        yy = y - u * 700 - zp; a = 1 - pr(u, .35, .6)
        if a <= 0: continue
        with tr(cv, x, yy, u * .5 * (-1 if i % 2 else 1), gk):
            is_ = .5 * pr(t, kal, .3) if i in KALAN else 0
            circ(cv, 0, -158, 37, col, a, isik=is_); line(cv, [(0, -115), (0, -52)], 13, col, a)
            line(cv, [(0, -52), (-27, 0)], 13, col, a); line(cv, [(0, -52), (27, 0)], 13, col, a)
            up = -62 if (i in KALAN and t > kal) else 34
            line(cv, [(0, -100), (-42, -100 + up)], 13, col, a); line(cv, [(0, -100), (42, -100 + up)], 13, col, a)
            circ(cv, -12, -161, 5.5, DARK, a); circ(cv, 12, -161, 5.5, DARK, a); circ(cv, 0, -154, 13, DARK, a, 5, 0, .3, 2.84)
    if t < yz:     # tarama cizgisi
        y = mix(420, 1200, eio(pr(t, gec, kal - gec))); line(cv, [(80, y), (1000, y)], 8, RED, .9 * pr(t, gec - .2, .2) * (1 - pr(t, kal, .2)), .9)

def s4(cv, t, d, g):
    z = [wt(4, 2) - .1, wt(4, 5) - .1, wt(4, 6) - .1, wt(4, 7) - .1]
    ad = ["YouTube Studio", "Analytics", "İçerik", "Shorts"]
    X = [330, 440, 590, 740]; Y = [1120, 955, 790, 625]
    text(cv, "NEREDE?", 540, 240, 100, YEL, 1 - pr(t, z[2], .25), isik=.4)
    zemin(cv, .0)
    for i in range(4):
        k = back(pr(t, .05 + i * .07, .35)); on = pr(t, z[i] + .22, .12)
        bas = 12 * math.sin(math.pi * pr(t, z[i] + .22, .25)); yy = Y[i] + bas; son = i == 3
        col = mixc((.4, .39, .48), GREEN if son else RED, on)
        with tr(cv, X[i], yy, 0, k):
            box(cv, -250, 0, 500, 128, 34, mixc(DARK, (.05, .17, .12) if son else (.2, .07, .1), on), 1, col, 8, .7 * on)
            circ(cv, -185, 64, 38, col); text(cv, str(i + 1), -185, 64, 48, WHT)
            text(cv, ad[i], -128, 64, 50, WHT, .45 + .55 * on, "Inter Display ExtraBold", 0, maxw=350)
    # ziplama
    nok = [(925, GROUND)] + [(X[i] - 203, Y[i]) for i in range(3)] + [(X[3], Y[3])]
    i = sum(t > q for q in z); x, y = nok[i]; h = 0
    if i:
        u = pr(t, z[i - 1], .32 if i == 1 else .26)
        if u < 1: x, y = mix(nok[i - 1][0], x, eio(u)), mix(nok[i - 1][1], y, u); h = math.sin(u * math.pi)
        y -= (330 if i == 1 else 120) * h
    N = poz(gul=.8, sev=.65, kas=.4, er=(165, -350) if i == 0 else (100, -190), kasr=1 if i == 0 else None)
    Zp = poz(el=(-178, -380), er=(178, -380), al=(-60, -50), ar=(40, -10), gul=1.1, sev=.7, agiz=.5)
    p = pmix(N, Zp, h)
    if i == 4 and h == 0: f = math.sin(t * 13); p = poz(el=(-178, -395 + 20 * f), er=(178, -395 - 20 * f), gul=1.2, kas=1, sev=.85, renk=GREEN)
    joje(cv, x, y, .56, konus(p, g, .9) if h == 0 else p, g, golge=i > 0 and h == 0)

def s5(cv, t, d, g):
    b = wt(5, 3) - .15; s = wt(5, 6) - .12; o = wt(5, 10) - .12
    if t < s:      # a) video cubugu
        a = 1 - pr(t, s - .12, .12); k = back(pr(t, 0, .35)); on = pr(t, b, .25)
        n = .30 - .19 * eio(pr(t, .2, .6))
        halka(cv, 540, 320, 128 * k, n, RED, f"%{round(n * 100)}", a, 92)
        nab = .5 + .5 * math.sin(t * 16)
        box(cv, 110, 525, 860 * k, 84, 42, DARK, a, (.4, .39, .48), 6)
        box(cv, 118, 533, 250 * k, 68, 34, mixc((.4, .39, .48), RED, on), a, RED if on > .5 else None, 5 + 5 * nab * on, on)
        if on > 0: text(cv, "VİDEONUN BAŞI", 118, 665, 58, RED, a * on, isik=.4, anchor=0)
        zemin(cv, a)
        p = kare(t, [(0, poz(sev=.35, renk=BLUE, gul=-.8, kas=-.2, by=-.8, bas=-.06), 0), (b, poz(el=(-165, -415), er=(95, -170), sev=.5, renk=RED, gul=-.3, kas=.5, bx=-.7, by=-.9), .3)])
        joje(cv, 620, GROUND, .78, konus(p, g, .8), g)
    elif t < o:    # b) uzun selam -> kaydirildi
        u = t - s; D = o - s; cik = eio(pr(u, D - .34, .3)); dy = -1500 * cik
        with tr(cv, 0, dy):
            zemin(cv)
            m = "Merhaba arkadaşlar, kanalıma hoş geldiniz, bugün sizlerle..."; n = int(len(m) * pr(u, .05, D - .5))
            k = back(pr(u, 0, .25))
            with tr(cv, 540, 400, 0, k):
                box(cv, -420, -190, 840, 350, 56, WHT)
                cv.c.new_path(); cv.c.move_to(-40, 150); cv.c.line_to(0, 235); cv.c.line_to(70, 150); cv.c.set_source_rgb(*WHT); cv.c.fill()
                sat, cur = [], ""
                for w_ in m.split():
                    if len(cur) + len(w_) > 21: sat.append(cur); cur = w_
                    else: cur = (cur + " " + w_).strip()
                sat.append(cur); kal = n
                for j, st in enumerate(sat[:3]):
                    text(cv, st[:max(0, kal)], -365, -100 + j * 88, 62, DARK, font="Inter Display ExtraBold", anchor=0); kal -= len(st) + 1
            p = poz(er=(168 + 20 * math.sin(t * 12), -400), gul=.9, sev=.55, agiz=.25 + .35 * abs(math.sin(t * 17)), kas=.4)
            joje(cv, 540, GROUND, .84, p, g)
            carpi(cv, 540, 900, 190, eo(pr(u, D * .5, .35)))
        if cik > 0 or u > D - .6: parmak(cv, 800, mix(1250, 250, cik) + (1 - eo(pr(u, D - .6, .2))) * 700)
    else:          # c) olay en basa
        u = t - o; fl = 1 - pr(u, 0, .22)
        zemin(cv); sar = 14 * math.exp(-u * 4) * math.sin(u * 60)
        f = math.sin(u * 14)
        p = poz(el=(-178, -395 + 22 * f), er=(178, -395 - 22 * f), gul=1.3, kas=1.1, goz=1.25, sev=.95, renk=GREEN, agiz=.8)
        zy = 70 * abs(math.sin(u * 7)) * math.exp(-u * .6)
        joje(cv, 540, GROUND - zy, .84, p, g)
        ty = GROUND - zy - 598 * .84
        for i in range(90):    # balondan fiskiran sivi
            v = u - rnd(i) * 1.1
            if v < 0 or v > 1.3: continue
            vx = (rnd(i + 20) - .5) * 780; vy = -(760 + 520 * rnd(i + 40))
            circ(cv, 540 + vx * v, ty + vy * v + 1150 * v * v, (9 + 17 * rnd(i + 60)) * (1 - v / 1.5), [GREEN, GREEN, YEL, WHT][i % 4], 1, isik=.5)
        k = back(pr(u, .02, .32))
        with tr(cv, 540 + sar, 330, -.04, k): text(cv, "OLAYI", 0, -70, 190, WHT, ol=16); text(cv, "EN BAŞA KOY!", 0, 95, 128, GREEN, isik=.7, ol=14, maxw=900)
        if fl > 0: cv.c.set_source_rgba(1, 1, 1, .75 * fl); cv.c.paint()

def s6(cv, t, d, g):
    q = wt(6, 3) - .1
    k = back(pr(t, 0, .35)); r = t > q
    dn = (t * .55) % 1
    circ(cv, 540, 355, 172 * k, (.2, .19, .26), 1, 38)
    a0 = t * 4.2; circ(cv, 540, 355, 172 * k, YEL if not r else GREEN, 1, 38, .9, a0, a0 + 1.9)
    v = 1 + .18 * (1 - pr(t, q, .3)) * float(r)
    with tr(cv, 540, 355, 0, k * v): text(cv, "%?", 0, 0, 170, WHT, isik=.3)
    y = eo(pr(t, q + .35, .35));
    zemin(cv)
    A = poz(er=(175, -300), el=(-90, -165), kas=.5, gul=.8, sev=.65, hip=(0, -160))
    B = poz(er=(205, -325), el=(-95, -160), egim=.1, bas=.08, kas=.2, kasr=1.2, gul=.9, sev=.75, renk=GREEN, goz=1.15, hip=(-10, -155))
    p = kare(t, [(0, A, 0), (q, B, .35)])
    joje(cv, 400, GROUND, .92, konus(p, g, 1.0), g)
    if y > 0:
        with tr(cv, 770, 930 + 8 * math.sin(t * 7), .05, back(pr(t, q + .35, .35))):
            box(cv, -195, -100, 390, 200, 44, RED, 1, None, 0); cv.c.new_path(); cv.c.move_to(-160, 60); cv.c.line_to(-215, 150); cv.c.line_to(-90, 90); cv.c.set_source_rgb(*RED); cv.c.fill()
            text(cv, "Yoruma", 0, -38, 68, WHT); text(cv, "yaz!", 0, 42, 68, WHT)

SAHNE = [s0, s1, s2, s3, s4, s5, s6]
# altyazi: (yazi, vurgu mu) kelime listesi; ses kelimeleriyle bire bir ayni sirada
ALT = ["Shorts videon *1.000 *kere izlendi. | Peki *gerçekten izlendi mi?",
       "YouTube, video oynamaya | *başladığı *an bunu | *izlenme sayıyor. | Karşıdaki *hemen *kaydırsa bile!",
       "Asıl bakman gereken | sayı *başka. | *İzlemeye *devam *edenler.",
       "Yani *ilk *saniyeleri geçip, | videoda *kalanların yüzdesi.",
       "Nerede mi? | YouTube *Studio'yu aç. | *Analytics, *İçerik, *Shorts.",
       "Bu oran *düşükse, | sorun videonun *başında. | Uzun uzun *selam *verme. | Olayı *en *başa koy!",
       "Şimdi aç, bak. | Seninki *yüzde *kaç?"]

def altyazi(cv, i, t):
    n = 0; grup = []
    for p in ALT[i].split("|"):
        ws = p.split(); grup.append((n, ws)); n += len(ws)
    assert n == len(KEL[i]), (i, n, len(KEL[i]))
    akt = 0
    for j, (b, ws) in enumerate(grup):
        if t >= KEL[i][b][1] - .06: akt = j
    b, ws = grup[akt]; t0 = KEL[i][b][1] - .06
    if t < t0 and akt == 0: t0 = t - .3
    size = 78; sp = size * .27
    sat, cur, cw = [], [], 0
    for k, w in enumerate(ws):
        s = w.lstrip("*"); g = tw(cv, s, size)
        if cur and cw + sp + g > 900: sat.append((cur, cw)); cur, cw = [], 0
        cw += (sp if cur else 0) + g; cur.append((b + k, s, w[0] == "*", g))
    sat.append((cur, cw)); pop = .88 + .12 * back(pr(t, t0, .2))
    with tr(cv, 540, 1385, 0, pop):
        for r, (ln, gw) in enumerate(sat):
            x = -gw / 2; y = (r - (len(sat) - 1) / 2) * 96
            for k, s, hi, g in ln:
                on = t >= KEL[i][k][1] - .04
                col = (YEL if hi else WHT)
                text(cv, s, x, y, size, col, 1 if on else .38, anchor=0, ol=15); x += g + sp


def arka(renk):
    y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
    r = np.sqrt((x - W / 16) ** 2 + ((y - 88) * .85) ** 2); k = np.exp(-(r / 85) ** 2)[..., None]
    im = np.array(BG, np.float32) + k * np.array([c * 62 for c in renk], np.float32)
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    im += np.random.default_rng(1).normal(0, 1.6, (H, W, 1))          # bantlasma olmasin
    im = np.clip(im, 0, 255).astype(np.uint8)[..., ::-1].copy()
    for yy in range(60, H, 90):
        for xx in range(45, W, 90): cv2.circle(im, (xx, yy), 2, (52, 46, 48), -1, cv2.LINE_AA)
    return im
ARKA = [arka(c) for c in (YEL, RED, GREEN, BLUE, RED, RED, GREEN)]

def frame(t):
    i = max(k for k in range(7) if BAS[k] <= t + 1e-6); lt = t - BAS[i]
    cv = C(); SAHNE[i](cv, lt, SURE[i], t)
    text(cv, "KANAL DENEYİ", 540, 96, 34, GREY, .9, "Inter Display ExtraBold")
    if not (i == 5 and False): altyazi(cv, i, lt)
    cv.c.set_source_rgb(*RED); cv.c.rectangle(0, H - 10, W * t / DUR, 10); cv.c.fill()
    cv.sf.flush(); cv.gs.flush()
    fg = np.frombuffer(cv.sf.get_data(), np.uint8).reshape(H, W, 4)
    gl = np.frombuffer(cv.gs.get_data(), np.uint8).reshape(H // 4, W // 4, 4)[..., :3]
    gl = cv2.add(cv2.GaussianBlur(gl, (0, 0), 5), cv2.GaussianBlur(gl, (0, 0), 16))
    out = cv2.add(ARKA[i], cv2.resize(gl, (W, H), interpolation=cv2.INTER_LINEAR))
    ia = cv2.cvtColor(255 - fg[..., 3], cv2.COLOR_GRAY2BGR)
    out = cv2.add(cv2.multiply(out, ia, scale=1 / 255), fg[..., :3])
    return out

def parca(i):
    a, b = round(BAS[i] * FPS), round((BAS[i] + SURE[i]) * FPS); ad = f"out/p{i}.mp4"; g = f"out/p{i}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-threads", "2", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-pix_fmt", "yuv420p", g], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.rename(g, ad); return ad

if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    if sys.argv[1] == "kare":
        for t in map(float, sys.argv[2:]): cv2.imwrite(f"out/k_{t:05.2f}.jpg", frame(t), [1, 90])
    else:
        from multiprocessing import Pool
        with Pool(2) as h: ps = h.map(parca, [5, 1, 4, 0, 3, 2, 6], chunksize=1)
        open("out/l.txt", "w").writelines(f"file 'p{i}.mp4'\n" for i in range(7))
        subprocess.run("ffmpeg -v error -y -f concat -i out/l.txt -c copy out/v.mp4", shell=True, check=True)
