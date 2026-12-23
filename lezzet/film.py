# Lezzet Savaşı videoları (dikey 1080x1920, 30 fps).  python lezzet/film.py lansman|secim|ceyrek|yari|final <no> [kare sn sn ...]   SESSIZ_TEST=1: sessiz deneme
import json, math, os, subprocess, sys
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURA); sys.path[:0] = [BURA, os.path.join(KOK, "yeni_format"), KOK]
import cairocffi as cairo, numpy as np
import sezon, yemek, dovus
from sezon import IL, CEYREK
W, H = 1080, 1920; F, F2 = "Inter Display Black", "Inter Display ExtraBold"; BEY, ALT, KIR, SY, YES = (1, 1, 1), (1., .80, .22), (1., .27, .27), (.09, .035, .07), (.35, .86, .42); OUT = f"{BURA}/out"; SESSIZ = bool(os.environ.get("SESSIZ_TEST"))
AX, AY = 540, 925      # saha merkezi
DAN = dict(adana="Adana'dan", urfa="Urfa'dan", antep="Antep'ten", hatay="Hatay'dan", bursa="Bursa'dan", kayseri="Kayseri'den", trabzon="Trabzon'dan", rize="Rize'den")
YA = dict(adana="Adana'ya", urfa="Urfa'ya", antep="Antep'e", hatay="Hatay'a", bursa="Bursa'ya", kayseri="Kayseri'ye", trabzon="Trabzon'a", rize="Rize'ye")
TUR = {"ceyrek": "ÇEYREK FİNAL", "yari": "YARI FİNAL", "final": "BÜYÜK FİNAL"}
AY_ = {"12": "Aralık", "01": "Ocak"}
def tarih(tur, no): g = sezon.GUN[(tur, no)]; return f"{int(g[8:])} {AY_[g[5:7]]}"
def sayi(n):
    b = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]; o = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]
    if n == 0: return "sıfır"
    if n > 999: return str(n)
    y, k = divmod(n, 100); return " ".join(x for x in (("" if y < 2 else b[y]) + (" yüz" if y else ""), o[k // 10], b[k % 10]) if x.strip()).strip()
def cl(x, a=0., b=1.): return a if x < a else b if x > b else x
def eo(x): return 1 - (1 - cl(x)) ** 3
def back(x): x = cl(x); return 1 + 2.9 * (x - 1) ** 3 + 1.9 * (x - 1) ** 2


class Sahne:
    """çizim yardımcıları"""
    def __init__(s): s.tb = {}; s.c = cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, 8, 8)); s.zem = s.zemin()
    def zemin(s):
        sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(sf); g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, .44, .07, .13); g.add_color_stop_rgb(.5, .27, .045, .12); g.add_color_stop_rgb(1, .13, .03, .09); c.set_source(g); c.paint(); c.set_source_rgba(1, .85, .6, .035)
        for i in range(-H, W, 90): c.move_to(i, 0); c.line_to(i + 45, 0); c.line_to(i + 45 + H, H); c.line_to(i + H, H); c.close_path(); c.fill()
        return sf
    def tw(s, m, b, f=F): s.c.select_font_face(f); s.c.set_font_size(b); return s.c.text_extents(m)[4]
    def yaz(s, m, x, y, b, r=BEY, a=1., an=.5, ol=0, f=F, mx=None):
        if a <= 0 or b < 3: return
        g = s.tw(m, b, f)
        if mx and g > mx: b *= mx / g; g = mx
        c = s.c; c.set_font_size(b); X, Y = x - g * an, y + b * .36
        if ol: c.move_to(X, Y); c.text_path(m); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(ol); c.set_source_rgba(*SY, a); c.stroke()
        c.move_to(X, Y); c.set_source_rgba(*r, a); c.show_text(m); c.new_path()
    def kut(s, x, y, w, h, r, col, a=1., ke=None, kw=4):
        if w <= 2 or h <= 2 or a <= 0: return
        c = s.c; r = min(r, w / 2, h / 2); c.new_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2); c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path(); c.set_source_rgba(*col, a)
        if ke: c.fill_preserve(); c.set_source_rgba(*ke, a); c.set_line_width(kw); c.stroke()
        else: c.fill()
    def rk(s, il): return tuple(v / 255 for v in IL[il][3])
    def tabak(s, il, j, x, y, r, yuz=0, a=1., d=0.):
        k = (il, j, yuz)
        if k not in s.tb: s.tb[k] = yemek.tabak(IL[il][4][j][0], IL[il][3], 480, yuz)
        if r < 2: return
        c = s.c; q = r / (480 * .45); c.save(); c.translate(x, y); c.rotate(d); c.scale(q, q); c.set_source_surface(s.tb[k], -240, -240); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()
    def catal(s, x, y, a, L, k=1., par=0):
        c = s.c; c.save(); c.translate(x, y); c.rotate(a); c.scale(L / 118 * k, k); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        def yol(): c.new_path(); c.move_to(-30, 0); c.line_to(62, 0); c.move_to(62, 0); c.curve_to(72, 0, 66, -19, 82, -19); c.line_to(116, -19); c.move_to(62, 0); c.curve_to(72, 0, 66, 19, 82, 19); c.line_to(116, 19); c.move_to(66, 0); c.line_to(118, 0)
        if par: yol(); c.set_line_width(34); c.set_source_rgba(1, .35, .1, .55); c.stroke()
        yol(); c.set_line_width(19); c.set_source_rgb(.14, .08, .12); c.stroke(); yol(); c.set_line_width(10); c.set_source_rgb(*((1, .55, .25) if par else (.90, .92, .96))); c.stroke(); c.restore()
    def tac(s, x, y, b):
        if b < 2: return
        c = s.c; c.save(); c.translate(x, y); c.scale(b / 40, b / 40); c.move_to(-26, 14)
        for X, Y in ((-30, -14), (-13, 0), (0, -22), (13, 0), (30, -14), (26, 14)): c.line_to(X, Y)
        c.close_path(); c.set_source_rgb(*ALT); c.fill_preserve(); c.set_source_rgb(.3, .18, 0); c.set_line_width(4); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke(); c.restore()
    def esya(s, tip, x, y, k):
        if k < .05: return
        c = s.c; c.save(); c.translate(x, y); c.scale(k, k); s.kut(-46, -46, 92, 92, 46, (1, .95, .85), 1, ALT, 6); c.set_line_cap(cairo.LINE_CAP_ROUND)
        if tip == "biber": c.move_to(-20, -14); c.curve_to(-26, 18, 0, 34, 30, 26); c.curve_to(12, 18, 12, 0, 10, -16); c.close_path(); c.set_source_rgb(.88, .10, .10); c.fill(); c.move_to(-4, -16); c.curve_to(-4, -26, 2, -30, 8, -32); c.set_line_width(8); c.set_source_rgb(.2, .6, .2); c.stroke()
        else: c.move_to(-20, -24); c.line_to(20, -24); c.line_to(14, 28); c.line_to(-14, 28); c.close_path(); c.set_source_rgb(.62, .80, .95); c.fill_preserve(); c.set_source_rgb(.3, .5, .7); c.set_line_width(4); c.stroke(); c.save(); c.scale(1, .3); c.arc(0, -80, 20, 0, 7); c.restore(); c.set_source_rgb(1, 1, 1); c.fill()
        c.restore()
    def konfeti(s, u):
        rg = np.random.default_rng(4); R = [(1, .8, .2), (1, .3, .3), (.3, .85, .45), (.3, .65, 1), (1, 1, 1)]
        for q in range(110): X, Y, v, w = rg.uniform(0, W), rg.uniform(-1300, 0), rg.uniform(260, 560), rg.uniform(14, 26); Y = (Y + v * u) % 2000 - 40; s.c.save(); s.c.translate(X + 30 * math.sin(u * 2 + q), Y); s.c.rotate(u * 3 + q); s.c.rectangle(-w / 2, -w / 4, w, w / 2); s.c.set_source_rgb(*R[q % 5]); s.c.fill(); s.c.restore()
    def ust(s, alt_, u=9):
        s.yaz("LEZZET SAVAŞI", 540, 190, 98 * back(u / .4), ALT, ol=16)
        if alt_: g = s.tw(alt_, 42) + 56; s.kut(540 - g / 2, 258, g, 66, 33, (.80, .10, .16)); s.yaz(alt_, 540, 291, 42)
    def balon(s, m, x, y, b, u, r=BEY):
        k = back(u / .3); g = (s.tw(m, b) + 70) * k; hh = (b * 1.9) * k; s.kut(x - g / 2, y - hh / 2, g, hh, 34, r); c = s.c; c.move_to(x - 40 * k, y + hh / 2 - 3); c.line_to(x - 62 * k, y + hh / 2 + 38 * k); c.line_to(x + 4 * k, y + hh / 2 - 3); c.close_path(); c.set_source_rgb(*r); c.fill(); s.yaz(m, x, y, b * k, SY)
    def vs(s, x, y, b): s.kut(x - b * .85, y - b * .85, b * 1.7, b * 1.7, b, (.80, .10, .16), 1, BEY, 7); s.yaz("VS", x, y, b)


