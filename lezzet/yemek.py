# 24 yemeğin üstten görünen çizimi (tabak yarıçapı 100 birim, merkez 0,0). Hepsi kendi çizimimiz.
import math, random
import cairocffi as cairo
T = 2 * math.pi
def h(x): return tuple(int(x[i:i + 2], 16) / 255 for i in (0, 2, 4))
def koyu(r, k=.72): return tuple(v * k for v in r)
def acik(r, k=.35): return tuple(v + (1 - v) * k for v in r)
class K:
    def __init__(s, c, sd=1): s.c = c; s.r = random.Random(sd)
    def dol(s, r, a=1, ke=None, kw=2.5):
        s.c.set_source_rgba(*r, a)
        if ke: s.c.fill_preserve(); s.c.set_source_rgba(*ke, a); s.c.set_line_width(kw); s.c.stroke()
        else: s.c.fill()
    def da(s, x, y, r, col, ke=None, kw=2.5, a=1): s.c.new_path(); s.c.arc(x, y, r, 0, T); s.dol(col, a, ke, kw)
    def el(s, x, y, w, hh, ac, col, ke=None, kw=2.5, a=1):
        c = s.c; c.new_path(); c.save(); c.translate(x, y); c.rotate(ac); c.scale(w, hh); c.arc(0, 0, 1, 0, T); c.restore(); s.dol(col, a, ke, kw)
    def yk(s, x, y, w, hh, ac, r, col, ke=None, kw=2.5, a=1):
        c = s.c; r = min(r, w / 2, hh / 2); c.new_path(); c.save(); c.translate(x, y); c.rotate(ac); w /= 2; hh /= 2
        c.arc(w - r, -hh + r, r, -T / 4, 0); c.arc(w - r, hh - r, r, 0, T / 4); c.arc(-w + r, hh - r, r, T / 4, T / 2); c.arc(-w + r, -hh + r, r, T / 2, .75 * T); c.close_path(); c.restore(); s.dol(col, a, ke, kw)
    def cz(s, P, col, w, a=1):
        c = s.c; c.new_path(); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        for p in P: c.line_to(*p)
        c.set_source_rgba(*col, a); c.set_line_width(w); c.stroke()
    def cok(s, P, col, ke=None, kw=2.5, a=1):
        s.c.new_path(); [s.c.line_to(*p) for p in P]; s.c.close_path(); s.dol(col, a, ke, kw)
    def nok(s, n, R, r, cols, r0=0):
        for _ in range(n): a = s.r.uniform(0, T); q = R * math.sqrt(s.r.uniform((r0 / R) ** 2, 1)); s.el(q * math.cos(a), q * math.sin(a), r * s.r.uniform(.6, 1.2), r * s.r.uniform(.4, .8), s.r.uniform(0, 3), s.r.choice(cols))
    def yes(s, x, y, b=1):      # maydanoz
        for i in range(5): a = T * i / 5; s.el(x + 6 * b * math.cos(a), y + 6 * b * math.sin(a), 6 * b, 4 * b, a, h("3f9b3a"), h("28702a"), 1)
    def lim(s, x, y, r=17): s.da(x, y, r, h("f6d23a"), h("c79a12"), 2); s.da(x, y, r * .8, h("fdf0a0")); [s.cz([(x, y), (x + r * .74 * math.cos(T * i / 8), y + r * .74 * math.sin(T * i / 8))], h("f3d758"), 2) for i in range(8)]
    def dom(s, x, y, r=17): s.da(x, y, r, h("e2412b"), h("a82416"), 2); [s.el(x + r * .5 * math.cos(T * i / 5), y + r * .5 * math.sin(T * i / 5), r * .27, r * .17, T * i / 5, h("f58a5c")) for i in range(5)]
    def bib(s, x, y, ac, L=52): s.el(x, y, L / 2, 8, ac, h("4da534"), h("2f7420"), 2); s.el(x, y - 2, L / 3, 2, ac, h("8fd06a"))
    def kofte(s, x, y, w, hh, ac, col="8a4b2a"): s.yk(x, y + 3, w, hh, ac, hh / 2, h("4a2412")); s.yk(x, y, w, hh, ac, hh / 2, h(col), h("5a2c16"), 2); [s.cz([(x + math.cos(ac) * w * k - math.sin(ac) * -hh * .3, y + math.sin(ac) * w * k + math.cos(ac) * -hh * .3), (x + math.cos(ac) * w * k - math.sin(ac) * hh * .3, y + math.sin(ac) * w * k + math.cos(ac) * hh * .3)], h("4f2612"), 3) for k in (-.25, 0, .25)]
    def sis(s, y, parca): s.cz([(-84, y), (84, y)], h("b9bec6"), 4); [f(-60 + 120 * i / (len(parca) - 1), y) for i, f in enumerate(parca)]
