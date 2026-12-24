# İlçe Savaşı: dikey kısa video (TikTok öncelikli). Bir ilin (ya da iki ilin) ilçeleri tek haritada canlı sınır savaşı yapar; her kum saatinde en küçükler elenir.
# 24 Ara 2026 ölçümü: 81 ilin TikTok videosunda en çok izlenenler Diyarbakır 24B, K.Maraş 17B, Konya 16B, Hatay 14B, Erzurum 11B. Kurallar:
#   ilk saniyede hareket başlar · sonuç yazıda söylenmez · ilçe adları doğru harflerle · her ilçenin adı haritada görünür.
#   python savas/ilce.py <harita> [kare sn sn ...]     TOHUM=sayı (boş = en heyecanlı maç seçilir)   SESSIZ_TEST=1: spikersiz
import hashlib, json, math, os, subprocess, sys
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURA); OUT = os.path.join(BURA, "out"); sys.path[:0] = [BURA, KOK, os.path.join(KOK, "yeni_format"), os.path.join(KOK, "golge")]
import cv2, numpy as np, cairocffi as cairo
import fetih, cizer as cz
from cizer import Cizer, ALT, KIR, BEY, SY, PAL, F2, cl, eo, back
from bilgi import ek
W, H, FPS = 1080, 1920, 30; MX, MY = 40, 318; cz.PX, cz.W = W, W; SESSIZ = bool(os.environ.get("SESSIZ_TEST"))
ust_ = lambda s: s.replace("i", "İ").replace("ı", "I").upper()


class Harita(fetih.Harita):
    def __init__(s, ad):
        d = json.load(open(f"{BURA}/ilce/{ad}.json", encoding="utf-8")); s.__dict__.update(d); s.hm = cv2.imread(f"{BURA}/ilce/{ad}.png", -1).astype(np.uint16); s.cev = cv2.imread(f"{BURA}/ilce/{ad}_c.png", 0)
        s.H = np.array(s.hucre, np.float32); s.S0 = np.array(s.sahip, np.int32); s.N = len(s.H); s.M = len(s.uye); s.alan = np.bincount(s.hm.ravel(), minlength=s.N + 1)[1:].astype(np.float32)
        k = [[] for _ in range(s.N)]
        for a, b in s.komsu: k[a].append(b); k[b].append(a)
        D = max(map(len, k)); s.derece = np.array([len(x) for x in k]); s.K = np.array([x + [-1] * (D - len(x)) for x in k], np.int32)


def turlar(M):
    k, L = M, []
    while k > 1: e = min(k - 4, max(1, round(k * .27))) if k > 5 else 1; L.append(e); k -= e
    T = [6.2] * len(L); T[0] = 8.; T[-1] = 7.5
    if len(L) > 1: T[-2] = 6.6
    return list(zip(T, L))