class Film:
    """sahneler: [(ad, [cümleler], en az süre, kuyruk)]; zamanlar gerçek ses süresinden çıkar"""
    def __init__(s, tur, no, durum):
        s.tur, s.no, s.durum = tur, no, durum; s.D = None; K = lambda j: IL[j][1]
        if tur == "lansman":
            s.s = [("kanca", ["Sekiz şehir, tek sofra! Hangi şehrin yemeği şampiyon olacak?"], 4, .2),
                   ("eslesme", ["Adana, Urfa'ya karşı!", "Antep, Hatay'a karşı!", "Bursa, Kayseri'ye karşı!", "Trabzon, Rize'ye karşı!"], 5, .3),
                   ("sec", ["Her ilden üç tescilli yemek var. Hangisi yarışsın, sen seçeceksin!"], 5, .2),
                   ("oy", ["Kural basit: herkesin bir oyu var. Her oy, ilinin yemeğine bir can ekler. En çok yirmi can!"], 6, .2),
                   ("esit", ["Hız ve güç herkeste aynı. Oylar eşit çıkarsa kura çekilir."], 4, .2),
                   ("birkez", ["Her maç yalnızca bir kez oynanır. Sonuç ne çıkarsa o!"], 3.5, .2),
                   ("takvim", ["Seçimler yirmi dört Aralık'ta başlıyor. Büyük final, üç Ocak Pazar günü!"], 5, .2),
                   ("cagri", ["Şehrin listede yoksa ilini yoruma yaz! Abone ol, sofrada yerini al!"], 5, .8)]
        elif tur == "secim":
            a, b = s.il = CEYREK[no]; n = ["Bir", "İki", "Üç", "Dört", "Beş", "Altı"]; L = lambda i, z: [f"{K(i)} için:"[:-1] + " adaylar!"] + [f"{n[z + j]}: {IL[i][4][j][2]}!" for j in range(3)]
            s.s = [("vs", [f"{K(a)} mı, {K(b)} mı? Yarışacak yemeği sen seç!".replace("Antep mı", "Antep mi").replace("Kayseri mı", "Kayseri mi").replace("Rize mı", "Rize mi")], 3.5, .1), ("il0", L(a, 0), 5, .2), ("il1", L(b, 3), 5, .2),
                   ("numara", ["Numarasını yoruma yaz! Her oy, ilinin yemeğine bir can ekler."], 4.5, .2), ("son", [f"Maç {sayi(28 + no)} Aralık'ta! Abone ol, şehrini yalnız bırakma!"], 4, .8)]
        else:
            m = s.m = durum["mac"][f"{tur}{no}"]; a, b = s.il = m["il"]; s.y = [durum["secilen"][i] for i in s.il]; s.D = dovus.Dovus([sezon.CAN + min(sezon.EN_COK, x) for x in m["oy"]], m["tohum"]); w = s.D.kazanan; ad = [IL[i][4][s.y[q]][2] for q, i in enumerate(s.il)]; kz = s.il[w]
            top = sum(m["oy"]); oy = "Bu maça hiç oy gelmedi. İki yemek de yüz canla başlıyor!" if not top else f"Oylar sayıldı! {YA[a]} {sayi(m['oy'][0])} oy, {YA[b]} {sayi(m['oy'][1])} oy!"
            son = {"ceyrek": f"{K(kz)} yarı finalde!", "yari": f"{K(kz)} büyük finalde!", "final": f"Lezzet Savaşı'nın şampiyonu {K(kz)}!"}[tur]
            s.s = [("vs", [{"ceyrek": "Çeyrek final!", "yari": "Yarı final!", "final": "Büyük final!"}[tur] + f" {DAN[a]} {ad[0]}! {DAN[b]} {ad[1]}!"], 4, .1), ("oylar", [oy], 3.5, .3), ("mac", s.mac_soz(ad), 0, 0), ("kazanan", [son, "İkinci sezonda hangi iller yarışsın? Yoruma yaz!" if tur == "final" else f"Ona can vermek için yoruma {K(kz)} yaz!"], 5.5, 1.)]
    def mac_soz(s, ad):
        """maç içi yorum: gerçek olaylara bağlı [(sn, metin)]"""
        D = s.D; K = [IL[i][1] for i in s.il]; L = [(.1, "Başladı!")]; i80 = False; r = int(s.m["tohum"]); v = 0
        for t, tip, x in D.olay:
            if tip == "vur":
                v += 1
                if v == 1: L.append((t + .1, f"İlk çatal {K[1 - x[0]]} tarafından!"))
            elif tip == "biber": L.append((t, f"{K[x[0]]} acı biberi kaptı! Üç vuruş iki kat!"))
            elif tip == "ayran": L.append((t, f"{K[x[0]]} ayranı içti, canı tazelendi!"))
            elif tip == "iki": L.append((t, "Son bölüm! Artık her vuruş iki kat!"))
            elif tip == "altin": L.append((t, "İnanılmaz! Canlar eşit, tek vuruş her şeyi bitirir!"))
        for n, (p0, p1, _, _, c0, c1, *_r) in enumerate(D.K):
            z = min(c0, c1)
            if z < 25 and n / 30 < D.sure - 3: j = 0 if c0 < c1 else 1; L.append((n / 30, f"{K[j]} çok zor durumda!" if abs(c0 - c1) > 12 else "Kıran kırana! İkisi de sallanıyor!")); break
        return sorted(L)
    def kur(s, sure):
        """sure(metin) → sn. Zaman çizelgesi: s.T = [(ad, baş, son)], s.L = [(baş, son, metin)]"""
        t = 0.; s.T = []; s.L = []
        for ad, C, az, ku in s.s:
            b = t
            if ad == "mac":
                son = b
                for q, m in C:
                    x = max(b + q, son + .1)
                    if x - b - q > 1.6 or x + sure(m) > b + s.D.sure + .9: continue
                    son = x + sure(m); s.L.append((x, son, m))
                t = max(b + s.D.sure + 1.0, son + .1)
            else:
                x = b + (.25 if b == 0 else .15)
                for m in C: s.L.append((x, x + sure(m), m)); x += sure(m) + (.14 if len(C) > 2 else .2)
                t = max(b + az, x + ku)
            s.T.append((ad, b, t))
        s.sure = t; return s
    def bas(s, n): return next(a for ad, a, b in s.T if ad == n)
    def soz(s, sn, j):
        """sahnedeki j. sözün başlangıcı"""
        a, b = next((a, b) for ad, a, b in s.T if ad == sn); return [x for x, _, _ in s.L if a <= x < b][j]