def tava(k, kenar="b8682e"): k.yk(0, 0, 196, 20, 0, 9, h("8f4c1e"), h("5f3010")); k.da(0, 0, 79, h(kenar), h("7a3f16"), 4)
def kase(k, kenar="f4efe6"): k.da(0, 0, 79, h(kenar), koyu(h(kenar), .7), 4)
def adanakebap(k):
    k.el(0, 4, 78, 52, 0, h("ecc98f"), h("c4964f")); k.nok(26, 48, 5, [h("cf9b52")])
    for y in (-20, 12): k.cz([(-88, y), (88, y)], h("c3c8d0"), 5); k.yk(0, y + 3, 138, 25, 0, 10, h("4a1d0e")); k.yk(0, y, 138, 24, 0, 10, h("a2482a"), h("5f2411")); [k.cz([(x, y - 9), (x + 5, y + 9)], h("6e2c16"), 4) for x in range(-58, 62, 14)]
    k.dom(-38, 46, 16); k.bib(24, 46, .15, 60); k.yes(-6, 50)
def bicibici(k):
    kase(k, "e9f3fb"); k.da(0, 0, 70, h("f23c66")); k.nok(60, 64, 9, [h("ffd9e4"), h("ffffff"), h("ff8fab")])
    for i in range(9): a = T * i / 9; k.yk(40 * math.cos(a), 40 * math.sin(a), 21, 21, a, 4, h("fffdf8"), h("e7c9cf"), 2)
    k.da(0, 0, 25, h("ffffff"), h("e6d5dc"), 2); k.nok(12, 20, 4, [h("ff6f92")])
def iclikofte(k):
    k.nok(14, 70, 14, [h("5db04a"), h("7cc862")], 45)
    for a in range(5):
        q = T * a / 5 - .3; x, y = 40 * math.cos(q), 40 * math.sin(q); c = k.c
        for d, col in ((3, "6e3410"), (0, "c47a34")): c.new_path(); c.save(); c.translate(x, y + d); c.rotate(q); c.move_to(-33, 0); c.curve_to(-14, -24, 14, -24, 33, 0); c.curve_to(14, 24, -14, 24, -33, 0); c.close_path(); c.restore(); k.dol(h(col), 1, h("7a3d12"), 2)
        k.el(x - 4, y - 7, 11, 3, q, h("e7a860"))
    k.lim(0, 0, 18)
def cigkofte(k):
    for a in range(9): q = T * a / 9; k.el(56 * math.cos(q), 56 * math.sin(q), 25, 17, q, h("6cbf4b"), h("3f8a2c")); k.cz([(38 * math.cos(q), 38 * math.sin(q)), (76 * math.cos(q), 76 * math.sin(q))], h("bfe6a0"), 2)
    for a in range(7):
        q = T * a / 7; x, y = 38 * math.cos(q), 38 * math.sin(q); k.yk(x, y + 3, 40, 21, q, 9, h("6d1c0c")); k.yk(x, y, 40, 20, q, 9, h("b63a1e"), h("7d200f"), 2)
        for j in (-10, 0, 10): k.el(x + j * math.cos(q), y + j * math.sin(q), 3, 8, q, h("8e2712"))
    k.lim(0, 0, 18)
def cigerkebabi(k):
    k.el(0, 2, 77, 56, 0, h("f0d3a0"), h("c79b58"))
    et = lambda x, y: (k.yk(x, y + 3, 22, 22, .1, 6, h("2f130c")), k.yk(x, y, 22, 21, .1, 6, h("6b2e1e"), h("3c160d"), 2), k.el(x - 3, y - 5, 6, 3, 0, h("9a5138")))
    for y in (-30, 0, 30): k.sis(y, [et] * 5)
    k.yes(-62, 48); k.dom(58, 50, 13)