class Oyun:
    """fetih.Savas'ın kısa hâli: çark yok, ilk kareden itibaren savaş. Olaylar: tehlike, elendi, lider, sampiyon"""
    def __init__(s, h, tohum):
        rg = np.random.default_rng(tohum); s.h = h; M, N = h.M, h.N; A = h.alan; own = h.S0.copy(); canli = np.ones(M, bool); form = rg.normal(0, .45, M); s.olay, s.fark, s.pay, s.saat = [], [], [], []; s.giris = 0.; s.alan0 = np.bincount(own, A, M)
        HZ = N // 5; T = turlar(M); f = 0; bas = 0.; dus = {}; eleme = []; lider = -1; lt = 0; say = np.zeros(0)
        for i, (sure, e) in enumerate(T):
            bit = bas + sure; s.saat.append((bas, bit, e)); uy = False
            while f / FPS < bit:
                t = f / FPS; deg = []; al = np.bincount(own, A, M)
                if f % 12 == 0: form += -.05 * form + rg.normal(0, .20, M)
                kc = canli.sum(); o2 = A.sum() / kc; g = .80 if i == 0 else .40 if kc > 2 else .10; p = np.exp(form) * np.clip(o2 / np.maximum(al, 1), .04, 30) ** g
                c = rg.integers(0, N, HZ); k = h.K[c, (rg.random(HZ) * h.derece[c]).astype(int)]; a, b = own[c], own[k]; m = a != b; c, k, a, b = c[m], k[m], a[m], b[m]
                if len(c):
                    nb = h.K[k]; no = np.where(nb >= 0, own[nb], -1); des = (no == a[:, None]).sum(1) / h.derece[k]; sav = (no == b[:, None]).sum(1) / h.derece[k]
                    q = p[a] / (p[a] + p[b]); q = np.clip(1.5 * q ** 2.2 * (.25 + 1.6 * des) * (1.35 - .9 * sav), 0, .95); q[~canli[b]] = 1.; q[~canli[a]] = 0; q[canli[b] & (np.bincount(own, minlength=M)[b] <= 5)] = 0
                    m = rg.random(len(c)) < q; k, a = k[m], a[m]; own[k] = a; deg += list(zip(k.tolist(), a.tolist()))
                for v in list(dus):
                    ic = np.nonzero(own == v)[0]
                    if not len(ic): dus.pop(v); continue
                    nb = h.K[ic]; no = np.where(nb >= 0, own[nb], -1); ok = (no >= 0) & canli[np.maximum(no, 0)]
                    for j in np.nonzero(ok.any(1) & (rg.random(len(ic)) < (.22 if t - dus[v] < 1.4 else .75)))[0]: y = int(rg.choice(no[j][ok[j]])); own[ic[j]] = y; deg.append((int(ic[j]), y))
                L = int(np.argmax(np.where(canli, al, -1)))
                if L != lider and t - lt > 2.5 and al[L] > 1.04 * (al[lider] if lider >= 0 else 0): s.olay.append((t, "lider", L)); lider = L; lt = t
                if not uy and bit - t <= 3.2: uy = True; s.olay.append((t, "tehlike", [int(v) for v in sorted(np.nonzero(canli)[0], key=lambda v: al[v])[:e + 1]]))
                s.fark.append(deg); s.pay.append(np.where(canli, al, 0).astype(np.float32)); f += 1
            al = np.bincount(own, A, M); r = sorted(np.nonzero(canli)[0], key=lambda v: al[v])[:e]; t = f / FPS
            if i == len(T) - 1: s.yakin = float(al[r[0]] / al.sum())
            for v in r: canli[v] = False; dus[int(v)] = t; eleme.append(int(v))
            s.olay.append((t, "elendi", ([int(v) for v in r], int(canli.sum())))); bas = t
        s.sampiyon = int(np.nonzero(canli)[0][0]); s.eleme = eleme + [s.sampiyon]; s.bit = t; s.olay.append((t, "sampiyon", s.sampiyon)); kal = np.nonzero(own != s.sampiyon)[0]; mrk = h.H[own == s.sampiyon].mean(0); dd = np.sqrt(((h.H[kal] - mrk) ** 2).sum(1)); dd = dd / (dd.max() + 1e-6) if len(dd) else dd
        for j in range(int(5.4 * FPS)):
            u = j / FPS / 1.6; x = kal[(dd <= u) & (dd > u - 1 / FPS / 1.6)] if j else kal[dd <= 0]; own[x] = s.sampiyon; s.fark.append([(int(v), s.sampiyon) for v in x]); s.pay.append(np.where(canli, np.bincount(own, A, M), 0).astype(np.float32))
        s.kare = len(s.fark); s.sure = s.kare / FPS; s.olay.sort(key=lambda o: o[0])
        yari = s.pay[int(s.bit * 15)]; sr = int((yari > yari[s.sampiyon]).sum()); s.puan = sum(1 for o in s.olay if o[1] == "lider") + 6 * min(.5, s.yakin) * 2 + min(3, sr) * 1.2 + (s.alan0[s.sampiyon] < A.sum() / M) * .8      # el değiştiren liderlik + çekişmeli final + geriden gelen


def sec_tohum(h, n=36):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(os.cpu_count()) as hv: P = list(hv.map(_puan, [(h.ad, 1000 + i) for i in range(n)]))
    P.sort(key=lambda a: -a[0]); print("en heyecanlı maçlar:", [(round(p, 1), t, h.uye[k][1]) for p, t, k in P[:5]]); return P[0][1]
def _puan(a): o = Oyun(Harita(a[0]), a[1]); return o.puan, a[1], o.sampiyon