class Cizer(Sahne):
    def __init__(s, V): super().__init__(); s.V = V
    def kare(s, t):
        sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); s.c = cairo.Context(sf); s.c.set_source_surface(s.zem, 0, 0); s.c.paint(); V = s.V; ad, a, b = next((x for x in V.T if x[1] <= t < x[2]), V.T[-1]); getattr(s, "s_" + ad)(t - a, t)
        for x, y, m in V.L:
            if x <= t < y + .12 and ad not in ("kanca",): s.altyazi(m)
        u = t - a
        if a > 0 and u < .14 and ad != "mac": s.c.set_source_rgba(1, .9, .7, .5 * (1 - u / .14)); s.c.paint()
        sf.flush(); return sf
    def altyazi(s, m):
        w = m.split(); L = [m] if s.tw(m, 46, F2) < 900 else None
        if not L: k = min(range(1, len(w)), key=lambda i: abs(s.tw(" ".join(w[:i]), 46, F2) - s.tw(" ".join(w[i:]), 46, F2))); L = [" ".join(w[:k]), " ".join(w[k:])]
        g = min(960, max(s.tw(x, 46, F2) for x in L)) + 56; hh = 28 + 60 * len(L); s.kut(540 - g / 2, 1500 - hh / 2, g, hh, 24, SY, .90); [s.yaz(x, 540, 1500 - hh / 2 + 44 + 60 * j, 46, BEY, f=F2, mx=940) for j, x in enumerate(L)]
    # ---- lansman ----
    def s_kanca(s, u, t):
        for n, i in enumerate(IL):
            k = back((u + .1 - .08 * n) / .35); s.tabak(i, 0, 165 + 250 * (n % 4), (590 if n < 4 else 1400) + 14 * math.sin(u * 4 + n * 1.3), 118 * k, 0, 1, .08 * math.sin(u * 5 + n))
        s.kut(120, 830, 840, 330, 40, SY, .93, ALT, 8); s.yaz("LEZZET SAVAŞI", 540, 925, 104 * back((u + .35) / .5), ALT, mx=780); s.yaz("BAŞLIYOR!", 540, 1050, 122 * back((u - .1) / .4), BEY); s.yaz("8 ŞEHİR · 1 ŞAMPİYON YEMEK", 540, 300, 62, BEY, ol=12, mx=960)
    def s_eslesme(s, u, t):
        s.ust("ÇEYREK FİNAL EŞLEŞMELERİ")
        for n, (a, b) in enumerate(CEYREK):
            q = t - s.V.soz("eslesme", n) + .12; y = 470 + 235 * n
            if q < 0: continue
            d = 700 * (1 - eo(q / .28))
            for i, x, z in ((a, 175 - d, 0), (b, 905 + d, 1)): r = s.rk(i); s.kut(60 - d if not z else 555 + d, y - 92, 465, 184, 40, tuple(v * .55 for v in r), .95, r, 6); s.tabak(i, 0, x, y, 82); s.yaz(IL[i][0], 375 - d if not z else 705 + d, y, 66, BEY, ol=8, mx=230)
            s.vs(540, y, 44 * back((q - .2) / .25))
    def aday(s, il, z, u, y0, r, ad=True, t0=lambda j: 0., b=58):
        for j in range(3):
            q = u - t0(j)
            if q < 0: continue
            k = back(q / .32); x = 195 + 345 * j; s.tabak(il, j, x, y0, r * k, 2 if q < 1 else 0, 1, .05 * math.sin(q * 6)); s.kut(x - r * 1.0 - 8, y0 - r * 1.02 - 8, 92 * k, 92 * k, 46, ALT, 1, SY, 7); s.yaz(str(z + j + 1), x - r - 8 + 46 * k, y0 - r * 1.02 - 8 + 46 * k, 66 * k, SY)
            if ad: s.isim(IL[il][4][j][1], x, y0 + r + 48, b * .8, 305)
    def isim(s, m, x, y, b, mx):
        w = m.split()
        if s.tw(m, b) > mx and len(w) > 1:
            k = min(range(1, len(w)), key=lambda i: max(s.tw(" ".join(w[:i]), b), s.tw(" ".join(w[i:]), b))); s.yaz(" ".join(w[:k]), x, y, b, BEY, ol=9, mx=mx); s.yaz(" ".join(w[k:]), x, y + b * 1.08, b, BEY, ol=9, mx=mx)
        else: s.yaz(m, x, y, b, BEY, ol=9, mx=mx)
    def s_sec(s, u, t):
        s.ust("1. KURAL: YEMEĞİ SEN SEÇ"); s.kut(50, 420, 980, 540, 44, tuple(v * .45 for v in s.rk("adana")), .92, s.rk("adana"), 7); s.yaz("ADANA'NIN ADAYLARI", 540, 480, 58, BEY, mx=900); s.aday("adana", 0, u - .5, 700, 128, t0=lambda j: .35 * j)
        if u > 2.2: s.balon("2", 330, 1090, 90, u - 2.2)
        if u > 2.7: s.balon("Bici bici!", 700, 1140, 62, u - 2.7, ALT)
        if u > 3.3: s.yaz("Numarayı ya da yemeğin adını yaz", 540, 1330, 48, BEY, eo((u - 3.3) / .3), ol=9, mx=960)
    def canbar(s, x, y, w, h, c, enf, r, a=1.):
        s.kut(x, y, w, h, h / 2, SY, .95 * a, BEY, 4); s.kut(x + 6, y + 6, max(0, (w - 12) * cl(c / enf)), h - 12, h / 2 - 6, r, a)
    def s_oy(s, u, t):
        s.ust("2. KURAL: HER OY +1 CAN"); s.tabak("bursa", 0, 540, 640, 190, 2, 1, .05 * math.sin(u * 5)); d = max(1.5, s.V.sure and next(b - a for ad, a, b in s.V.T if ad == "oy") - 3.2); n = int(20 * cl((u - 1.4) / d)); s.canbar(110, 905, 860, 92, 100 + n, 120, YES); s.yaz(f"{100 + n} CAN", 540, 951, 62, BEY, ol=9)
        for j in range(12):
            q = u - 1.4 - d * j / 12
            if 0 < q < .9: x = 200 + (j * 277) % 680; y = 1330 - 380 * eo(q / .9); s.kut(x - 62, y - 42, 124, 84, 42, BEY, 1 - q / .95); s.yaz("+1", x, y, 54, (.1, .55, .2), 1 - q / .95)
        s.kut(150, 1050, 780, 210, 34, SY, .88); s.yaz("KİŞİ BAŞI 1 OY", 540, 1110, 64, ALT); s.yaz(f"BAŞLANGIÇ 100 · EN ÇOK +{sezon.EN_COK}", 540, 1200, 50, BEY, mx=720); s.yaz("Oylar YouTube ve Instagram'dan sayılır", 540, 1345, 42, BEY, .95, ol=8, f=F2)
    def s_esit(s, u, t):
        s.ust("3. KURAL: HERKES EŞİT")
        for i, x, z in (("trabzon", 290, 0), ("rize", 790, math.pi)): a = u * 4 + z; r = 150; s.catal(x + r * math.cos(a), 690 + r * math.sin(a), a, 112); s.tabak(i, 0, x, 690, r)
        for n, m in enumerate(("AYNI HIZ", "AYNI GÜÇ", "AYNI ÇATAL")): q = back((u - .4 - .35 * n) / .3); g = 300 * q; s.kut(200 + 340 * n - g / 2, 1010, g, 96 * q, 30, YES, 1); s.yaz(m, 200 + 340 * n, 1010 + 48 * q, 44 * q, SY, mx=270)
        if u > 2: a = eo((u - 2) / .3); s.kut(150, 1170, 780, 150, 34, SY, .9 * a); s.yaz("OYLAR EŞİTSE → KURA", 540, 1245, 62, ALT, a, mx=720)
    def s_birkez(s, u, t):
        s.ust("4. KURAL: TEK MAÇ"); k = back(u / .35); s.kut(540 - 300 * k, 560, 600 * k, 520 * k, 60, (.80, .10, .16), 1, BEY, 10); s.yaz("1", 540, 760, 380 * k, BEY); s.yaz("KEZ OYNANIR", 540, 1000, 78 * k, ALT, mx=520); s.yaz("SONUÇ NE ÇIKARSA O YAYINLANIR", 540, 1220, 54, BEY, eo((u - .8) / .3), ol=10, mx=980)
    def s_takvim(s, u, t):
        s.ust("HER GÜN SAAT 16:00")
        for n, (g, m, r) in enumerate((("24-27 ARALIK", "YEMEĞİNİ SEÇ", (.16, .45, .85)), ("28-31 ARALIK", "ÇEYREK FİNAL", (.55, .25, .75)), ("1-2 OCAK", "YARI FİNAL", (.85, .45, .10)), ("3 OCAK PAZAR", "BÜYÜK FİNAL", (.80, .10, .16)))):
            q = u - .15 - .45 * n; y = 420 + 225 * n; d = 900 * (1 - eo(q / .3))
            if q > 0: s.kut(70 + d, y, 940, 195, 38, r, 1, ALT if n == 3 else BEY, 9 if n == 3 else 4); s.yaz(g, 540 + d, y + 58, 50, ALT if n < 3 else BEY); s.yaz(m, 540 + d, y + 133, 80, BEY if n < 3 else ALT, mx=860)
    def s_cagri(s, u, t):
        s.ust("İLK KAPIŞMA: 24 ARALIK 16:00"); s.tabak("adana", 0, 280, 620, 190 * back(u / .3), 0, 1, .05 * math.sin(u * 6)); s.tabak("urfa", 0, 800, 620, 190 * back((u - .1) / .3), 0, 1, -.05 * math.sin(u * 6)); s.vs(540, 620, 62 * back((u - .2) / .3)); s.yaz("ADANA", 280, 875, 86, BEY, ol=12); s.yaz("URFA", 800, 875, 86, BEY, ol=12)
        k = back((u - .5) / .3); s.kut(540 - 440 * k, 985, 880 * k, 150 * k, 40, BEY); s.yaz("ŞEHRİN YOK MU? İLİNİ YAZ!", 540, 985 + 75 * k, 58 * k, SY, mx=800); k = back((u - 1.6) / .3) * (1 + .03 * math.sin(u * 7)); s.kut(540 - 280 * k, 1195, 560 * k, 140 * k, 70, (.90, .08, .12)); s.yaz("ABONE OL", 540, 1195 + 70 * k, 78 * k, BEY)
    # ---- seçim ----
    def s_vs(s, u, t):
        V = s.V; a, b = V.il; y = getattr(V, "y", [0, 0]); s.ust({"secim": f"{V.no + 1}. SEÇİM"}.get(V.tur) or TUR[V.tur])
        for i, x, z in ((a, 285, -1), (b, 795, 1)): d = 700 * (1 - eo((u + .22) / .35)) * z; r = s.rk(i); s.kut(x - 235 + d, 480, 470, 800, 50, tuple(v * .5 for v in r), .95, r, 8); [s.tabak(i, j, x + d + X, Y, 112, 0, 1, z * .05 * math.sin(u * 7 + j)) for j, X, Y in ((0, 0, 625), (1, -112, 835), (2, 112, 835))] if V.tur == "secim" else s.tabak(i, y[0 if z < 0 else 1], x + d, 760, 195, 0, 1, z * .05 * math.sin(u * 7)); s.yaz(IL[i][0], x + d, 1040, 104, BEY, ol=12, mx=430); V.tur != "secim" and s.isim(IL[i][4][y[0 if z < 0 else 1]][1], x + d, 1145, 50, 420)
        s.vs(540, 760 if V.tur != "secim" else 640, 78 * back((u - .15) / .3)); V.tur == "secim" and s.yaz("HANGİ YEMEK YARIŞSIN?", 540, 1165, 66, ALT, ol=12, mx=940)
    def il_aday(s, il, z, u, t, sn):
        r = s.rk(il); s.ust("NUMARANI SEÇ"); s.kut(30, 400, 1020, 860, 50, tuple(v * .45 for v in r), .94, r, 8); s.yaz(IL[il][0], 540, 505, 130, BEY, ol=14, mx=900); t0 = lambda j: s.V.soz(sn, j + 1) - s.V.bas(sn) - .1; k = max([j for j in range(3) if u > t0(j)] + [-1])
        for j in range(3):
            q = u - t0(j)
            if q > 0 and k == j: s.kut(195 + 345 * j - 165, 640, 330, 560, 40, BEY, .16)
        s.aday(il, z, u, 855, 145, t0=t0, b=62)
    def s_il0(s, u, t): s.il_aday(s.V.il[0], 0, u, t, "il0")
    def s_il1(s, u, t): s.il_aday(s.V.il[1], 3, u, t, "il1")
    def ikili(s, u, y0=400):
        for n, i in enumerate(s.V.il):
            r = s.rk(i); y = y0 + 445 * n; s.kut(30, y, 1020, 425, 44, tuple(v * .45 for v in r), .94, r, 7); s.yaz(IL[i][0], 540, y + 48, 66, BEY, ol=9); s.aday(i, 3 * n, u + 5, y + 200, 98, b=46)
    def s_numara(s, u, t): s.ust("1 - 6 ARASI NUMARA YAZ"); s.ikili(u); k = 1 + .04 * math.sin(u * 8); s.kut(540 - 440 * k, 1305, 880 * k, 96, 48, ALT); s.yaz("HER OY = +1 CAN · KİŞİ BAŞI 1 OY", 540, 1353, 48 * k, SY, mx=820)
    def s_son(s, u, t): s.ust(f"MAÇ: {tarih('ceyrek', s.V.no).upper()} 16:00"); s.ikili(u); k = 1 + .03 * math.sin(u * 7); s.kut(540 - 440 * k, 1305, 880 * k, 96, 48, (.90, .08, .12)); s.yaz(f"SON OY: {tarih('ceyrek', s.V.no).upper()} 10:00", 540, 1353, 56 * k, BEY, mx=820)
    # ---- maç ----
    def s_oylar(s, u, t):
        V = s.V; m = V.m; s.ust("OYLAR SAYILDI")
        for n, i in enumerate(V.il):
            r = s.rk(i); y = 400 + 480 * n; j = V.y[n]; s.kut(40, y, 1000, 455, 46, tuple(v * .45 for v in r), .95, r, 8); s.tabak(i, j, 200, y + 175, 125, 2, 1, .05 * math.sin(u * 6)); s.yaz(IL[i][0], 375, y + 62, 76, BEY, an=0, ol=9, mx=600)
            if V.tur == "ceyrek":
                oy = m["secim"][n]
                for q in range(3): Y = y + 135 + 62 * q; ka = q == j; s.kut(375, Y - 27, 630, 54, 16, ALT if ka else SY, 1 if ka else .6); s.yaz(IL[i][4][q][1], 393, Y, 33, SY if ka else BEY, an=0, mx=440); s.yaz(f"{oy[q]} oy", 988, Y, 34, SY if ka else BEY, an=1)
                if m["kura"][n]: s.kut(66, y + 305, 268, 52, 26, BEY); s.yaz("KURA SEÇTİ", 200, y + 331, 36, SY)
            else: s.isim(IL[i][4][j][1], 690, y + 160, 56, 600); s.yaz(f"{m['oy'][n]} OY GELDİ", 690, y + 275, 58, ALT, ol=8)
            e = min(sezon.EN_COK, m["oy"][n]); c = 100 + e * eo((u - .8) / 1.2); s.canbar(70, y + 372, 940, 62, c, 120, YES); s.yaz(f"{int(round(c))} CAN" + (f"  (100 + {e} oy)" if e else ""), 540, y + 403, 40, BEY, ol=7)
    def saha(s, k, tm, son=False):
        V = s.V; D = V.D; p0, p1, a0, a1, c0, c1, b0, b1, es = k; P = (p0, p1); S = dovus.S; sar = max([1 - (tm - q) / .22 for q, tip, x in D.olay if tip == "vur" and 0 <= tm - q < .22] + [0]); ox, oy = 13 * sar * math.sin(tm * 90), 13 * sar * math.cos(tm * 77); c = s.c
        for n, i in enumerate(V.il):
            x = 40 if n == 0 else 550; can = (c0, c1)[n]; s.yaz(IL[i][0], x + (10 if n == 0 else 480), 366, 58, BEY, an=n, ol=9, mx=330); s.yaz(str(can), x + (480 if n == 0 else 10), 366, 62, ALT if can > 30 else KIR, an=1 - n, ol=9); w = 490; s.kut(x, 402, w, 52, 26, SY, .95, BEY, 4); f = (w - 12) * can / 120; s.kut(x + 6 if n == 0 else x + w - 6 - f, 408, f, 40, 20, s.rk(i) if can > 30 or math.sin(tm * 14) > 0 else KIR)
        c.save(); c.translate(AX + ox, AY + oy); z = next((q for q, tip, _ in D.olay if tip == "altin"), None); dar = 170 * min(1, max(0, tm - z) / 3) if z else 0; s.kut(-S - 12, -S - 12, 2 * S + 24, 2 * S + 24, 34, (.95, .90, .82), 1, ALT if tm < dovus.SON2 else KIR, 12); q = 2 * S / 8
        for i in range(8):
            for j in range(8):
                if (i + j) % 2: c.rectangle(-S + i * q, -S + j * q, q, q)
        c.set_source_rgba(.80, .16, .18, .30); c.fill()
        if dar: c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.rectangle(-S, -S, 2 * S, 2 * S); c.rectangle(-S + dar, -S + dar, 2 * (S - dar), 2 * (S - dar)); c.set_source_rgba(.75, .05, .08, .85); c.fill(); c.set_fill_rule(cairo.FILL_RULE_WINDING); s.yaz("TEK VURUŞ!", 0, -S + dar / 2, 70, ALT, min(1, dar / 120), ol=12)
        if es: s.esya(es[2], es[0], es[1], back((tm - es[3]) / .3) * (1 + .06 * math.sin(tm * 8)))
        for n in (0, 1): a = (a0, a1)[n]; r = dovus.R - 6; s.catal(P[n][0] + r * math.cos(a), P[n][1] + r * math.sin(a), a, dovus.U, 1.15, (b0, b1)[n])
        for n, i in enumerate(V.il):
            vr = any(tip == "vur" and x[0] == n and 0 <= tm - q < .4 for q, tip, x in D.olay); yk = son and D.kazanan != n
            if (b0, b1)[n]: c.new_path(); c.arc(*P[n], dovus.R + 9, 0, 7); c.set_source_rgba(1, .35, .1, .6 + .3 * math.sin(tm * 15)); c.set_line_width(14); c.stroke()
            s.tabak(i, V.y[n], *P[n], dovus.R, 1 if vr or yk else 0, .45 if yk else 1, .10 * math.sin(tm * 6 + n) + (.5 if yk else 0))
        for t0, tip, x in D.olay:
            z = tm - t0
            if tip == "vur" and 0 <= z < .8: s.yaz(f"-{x[1]}", x[2][0], x[2][1] - 60 - 110 * eo(z / .8), 92 if x[1] < 14 else 122, KIR, 1 - cl((z - .5) / .3), ol=16)
            if tip == "ayran" and 0 <= z < 1: s.yaz("AYRAN! +CAN", x[1][0], x[1][1] - 60 - 100 * eo(z), 56, YES, 1 - cl((z - .7) / .3), ol=12)
            if tip == "biber" and 0 <= z < 1: s.yaz("ACI BİBER! x2", x[1][0], x[1][1] - 60 - 100 * eo(z), 56, ALT, 1 - cl((z - .7) / .3), ol=12)
            if tip == "cin" and 0 <= z < .25:
                for j in range(8): a = j * math.pi / 4; c.move_to(x[0] + 20 * math.cos(a), x[1] + 20 * math.sin(a)); c.line_to(x[0] + (30 + 150 * z) * math.cos(a), x[1] + (30 + 150 * z) * math.sin(a))
                c.set_source_rgba(1, .9, .3, 1 - z / .25); c.set_line_width(8); c.stroke()
        c.restore()
        if 0 <= tm - dovus.SON2 < 1.6 and D.sure > dovus.SON2: s.yaz("HASAR 2 KAT!", 540, 700, 110 * back((tm - dovus.SON2) / .3), KIR, ol=20)
    def s_mac(s, u, t): D = s.V.D; s.ust(TUR[s.V.tur]); n = int(round(u * 30)); s.saha(D.K[min(n, len(D.K) - 1)], min(u, D.sure + .001 if n >= len(D.K) else u) if n < len(D.K) else u, n >= len(D.K))
    def s_kazanan(s, u, t):
        V = s.V; w = V.D.kazanan; i = V.il[w]; f = V.tur == "final"; c = s.c
        for j in range(16): a = j * math.pi / 8 + u * .3; c.move_to(540, 760); c.line_to(540 + 1500 * math.cos(a), 760 + 1500 * math.sin(a)); c.line_to(540 + 1500 * math.cos(a + .2), 760 + 1500 * math.sin(a + .2)); c.close_path()
        c.set_source_rgba(*s.rk(i), .28); c.fill(); s.konfeti(u); s.ust("ŞAMPİYON" if f else "KAZANAN"); k = back(u / .4); s.tabak(i, V.y[w], 540, 760, 270 * k, 2, 1, .06 * math.sin(u * 5)); s.tac(540, 470, 130 * k); s.yaz(IL[i][0], 540, 1115, 150 * k, BEY, ol=20, mx=940); s.yaz(IL[i][4][V.y[w]][1], 540, 1235, 72, ALT, ol=13, mx=940)
        if u > 2: k = back((u - 2) / .3); m = "2. SEZONA HANGİ İLLER GİRSİN?" if f else f"+1 CAN İÇİN YAZ: {IL[i][0]}"; s.kut(540 - 440 * k, 1305, 880 * k, 100, 50, BEY); s.yaz(m, 540, 1355, 58 * k, SY, mx=810)