def patlicankebap(k):
    k.el(0, 2, 77, 56, 0, h("f0d3a0"), h("c79b58")); et = lambda x, y: (k.da(x, y + 2, 14, h("4a1d0e")), k.da(x, y, 14, h("9a4a2a"), h("5f2411"), 2)); pt = lambda x, y: (k.yk(x, y, 21, 32, 0, 8, h("4b2362"), h("2a0f3b"), 2), k.yk(x, y, 11, 25, 0, 5, h("e2cf9b")))
    for y in (-24, 18): k.sis(y, [pt, et, pt, et, pt, et])
    k.bib(-20, 53, 0, 56); k.dom(34, 53, 13)
def baklava(k):
    for x, y in [(-1, -.5), (0, -1), (1, -.5), (0, 0), (-1, .5), (1, .5), (0, 1)]:
        x *= 47; y *= 46; P = [(x - 25, y), (x, y - 25), (x + 25, y), (x, y + 25)]; k.cok([(a, b + 7) for a, b in P], h("9a5a12"), h("7a430b")); k.cok(P, h("edb044"), h("a5670f")); k.cz([(x - 14, y - 4), (x, y - 17), (x + 14, y - 4)], h("ffdf8e"), 3); k.el(x, y + 3, 11, 8, 0, h("6faa2f"), h("4b7d1b"), 1.5); [k.da(x + k.r.uniform(-7, 7), y + 3 + k.r.uniform(-4, 4), 2, h("a6d65c")) for _ in range(5)]
def beyran(k):
    kase(k, "c98a4b"); k.da(0, 0, 70, h("cf3a16")); k.da(0, 0, 58, h("e2561f")); k.nok(26, 62, 7, [h("f59a3a"), h("ffb95c")]); k.nok(40, 40, 6, [h("fff6e2")])
    for i in range(12): a = k.r.uniform(0, T); q = k.r.uniform(0, 40); k.yk(q * math.cos(a), q * math.sin(a), 32, 9, a * 2, 4, h("8d4b2c"), h("5c2c17"), 1.5)
    k.nok(10, 60, 5, [h("a11208")]); k.yes(30, 36); k.yes(-38, 30, .8)
def lahmacun(k):
    k.el(0, 0, 80, 77, .2, h("e6b56c"), h("b07a34"), 3); k.el(0, 0, 69, 66, .2, h("bd4424")); k.nok(80, 64, 6, [h("8e2e16"), h("d8663a"), h("a83a1c")]); k.nok(22, 62, 6, [h("4ea23a"), h("e84f30")]); k.lim(-38, 40, 17); k.yes(38, 42)
def kunefe(k):
    k.da(0, 0, 80, h("b9bfc8"), h("7e8590"), 4); k.da(0, 0, 70, h("d9731a"), h("a34f0c"), 3)
    for i in range(170): a = k.r.uniform(0, T); q = 66 * math.sqrt(k.r.random()); x, y = q * math.cos(a), q * math.sin(a); b = k.r.uniform(0, T); k.cz([(x, y), (x + 9 * math.cos(b), y + 9 * math.sin(b))], h(k.r.choice(["f39a35", "e98420", "ffb75a", "c9630f"])), 2.4)
    k.da(0, 0, 26, h("5f9a2a")); k.nok(60, 26, 4, [h("8cc84c"), h("4d8420"), h("a9dc6a")])
def tepsikebabi(k):
    k.da(0, 0, 80, h("aeb4bd"), h("747b86"), 4); k.da(0, 0, 70, h("8d3d22"), h("5b2211"), 3); k.nok(90, 66, 6, [h("a7522f"), h("74301a"), h("bb6239")]); [k.nok(1, 60, 6, [h("4ea23a")]) for _ in range(18)]
    for i in range(6): a = T * i / 6; (k.dom(45 * math.cos(a), 45 * math.sin(a), 15) if i % 2 == 0 else k.bib(45 * math.cos(a), 45 * math.sin(a), a, 40))
    k.dom(0, 0, 17)
