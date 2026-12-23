# Fetih videosu çizeri: yatay 1920x1080, solda canlı harita, sağda sıralama + kum saati. Kare başına ~40 ms.
import math, os, sys
import cv2, numpy as np, cairocffi as cairo
from PIL import Image
KOK = os.path.dirname(os.path.abspath(__file__)); W, H, PX, MH = 1920, 1080, 1420, 1080; F = "Inter Display Black"; F2 = "Inter Display ExtraBold"
ALT = (1., .80, .22); KIR = (1., .25, .28); BEY = (1, 1, 1); SY = (.035, .045, .085)
PAL = [(230, 57, 70), (38, 132, 255), (46, 204, 113), (255, 183, 3), (155, 93, 229), (255, 120, 40), (0, 200, 200), (255, 105, 180), (120, 200, 40), (100, 110, 255), (210, 120, 60), (0, 150, 120), (240, 220, 80), (190, 50, 140), (90, 190, 255), (255, 150, 130), (130, 140, 60), (200, 170, 255), (60, 100, 170), (160, 60, 50), (150, 230, 180), (230, 190, 140), (110, 60, 160), (0, 110, 70)]
def cl(x, a=0., b=1.): return a if x < a else b if x > b else x
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def back(x): x = cl(x); return 1 + 2.9 * (x - 1) ** 3 + 1.9 * (x - 1) ** 2
def lab(c): return cv2.cvtColor(np.uint8([[c]]), cv2.COLOR_RGB2LAB)[0, 0].astype(float)