class Video:
    def __init__(s, ad, tohum=None):
        s.ad = ad; s.h = Harita(ad); s.tohum = tohum or sec_tohum(s.h); s.S = Oyun(s.h, s.tohum); s.cift = len(s.h.iller) == 2; s.il = [i for i in s.h.iller]


class Dikey(Cizer):
    def __init__(s, V):
        cz.H, cz.MH = H, H; h = V.h; super().__init__(V); s.kam = [h.w / 2, h.h / 2, 1.]; s.A = np.float32([[1, 0, MX], [0, 1, MY]])
        g = np.linspace(0, 1, H)[:, None, None]; s.zem = np.repeat((np.array([70, 40, 26]) * (1 - g) + np.array([26, 14, 8]) * g), W, 1).astype(np.uint8)
        v = s.zv = cv2.warpAffine(h.hm, s.A, (W, H), flags=cv2.INTER_NEAREST, borderValue=0); kara = s.zk = (v > 0).astype(np.uint8); m = s.taban_im = s.zem.copy(); s.ys = slice(MY - 10, MY + h.h + 26)
        c = cv2.warpAffine(h.cev, s.A, (W, H), flags=cv2.INTER_LINEAR); c = cv2.GaussianBlur(c, (0, 0), 1.2); y_, x_ = np.mgrid[0:H, 0:W].astype(np.float32); so = np.clip(np.minimum(np.minimum(x_ - MX, MX + h.w - x_), np.minimum(y_ - MY, MY + h.h - y_)) / 95, 0, 1); c = (c * so).astype(np.uint8); m[:] = cv2.add(cv2.multiply(m, cv2.cvtColor(255 - c // 3, cv2.COLOR_GRAY2BGR), scale=1 / 255), cv2.cvtColor((c * .13).astype(np.uint8), cv2.COLOR_GRAY2BGR))
        gl = np.zeros_like(kara); gl[14:] = kara[:-14]; gl = cv2.dilate(gl, np.ones((14, 1), np.uint8), anchor=(0, 13)); m[(gl > 0) & (kara == 0)] = (20, 11, 6)
        if V.cift:      # iki il: bir taraf sıcak, bir taraf soğuk renkler
            sic = [(230, 57, 70), (255, 120, 40), (255, 183, 3), (210, 80, 60), (255, 105, 130), (240, 150, 40), (190, 50, 70), (255, 90, 90)]; sog = [(38, 132, 255), (0, 200, 200), (100, 110, 255), (90, 190, 255), (60, 100, 200), (0, 150, 170), (130, 120, 255), (40, 170, 220)]; rg = np.random.default_rng(2); say = [0, 0]
            for i in range(h.M): t = h.takim[i]; s.renk[i] = np.clip(np.array((sic, sog)[t][say[t] % 8]) + rg.integers(-14, 15, 3), 20, 255); say[t] += 1
        s.konum()
    def ilerle(s, f):
        while s.f < f:
            s.f += 1; s.par *= .88
            for c, y in s.V.S.fark[s.f]: s.own[c] = y; s.par[c] = 1
            if s.f % 4 == 0: s.konum()
    def kare(s, f):
        s.ilerle(f); h, S = s.h, s.V.S; T = f / FPS; C = s.renk[s.own] * s.dok[:, None]; C = C + (255 - C) * (s.par * .62)[:, None]; son = next(((i, a, b, e) for i, (a, b, e) in enumerate(S.saat) if a <= T < b), None); s.son = son
        if son and son[2] - T < 3.2 and s.kalan() > 1:      # tehlikedekiler yanıp söner
            t = next((x for q, tip, x in reversed(S.olay) if tip == "tehlike" and q <= T), []); r = [i for i in t if S.pay[s.f][i] > 0][:son[3]]; k = .5 + .5 * math.sin(T * 15); m = np.isin(s.own, r); C[m] = C[m] * (1 - .55 * k) + np.array([255, 30, 40]) * .55 * k
        L = np.zeros((h.N + 1, 4), np.uint8); L[1:, :3] = np.clip(C, 0, 255)[:, ::-1]; ow = np.zeros(h.N + 1, np.int16); ow[1:] = s.own + 1; im = s.taban_im.copy(); Y = s.ys; v, kara = s.zv[Y], s.zk[Y]; m = im[Y]
        bo = cv2.cvtColor(L.view(np.uint32).ravel().take(v).view(np.uint8).reshape(v.shape[0], W, 4), cv2.COLOR_BGRA2BGR); m[:] = cv2.copyTo(bo, kara, m.copy()); o = ow.take(v); e = np.zeros(v.shape, np.uint8); np.not_equal(o[:, 1:], o[:, :-1], out=e[:, 1:].view(bool)); e[1:] |= (o[1:] != o[:-1]); e *= 255
        e = cv2.GaussianBlur(cv2.dilate(e, np.ones((3, 3), np.uint8)), (3, 3), 0); m[:] = cv2.add(cv2.multiply(m, cv2.cvtColor(255 - e, cv2.COLOR_GRAY2BGR), scale=1 / 255), cv2.cvtColor(e, cv2.COLOR_GRAY2BGR))
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); s.c = cairo.Context(sf); s.etiketler(T); s.baslik(T); s.pano(T); s.olaylar(T); s.altyazi(T); sf.flush(); fg = np.frombuffer(sf.get_data(), np.uint8).reshape(H, W, 4); im = cv2.add(cv2.multiply(im, cv2.cvtColor(255 - fg[..., 3], cv2.COLOR_GRAY2BGR), scale=1 / 255), fg[..., :3])
        d = min([T - t for t, tip, _ in S.olay if tip == "elendi" and T >= t] + [9])
        if d < .30: k = 1 - d / .30; im = cv2.convertScaleAbs(im, alpha=1 + .35 * k, beta=26 * k); q = int(11 * k * math.sin(d * 90)); im = np.roll(im, q, 1) if q else im
        return im
    def baslik(s, T):
        V = s.V; n = s.h.M
        if V.cift: a, b = [ust_(x) for x in V.il]; s.yaz(a, 350, 170, 84, (1., .52, .36), ol=16, mx=560); s.yaz("VS", 640, 170, 46, BEY, ol=10); s.yaz(b, 880, 170, 84, (.45, .75, 1.), ol=16, mx=380)
        else: s.yaz(ust_(V.il[0]), 540, 168, 138, ALT, ol=20, mx=960)
        s.yaz(f"{n} İLÇE KAPIŞIYOR · SON KALAN KAZANIR", 540, 268, 43, BEY, ol=9, mx=980)
    def pano(s, T):
        S, Y = s.V.S, MY + s.h.h + 30; p = S.pay[min(s.f, S.kare - 1)]; top = max(1, p.sum())
        if s.son:
            i, a, b, e = s.son; k = b - T; ac = k <= 3.2; s.kut(40, Y, 860, 122, 28, SY, .9, KIR if ac else (.3, .4, .6), 5 if ac else 3); s.saat_(T, 104, Y + 61, .56, (T - a) / (b - a), ac); s.yaz(f"{math.ceil(k)}", 214, Y + 61, 96 * (1.42 - .42 * eo((1 - k % 1) * 4) if ac else 1), KIR if ac else ALT, ol=8 if ac else 0)
            if s.kalan() == 2: r = [int(x) for x in np.nonzero(p)[0]]; s.yaz("BÜYÜK FİNAL", 290, Y + 40, 44, ALT, an=0); s.yaz(f"{s.ad(r[0])} – {s.ad(r[1])}", 290, Y + 88, 34, BEY, an=0, mx=590)
            else: s.yaz("EN KÜÇÜK İLÇE ELENECEK" if e == 1 else f"EN KÜÇÜK {e} İLÇE ELENECEK", 290, Y + 40, 38, BEY, an=0, mx=590); s.yaz(f"KALAN {s.kalan()} / {s.h.M}", 290, Y + 88, 34, (.70, .80, .95), an=0)
        r = [int(i) for i in sorted(range(s.h.M), key=lambda i: -p[i]) if p[i] > 0][:3]; Y += 140; mx = p.max() + 1
        for j, i in enumerate(r):
            y = s.py[i] = s.py.get(i, j) + (j - s.py.get(i, j)) * .2; y = Y + 58 * y; s.kut(40, y, 860, 52, 14, (.09, .12, .2), .88); s.kut(40, y, max(30, 860 * p[i] / mx * .98), 52, 14, s.rk(i), .92); s.yaz(f"{j + 1}. {s.ad(i)}", 62, y + 27, 34, BEY, an=0, ol=7, mx=560); s.yaz(f"%{100 * p[i] / top:.0f}", 880, y + 27, 34, BEY, an=1, ol=7)
        for i in list(s.py):
            if i not in r: s.py.pop(i)
        s.yaz("Harita verisi: © OpenStreetMap katkıcıları", 40, Y + 58 * 3 + 16, 19, (.6, .66, .78), .75, an=0, f=F2)
    def saat_(s, T, x, y, q, u, ac):
        s.son, bek = (0, 0, 1, 1), s.son; c = s.c; c.save(); c.translate(x, y); z = q * (1 + (.07 * abs(math.sin(T * 9)) if ac else 0)); c.scale(z, z); kum = KIR if ac else ALT
        def yol(): c.new_path(); c.move_to(-50, -80); c.line_to(50, -80); c.curve_to(50, -30, 7, -22, 7, 0); c.curve_to(7, 22, 50, 30, 50, 80); c.line_to(-50, 80); c.curve_to(-50, 30, -7, 22, -7, 0); c.curve_to(-7, -22, -50, -30, -50, -80); c.close_path()
        yol(); c.set_source_rgba(.75, .88, 1, .16); c.fill(); c.save(); yol(); c.clip(); c.set_source_rgb(*kum); c.rectangle(-60, -72 + 72 * u, 120, 72 * (1 - u)); c.fill(); hy = 74 * u; c.move_to(-60, 82); c.line_to(-60, 82 - hy * .75); c.line_to(0, 82 - hy * 1.08); c.line_to(60, 82 - hy * .75); c.line_to(60, 82); c.close_path(); c.fill(); c.rectangle(-2.5, 0, 5, 80); c.fill(); c.restore()
        yol(); c.set_source_rgb(1, 1, 1); c.set_line_width(6); c.stroke(); [s.kut(-62, Y, 124, 14, 6, (.62, .42, .22)) for Y in (-92, 78)]; c.restore(); s.son = bek
    def olaylar(s, T):
        S = s.V.S; cx = 500; Y = MY + 66
        for t, tip, x in S.olay:
            u = T - t
            if tip == "elendi" and 0 <= u < 1.9 and x[1] > 1:
                a = 1 - eo((u - 1.6) / .3); b = 1.45 - .45 * eo(u / .15); L = [s.ad(i) for i in x[0]]; m = " · ".join(L); g = min(960, max(430, s.tw(m, 62) + 80)); s.kut(cx - g / 2 * b, Y - 74 * b, g * b, 148 * b, 24, (.62, .03, .08), .95 * a, BEY, 6); s.yaz("ELENDİ", cx, Y - 34, 46 * b, ALT, a); s.yaz(m, cx, Y + 26, 62 * b, BEY, a, mx=g - 40)
            if tip == "sampiyon" and u >= 0:
                b = back(u / .35); rg = np.random.default_rng(4)
                for q in range(110): X, Y_, v, w = rg.uniform(0, W), rg.uniform(-900, 0), rg.uniform(500, 900), rg.uniform(12, 24); Y_ = Y_ + v * u; s.c.save(); s.c.translate(X + 26 * math.sin(u * 3 + q), Y_); s.c.rotate(u * 4 + q); s.c.rectangle(-w / 2, -w / 4, w, w / 2); s.c.set_source_rgb(*[z / 255 for z in PAL[q % len(PAL)]]); s.c.fill(); s.c.restore()
                Z = MY + s.h.h / 2; s.kut(540 - 470 * b, Z - 170 * b, 940 * b, 340 * b, 40, SY, .95, ALT, 12); s.tac(540, Z - 186, 120 * b); s.yaz("ŞAMPİYON", 540, Z - 76, 74 * b, ALT); s.yaz(s.ad(x), 540, Z + 50, 150 * b, BEY, mx=860)
                if s.V.cift: s.yaz(ust_(s.V.il[s.h.takim[x]]) + " KAZANDI", 540, Z + 136, 40 * b, (.8, .88, 1))
                if u > 2.6: a = eo((u - 2.6) / .3); s.kut(170, Z + 210, 740, 100, 24, (.85, .12, .18), .97 * a); s.yaz("Sıradaki il hangisi olsun?", 540, Z + 260, 48, BEY, a, mx=690)
    def altyazi(s, T): pass


def sozler(V):
    """spikerin sözleri (sn, metin). Kısa: olaylar 6 sn'de bir geliyor"""
    h, S = V.h, V.S; from anlatim import yaz_sayi; A = lambda i: h.uye[i][1]; n = yaz_sayi(h.M); L = []
    L.append((.05, (f"{ek(V.il[0], 'in')} {n} ilçesi kapışıyor!" if not V.cift else f"{V.il[0]}, {V.il[1]}! {n.capitalize()} ilçe kapışıyor!") + " Kum bitince en küçükler elenir. Son kalan kazanır!"))
    el = ["{} gitti!", "{} elendi!", "{} haritadan silindi!", "{} veda etti!"]; j = 0
    def liste(v): v = [A(x) for x in v]; return v[0] if len(v) == 1 else ", ".join(v[:-1]) + " ve " + v[-1]
    for t, tip, x in S.olay:
        if tip == "elendi" and x[1] > 1:
            v = x[0]; m = el[j % 4].format(liste(v) if len(v) < 4 else f"{yaz_sayi(len(v))} ilçe birden").strip(); m = m[0].replace("i", "İ").upper() + m[1:]; j += 1
            if x[1] == 2: r = [i for i in range(h.M) if S.pay[min(S.kare - 1, int(t * 30) + 40)][i] > 0][:2]; m += f" Büyük final: {A(r[0])}, {A(r[1])}!"
            elif x[1] in (3, 5): m += f" Son {yaz_sayi(x[1])} ilçe!"
            L.append((t + .1, m))
        if tip == "sampiyon": L.append((t + .15, f"Şampiyon {A(x)}!")); L.append((t + 2.7, "Sıradaki il hangisi olsun?"))
    return L


def karistir(V, Y, yol):
    import kit
    from kit import SR, note, hz, sfx_whoosh, sfx_thud, sfx_pop, sfx_tick, sfx_ding
    S = V.S; D = S.sure; m, mz = kit.Mix(D), kit.Mix(D); rg = np.random.default_rng(2)
    for a, b, _, x in Y:
        if x is not None: m.add(x, a)
    t_ = np.arange(int(.28 * SR)) / SR; kick = (np.sin(2 * np.pi * (48 * t_ + 60 * (1 - np.exp(-t_ * 30)) / 30)) * np.exp(-t_ * 13)).astype(np.float32); n_ = int(.16 * SR); sn = (rg.standard_normal(n_) * np.exp(-np.arange(n_) / SR * 26)).astype(np.float32); n2 = int(.05 * SR); hh = (np.diff(rg.standard_normal(n2 + 1)) * np.exp(-np.arange(n2) / SR * 90)).astype(np.float32)
    BPM = 132; q = 60 / BPM; kok = [(45, 0), (45, 0), (41, 1), (43, 1)]
    def olcu(k, tip):
        x = kit.Mix(4 * q + 1.); r, mj = kok[k]; ac = (r + 12, r + 15 + mj, r + 19)
        for b in range(4): x.add(kick * .6, b * q); x.add(hh * .11, (b + .5) * q)
        for b in (1, 3): x.add(sn * .17, b * q)
        if tip == 2: [x.add(sn * (.05 + .006 * j), j * q / 4) for j in range(16)]
        for j in range(8): x.add(note(hz(r - 12), q * .45, "pad", .18, a=.005, r=.08), j * q / 2)
        [x.add(note(hz(z), 4 * q, "pad", .035, a=.05, r=.4), 0) for z in ac]; [x.add(note(hz(ac[z] + 12), .30, "piano", .075, a=.003, r=.2), j * q / 2) for j, z in enumerate((0, 1, 2, 1, 0, 2, 1, 2))]; return x.buf.copy()
    O = {(k, tip): olcu(k, tip) for k in range(4) for tip in (1, 2)}; t = 0.; n = 0
    while t < S.bit - .3: s = next(((a, b) for a, b, _ in S.saat if a <= t + q < b), None); mz.add(O[n % 4, 2 if s and s[1] - t < 3.4 else 1], t); t += 4 * q; n += 1
    [mz.add(note(hz(z), 2.8, "pad", .07, a=.02, r=1.2), S.bit + .05 + j * 2.7) for z in (57, 61, 64, 69) for j in range(2)]
    fx = lambda x, a, v: m.add(x * v, max(0, a)); alk = np.convolve(rg.standard_normal(int(4 * SR)), np.ones(9) / 9, "same").astype(np.float32) * np.exp(-np.linspace(0, 3, int(4 * SR))) * np.minimum(1, np.linspace(0, 30, int(4 * SR))).astype(np.float32); tik = sfx_tick(); fx(sfx_thud(.6), 0, .8); fx(sfx_whoosh(.5), 0, .5)
    for t, tip, x in S.olay:
        if tip == "elendi" and x[1] > 1: fx(sfx_thud(.7), t, 1.); fx(sfx_whoosh(.6), t + .05, .5); [fx(tik, t - j, .9 + .25 * (3 - j)) for j in range(1, 4)]
        elif tip == "lider" and t > 3: fx(sfx_ding(), t, .14)
        elif tip == "sampiyon": [fx(tik, t - j, 1.) for j in range(1, 4)]; fx(sfx_thud(.9), t, 1.); fx(alk, t + .1, .6); [fx(note(hz(z), .5, "piano", .3, a=.003, r=.4), t + .13 * j, .8) for j, z in enumerate((69, 73, 76, 81))]
    hiz = np.array([len(d) for d in S.fark], float); hiz = np.convolve(hiz, np.ones(5) / 5, "same"); g = np.random.default_rng(6)      # sınır kaydıkça hafif "pıt" sesleri: harita canlı duyulur
    for f in range(0, int(S.bit * 30), 5): fx(sfx_pop(300 + 260 * g.random(), .05), f / 30 + g.random() * .1, .05 + .05 * min(1, hiz[f] / 40))
    zf = cv2.blur(np.abs(m.buf).reshape(-1, 1), (1, 6001)).ravel(); sozlu = any(x is not None for *_, x in Y); m.buf[:len(mz.buf)] += mz.buf * (np.where(zf[:len(mz.buf)] > .02, .34, .66).astype(np.float32) if sozlu else .62); m.save(yol + ".ham.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", yol + ".ham.wav", "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false,afade=t=out:st={D - .5:.2f}:d=0.5", "-ar", "48000", "-ac", "2", yol], check=True)


_c = {}
def parca(a):
    ad, tohum, x, y, yol = a; cv2.setNumThreads(1); V = Video(ad, tohum); c = Dikey(V); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-maxrate", "5M", "-bufsize", "10M", "-pix_fmt", "yuv420p", "-g", "60", yol], stdin=subprocess.PIPE)
    for n in range(x, y): p.stdin.write(c.kare(n).tobytes())
    p.stdin.close(); assert p.wait() == 0; return yol


def yazi(V):
    """TikTok/YouTube yazıları: sonuç söylenmez"""
    h = V.h; from bilgi import ek; A = [u[1] for u in h.uye]; b = V.il; et = lambda s: "#" + s.replace(" ", "").replace("'", "").replace("I", "ı").replace("İ", "i").lower()
    if V.cift: bas = f"{b[0]} mı {b[1]} mı? {h.M} ilçe tek haritada kapıştı"; ac = f"{b[0]} ve {ek(b[1], 'in')} {h.M} ilçesi aynı haritada. Son kalan ilçe hangi ilden çıktı? Sen hangi ilçedensin?"
    else: bas = f"{ek(b[0], 'in')} {h.M} ilçesi kapıştı, son kalan hangisi?"; ac = f"Kum saati her bittiğinde en küçük ilçeler elendi. Senin ilçen kaçıncı oldu? Yorumlara yaz."
    tt = f"{bas} 👀 {ac} " + " ".join([et(x) for x in b] + ["#illersavaşı", "#ilçeler", "#harita"]); return dict(ad=V.ad, baslik=bas, aciklama=f"{ac}\n\nKural: Sınırlar canlı savaşır, kum saati bitince en küçük toprağı kalan ilçeler elenir. Maç bir bilgisayar simülasyonudur, gerçekle ilgisi yoktur.\nHarita verisi: © OpenStreetMap katkıcıları (ODbL)", tiktok=tt, etiketler=[x.lower() for x in b] + ["iller savaşı", "ilçeler savaşı", "ilçeler kapışıyor", "türkiye haritası"] + A[:6], sampiyon=A[V.S.sampiyon], tohum=V.tohum, sure=round(V.S.sure, 1))


def kapak(V, yol):
    """TikTok/Instagram kapağı: harita + il adı + soru. Yazılar 3:4 ızgara kırpmasında (y 240-1680) görünür kalır."""
    c = Dikey(V); c.baslik = c.pano = c.olaylar = lambda T: None; DY = 235; im = cv2.warpAffine(c.kare(24), np.float32([[1, 0, 0], [0, 1, DY]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c.c = cairo.Context(sf); n = V.h.M; Z = MY + DY + V.h.h + 40; il = [ust_(x) for x in V.il]
    if V.cift: c.yaz(il[0], 540, 330, 132, (1., .52, .36), ol=22, mx=940); c.yaz("VS", 540, 425, 60, BEY, ol=12); c.yaz(il[1], 540, 520, 132, (.45, .75, 1.), ol=22, mx=940)
    else: c.yaz(il[0], 540, 370, 176, ALT, ol=26, mx=980); c.yaz(f"{n} İLÇE · 1 ŞAMPİYON", 540, 494, 62, BEY, ol=13, mx=960)
    Z = min(Z, 1490); c.kut(90, Z, 900, 176, 30, (.85, .12, .18), .97, BEY, 6); c.yaz("SENİN İLÇEN", 540, Z + 52, 66, BEY, ol=0); c.yaz("KAÇINCI OLDU?", 540, Z + 122, 74, (1., .86, .25), ol=0)
    sf.flush(); fg = np.frombuffer(sf.get_data(), np.uint8).reshape(H, W, 4); im = cv2.add(cv2.multiply(im, cv2.cvtColor(255 - fg[..., 3], cv2.COLOR_GRAY2BGR), scale=1 / 255), fg[..., :3]); cv2.imwrite(yol, im, [1, 93]); return yol


def main():
    ad = sys.argv[1]; os.makedirs(OUT, exist_ok=True); V = Video(ad, int(os.environ.get("TOHUM") or 0) or None); S = V.S; L = sozler(V); print(f"{ad}: {V.h.M} ilçe, {S.sure:.1f} sn, tohum {V.tohum}, final %{100 * S.yakin:.0f}", flush=True)
    if len(sys.argv) > 2 and sys.argv[2] == "metin": [print(f"{t:5.1f} {m}") for t, m in L]; print(json.dumps(yazi(V), ensure_ascii=False, indent=1)); return
    if len(sys.argv) > 2 and sys.argv[2] == "kare":
        c = Dikey(V)
        for t in map(float, sys.argv[3:]): cv2.imwrite(f"{OUT}/ilce_{t:05.1f}.jpg", c.kare(min(S.kare - 1, int(t * 30))), [1, 88])
        return
    if len(sys.argv) > 2 and sys.argv[2] == "kapak": print(kapak(V, f"{OUT}/ilce-{ad}.jpg")); return
    import uret; uret.SESSIZ = SESSIZ; Y = uret.seslendir(L) if not SESSIZ else []; karistir(V, Y, f"{OUT}/i.wav"); n = max(1, os.cpu_count() or 1); bl = [round(S.kare * i / n) for i in range(n + 1)]; D = f"{OUT}/p"; os.makedirs(D, exist_ok=True)
    from multiprocessing import get_context
    with get_context("spawn").Pool(n) as hv: yol = hv.map(parca, [(ad, V.tohum, bl[i], bl[i + 1], os.path.abspath(f"{D}/i{i}.mp4")) for i in range(n)], chunksize=1)
    open(f"{D}/il.txt", "w").writelines(f"file '{y}'\n" for y in yol); cik = f"{OUT}/ilce-{ad}.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{D}/il.txt", "-i", f"{OUT}/i.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", cik], check=True)
    kapak(Video(ad, V.tohum), cik[:-4] + ".jpg"); json.dump(yazi(V), open(cik[:-4] + ".json", "w"), ensure_ascii=False, indent=1); print("tamam", cik, os.path.getsize(cik) // 1000, "KB")
if __name__ == "__main__": main()