def kaytaz(k):
    for i in range(5):
        a = T * i / 5 - T / 4; x, y = 45 * math.cos(a), 45 * math.sin(a); k.da(x, y + 4, 28, h("9b611f")); k.da(x, y, 28, h("eebc68"), h("b07a2c")); [k.da(x, y, r, h("dda04a"), h("c08a38"), 1.5) for r in (24,)]; k.da(x, y, 18, h("b2472a")); [k.el(x + k.r.uniform(-11, 11), y + k.r.uniform(-11, 11), 4, 3, 0, h(k.r.choice(["7d2d17", "d46a40", "e8c14a"]))) for _ in range(12)]
    k.yes(0, 0, 1.4)
def bursadoner(k):
    k.el(0, 0, 80, 64, 0, h("e9e4da"), h("a9a294"), 3); [k.yk(k.r.uniform(-54, 54), k.r.uniform(-38, 38), 18, 18, k.r.uniform(0, 3), 3, h("e2ae62"), h("b47c33"), 1.5) for _ in range(24)]
    for i in range(17): x = -56 + 7 * i; k.el(x, k.r.uniform(-14, 10), 24, 9, 1.2 + k.r.uniform(-.4, .4), h(k.r.choice(["8e4c2c", "a45d38", "7a3e22"])), h("52270f"), 1.6)
    k.el(6, -4, 34, 13, -.2, h("d8371c")); k.el(-20, 8, 18, 7, .3, h("e8542c")); k.el(-4, -7, 14, 4, -.2, h("ffb03a")); k.el(55, 26, 23, 17, 0, h("fffdf7"), h("ddd3c0"), 2); k.dom(-52, 28, 14); k.bib(-18, 42, .2, 46)
def inegol(k):
    for i, (x, y, a) in enumerate([(-40, -30, .25), (4, -38, .1), (44, -22, .4), (-42, 8, .2), (2, 0, .15), (42, 18, .3)]): k.kofte(x, y, 44, 21, a, "93522f")
    k.dom(-34, 45, 16); k.bib(6, 46, 0, 50); k.lim(50, 50, 13)
def kestane(k):
    for x, y in [(-38, -34), (4, -46), (44, -28), (-52, 8), (-10, -4), (32, 10), (-30, 42), (14, 48), (56, 40)]:
        x *= .92; y *= .92; c = k.c
        for d, col in ((4, "3a1a08"), (0, "8a4517")): c.new_path(); c.move_to(x, y - 23 + d); c.curve_to(x + 30, y - 14 + d, x + 26, y + 20 + d, x, y + 21 + d); c.curve_to(x - 26, y + 20 + d, x - 30, y - 14 + d, x, y - 23 + d); k.dol(h(col), 1, h("4e240a"), 2)
        k.el(x - 8, y - 6, 7, 4, -.6, h("e09a56")); k.el(x + 7, y + 10, 8, 2.5, -.3, h("b46a2c"))
def manti(k):
    kase(k); k.da(0, 0, 70, h("fbf7ec"))
    for i in range(46): a = k.r.uniform(0, T); q = 60 * math.sqrt(k.r.random()); x, y = q * math.cos(a), q * math.sin(a); k.yk(x, y + 2, 15, 15, a, 3, h("c79c5a")); k.yk(x, y, 15, 14, a, 3, h("f5dda8"), h("cda45e"), 1.5); k.cz([(x - 4, y - 4), (x + 4, y + 4)], h("d9b470"), 1.6); k.cz([(x + 4, y - 4), (x - 4, y + 4)], h("d9b470"), 1.6)
    k.el(0, 4, 42, 27, .2, h("fffef9"), a=.92); [k.cz([(-34 + 14 * i, -14), (-28 + 14 * i, 6), (-36 + 14 * i, 24)], h("d6401c"), 6, .9) for i in range(6)]; k.nok(20, 52, 3, [h("3f7d30"), h("8f1f10")])