def kapak(V, yol):
    """konuyu gösterir, kazananı ele vermez"""
    s = Sahne(); s.V = V; sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); s.c = cairo.Context(sf); s.c.set_source_surface(s.zem, 0, 0); s.c.paint()
    if V.tur == "lansman":
        for n, i in enumerate(IL): s.tabak(i, 0, 175 + 243 * (n % 4), 560 if n < 4 else 1330, 116)
        s.yaz("HANGİ ŞEHRİN", 540, 765, 126, BEY, ol=22, mx=980); s.yaz("YEMEĞİ", 540, 952, 170, ALT, ol=26); s.yaz("ŞAMPİYON OLUR?", 540, 1118, 126, BEY, ol=22, mx=980)
    else:
        a, b = V.il; y = getattr(V, "y", None)
        if V.tur == "secim":
            for n, i in enumerate(V.il):
                Y = 640 + 590 * n; s.kut(-20, Y - 215, 1120, 430, 0, tuple(v * .55 for v in s.rk(i))); [s.tabak(i, j, 190 + 350 * j, Y + 45, 160) for j in range(3)]; s.yaz(IL[i][0], 540, Y - 165, 128, BEY, ol=22)
            s.yaz("HANGİSİ YARIŞSIN?", 540, 330, 112, ALT, ol=22, mx=1000)
        else:
            for i, j, x, Y in ((a, y[0], 320, 640), (b, y[1], 760, 1180)): s.kut(-20, Y - 265, 1120, 530, 0, tuple(v * .5 for v in s.rk(i))); q = 1 if x < 500 else -1; s.catal(x + q * 215, Y, 0 if q > 0 else math.pi, 190, 1.6); s.tabak(i, j, x, Y, 235); s.yaz(IL[i][0], 830 if x < 500 else 250, Y + (165 if q > 0 else -165), 116, BEY, ol=20, mx=400)
            s.vs(540, 910, 100); s.yaz(TUR[V.tur], 540, 310, 110, ALT, ol=20, mx=980)
    sf.flush(); import cv2; cv2.imwrite(yol, np.frombuffer(sf.get_data(), np.uint8).reshape(H, W, 4)[..., :3], [1, 92])


