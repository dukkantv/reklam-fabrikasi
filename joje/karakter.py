# Joje: Kanal Deneyi'nin karakteri (cam deney balonu kafalı, kırmızı atkılı çöp adam). 16 Ara 2026'daki ilk Joje kısasından (28 günün en çok izlenen kısası: 1.710 izlenme, %74 tutma).
# Çizim araçları golge/cizgi.py ile ortak; renkler Kanal Deneyi'ninki. Sıvının rengi ruh hâlidir: sarı mutlu, mavi şaşkın, kırmızı kızgın/tehlike, yeşil çözdü.
import math, os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "golge")]
import cairocffi as cairo
from cizgi import C, W, H, FPS, cl, pr, eo, eio, back, mix, mixc, rnd, line, circ, rr, box, tw, text, tr, ik
RED, GREEN, YEL, WHT, GREY, BLUE, PUR = [tuple(c / 255 for c in x) for x in ((255, 48, 72), (60, 230, 140), (255, 205, 70), (245, 245, 250), (150, 150, 168), (90, 190, 255), (178, 120, 255))]
DARK = (30 / 255, 28 / 255, 38 / 255); GROUND = 1190

DUR_POZ = dict(el=(-105, -175), er=(105, -175), al=(-42, 0), ar=(42, 0), hip=(0, -165), egim=0.0, bas=0.0, sev=.55, renk=YEL, goz=1.0, bx=0.0, by=0.0, kas=0.0, kasr=None, gul=.7, agiz=0.0)
def poz(**k): d = dict(DUR_POZ); d.update(k); return d
def pmix(a, b, k):
    r = {}
    for q in a:
        u, v = a[q], b[q]
        if u is None or v is None: r[q] = v if k > .5 else u
        elif isinstance(u, tuple): r[q] = tuple(mix(x, y, k) for x, y in zip(u, v))
        else: r[q] = mix(u, v, k)
    return r
def gec(t, ks):
    """ks: [(zaman, poz, geçiş süresi)]"""
    p = ks[0][1]
    for z, q, d in ks[1:]:
        if t >= z: p = pmix(p, q, back(pr(t, z, d)) if d > .16 else eo(pr(t, z, d)))
    return p
POZ = dict(
    dur=poz(), sevin=poz(el=(-178, -395), er=(178, -395), gul=1.25, kas=1, sev=.85, renk=GREEN), sok=poz(el=(-128, -330), er=(128, -330), sev=.42, renk=BLUE, goz=1.35, gul=-.3, kas=1.1, agiz=.55),
    dusun=poz(el=(-95, -160), er=(52, -330), sev=.45, renk=BLUE, bas=.12, bx=.4, by=-.8, gul=-.3, kas=-.2, kasr=1.1), goster=poz(er=(196, -330), el=(-95, -165), egim=.06, kas=.5, gul=.9, sev=.7),
    yukari=poz(er=(150, -430), el=(-95, -165), by=-.8, kas=.7, gul=.8, sev=.7), hayir=poz(el=(-150, -250), er=(150, -250), renk=RED, sev=.7, gul=-.9, kas=-.7), panik=poz(el=(-70, -418), er=(70, -418), renk=RED, sev=.95, goz=1.3, gul=-.6, kas=1.1, agiz=.6),
    el_salla=poz(er=(172, -400), gul=1.1, sev=.7, kas=.5), tamam=poz(er=(150, -300), el=(-95, -165), renk=GREEN, sev=.8, gul=1.1, kas=.5))