def pastirma(k):
    for i in range(9):
        a = -2.7 + i * .29 * 1.05 + 0; a = T * i / 9; x, y = 38 * math.cos(a), 38 * math.sin(a); k.el(x, y, 37, 20, a + .5, h("b8641c"), h("7a3b0c"), 2); k.el(x, y, 32, 15, a + .5, h("8f1626")); k.el(x + 3, y - 2, 22, 4, a + .62, h("c23a4a")); k.cz([(x - 14 * math.cos(a + .5), y - 14 * math.sin(a + .5)), (x + 16 * math.cos(a + .4), y + 16 * math.sin(a + .4))], h("e9a7a0"), 2)
    k.da(0, 0, 15, h("8f1626"), h("b8641c"), 4); k.yes(0, 0)
def yaglama(k):
    for i, r in enumerate((79, 75, 71)): k.el(i, -3 * i, r, r - 6, .1, h("eccb92"), h("b98a45"), 2)
    k.el(2, -6, 62, 57, .1, h("c4502a")); k.nok(100, 56, 5, [h("8a3218"), h("e07a48"), h("a5401f")]); k.nok(18, 56, 5, [h("4ea23a")]); k.el(2, -6, 27, 22, 0, h("fffdf6"), h("e6dcc6"), 2); k.nok(8, 14, 3, [h("c73a1c")]); [k.cz([(2 + 30 * math.cos(q), -6 + 27 * math.sin(q)), (2 + 62 * math.cos(q), -6 + 57 * math.sin(q))], h("7d2f14"), 2, .7) for q in [T * i / 4 + .4 for i in range(4)]]
def akcaabat(k):
    for x, y in [(-36, -30), (10, -42), (48, -14), (-46, 14), (0, 0)]: k.el(x, y + 4, 26, 21, .1, h("43200f")); k.el(x, y, 26, 21, .1, h("86492a"), h("52280f"), 2); [k.cz([(x + d - 5, y - 13), (x + d + 5, y + 13)], h("3f1c0c"), 3.5) for d in (-11, 0, 11)]
    k.bib(-18, 46, -.1, 58); k.dom(28, 42, 16); k.yes(56, 30)
def peynirli(k, kasik):
    tava(k, "c9763a"); k.da(0, 0, 68, h("f3b81f")); k.el(-10, -8, 50, 44, .3, h("ffd348")); k.nok(26, 62, 9, [h("ffe88a"), h("f0a514")])
    k.nok(14, 64, 6, [h("d98a12")], 45); [k.el(k.r.uniform(-38, 38), k.r.uniform(-38, 38), 12, 7, k.r.uniform(0, 3), h("fff0a8")) for _ in range(9)]
    if kasik: k.yk(62, -52, 92, 12, -.7, 6, h("a86a32"), h("6d3f16")); k.el(22, -16, 22, 15, -.7, h("bd7c40"), h("6d3f16")); k.el(20, -14, 16, 10, -.7, h("ffd348"))
    else: [k.cz([(-54 + 12 * i, 20), (-50 + 12 * i, 40 + 6 * math.sin(i * 2)), (-54 + 12 * i, 56 - abs(i - 4) * 4)], h("fff2b5"), 5) for i in range(1, 9)]; k.yk(-4, -32, 26, 20, .3, 4, h("fff6cf"), h("ecc648"), 2)
def kuymak(k): peynirli(k, False)
def muhlama(k): peynirli(k, True)
def sutlac(k):
    kase(k, "c77a45"); k.da(0, 0, 70, h("fbf1d8")); [k.el(k.r.uniform(-42, 42), k.r.uniform(-42, 42), k.r.uniform(12, 24), k.r.uniform(9, 16), k.r.uniform(0, 3), h(k.r.choice(["d79748", "b8712a", "e8b56c"])), a=.75) for _ in range(13)]
    k.da(0, 0, 25, h("c98d4c"), a=.35); [k.da(k.r.uniform(-20, 20), k.r.uniform(-18, 18), 6.5, h(k.r.choice(["c98b4a", "e3b57c", "a7692e"])), h("7b4a1c"), 1.5) for _ in range(17)]