def ses_uret(metinler):
    """{metin: dalga}. Levent'in klon spiker sesi; bozuk çıkan cümle yeniden denenir."""
    if SESSIZ: return {}
    import importlib.util; os.environ.setdefault("SAVAS_SES", "/tmp/lezzet_ses"); sys.path.insert(0, f"{KOK}/savas"); sys.path.insert(1, f"{KOK}/golge"); sp = sys.modules.pop("film", None); import uret, hashlib; from multiprocessing import get_context
    os.makedirs(uret.SES, exist_ok=True); R = {}; kalan = list(dict.fromkeys(metinler))
    for tur in range(3):
        with get_context("spawn").Pool(2 if (os.cpu_count() or 2) >= 4 else 1) as hv: Y = hv.map(uret.soz_uret, [(i, len(kalan), m) for i, m in enumerate(kalan)], chunksize=1)
        yn = []
        for m, y in zip(kalan, Y):
            x = np.load(y + ".npy") if y else np.zeros(0)
            if len(x) > 3000: R[m] = x.astype(np.float32)
            else: yn.append(m); y and os.path.exists(y + ".npy") and os.remove(y + ".npy")
        kalan = yn
        if not kalan: break
    if kalan: print("SES ÇIKMADI:", kalan)
    return R
def karistir(V, R, yol):
    import kit; from kit import SR, note, hz, sfx_whoosh, sfx_thud, sfx_pop, sfx_ding, sfx_tick; m = kit.Mix(V.sure); mz = kit.Mix(V.sure); rg = np.random.default_rng(2)
    for a, b, x in V.L:
        if x in R: z = R[x].copy(); f = SR // 100; z[:f] *= np.linspace(0, 1, f); z[-4 * f:] *= np.linspace(1, 0, 4 * f); g = z[np.abs(z) > .01]; m.add(np.tanh(z * .15 / (np.sqrt((g ** 2).mean()) + 1e-6) * 1.1) / 1.1, a)
    # müzik: darbuka (düm-tek) + bas + telli hicaz motif, 116 vuruş
    n_ = int(.3 * SR); t_ = np.arange(n_) / SR; dum = (np.sin(2 * np.pi * (72 * t_ + 50 * (1 - np.exp(-t_ * 32)) / 32)) * np.exp(-t_ * 12)).astype(np.float32); tek = (rg.standard_normal(int(.09 * SR)) * np.exp(-np.arange(int(.09 * SR)) / SR * 55)).astype(np.float32); q = 60 / 116; mel = [62, 63, 66, 67, 69, 67, 66, 63, 62, 66, 69, 70, 69, 67, 66, 63]; t = 0.; k = 0
    while t < V.sure - .4:
        for x, w in ((0, .6), (1.5, .45), (2, .6)): mz.add(dum * w, t + x * q)
        for x in (.5, 1, 2.5, 3, 3.5): mz.add(tek * (.17 if x in (1, 3) else .08), t + x * q)
        for j in range(8): mz.add(note(hz(mel[(k * 8 + j) % 16] + (12 if k % 4 == 3 else 0)), .30, "piano", .085, a=.003, r=.2), t + j * q / 2)
        for j in range(4): mz.add(note(hz((38, 38, 43, 39)[k % 4]), q * .8, "pad", .17, a=.005, r=.1), t + j * q)
        t += 4 * q; k += 1
    fx = lambda x, a, v: m.add(x * v, max(0, a))
    for ad, a, b in V.T:
        if a: fx(sfx_whoosh(.4), a - .15, .45)
        if ad == "mac":
            for t, tip, x in V.D.olay:
                if tip == "vur": fx(sfx_thud(.35), a + t, .75); fx(sfx_tick(), a + t, .8)
                elif tip == "cin": fx(sfx_ding(), a + t, .35)
                elif tip == "tok": fx(sfx_pop(300, .08), a + t, .3)
                elif tip in ("biber", "ayran"): fx(sfx_ding(), a + t, .7); fx(sfx_pop(900, .1), a + t + .08, .5)
                elif tip == "iki": fx(sfx_whoosh(.6), a + t, .7); fx(sfx_thud(.7), a + t + .2, .8)
                elif tip == "bitti": fx(sfx_thud(.9), a + t, 1.)
        if ad == "kazanan": N = int(4.5 * SR); alk = np.convolve(rg.standard_normal(N), np.ones(9) / 9, "same").astype(np.float32) * np.exp(-np.linspace(0, 3, N)) * np.minimum(1, np.linspace(0, 12, N)) * (.6 + .4 * np.abs(rg.standard_normal(N))); fx(alk, a + .05, .5); [fx(note(hz(z), .5, "piano", .3, a=.003, r=.4), a + .12 * j, .8) for j, z in enumerate((69, 73, 76, 81))]
        if ad in ("il0", "il1", "eslesme"): [fx(sfx_pop(520 + 120 * j, .1), x - .05, .6) for j, x in enumerate([x for x, _, _ in V.L if a <= x < b])]
        if ad == "takvim": [fx(sfx_pop(500 + 120 * j, .1), a + .2 + .45 * j, .6) for j in range(4)]
    import cv2; zf = cv2.blur(np.abs(m.buf).reshape(-1, 1), (1, 5001)).ravel(); m.buf[:len(mz.buf)] += mz.buf * np.where(zf > .012, .30, .70).astype(np.float32); m.save(yol + ".h.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", yol + ".h.wav", "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false,afade=t=out:st={V.sure - .5:.2f}:d=0.5", "-ar", "48000", "-ac", "2", yol], check=True); os.remove(yol + ".h.wav")
