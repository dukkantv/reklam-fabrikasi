# Kasa Kurgu - Dedektif Golge UZUN bolum (yatay 1920x1080). 1. parca: acilis + Vaka 1 (Uc Mum, genisletilmis).
import golge as G, cizgi as Z, golge2 as M2, golge3 as M3
from golge import *
from golge2 import yuz
from golge3 import yuz3
WW, HH = 1920, 1080
TU = json.load(open("uzun_zaman.json"))     # {"seg":[{"tur","i","bas","sure"}], "kel":{"n0":[[w,s,e]..]}}
SEG = TU["seg"]; KU = TU["kel"]; TOP = SEG[-1]["bas"] + SEG[-1]["sure"]
# 1. vakanin dikey sahneleri (golge2/golge3 SAHNE'yi degistirdigi icin burada yeniden kuruluyor)
V1 = [g0, g1, g2, ifade(0, "“Kitap okuyordum.”"), ifade(1, "“Mektup yazıyordum.”"), ifade(2, "“Odamdan hiç çıkmadım.”"), g6, g7, g8]
ALT1 = ["", "Saat *22:00'de, köşkün elektriği *kesildi. | Kâhya, üç misafire de | *aynı *mumdan verdi.", "Saat *23:00'te ise, | ev sahibi salonda *ölü *bulundu.",
 "Selma, bir saattir odamda, | *mum *ışığında kitap okuyorum dedi.", "Kerem, ben de odamdaydım, | *mektup yazıyordum dedi.", "Doktor Vedat ise, mumu yaktım, | *odamdan *hiç *çıkmadım dedi.",
 "Ama biri *yalan söylüyor. | *Dikkatli bak. | *Katil *kim?", "*Doktor *Vedat! | Bir saat yanan mum *erir. | Onunki neredeyse *hiç *erimemiş.", "Yani odasında *değildi. | Sen *kaç *saniyede buldun?"]
ALTN = {0: "*Dört suç. | *On *iki şüpheli. | Ve hepsinde, | *kanıt gözünün önünde.", 1: "Ben *Dedektif *Gölge. | Bu gece, sadece | *tek bir kuralımız var.", 2: "*Söylenene değil, | *gördüğüne inan.",
 3: "İlk vaka *kolay. | Ama *sonuncusunu, | ben bile *ilk *bakışta çözemedim.", 4: "Hazırsan, *başlayalım. | Birinci vaka. | *Üç *mum.", 5: "Önce, herkesin *sebebine baktım. | Üçünün de ev sahibiyle | bir *derdi vardı.",
 6: "Selma'nın, ona | çok büyük bir *borcu vardı.", 7: "Kerem, *mirastan çıkarılmıştı.", 8: "Doktor Vedat ise, | ortaya çıkmasını istemediği | bir *sır saklıyordu.", 9: "Kerem'in ellerinde, | *koyu *lekeler vardı. | *Şüpheli görünüyor, değil mi?",
 10: "Peki Kerem'in ellerindeki | *leke neydi? | Sadece *mürekkep. | Çünkü gerçekten | *mektup yazmıştı.", 11: "Selma ise, okuduğu *kitabın sonunu bana | *kelimesi *kelimesine anlattı.", 13: "Bu *kolaydı. | Şimdi, *ışıkları *söndürüyorum."}
def wn(i, k): w = KU[f"n{i}"]; return w[min(k, len(w) - 1)][1]

class CY(C):
    def __init__(s):
        s.sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, HH); s.c = cairo.Context(s.sf); s.gs = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW // 4, HH // 4); s.g = cairo.Context(s.gs); s.g.scale(.25, .25)
        for c in (s.c, s.g): c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