class Cizer:
    def __init__(s, V):
        s.V = V; h = s.h = V.h; S = V.S; s.sozler = []; s.renkler(); s.own = h.S0.copy(); s.f = -1; s.par = np.zeros(h.N, np.float32); rg = np.random.default_rng(3); s.dok = rg.uniform(.93, 1.05, h.N).astype(np.float32)
        s.taban = min(PX / h.w, 960 / h.h) if h.w > 1400 else 1.; s.kam = [h.w / 2, h.h / 2, s.taban]; s.et = {}; s.py = {}; s.odak = None
        g = np.linspace(0, 1, H)[:, None, None]; s.zem = np.repeat((np.array([58, 36, 20]) * (1 - g) + np.array([30, 17, 9]) * g), W, 1).astype(np.uint8)       # BGR deniz
        for x in range(0, W, 60): s.zem[:, x] = np.minimum(255, s.zem[:, x] + 5)
        for y in range(0, H, 60): s.zem[y] = np.minimum(255, s.zem[y] + 5)
        s.bay = {}
        if h.tur == "ulke":
            for i, (k, _) in enumerate(h.uye):
                im = Image.open(f"{KOK}/bayrak/{k}.png").convert("RGBA"); a = np.asarray(im)[..., [2, 1, 0, 3]].copy(order="C"); s.bay[i] = (cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, a.shape[1], a.shape[0]), a)
        s.elt = {}; s.elsira = []
    def renkler(s):
        h = s.h; M = h.M; kom = [set() for _ in range(M)]
        for a, b in h.komsu:
            x, y = h.sahip[a], h.sahip[b]
            if x != y: kom[x].add(y); kom[y].add(x)
        L = [lab(c) for c in PAL]; R = [-1] * M; say = [0] * len(PAL)
        for i in sorted(range(M), key=lambda i: -len(kom[i])):
            def puan(c): d = [np.abs(L[c] - L[R[j]]).sum() for j in kom[i] if R[j] >= 0]; return min(d + [120]) - 38 * say[c]
            c = max(range(len(PAL)), key=puan); R[i] = c; say[c] += 1
        rg = np.random.default_rng(1); s.renk = np.clip(np.array([PAL[c] for c in R]) + (rg.integers(-16, 17, (M, 3)) if M > 24 else 0), 20, 255).astype(np.float32)
    def ilerle(s, f):
        S = s.V.S
        if f - s.f > 3: s.py = {}
        while s.f < f:
            s.f += 1; s.par *= .90
            for c, y in S.fark[s.f]: s.own[c] = y; s.par[c] = 1
            if s.f % 5 == 0: s.konum()
            T = s.f / 30; hed = [s.h.w / 2, s.h.h / 2, s.taban]
            if s.h.w > 1400 and not (s.h.tur == "il" and (S.pay[min(s.f, S.kare - 1)] > 0).sum() > 30):       # 81 ilde ilk turlarda bütün Türkiye görünür kalır, kimsenin ili ekrandan çıkmaz; büyük haritada kamera olayın olduğu yere yaklaşır
                for t, tip, x in S.olay:
                    if tip == "elendi" and t - .6 < T < t + 3.4: v = max(x[0], key=lambda i: S.alan0[i]); c = s.h.H[s.h.S0 == v].mean(0); hed = [c[0], c[1], s.taban * 1.55]
                    if tip == "dondu" and t - .3 < T < t + 3.5: c = s.h.H[s.h.S0 == x].mean(0); hed = [c[0], c[1], s.taban * 1.7]
                    if tip == "tehlike" and t + .3 < T < t + 6: c = s.h.H[s.own == x[0]]; c = c.mean(0) if len(c) else hed[:2]; hed = [c[0], c[1], s.taban * 1.45]
            for q in range(3): s.kam[q] += (hed[q] - s.kam[q]) * .055
    def konum(s):
        h = s.h; o = s.own; A = h.alan; n = np.bincount(o, A, h.M); X = np.bincount(o, A * h.H[:, 0], h.M); Y = np.bincount(o, A * h.H[:, 1], h.M)
        ok = np.where(h.K >= 0, o[h.K] == o[:, None], False).sum(1) / h.derece       # içteki hücreler
        for i in np.nonzero(n)[0]:
            c = np.nonzero(o == i)[0]; m = np.array([X[i], Y[i]]) / n[i]; e = s.et.get(i); d = ((h.H[c] - m) ** 2).sum(1) - ok[c] * (n[i] * .22)
            if e is not None: d = d + ((h.H[c] - e[:2]) ** 2).sum(1) * .6
            y = h.H[c[np.argmin(d)]]; s.et[i] = np.array([*y, n[i]]) if e is None else np.array([e[0] + (y[0] - e[0]) * .16, e[1] + (y[1] - e[1]) * .16, e[2] + (n[i] - e[2]) * .25])
        for i in list(s.et):
            if n[i] == 0: s.et.pop(i)
    def kare(s, f):
        s.ilerle(f); h, S = s.h, s.V.S; T = f / 30; z = s.kam[2]; A = np.float32([[z, 0, PX / 2 - s.kam[0] * z], [0, z, 560 - s.kam[1] * z]]); s.A = A
        if getattr(s, "zA", None) is None or np.abs(A - s.zA).max() > .02:       # kamera oynamadıysa zemin, deniz ve gölge yeniden hesaplanmaz
            s.zA = A.copy(); v = s.zv = cv2.warpAffine(h.hm, A, (PX, MH), flags=cv2.INTER_NEAREST, borderValue=0); kara = s.zk = (v > 0).astype(np.uint8); s.taban_im = s.zem.copy(); m = s.taban_im[:, :PX]
            if s.cev_var(): m[cv2.warpAffine(h.cev, A, (PX, MH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) > 127] = (62, 50, 44)
            d = max(5, int(9 * z / s.taban)); g = np.zeros_like(kara); g[d:] = kara[:-d]; g = cv2.dilate(g, np.ones((d, 1), np.uint8), anchor=(0, d - 1)); m[(g > 0) & (kara == 0)] = (22, 13, 8)
        v, kara = s.zv, s.zk; C = s.renk[s.own] * s.dok[:, None]; C = C + (255 - C) * (s.par * .75)[:, None]
        t0 = T - .3        # açılış: iller tek tek renklenir
        if T < S.giris: k = np.clip((t0 - 2.6 * np.arange(h.M) / h.M) / .3, 0, 1)[h.S0]; C = C * k[:, None] + 58 * (1 - k)[:, None]
        L = np.zeros((h.N + 1, 4), np.uint8); L[1:, :3] = np.clip(C, 0, 255)[:, ::-1]; ow = np.zeros(h.N + 1, np.int16); ow[1:] = s.own + 1
        im = s.taban_im.copy(); m = im[:, :PX]; bo = cv2.cvtColor(L.view(np.uint32).ravel().take(v).view(np.uint8).reshape(MH, PX, 4), cv2.COLOR_BGRA2BGR); m[:] = cv2.copyTo(bo, kara, m.copy())
        o = ow.take(v); e = np.zeros((MH, PX), np.uint8); np.not_equal(o[:, 1:], o[:, :-1], out=e[:, 1:].view(bool)); e[1:] |= (o[1:] != o[:-1]); e *= 255
        e = cv2.GaussianBlur(cv2.dilate(e, np.ones((2, 2), np.uint8)), (3, 3), 0); m[:] = cv2.add(cv2.multiply(m, cv2.cvtColor(255 - e, cv2.COLOR_GRAY2BGR), scale=1 / 255), cv2.cvtColor(cv2.convertScaleAbs(e, alpha=.97), cv2.COLOR_GRAY2BGR))
        s.son = next(((i, a, b, q) for i, (a, b, q) in enumerate(S.saat) if a <= T < b), None)
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = s.c = cairo.Context(sf); s.etiketler(T); s.ust(T); s.panel(T); s.olaylar(T); s.alt(T); sf.flush()
        fg = np.frombuffer(sf.get_data(), np.uint8).reshape(H, W, 4); im = cv2.add(cv2.multiply(im, cv2.cvtColor(255 - fg[..., 3], cv2.COLOR_GRAY2BGR), scale=1 / 255), fg[..., :3])
        fl = max([1 - (T - t) / .3 for t, tip, _ in S.olay if tip in ("elendi", "sampiyon", "dondu") and 0 <= T - t < .3] + [0]); return cv2.convertScaleAbs(im, alpha=1 + .5 * fl, beta=45 * fl) if fl > 0 else im
    def cev_var(s):
        if not hasattr(s, "_cv"): s._cv = bool(s.h.cev.any())
        return s._cv
    # ---- yazı ----
    def tw(s, m, b, f=F): s.c.select_font_face(f); s.c.set_font_size(b); return s.c.text_extents(m)[4]
    def yaz(s, m, x, y, b, r=BEY, a=1., an=.5, ol=0, f=F, mx=None):
        if a <= 0 or b < 3: return
        g = s.tw(m, b, f)
        if mx and g > mx: b *= mx / g; g = mx
        c = s.c; c.set_font_size(b); X, Y = x - g * an, y + b * .36
        if ol: c.move_to(X, Y); c.text_path(m); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(ol); c.set_source_rgba(.02, .03, .06, a); c.stroke()
        c.move_to(X, Y); c.set_source_rgba(*r, a); c.show_text(m); c.new_path()
    def kut(s, x, y, w, h_, r, col, a=1., ke=None, kw=4):
        c = s.c; r = min(r, w / 2, h_ / 2)
        if w <= 0 or h_ <= 0: return
        c.new_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h_ - r, r, 0, math.pi / 2); c.arc(x + r, y + h_ - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path(); c.set_source_rgba(*col, a); c.fill_preserve()
        if ke: c.set_source_rgba(*ke, a); c.set_line_width(kw); c.stroke()
        c.new_path()
    def rk(s, i): return tuple(s.renk[i] / 255)
    def bayrak(s, i, x, y, g, a=1.):
        if i not in s.bay: return s.kut(x - g / 2, y - g * .375, g, g * .75, 5, s.rk(i), a, BEY, 2)
        c = s.c; q = g / 120; c.save(); c.translate(x - g / 2, y - g * .375); c.scale(q, q); c.rectangle(0, 0, 120, 90); c.set_source_surface(s.bay[i][0], 0, 0); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .9); c.set_line_width(2.5 / q); c.stroke(); c.restore()
    def ad(s, i): return s.h.uye[i][1].replace("i", "İ").replace("ı", "I").upper()
    def etiketler(s, T):
        z = s.kam[2]; p = s.V.S.pay[min(s.f, s.V.S.kare - 1)]; lid = int(np.argmax(p)) if T > s.V.S.giris + 6 else -1; il = s.h.tur == "il"; kapla = []
        s.c.rectangle(0, 0, PX, H); s.c.save(); s.c.clip()
        # 23 Ara 2026 (Levent: "bakan kendi ilini görmezse hoş olmaz"): yaşayan HER ilin adı haritada yazar; sığmayan ad küçülür ya da yana kayar
        if not hasattr(s, "kay"): s.kay = {}
        ort = sorted(s.et.items(), key=lambda a: -a[1][2]); bek = []
        def boy(i, e): m = s.ad(i); return cl(math.sqrt(e[2] * z * z) / (4.2 if il else 5.2) * (6.5 / max(6.5, len(m))) ** .55, 0, 74)
        def kutu(i, x, y, b): g = s.tw(s.ad(i), b); return (x - g / 2 - 1, y - b * .5, x + g / 2 + 1, y + b * .5) if il else (x - g / 2, y - b * .7, x + g / 2, y + b * .7)
        def bos(K): return not any(K[0] < q[2] and K[2] > q[0] and K[1] < q[3] and K[3] > q[1] for q in kapla)
        def koy(i, x, y, b, K):
            kapla.append(K)
            if s.bay: s.bayrak(i, x, y - b * 1.0, b * 1.25)
            s.yaz(s.ad(i), x, y + (b * .12 if s.bay else 0), b, BEY, ol=max(4 if b > 17 else 3.4, b * .22))
            if i == lid and b > 15: s.tac(x, y - b * (1.05 if not s.bay else 1.75), b * .8)
        for i, e in ort:
            if T < s.V.S.giris and T < .4 + 2.6 * i / s.h.M: continue
            x, y = s.A[0, 0] * e[0] + s.A[0, 2], s.A[1, 1] * e[1] + s.A[1, 2]; al = e[2] * z * z; b = boy(i, e)
            if not (0 < x < PX and 60 < y < H): continue
            if b < (17 if il else 11.5):
                if il: bek.append((i, x, y, max(b, 14.)))
                elif s.bay and al > 120: s.bayrak(i, x, y, 20)
                continue
            K = kutu(i, x, y, b)
            if bos(K): koy(i, x, y, b, K)
            elif il: bek.append((i, x, y, min(b, 17.)))
        for i, x, y, b in bek:      # küçük iller: önce son kullanılan yer, sonra merkezden dışa doğru ilk boş yer
            yer = [(0, 0)] + [(r * math.cos(q * math.pi / 6), r * math.sin(q * math.pi / 6) * .8) for r in (8, 15, 23, 32, 42) for q in (3, 9, 0, 6, 2, 4, 8, 10, 1, 5, 7, 11)]; o = s.kay.get(i); secim = None
            for bb in (b, 13., 11.5):
                for d in ([o] if o else []) + yer:
                    X, Y = cl(x + d[0], 34, PX - 34), y + d[1]; K = kutu(i, X, Y, bb)
                    if bos(K): secim = (X, Y, bb, K, d); break
                if secim: break
            if not secim: s.kay.pop(i, None); secim = (x, y, 11.5, kutu(i, x, y, 11.5), None)
            X, Y, bb, K, d = secim
            if d: s.kay[i] = d
            if d and math.hypot(*d) > 24: s.c.new_path(); s.c.move_to(x, y); s.c.line_to(X, Y); s.c.set_source_rgba(1, 1, 1, .8); s.c.set_line_width(2); s.c.stroke()
            koy(i, X, Y, bb, K)
        s.c.restore()
    def tac(s, x, y, b):
        if b < 2: return
        c = s.c; c.save(); c.translate(x, y); c.scale(b / 40, b / 40); c.move_to(-26, 14)
        for X, Y in ((-30, -14), (-13, 0), (0, -22), (13, 0), (30, -14), (26, 14)): c.line_to(X, Y)
        c.close_path(); c.set_source_rgb(*ALT); c.fill_preserve(); c.set_source_rgb(.3, .18, 0); c.set_line_width(4); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke(); c.restore()
    def kalan(s): return int((s.V.S.pay[min(s.f, s.V.S.kare - 1)] > 0).sum())
    def ust(s, T):
        V = s.V; a = eo(T / .4); g = s.tw(V.ust, 50) + 70; s.kut(24, 22, g, 78, 18, SY, .86 * a); s.yaz(V.ust, 24 + g / 2, 61, 50, BEY, a)
        m = f"KALAN {s.kalan()} / {s.h.M}"; g2 = s.tw(m, 44) + 60; s.kut(24 + g + 16, 22, g2, 78, 18, (.85, .12, .18), .95 * a); s.yaz(m, 24 + g + 16 + g2 / 2, 61, 44, BEY, a)
    def saat(s, T, x, y, q):
        c = s.c; c.save(); c.translate(x, y); u, k = 0., 0
        if s.son: i, a, b, e = s.son; u = (T - a) / (b - a); k = math.ceil(b - T)
        acil = 0 < k <= 10; c.scale(q * (1 + (.05 * abs(math.sin(T * math.pi * 2)) if acil else 0)), q * (1 + (.05 * abs(math.sin(T * math.pi * 2)) if acil else 0))); kum = KIR if acil else ALT
        def yol(): c.new_path(); c.move_to(-50, -80); c.line_to(50, -80); c.curve_to(50, -30, 7, -22, 7, 0); c.curve_to(7, 22, 50, 30, 50, 80); c.line_to(-50, 80); c.curve_to(-50, 30, -7, 22, -7, 0); c.curve_to(-7, -22, -50, -30, -50, -80); c.close_path()
        yol(); c.set_source_rgba(.75, .88, 1, .16); c.fill(); c.save(); yol(); c.clip(); c.set_source_rgb(*kum); c.rectangle(-60, -72 + 72 * u, 120, 72 * (1 - u)); c.fill(); hy = 74 * u; c.move_to(-60, 82); c.line_to(-60, 82 - hy * .75); c.line_to(0, 82 - hy * 1.08); c.line_to(60, 82 - hy * .75); c.line_to(60, 82); c.close_path(); c.fill()
        if s.son: c.rectangle(-2.5, 0, 5, 80); c.fill()
        c.restore(); yol(); c.set_source_rgb(1, 1, 1); c.set_line_width(5); c.stroke(); [s.kut(-62, Y, 124, 14, 6, (.62, .42, .22)) for Y in (-92, 78)]; c.restore(); return k, acil
    def panel(s, T):
        S = s.V.S; c = s.c; s.kut(PX, -20, W - PX + 40, H + 40, 0, SY, .93); c.set_source_rgba(1, 1, 1, .12); c.rectangle(PX, 0, 3, H); c.fill(); p = S.pay[min(s.f, S.kare - 1)]; top = max(1, p.sum()); il = s.h.tur == "il"
        k, acil = s.saat(T, PX + 86, 118, 1.0)
        if s.son: i, a, b, e = s.son; n = len(S.saat); s.yaz("FİNAL" if s.kalan() == 2 else f"TUR {i + 1}", PX + 168, 52, 40, (.72, .80, .95), an=0); s.yaz(f"{k}", PX + 168, 118, 92, KIR if acil else BEY, an=0); s.yaz("saniye sonra" if not acil else "ELENİYOR!", PX + 168 + s.tw(f"{k}", 92) + 16, 106, 27, KIR if acil else (.72, .80, .95), an=0, f=F2); s.yaz(f"en küçük {'olan' if e == 1 else str(e) + ' ' + ('il' if il else 'ülke')} elenir", PX + 168, 184, 27, (.72, .80, .95), an=0, f=F2, mx=310)
        elif T >= S.bit: s.yaz("OYUN BİTTİ", PX + 168, 112, 52, ALT, an=0)
        elif T < S.giris: s.yaz("HAZIR MISIN?", PX + 168, 112, 48, ALT, an=0, mx=310)
        else: s.yaz("GERİ DÖNÜŞ", PX + 168, 112, 50, ALT, an=0, mx=310)
        for t, tip, x in S.olay:
            if tip == "elendi" and t <= T:
                for v in x[0]:
                    if v not in s.elt or s.elt[v] < t: s.elt[v] = t; s.elsira = [q for q in s.elsira if q != v] + [v]
            if tip == "dondu" and t <= T and x in s.elt and s.elt[x] < t: s.elt.pop(x); s.elsira = [q for q in s.elsira if q != x]
        r = [int(i) for i in sorted(range(s.h.M), key=lambda i: -p[i]) if p[i] > 0]; Y0, N = 232, 14; hY = (H - Y0 - 16) / N; e = s.son[3] if s.son else 1; g = []
        if len(r) <= N: g = [(i, j) for j, i in enumerate(r)]; g += [(i, len(r) + j) for j, i in enumerate(reversed(s.elsira)) if len(r) + j < N]
        else: g = [(i, j) for j, i in enumerate(r[:8])] + [(None, 8)] + [(i, 9 + j) for j, i in enumerate(r[-5:])]
        go = {i for i, _ in g}
        for i in list(s.py):
            if i not in go: s.py.pop(i)
        mx = p.max() + 1
        for i, j in g:
            if i is None: s.yaz(f"• • •  {len(r) - 13} {'il' if il else 'ülke'} daha  • • •", PX + 250, Y0 + hY * 8.5, 24, (.6, .7, .85), f=F2); continue
            y = s.py[i] = s.py.get(i, j) + (j - s.py.get(i, j)) * .18; y = Y0 + hY * y; ol = p[i] <= 0; teh = not ol and s.son and i in r[-max(2, e + 1):] and len(r) > 2; yan = teh and acil and math.sin(T * 12) > 0
            s.kut(PX + 18, y + 3, W - PX - 36, hY - 6, 12, (.45, .05, .08) if yan else (.10, .13, .21) if not ol else (.06, .07, .11), .95)
            if not ol: s.kut(PX + 18, y + hY - 13, max(12, (W - PX - 36) * p[i] / mx), 10, 5, s.rk(i), 1)
            col = (.45, .5, .6) if ol else BEY; m_ = y + hY / 2 - 4; s.yaz("✕" if False else str(r.index(i) + 1) if not ol else "–", PX + 48, m_, 28, KIR if teh else col)
            s.bayrak(i, PX + 100, m_, 46, .4 if ol else 1) if s.bay else s.kut(PX + 78, m_ - 15, 40, 30, 8, s.rk(i), .35 if ol else 1, BEY, 2)
            s.yaz(s.ad(i), PX + 136, m_, 31, col, an=0, mx=215); s.yaz("ELENDİ" if ol else f"%{100 * p[i] / top:.1f}".replace(".", ","), W - 34, m_, 25 if ol else 30, KIR if ol else ALT, .7 if ol else 1, an=1)
    def cark(s, T, t, aday, v, bas, alt_, sure=4.6):
        u = T - t; a = eo(u / .3) * (1 - eo((u - sure - 1.6) / .3)); c = s.c
        if a <= 0: return
        if len(aday) > 12: rg = np.random.default_rng(v); aday = [x for x in rg.permutation(aday) if x != v][:11] + [v]; aday = [int(x) for x in rg.permutation(aday)]
        n = len(aday); q = 2 * math.pi / n; k = aday.index(v); son = -math.pi / 2 - (k + .5) * q; d = son - 2 * math.pi * 5 * (1 - cl(u / sure)) ** 3; R = 285 * (.6 + .4 * back(u / .35)); cx, cy = PX / 2, 575
        c.set_source_rgba(.01, .02, .05, .62 * a); c.rectangle(0, 0, PX, H); c.fill(); s.yaz(bas, cx, 205, 76, ALT, a, ol=14, mx=1250)
        for j, i in enumerate(aday):
            c.new_path(); c.move_to(cx, cy); c.arc(cx, cy, R, d + j * q, d + (j + 1) * q); c.close_path(); c.set_source_rgba(*s.rk(i), a); c.fill_preserve(); c.set_source_rgba(1, 1, 1, a); c.set_line_width(4); c.stroke()
            c.save(); c.translate(cx, cy); c.rotate(d + (j + .5) * q); s.yaz(s.ad(i), R - 18, 0, min(40, R * q * .42), BEY, a, an=1, ol=7, mx=R * .66); c.restore()
        c.arc(cx, cy, 34, 0, 7); c.set_source_rgba(1, 1, 1, a); c.fill(); c.move_to(cx - 28, cy - R - 34); c.line_to(cx + 28, cy - R - 34); c.line_to(cx, cy - R + 22); c.close_path(); c.set_source_rgba(*KIR, a); c.fill_preserve(); c.set_source_rgba(1, 1, 1, a); c.set_line_width(5); c.stroke()
        if u > sure: b = back((u - sure) / .3); s.kut(cx - 430 * b, cy - 85 * b, 860 * b, 170 * b, 26, SY, .96 * a, s.rk(v), 9); s.yaz(s.ad(v), cx, cy - 26, 82 * b, BEY, a, mx=780); s.yaz(alt_, cx, cy + 46, 42 * b, ALT, a, mx=780)
    def olaylar(s, T):
        S = s.V.S; cx = PX / 2
        for t, tip, x in S.olay:
            u = T - t
            if tip == "elendi" and 0 <= u < 3 and x[1] > 1:
                a = 1 - eo((u - 2.7) / .3); b = 1.5 - .5 * eo(u / .18); v = x[0]; m = s.ad(v[0]) if len(v) == 1 else f"{len(v)} {'İL' if s.h.tur == 'il' else 'ÜLKE'} BİRDEN"; y = 300; g = max(520, min(1150, s.tw(m, 100) + 120)); s.kut(cx - g / 2 * b, y - 105 * b, g * b, 210 * b, 26, (.55, .04, .08), .94 * a, BEY, 7); s.yaz(m, cx, y - 34, 100 * b, BEY, a, mx=g - 60); s.yaz("ELENDİ!", cx, y + 56, 62 * b, ALT, a)
                if len(v) > 1: ad_ = ", ".join(s.ad(i) for i in v[:6]) + (" …" if len(v) > 6 else ""); s.kut(cx - 560, y + 118, 1120, 52, 14, SY, .9 * a); s.yaz(ad_, cx, y + 144, 27, BEY, a, f=F2, mx=1080)
            if tip == "cark" and 0 <= u < 6.6: s.cark(T, t, x[2], x[0], "KADER ÇARKI", "2X HÜCUM GÜCÜ" if x[1] == "hucum" else "KALKAN: 13 SANİYE")
            if tip == "donus" and 0 <= u < 7.4: s.cark(T, t, x[1], x[0], "GERİ DÖNÜŞ ÇARKI", "OYUNA GERİ DÖNDÜ!", 5.0)
            if tip == "cark" and 5.2 < u < 18.2: v = x[0]; s.kut(24, 116, 430, 62, 16, SY, .9, s.rk(v), 5); s.yaz(f"{'2X HÜCUM' if x[1] == 'hucum' else 'KALKAN'}: {s.ad(v)}", 44, 147, 32, ALT, an=0, mx=310); s.yaz(f"{math.ceil(18.2 - u)}", 428, 147, 36, BEY, an=1)
            if tip == "sampiyon" and u >= 0:
                b = back(u / .4); rg = np.random.default_rng(4)
                for q in range(130): X, Y, v, w = rg.uniform(0, PX), rg.uniform(-900, 0), rg.uniform(170, 380), rg.uniform(10, 20); Y = (Y + v * u) % 1150 - 40; s.c.save(); s.c.translate(X + 26 * math.sin(u * 2 + q), Y); s.c.rotate(u * 3 + q); s.c.rectangle(-w / 2, -w / 4, w, w / 2); s.c.set_source_rgb(*[z / 255 for z in PAL[q % len(PAL)]]); s.c.fill(); s.c.restore()
                s.kut(cx - 520 * b, 178, 1040 * b, 250, 34, SY, .95, ALT, 10); s.yaz("ŞAMPİYON", cx, 232, 58 * b, ALT); s.yaz(s.ad(x), cx, 340, 150 * b, BEY, mx=940); s.tac(cx, 140, 92 * b)
                if u > 7.5: y = 640; s.kut(cx - 450, y, 900, 180, 26, (.8, .1, .16), .96 * eo((u - 7.5) / .3)); s.yaz(s.V.kart[0], cx, y + 58, 48, BEY, mx=850); s.yaz(s.V.kart[1], cx, y + 126, 44, ALT, mx=850)
        if s.kalan() == 2 and s.son:
            p = S.pay[s.f]; r = sorted(np.nonzero(p)[0]); o = p[r[0]] / (p[r[0]] + p[r[1]]); s.kut(60, 122, 1300, 74, 20, SY, .9); s.kut(70, 132, 1280 * o, 54, 14, s.rk(r[0])); s.kut(70 + 1280 * o, 132, 1280 * (1 - o), 54, 14, s.rk(r[1])); s.yaz(s.ad(r[0]) + f"  %{100 * o:.0f}", 90, 159, 36, BEY, an=0, ol=7); s.yaz(f"%{100 - 100 * o:.0f}  " + s.ad(r[1]), 1330, 159, 36, BEY, an=1, ol=7)
        if s.son and 0 < s.son[2] - T <= 3 and s.kalan() > 1: k = math.ceil(s.son[2] - T); f = 1 - (s.son[2] - T) % 1; s.yaz(str(k), cx, 560, 330 * (1.25 - .25 * eo(f * 4)), KIR, .85 * (1 - f * .5), ol=20)
        if T < S.giris: a = 1 - eo((T - S.giris + .35) / .35); b = back(T / .35); s.kut(cx - 600, 380, 1200, 270, 34, SY, .9 * a); s.yaz(s.V.kanca[0], cx, 466, 112 * b, BEY, a, mx=1100); s.yaz(s.V.kanca[1], cx, 584, 74 * back((T - .7) / .35), ALT, a, mx=1100)
    def alt(s, T):
        for a, b, m in s.sozler:
            if a <= T < b + .25:
                w = m.split(); g = s.tw(m, 34, F2)
                L = [m] if g < 1250 else [" ".join(w[:(len(w) + 1) // 2]), " ".join(w[(len(w) + 1) // 2:])]; g = min(1300, max(s.tw(x, 34, F2) for x in L)) + 56; hh = 26 + 44 * len(L); s.kut(PX / 2 - g / 2, 1058 - hh, g, hh, 18, (.02, .03, .06), .88); [s.yaz(x, PX / 2, 1058 - hh + 35 + 44 * j, 34, BEY, f=F2, mx=1300) for j, x in enumerate(L)]; break
