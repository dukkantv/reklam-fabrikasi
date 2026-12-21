# Kanal Deneyi - "Joje" cop adam Short'u. Cizim: cairo, isik: OpenCV. 1080x1920, 30 fps.
import json, math, os, subprocess, sys
import numpy as np, cv2, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
BG = (13, 11, 18)
RED, GREEN, YEL, WHT, GREY, BLUE, PUR = [tuple(c / 255 for c in x) for x in (
    (255, 48, 72), (60, 230, 140), (255, 205, 70), (245, 245, 250), (150, 150, 168), (90, 190, 255), (178, 120, 255))]
DARK = (30 / 255, 28 / 255, 38 / 255)
GROUND = 1190
T = json.load(open("zaman.json"))
# T = {"bas":[...], "sure":[...], "kelime":[[[w,s,e]...]...], "env":[...]}  (saniye, env 30 fps)
BAS, SURE, KEL, ENV = T["bas"], T["sure"], T["kelime"], T["env"]
DUR = BAS[-1] + SURE[-1]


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