def mono(cv, s, x, y, size, col=SY, a=1., anchor=0, maxw=None, kalin=True):
    c = cv.c; c.select_font_face("FreeMono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if kalin else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size); g = c.text_extents(s)[4]
    if maxw and g > maxw: size *= maxw / g; c.set_font_size(size); g = maxw
    c.move_to(x - g * anchor, y + size * .3); c.set_source_rgba(*col, a); c.show_text(s); c.new_path(); return g

# ---------- yatay arka planlar ----------
def _isw(cx, cy, rx, ry, ic, dis):
    y, x = np.mgrid[0:HH // 8, 0:WW // 8].astype(np.float32); r = ((x * 8 - cx) / rx) ** 2 + ((y * 8 - cy) / ry) ** 2; g = dis + (ic - dis) * np.exp(-r)
    return cv2.resize(np.stack([g * 1.07, g, g * .97], -1), (WW, HH), interpolation=cv2.INTER_CUBIC)
def _cw(f, im, b=0):
    cv = CY(); f(cv); cv.sf.flush(); a = np.frombuffer(cv.sf.get_data(), np.uint8).reshape(HH, WW, 4).astype(np.float32)
    if b: a = cv2.GaussianBlur(a, (0, 0), b)
    return np.clip(im * (1 - a[..., 3:] / 255) + a[..., :3], 0, 255).astype(np.uint8)
def _perdew(cv):
    for x in range(-20, 1960, 120): line(cv, [(x, 0), (x + 14, 880)], 20, (0, 0, 0), .10)
    box(cv, 0, 870, WW, 300, 0, (.02, .02, .03), .82)
PERW = _cw(_perdew, _isw(960, 520, 1050, 560, 178, 18), 7); KOYW = _isw(960, 480, 1050, 560, 66, 10).astype(np.uint8); SIYW = np.full((HH, WW, 3), 5, np.uint8)
ODAW = _cw(lambda cv: [line(cv, [(x, 0), (x, 800)], 4, (0, 0, 0), .25) for x in range(0, 1920, 160)] + [line(cv, [(0, y), (1920, y)], 4, (0, 0, 0), .25) for y in range(40, 800, 120)], _isw(1080, 420, 700, 520, 74, 9), 2)
def _kapiw(cv):
    c = cv.c; c.new_path(); c.move_to(780, 130); c.line_to(1140, 130); c.line_to(1140, 830); c.line_to(1420, 1080); c.line_to(500, 1080); c.line_to(780, 830); c.close_path()
    g = cairo.LinearGradient(0, 130, 0, 1080); g.add_color_stop_rgba(0, .95, .96, 1, 1); g.add_color_stop_rgba(.75, .85, .87, .92, .9); g.add_color_stop_rgba(1, .5, .52, .6, .15); c.set_source(g); c.fill()
KAPW = _cw(_kapiw, _isw(960, 480, 620, 560, 62, 8), 6)
GRW = [cv2.resize(_r.integers(0, 10, (HH // 2, WW // 2), np.uint8), (WW, HH))[..., None].repeat(3, 2) for _r in [np.random.default_rng(q) for q in range(6)]]

# ---------- defter (sag panel) ----------
NOT = [(1, 1, "22:00  elektrik kesildi"), (1, 9, "Üç misafire AYNI mum"), (2, 6, "23:00  ev sahibi ölü")]
KISI = [(3, 0, "SELMA", "“Kitap okuyordum.”"), (4, 1, "KEREM", "“Mektup yazıyordum.”"), (5, 2, "DR. VEDAT", "“Odamdan çıkmadım.”")]
def defter(cv, i, t, d):
    """i: calan dikey sahne; yazilar sirayla belirir"""
    with tr(cv, 1462, 478, .012 + .004 * math.sin(t * .7)):
        box(cv, -402, -404, 820, 850, 14, (0, 0, 0), .45); box(cv, -412, -420, 820, 850, 14, (.83, .80, .71)); 
        for q in range(12): line(cv, [(-372, -262 + q * 56), (376, -262 + q * 56)], 2, (.45, .50, .62), .35)
        line(cv, [(-318, -410), (-318, 420)], 3, KIR, .45)
        for q in range(9): circ(cv, -376, -360 + q * 92, 13, (.12, .12, .15)); line(cv, [(-376, -360 + q * 92), (-424, -366 + q * 92)], 7, GRI)
        mono(cv, "VAKA 1", -290, -352, 56, KIR); mono(cv, "ÜÇ MUM", -40, -352, 56, SY); line(cv, [(-290, -314), (330, -318)], 5, SY, .8)
        y = -262
        for (s, k, m) in NOT:
            n = len(m) if i > s else (int(len(m) * pr(t, wt(s, k), .7)) if i == s else 0)
            if n: mono(cv, m[:n], -290, y, 40, SY)
            y += 56
        for (s, kim, ad, soz) in KISI:
            a = 1. if i > s else (back(pr(t, .1, .3)) if i == s else 0); yy = y + 72
            if a > 0:
                kt = kim == 2 and i >= 7
                with tr(cv, -226, yy, -.03, a): box(cv, -56, -62, 112, 124, 6, KAG, 1, SY, 3); c = cv.c; c.save(); c.rectangle(-48, -54, 96, 98); c.clip(); c.set_source_rgba(.5, .52, .58, 1); c.paint(); cv.g.save(); cv.g.rectangle(-48, -54, 96, 98); cv.g.clip(); kisi(cv, kim, 0, 268 - (30 if kim == 2 else 0), .5, t, tut=False); c.restore(); cv.g.restore()
                mono(cv, f"{'ABC'[kim]}  {ad}", -146, yy - 30, 46, KIR if kt else SY, cl(a)); n = len(soz) if i > s else int(len(soz) * pr(t, 1.2, 1.2)); mono(cv, soz[:n], -146, yy + 26, 35, (.25, .25, .32))
                if kt:
                    e = eo(pr(t, .5, .25)) if i == 7 else 1; c = cv.c; c.save(); c.translate(60, yy); c.scale(1, .42); c.new_path(); c.arc(0, 0, 330 * e, -.4, -.4 + 2 * math.pi * e); c.restore(); c.set_source_rgba(*KIR, .9); c.set_line_width(8); c.stroke()
            y += 146
_m = np.ones((1080, round(1080 * 1080 / 1240), 3), np.float32); _n = 110; _m[:, -_n:] *= np.linspace(1, 0, _n)[None, :, None] ** 1.0; MASKF = _m
def birles(cv, arka, sm, w, h):
    fg = np.frombuffer(cv.sf.get_data(), np.uint8).reshape(h, w, 4); gl = np.frombuffer(cv.gs.get_data(), np.uint8).reshape(h // 4, w // 4, 4)[..., :3]
    gl = cv2.add(cv2.GaussianBlur(gl, (0, 0), 5), cv2.GaussianBlur(gl, (0, 0), 20)); gl = cv2.resize(gl, (w, h), interpolation=cv2.INTER_LINEAR)
    out = cv2.convertScaleAbs(arka, alpha=1 + .9 * sm, beta=55 * sm) if sm > 0 else arka
    out = cv2.add(out, gl); ia = cv2.cvtColor(255 - fg[..., 3], cv2.COLOR_GRAY2BGR); out = cv2.add(cv2.multiply(out, ia, scale=1 / 255), fg[..., :3]); return cv2.addWeighted(out, 1, gl, .30, 0)
def gomulu(i, t, d):
    cv = C(); arka, sm = V1[i](cv, t, d, BAS[i] + t); cv.sf.flush(); cv.gs.flush()
    p = birles(cv, arka, sm, W, H)[100:1340]; w = MASKF.shape[1]; p = cv2.resize(p, (w, 1080), interpolation=cv2.INTER_AREA)
    out = KOYW.copy(); n = 110; out[:, :w - n] = p[:, :w - n]; q = np.linspace(1, 0, n, dtype=np.float32)[None, :, None]; out[:, w - n:w] = (p[:, w - n:w] * q + KOYW[:, w - n:w] * (1 - q)).astype(np.uint8)
    return out

# ---------- yatay sahneler ----------
def bas_(cv, s, x, y, t, z, size, col=KAG, isik=None, **k):
    with tr(cv, x, y, 0, back(pr(t, z, .28))): text(cv, s, 0, 0, size, col, isik=(0 if col == KAG else .6) if isik is None else isik, ol=15, **k)
def buyuk_golge(cv, x, y, s, t, bx=0):
    """on planda arkadan dedektif: sapka + yaka"""
    with tr(cv, x, y + 4 * math.sin(t * 1.3), 0, s):
        yol(cv, lambda c: (c.move_to(-250, 420), c.curve_to(-240, 130, -170, 70, -92, 46), c.line_to(92, 46), c.curve_to(170, 70, 240, 130, 250, 420), c.close_path()))
        yol(cv, lambda c: (c.move_to(-100, 70), c.line_to(-118, -40), c.line_to(-40, 36), c.line_to(40, 36), c.line_to(118, -40), c.line_to(100, 70), c.close_path()), (.07, .07, .09)); ell(cv, 0, -40, 74, 82)
        ell(cv, 0, -92, 168, 26); yol(cv, lambda c: (c.move_to(-88, -92), c.curve_to(-86, -176, -62, -222, -26, -212), c.curve_to(0, -202, 12, -212, 32, -214), c.curve_to(66, -216, 86, -170, 88, -92), c.close_path())); line(cv, [(-86, -108), (86, -108)], 14, (.35, .36, .42))
def lamba(cv, t, x=1080, g_=.10):
    a = g_ * math.sin(t * 1.7); c = cv.c
    with tr(cv, x, -20, a):
        for cc, al in ((c, .10), (cv.g, .14)): cc.new_path(); cc.move_to(-70, 190); cc.line_to(70, 190); cc.line_to(560, 1200); cc.line_to(-560, 1200); cc.close_path(); cc.set_source_rgba(1, .93, .78, al); cc.fill()
        line(cv, [(0, 0), (0, 130)], 7, SY); yol(cv, lambda c: (c.move_to(-26, 124), c.line_to(26, 124), c.line_to(96, 196), c.line_to(-96, 196), c.close_path()), (.10, .10, .13), 1, GRI, 4); circ(cv, 0, 200, 22, AMB, 1, 0, .9)
def masaw(cv, y=790):
    box(cv, -20, y, 1960, 30, 6, (.62, .61, .60)); box(cv, -20, y + 28, 1960, 400, 0, (.09, .09, .12))

KAD = [("k", 0), ("k", 1), ("k", 2), ("y", "aylin"), ("y", "tarik"), ("y", "nermin"), ("z", "kemal"), ("z", "suna"), ("z", "orhan"), ("?", 0), ("?", 1), ("?", 2)]
def bust(cv, tip, kim, t, bx=0, by=0):
    if tip == "k": 
        c = cv.c; c.save(); c.rectangle(-150, -260, 300, 395); c.clip(); kisi(cv, kim, 0, 440, 1., t, tut=False, bx=bx, by=by); c.restore()
    elif tip == "y": yuz(cv, kim, t, bx, by)
    elif tip == "z": yuz3(cv, kim, t, bx, by)
    else:
        ell(cv, 0, -62, 54, 62); yol(cv, lambda c: (c.move_to(-100, 135), c.curve_to(-100, 40, -60, 22, -24, 14), c.line_to(24, 14), c.curve_to(60, 22, 100, 40, 100, 135), c.close_path())); text(cv, "?", 0, -60, 84, KIR, isik=.6)
def n0(cv, t, d):
    a = wn(0, 2) - .05; k = wn(0, 7) - .05; 
    for j, (tip, kim) in enumerate(KAD):
        x = 135 + j * 150; z = back(pr(t, (.0 if t < a else 0) + j * .05, .3)); son = t > k
        with tr(cv, x, 770 + (1 - z) * 400, 0, .92): bust(cv, tip, kim, t, (960 - x) / 900 if t < k else 0, 0)
    box(cv, 0, 872, WW, 10, 0, SY)
    if t < a: bas_(cv, "4 SUÇ", 960, 270, t, 0, 250, KIR)
    elif t < k: bas_(cv, "12 ŞÜPHELİ", 960, 270, t, a, 230)
    else: bas_(cv, "KANIT EKRANDA", 960, 270, t, k, 200, AMB)
    return PERW, simsek(t, a) * .8 + simsek(t, 0) * .6
def n1(cv, t, d):
    k = eio(pr(t, 0, 1.2)); dedektif(cv, mix(960, 590, eio(pr(t, .8, .7))), mix(800, 960, k), mix(.72, 1.35, k), t, t * 11 if t < 1.5 else 0, bx=.8 if t > 1.5 else 0, sapka=float(wn(1, 2) + .1 < t < wn(1, 3) + .5))
    z = wn(1, 1) - .05
    if t > max(z, 1.4): bas_(cv, "DEDEKTİF", 1330, 360, t, max(z, 1.4), 150); bas_(cv, "GÖLGE", 1330, 560, t, max(z, 1.4) + .12, 210, AMB)
    u = wn(1, 6) - .05
    if t > u: bas_(cv, "TEK KURAL", 1330, 745, t, u, 110, KIR)
    return KAPW, 0
def n2(cv, t, d):
    g_ = wn(2, 2) - .05
    for q in (-1, 1): pass
    ac = eo(pr(t, g_, .3)); c = cv.c       # dev goz
    with tr(cv, 960, 600):
        h = 30 + 210 * ac
        yol(cv, lambda c: (c.move_to(-430, 0), c.curve_to(-200, -h * 1.5, 200, -h * 1.5, 430, 0), c.curve_to(200, h * 1.5, -200, h * 1.5, -430, 0), c.close_path()), (.93, .93, .95), 1, SY, 22)
        c.save(); c.new_path(); c.move_to(-430, 0); c.curve_to(-200, -h * 1.5, 200, -h * 1.5, 430, 0); c.curve_to(200, h * 1.5, -200, h * 1.5, -430, 0); c.clip()
        bx = 90 * math.sin(t * 2.2); circ(cv, bx, 0, 150, AMB, 1); circ(cv, bx, 0, 76, SY); circ(cv, bx + 44, -48, 26, KAG); [line(cv, [(bx + 88 * math.cos(q * .42), 88 * math.sin(q * .42)), (bx + 140 * math.cos(q * .42), 140 * math.sin(q * .42))], 4, (.6, .35, .05), .6) for q in range(15)]; c.restore()
    if t < g_:
        bas_(cv, "SÖYLENENE", 960, 215, t, 0, 190, GRI); e = eo(pr(t, wn(2, 1), .22))
        if e > 0: line(cv, [(400, 215), (400 + 1120 * e, 205)], 26, KIR, 1, .7)
    else: bas_(cv, "GÖRDÜĞÜNE İNAN", 960, 215, t, g_, 170, AMB)
    return KOYW, 0
def n3(cv, t, d):
    s = wn(3, 4) - .1
    for j, (ad, yl) in enumerate((("ÜÇ MUM", 1), ("5 SANİYE", 2), ("TÜNEL", 3), ("?", 5))):
        x = 270 + j * 460; z = back(pr(t, .05 + j * .12, .32)); son = j == 3; v = 1 + (.07 * math.sin(t * 6) + .05 if son and t > s else 0); k = 1. if not (t > s and not son) else .45
        with tr(cv, x, 560 + (1 - z) * 700, (-.03, .02, -.02, .025)[j], v):
            box(cv, -188, -236, 400, 520, 18, (0, 0, 0), .5); box(cv, -120, -302, 170, 80, 14, (.50, .47, .40), k); box(cv, -200, -250, 400, 520, 18, (.58, .54, .46) if not son else (.42, .10, .12), k, KIR if son and t > s else SY, 8, .8 if son and t > s else 0)
            mono(cv, f"VAKA {j + 1}", -35, -276, 32, SY, k, .5); text(cv, ad, 0, -60, 84 if not son else 240, SY if not son else KIR, k, maxw=350, isik=0 if not son else .6)
            for q in range(5): an = [(q * 66 - 132 + (26 if r_ % 2 == 0 else 11) * math.sin(r_ * math.pi / 5), 170 - (26 if r_ % 2 == 0 else 11) * math.cos(r_ * math.pi / 5)) for r_ in range(10)]; yol(cv, lambda c: ([c.line_to(*p) for p in an], c.close_path()), (KIR if son else SY) if q < yl else (.2, .2, .22), k if q < yl else .25 * k)
    bas_(cv, "ZORLUK ARTIYOR" if t < s else "BEN BİLE ZORLANDIM", 960, 130, t, 0 if t < s else s, 110, KAG if t < s else KIR)
    return KOYW, 0
def n4(cv, t, d):
    v = wn(4, 2) - .05; u = wn(4, 4) - .05
    for i, x in enumerate((1180, 1420, 1660)): mum(cv, x, 850, 130, t, 3.4, eo(pr(t, u + i * .16, .2)), tohum=i); 
    if t > v: bas_(cv, "VAKA 1", 560, 400, t, v, 150, GRI, 0)
    if t > u: bas_(cv, "ÜÇ MUM", 560, 590, t, u, 230, AMB)
    line(cv, [(120, 862), (1800, 862)], 8, GRI, .6)
    return KOYW, 0

IK = {6: "BORÇ", 7: "MİRAS", 8: "SIR"}
def pano(cv, t, ak, kz, d):
    """sebep panosu. ak: aktif kisi (None/0/1/2), kz: aktiflesme ani"""
    xs = (330, 960, 1590)
    for j in range(3):
        z = back(pr(t, .1 + j * .16, .3)) if ak is None else 1; on = ak == j; don_ = ak is not None and j < ak
        if z <= 0: continue
        line(cv, [(960, 120), (xs[j], 250)], 6, KIR, cl(z) * .9, .3)
        with tr(cv, xs[j], 520, (-.03, .01, .03)[j], z * (.97 if on else .9)):
            box(cv, -196, -270, 420, 660, 8, (0, 0, 0), .5); box(cv, -210, -285, 420, 660, 8, KAG if on or ak is None else (.55, .54, .50)); c = cv.c; vy = -105 if j == 2 else 0
            c.save(); cv.g.save(); [q.rectangle(-185, -260, 370, 380) for q in (c, cv.g)]; c.clip(); cv.g.clip(); c.set_source_rgba(.50, .52, .58, 1); c.paint(); kisi(cv, j, 0, 890 + vy, 1.75, t, tut=False, kas=-.3 if on else 0, bx=.4 * math.sin(t * 2 + j)); c.restore(); cv.g.restore()
            if ak is not None and not on and not don_: box(cv, -185, -260, 370, 380, 0, (0, 0, 0), .45)
            mono(cv, AD[j], 0, 160, 54, SY, 1, .5, 380); circ(cv, 0, -272, 17, KIR)
            e = eo(pr(t, kz, .22)) if on else float(don_)
            if e > 0:
                with tr(cv, 0, 290, -.05, 1.5 - .5 * e): box(cv, -165, -56, 330, 112, 10, (0, 0, 0), 0, KIR, 10); c = cv.c; rr(c, -165, -56, 330, 112, 10); c.set_source_rgba(*KIR, cl(e)); c.set_line_width(10); c.stroke(); text(cv, IK[6 + j], 0, 0, 84, KIR, cl(e), maxw=290)
    circ(cv, 960, 118, 16, KIR); 
    if ak is not None:   # simge animasyonu
        x = xs[ak] + (318 if ak < 2 else -318); e = back(pr(t, kz - .1, .3))
        with tr(cv, x, 560, 0, .86 * e):
            if ak == 0:
                for q in range(7): h = eo(pr(t, kz + q * .08, .2)); ell(cv, 0, 120 - q * 30 * h, 74, 20, SY); ell(cv, 0, 114 - q * 30 * h, 68, 17, AMB if q == 6 else (.75, .58, .25)); 
            elif ak == 1:
                r_ = eo(pr(t, kz + .15, .3)) * 34
                for s_ in (-1, 1):
                    with tr(cv, s_ * r_, 0, s_ * r_ * .004): yol(cv, lambda c: (c.move_to(0, -140), c.line_to(s_ * 105, -140), c.line_to(s_ * 105, 140), c.line_to(0, 140), c.line_to(14, 90), c.line_to(-12, 40), c.line_to(12, -20), c.line_to(-12, -80), c.close_path()), KAG); [line(cv, [(s_ * 24, q), (s_ * 88, q)], 6, GRI) for q in (-96, -56, -16, 24, 64)]
            else:
                box(cv, -120, -80, 240, 165, 10, KAG, 1, SY, 6); line(cv, [(-116, -74), (0, 20), (116, -74)], 6, SY); circ(cv, 0, 22, 34, KIR, 1, 0, .6); text(cv, "?", 0, 22, 46, KAG)
def n5(cv, t, d):
    pano(cv, t, None, 0, d)
    return ODAW, 0
def npn(n, j, k):
    def f(cv, t, d): pano(cv, t, j, wn(n, k) - .05, d); return ODAW, 0
    return f
def sorgu(cv, t, kim, sol, sag, **k):
    lamba(cv, t); kisi(cv, kim, 1120, 1300, 1.62, t, tut=False, sol=sol, sag=sag, **k); masaw(cv)
def el(cv, x, y, leke, s=1.35):
    """kagit ustunde acik el: parmaklar asagi bakar, murekkep parmak uclarinda"""
    f = -1 if x < 1120 else 1
    with tr(cv, x, y + 14, 0, s):
        yol(cv, lambda c: (c.move_to(-92, 4), c.line_to(92, 4), c.line_to(112, 98), c.line_to(-112, 98), c.close_path()), (.80, .78, .72), 1, SY, 4)
        line(cv, [(-f * 22, 16), (-f * 52, 38)], 17, TEN)
        for q, (dx, uz) in enumerate(((-24, 66), (-7, 76), (11, 74), (28, 60))):
            p1, p2 = (f * dx, 18), (f * dx * 1.35, uz); line(cv, [p1, p2], 17, SY); 
        for q, (dx, uz) in enumerate(((-24, 66), (-7, 76), (11, 74), (28, 60))):
            p1, p2 = (f * dx, 18), (f * dx * 1.35, uz); line(cv, [p1, p2], 13, TEN)
            if leke and q < 3: line(cv, [(mix(p1[0], p2[0], .72), mix(p1[1], p2[1], .72)), p2], 13, (.07, .07, .16))
        ell(cv, 0, 12, 40, 24, TEN)
        if leke: ell(cv, f * -8, 14, 10, 6, (.07, .07, .16), .85); circ(cv, f * 62, 62, 7, (.07, .07, .16), .8); circ(cv, f * 74, 76, 4, (.07, .07, .16), .8)
def n9(cv, t, d):
    z = wn(9, 2) - .1; s = wn(9, 5) - .05; yk = eo(pr(t, z, .35))
    sorgu(cv, t, 1, (-104, -318), (104, -318), kas=-.7, goz=1.15, bx=math.sin(t * 3) * .7, by=.3)
    el(cv, 930, 806, True); el(cv, 1310, 806, True); buyuk_golge(cv, 300, 800, 1.25, t)
    if yk > 0:
        for x in (930, 1310): circ(cv, x, 878, 128 * yk + 4 * math.sin(t * 8), AMB, 1, 10, .8)
        bas_(cv, "LEKE?", 1640, 560, t, z, 130, AMB)
    if t > s: bas_(cv, "ŞÜPHELİ", 440, 220, t, s, 150, KIR)
    return ODAW, 0
def n10(cv, t, d):
    q = wn(10, 5) - .05; m = wn(10, 8) - .1
    if t < q:
        sorgu(cv, t, 1, (-104, -318), (104, -318), kas=-.5, goz=1.1, by=.6); el(cv, 930, 806, True); el(cv, 1310, 806, True); buyuk_golge(cv, 300, 800, 1.25, t); bas_(cv, "BU LEKE NE?", 460, 220, t, .1, 120); return ODAW, 0
    u = t - q     # mektup + kalem
    with tr(cv, 900, 560, -.05, back(pr(u, 0, .3))):
        box(cv, -410, -380, 850, 800, 10, (0, 0, 0), .5); box(cv, -430, -400, 850, 800, 10, KAG)
        sat = ["Sevgili anneciğim,", "", "Bu gece burada elektrik", "kesildi. Sana bu satırları", "mum ışığında yazıyorum.", "Herkes odasına çekildi..."]; n = int(sum(map(len, sat)) * pr(u, .2, d - q - .5)); kx, ky = -370, -300
        for r_, st in enumerate(sat):
            p = st[:max(0, n)]; n -= len(st); g_ = mono(cv, p, -370, -300 + r_ * 92, 45, (.12, .12, .25)) if p else 0
            if p: kx, ky = -370 + g_, -300 + r_ * 92
        with tr(cv, kx + 8, ky + 8, .5 + .06 * math.sin(t * 30)): yol(cv, lambda c: (c.move_to(0, 0), c.line_to(16, -40), c.curve_to(90, -160, 120, -300, 90, -380), c.curve_to(20, -320, -16, -160, 2, -40), c.close_path()), (.86, .87, .9), 1, SY, 5); line(cv, [(0, 0), (60, -250)], 5, SY)
    with tr(cv, 1600, 820): box(cv, -80, -110, 160, 150, 22, (.07, .07, .11), 1, GRI, 6); box(cv, -46, -146, 92, 42, 10, (.07, .07, .11), 1, GRI, 6)
    bas_(cv, "MÜREKKEP", 1600, 420, t, q, 96)
    if t > m: damga(cv, 1600, 590, t, m, "TEMİZ")
    return KOYW, 0
def damga(cv, x, y, t, z, s, col=(.45, .92, .60)):
    e = eo(pr(t, z, .18))
    with tr(cv, x, y, -.10, 1.6 - .6 * e): c = cv.c; rr(c, -200, -70, 400, 140, 14); c.set_source_rgba(*col, cl(e * 2)); c.set_line_width(12); c.stroke(); text(cv, s, 0, 0, 96, col, cl(e * 2), isik=.3, maxw=350)
def n11(cv, t, d):
    k = wn(11, 6) - .1; sorgu(cv, t, 0, (-70, -322), (70, -322), kas=.4, bx=-.5, by=.2 if t % 2 < 1 else -.2)
    with tr(cv, 1120, 792):     # acik kitap, sayfa cevrilir
        yol(cv, lambda c: (c.move_to(0, 6), c.curve_to(-60, -34, -170, -34, -230, -10), c.line_to(-230, 22), c.curve_to(-170, 0, -60, 0, 0, 34), c.curve_to(60, 0, 170, 0, 230, 22), c.line_to(230, -10), c.curve_to(170, -34, 60, -34, 0, 6), c.close_path()), KAG, 1, SY, 5)
        f = (t * .9) % 1; x = 220 * math.cos(math.pi * f); h_ = -120 * math.sin(math.pi * f); yol(cv, lambda c: (c.move_to(0, 4), c.curve_to(x * .4, h_ - 20, x * .8, h_ - 16, x, h_ - 8), c.line_to(x, h_ + 14), c.curve_to(x * .7, h_ + 6, x * .4, h_ + 14, 0, 30), c.close_path()), (.82, .80, .74), 1, SY, 4)
    buyuk_golge(cv, 300, 800, 1.25, t)
    with tr(cv, 1570, 300, .03, back(pr(t, .7, .3))):
        yol(cv, lambda c: (c.move_to(-150, 80), c.line_to(-270, 200), c.line_to(-60, 110), c.close_path()), KAG); box(cv, -270, -140, 560, 260, 50, KAG); [line(cv, [(-210, -70 + q * 52), (-210 + (440 if q < 2 else 260) * pr(t, 1. + q * .5, .5), -70 + q * 52)], 14, GRI) for q in range(3) if t > 1. + q * .5]
    if t > k: damga(cv, 1570, 560, t, k, "TEMİZ")
    return ODAW, 0
def n13(cv, t, d):
    s = wn(13, 2) - .1; f = wn(13, 4) + .12
    dedektif(cv, 700, 960, 1.45, t, 0, bx=.8, sapka=0)
    line(cv, [(1150, 0), (1150, 420)], 6, GRI); circ(cv, 1150, 440, 22, KAG); cek = 40 * eio(pr(t, f - .2, .15)); line(cv, [(1150, 420), (1150, 440 + cek)], 6, GRI)
    with tr(cv, 1150, 455 + cek): circ(cv, 0, 0, 20, KAG)
    if t < s: bas_(cv, "BU KOLAYDI", 1400, 240, t, 0, 130)
    if t > f:
        cv.c.set_source_rgba(0, 0, 0, 1); cv.c.paint(); gozler(cv, 700, 960 - 508 * 1.45, 30, t, .0, 0, .62, .6, r=20, acik=False); bas_(cv, "VAKA 2", 1260, 470, t, f + .35, 130, GRI, 0); bas_(cv, "5 SANİYE KARANLIK", 1260, 620, t, f + .5, 120, AMB, maxw=1100); return SIYW, 0
    return PERW, 0
NS = {0: n0, 1: n1, 2: n2, 3: n3, 4: n4, 5: n5, 6: npn(6, 0, 5), 7: npn(7, 1, 1), 8: npn(8, 2, 7), 9: n9, 10: n10, 11: n11, 13: n13}

def altyaziw(cv, alt, kel, t):
    n = 0; gr = []
    for p in alt.split("|"): ws = p.split(); gr.append((n, ws)); n += len(ws)
    assert n == len(kel), (alt, n, len(kel)); ak = 0
    for j, (b, ws) in enumerate(gr):
        if t >= kel[b][1] - .06: ak = j
    b, ws = gr[ak]; size = 58; sp = size * .27; gs = [tw(cv, w.lstrip("*"), size) for w in ws]; g = sum(gs) + sp * (len(ws) - 1); x = -g / 2
    with tr(cv, 960, 1026, 0, .9 + .1 * back(pr(t, kel[b][1] - .06, .2))):
        for k, w in enumerate(ws): text(cv, w.lstrip("*"), x, 0, size, AMB if w[0] == "*" else KAG, 1 if t >= kel[b + k][1] - .04 else .42, anchor=0, ol=15); x += gs[k] + sp
def kare(t):
    s = max((q for q in SEG if q["bas"] <= t + 1e-6), key=lambda q: q["bas"]); lt = t - s["bas"]; i = s["i"]; cv = CY()
    if s["tur"] == "e":
        arka = gomulu(i, lt, s["sure"]); sm = 0; defter(cv, i, lt, s["sure"])
        if not (i == 6 and lt > KEL[6][-1][2] + .4): altyaziw(cv, ALT1[i], KEL[i], lt)
    else:
        arka, sm = NS[i](cv, lt, s["sure"])
        altyaziw(cv, ALTN[i], KU[f"n{i}"], lt)
    cv.c.set_source_rgb(*AMB); cv.c.rectangle(0, HH - 8, WW * t / TOP, 8); cv.c.fill(); cv.sf.flush(); cv.gs.flush()
    return cv2.add(birles(cv, arka, sm, WW, HH), GRW[int(t * 15) % 6])
def parca(j):
    s = SEG[j]; a, b = round(s["bas"] * FPS), round((s["bas"] + s["sure"]) * FPS); ad = f"out/p{j}.mp4"; g = f"out/p{j}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{WW}x{HH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "23", "-preset", "veryfast", "-threads", "2",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-pix_fmt", "yuv420p", g], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(kare(n / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.rename(g, ad)
if __name__ == "__main__":
    if sys.argv[1] == "kare":
        for a in sys.argv[2:]: j, f = a.split(":"); s = SEG[int(j)]; cv2.imwrite(f"out/k_{int(j):02d}_{f}.jpg", kare(s["bas"] + s["sure"] * float(f)), [1, 90])
    else:
        from multiprocessing import Pool
        S = [int(x) for x in sys.argv[2:]] or list(range(len(SEG)))
        with Pool(2) as h: h.map(parca, S, chunksize=1)
        open("out/l.txt", "w").writelines(f"file 'p{j}.mp4'\n" for j in range(len(SEG))); subprocess.run("ffmpeg -v error -y -f concat -i out/l.txt -c copy out/v.mp4", shell=True, check=True)