def kurul(tur, no, d, R):
    import re; V = Film(tur, no, d); return V.kur(lambda m: len(R[m]) / 44100 if m in R else .35 + len(m) / 15.5)
def parca(a):
    try:
        tur, no, d, L, T, sure, x, y, yol = a; V = Film(tur, no, d); V.L, V.T, V.sure = L, T, sure; s = Cizer(V); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-threads", "1", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-pix_fmt", "yuv420p", yol], stdin=subprocess.PIPE)
        for n in range(x, y): p.stdin.write(s.kare(n / 30).get_data())
        p.stdin.close(); assert p.wait() == 0; return yol
    except BaseException: import traceback; raise RuntimeError(traceback.format_exc()[-1500:]) from None
def uret(tur, no, d, kareler=None):
    os.makedirs(OUT, exist_ok=True); V = Film(tur, no, d); M = [x[1] if isinstance(x, tuple) else x for _, C, _, _ in V.s for x in C]; R = ses_uret(M) if kareler is None else {}
    if not SESSIZ and kareler is None and len(R) < len(set(M)) - (0 if tur in ("lansman", "secim") else 2): raise SystemExit("Seslerin bir kısmı bozuk, video üretilmedi")
    if R: V.s = [(a, [x for x in C if (x[1] if isinstance(x, tuple) else x) in R], b, c) for a, C, b, c in V.s]
    V.kur(lambda m: len(R[m]) / 44100 if m in R else .35 + len(m) / 15.5); print(tur, no, f"{V.sure:.1f} sn", [(a, round(b, 1)) for a, b, _ in V.T], flush=True); kapak(V, f"{OUT}/kapak.jpg")
    if kareler is not None:
        import cv2; s = Cizer(V); I = [cv2.resize(np.frombuffer(s.kare(t).get_data(), np.uint8).reshape(H, W, 4)[..., :3], (360, 640), interpolation=3) for t in (kareler or [(a + min(b - a - .1, max(2.6, .8 * (b - a)))) for _, a, b in V.T])]; I.append(cv2.resize(cv2.imread(f"{OUT}/kapak.jpg"), (360, 640), interpolation=3)); n = 5
        while len(I) % n: I.append(I[0] * 0)
        cv2.imwrite(f"/tmp/l_{tur}{no}.jpg", cv2.vconcat([cv2.hconcat(I[i:i + n]) for i in range(0, len(I), n)]), [1, 88]); return V
    karistir(V, R, f"{OUT}/a.wav"); from multiprocessing import get_context; n = max(2, os.cpu_count() or 2); N = int(V.sure * 30); bl = [round(N * i / n) for i in range(n + 1)]
    with get_context("spawn").Pool(n) as hv: Y = hv.map(parca, [(tur, no, d, V.L, V.T, V.sure, bl[i], bl[i + 1], f"{OUT}/p{i}.mp4") for i in range(n)], chunksize=1)
    open(f"{OUT}/l.txt", "w").writelines(f"file '{y}'\n" for y in Y); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/l.txt", "-i", f"{OUT}/a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"{OUT}/video.mp4"], check=True); return V
def ornek(tur, no, a=5, b=3):
    """deneme için uydurma oylarla maç (yayınlanmaz)"""
    il = {"ceyrek": CEYREK[no], "yari": ("adana", "hatay"), "final": ("adana", "rize")}.get(tur); return {"secilen": {i: 1 for i in IL}, "mac": {f"{tur}{no}": {"il": il, "oy": [a, b], "tohum": 7, "secim": [[1, 3, 1], [0, 2, 1]], "kura": [False, b == 0]}}, "kazanan": {}} if il else {}
if __name__ == "__main__":
    a = sys.argv; tur, no = a[1], int(a[2]); uret(tur, no, ornek(tur, no), [float(x) for x in a[4:]] if len(a) > 3 and a[3] == "kare" else None)