def joje(cv, x, y, s, p, t, golge=True):
    INK, L = WHT, 15
    if golge:
        with tr(cv, x, y + 10 * s, 0, s, s * .16): circ(cv, 0, 0, 120, (0, 0, 0), .45)
    with tr(cv, x, y, 0, s):
        hx, hy = p["hip"]; e = p["egim"]; nx, ny = hx + math.sin(e) * 165, hy - math.cos(e) * 165; sx, sy = mix(hx, nx, .84), mix(hy, ny, .84)
        for q, yon in ((p["al"], 1), (p["ar"], -1)): k, u = ik(hx, hy, q[0], q[1], 86, 86, yon); line(cv, [(hx, hy), k, u], L, INK); line(cv, [u, (u[0] + (22 if yon < 0 else -22), u[1])], L, INK)
        line(cv, [(hx, hy), (nx, ny)], L, INK); wv = [math.sin(t * 5.2 + i * .9) * (5 + 5 * i) for i in range(5)]
        line(cv, [(nx + 8, ny + 6)] + [(nx + 26 + 25 * i, ny + 16 + 13 * i + wv[i]) for i in range(1, 5)], 20, RED); line(cv, [(nx - 27, ny + 2), (nx + 27, ny + 2)], 24, RED)
        with tr(cv, nx, ny, e * .5 + p["bas"]):
            R = 104; cy = -R - 6; c = cv.c; c.save(); c.new_path()
            def yol(c): c.new_path(); c.arc(0, cy, R, -math.pi / 2 + .30, 1.5 * math.pi - .30); c.line_to(-31, cy - R - 46); c.line_to(31, cy - R - 46); c.close_path()
            yol(c); c.set_source_rgba(.17, .17, .25, 1); c.fill_preserve(); c.clip(); lv = cy + R - 2 * R * cl(p["sev"], 0, 1.3); rot = -(e * .5 + p["bas"]) * .9; c.new_path(); c.move_to(-160, 160)
            for i in range(-8, 9): q = i * 18; c.line_to(q, lv + math.sin(t * 6 + i * .55) * 6 + math.tan(rot) * q)
            c.line_to(160, 160); c.close_path(); c.set_source_rgba(*p["renk"], .95); c.fill()
            for i in range(7):
                z = (t * (.35 + .25 * rnd(i)) + rnd(i + 9)) % 1; by = mix(cy + R, lv, z)
                if by > lv + 12: c.new_path(); c.arc((rnd(i + 3) - .5) * 140, by, 5 + 6 * rnd(i + 5), 0, 7); c.set_source_rgba(1, 1, 1, .38); c.fill()
            c.restore(); g = cv.g; yol(g); g.set_source_rgba(*p["renk"], .42); g.fill(); yol(c); c.set_source_rgba(*INK, 1); c.set_line_width(11); c.stroke(); line(cv, [(-42, cy - R - 48), (42, cy - R - 48)], 15, INK)
            circ(cv, 0, cy, R - 21, (1, 1, 1), .55, 9, 0, math.pi * 1.08, math.pi * 1.32); ink = (.07, .06, .10); gx, gy = p["bx"] * 13, p["by"] * 10; kr = p["kas"] if p["kasr"] is None else p["kasr"]; q = t % 2.7; kirp = abs(q - .065) / .065 if q < .13 else 1.
            for sgn, kas in ((-1, p["kas"]), (1, kr)):
                ex = sgn * 36 + gx * .6
                with tr(cv, ex, cy - 14, 0, 1, max(.08, min(1.35, p["goz"]) * kirp)): circ(cv, 0, 0, 25, WHT); circ(cv, gx, gy, 12.5, ink)
                kyy = cy - 56 - kas * 16; line(cv, [(ex - 21, kyy), (ex + 21, kyy)], 10, ink if lv < kyy else WHT)
            my = cy + 40; o = p["agiz"]; gl = p["gul"]
            if o > .08: c.new_path(); c.move_to(-30, my); c.curve_to(-22, my + 12 + 40 * o, 22, my + 12 + 40 * o, 30, my); c.curve_to(16, my - 12 * gl + 3, -16, my - 12 * gl + 3, -30, my); c.close_path(); c.set_source_rgba(*ink, 1); c.fill()
            else: c.new_path(); c.move_to(-30, my - gl * 9); c.curve_to(-16, my + gl * 16, 16, my + gl * 16, 30, my - gl * 9); c.set_source_rgba(*(ink if lv < my else WHT), 1); c.set_line_width(10); c.stroke()
        for q, yon in ((p["el"], 1), (p["er"], -1)): k, u = ik(sx, sy, q[0], q[1], 102, 102, yon); line(cv, [(sx, sy), k, u], L, INK); circ(cv, u[0], u[1], 14, INK)
def komsu(cv, x, y, s, t, col=GREY, agiz=0., kol=0., to=0.):
    """figüran: gri küçük çöp adam (efsaneyi söyleyenler)"""
    with tr(cv, x, y - abs(math.sin(t * 3 + to)) * 5, 0, s):
        line(cv, [(0, -52), (-27, 0)], 13, col); line(cv, [(0, -52), (27, 0)], 13, col); line(cv, [(0, -118), (0, -52)], 13, col); line(cv, [(0, -100), (-44, -66 - 60 * kol)], 13, col); line(cv, [(0, -100), (44, -66 - 60 * kol)], 13, col)
        circ(cv, 0, -160, 42, col); [circ(cv, q * 14, -166, 6, DARK) for q in (-1, 1)]; ag = 5 + 9 * agiz * abs(math.sin(t * 15 + to))
        with tr(cv, 0, -146, 0, 1, ag / 12): circ(cv, 0, 0, 12, DARK)
def carpi(cv, x, y, r, k, col=RED, w=34):
    a, b = cl(k * 2), cl(k * 2 - 1)
    if a > 0: line(cv, [(x - r, y - r), (x - r + 2 * r * a, y - r + 2 * r * a)], w, col, isik=.8)
    if b > 0: line(cv, [(x + r, y - r), (x + r - 2 * r * b, y - r + 2 * r * b)], w, col, isik=.8)
def tik(cv, x, y, r, k, col=GREEN, w=22):
    p1, p2, p3 = (x - r, y), (x - r * .25, y + r * .7), (x + r, y - r * .75); a, b = cl(k * 2.5), cl(k * 1.7 - .7)
    if a > 0: line(cv, [p1, (mix(p1[0], p2[0], a), mix(p1[1], p2[1], a))], w, col, isik=.7)
    if b > 0: line(cv, [p2, (mix(p2[0], p3[0], b), mix(p2[1], p3[1], b))], w, col, isik=.7)
def zemin(cv, a=1.0): line(cv, [(70, GROUND + 14), (1010, GROUND + 14)], 5, (.32, .30, .40), a)