def fasulye(k):
    kase(k, "a4512a"); k.da(0, 0, 70, h("d9571c")); k.nok(20, 64, 8, [h("f08a34")])
    for i in range(34): a = k.r.uniform(0, T); q = 58 * math.sqrt(k.r.random()); x, y = q * math.cos(a), q * math.sin(a); b = k.r.uniform(0, 3); k.el(x, y + 2, 13, 8, b, h("9f3b10")); k.el(x, y, 13, 8, b, h("fbe6bf"), h("cf9a5a"), 1.6); k.el(x - 2, y - 2, 6, 2.4, b, h("fffaf0"))
    [k.yk(x, y, 17, 14, .3, 4, h("7e3d22"), h("4d210f"), 1.6) for x, y in ((-30, 26), (34, -24), (22, 38))]; k.bib(-8, -42, .3, 42)
def rizesimidi(k):
    c = k.c
    for w, col in ((46, "8c5718"), (40, "e3a950"), (22, "f3c878")): c.new_path(); c.arc(0, 3 if w == 46 else 0, 50, 0, T); c.set_line_width(w); c.set_source_rgb(*h(col)); c.stroke()
    for i in range(22): a = T * i / 22; k.cz([(33 * math.cos(a), 33 * math.sin(a)), (50 * math.cos(a + .22), 50 * math.sin(a + .22)), (67 * math.cos(a + .3), 67 * math.sin(a + .3))], h("bd7f2c"), 3, .8)
def tabak(kod, renk, B=300, yuz=0, olu=False):
    """tabak karakteri → cairo yüzeyi (B×B, tabak yarıçapı B*.45). yuz: 0 kararlı, 1 acı, 2 mutlu"""
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, B, B); c = cairo.Context(sf); c.translate(B / 2, B / 2); c.scale(B * .45 / 100, B * .45 / 100); k = K(c, sum(map(ord, kod))); r = tuple(v / 255 for v in renk)
    k.da(0, 5, 100, (0, 0, 0), a=.30); k.da(0, 0, 99, r, koyu(r, .55), 4); k.da(0, 0, 89, (1, 1, 1), koyu(r, .75), 2); k.da(0, 0, 80, h("f1ece2")); globals()[kod](k)
    if yuz is not None:
        for x in (-23, 23):
            if yuz == 1: k.da(x, -14, 18, (1, 1, 1), h("1a1420"), 4); k.cz([(x - 8, -21), (x + 6, -14), (x - 8, -7)] if x < 0 else [(x + 8, -21), (x - 6, -14), (x + 8, -7)], h("1a1420"), 5)
            else: k.da(x, -14, 19, (1, 1, 1), h("1a1420"), 4); k.da(x + (4 if x < 0 else -4) * (yuz == 0), -12, 9.5, h("1a1420")); k.da(x + 3 - (0 if x < 0 else 6) * 0, -16, 3.4, (1, 1, 1))
            if yuz == 0: s = 1 if x < 0 else -1; k.cz([(x - 17 * s, -40), (x + 16 * s, -29)], h("1a1420"), 7)
        c.new_path()
        if yuz == 0: k.cz([(-13, 24), (0, 20), (13, 24)], h("1a1420"), 6)
        elif yuz == 1: k.el(0, 25, 11, 13, 0, h("5b0f18"), h("1a1420"), 4)
        else: c.arc(0, 14, 22, .1, math.pi - .1); c.close_path(); k.dol(h("7a1220"), 1, h("1a1420"), 4); k.el(0, 29, 10, 5, 0, h("ff7f8f"))
    sf.flush(); return sf
if __name__ == "__main__":
    import sezon; L = [(i, y) for i, v in sezon.IL.items() for y in v[4]]; S = cairo.ImageSurface(cairo.FORMAT_RGB24, 1560, 1120); c = cairo.Context(S); c.set_source_rgb(.2, .16, .24); c.paint()
    for n, (i, y) in enumerate(L):
        x, q = n % 6 * 260, n // 6 * 280; c.set_source_surface(tabak(y[0], sezon.IL[i][3], 250, None if n % 6 > 3 else n % 3), x + 5, q + 5); c.paint(); c.set_source_rgb(1, 1, 1); c.select_font_face("Inter Display Black"); c.set_font_size(20); c.move_to(x + 20, q + 272); c.show_text(y[1])
    S.write_to_png("/tmp/yemek.png")
