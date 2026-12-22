# Fetih motoru (23 Ara 2026, Levent: "Türkiye'nin bölgeleri savaşıyor → bitince illeri; dünya kıtaları → bitince ülkeler").
# Kural tek cümle: sınırlar canlı savaşır; KUM SAATİ bitince en küçük toprağı kalan elenir, toprağı komşularına dağılır. Sonuç önceden belli değildir (tohum).
import json, math, os
import cv2, numpy as np
KOK = os.path.dirname(os.path.abspath(__file__)); FPS = 30


class Harita:
    def __init__(s, ad):
        d = json.load(open(f"{KOK}/veri/{ad}.json", encoding="utf-8")); s.__dict__.update(d); s.hm = cv2.imread(f"{KOK}/veri/{ad}.png", -1).astype(np.uint16); s.cev = cv2.imread(f"{KOK}/veri/{ad}_c.png", 0)
        s.H = np.array(s.hucre, np.float32); s.S0 = np.array(s.sahip, np.int32); s.N = len(s.H); s.M = len(s.uye); s.alan = np.bincount(s.hm.ravel(), minlength=s.N + 1)[1:].astype(np.float32)
        k = [[] for _ in range(s.N)]
        for a, b in s.komsu: k[a].append(b); k[b].append(a)
        D = max(map(len, k)); s.derece = np.array([len(x) for x in k]); s.K = np.array([x + [-1] * (D - len(x)) for x in k], np.int32)


def turlar(M, hedef):
    """[(süre, kaç kişi elenir)] — hedef: toplam saniye. Kalabalıkta toplu, sonlarda tek tek"""
    k, L = M, []
    while k > 1: e = max(1, int(k * (.10 if M < 100 else .14))) if k > 12 else 1; L.append(e); k -= e
    T = max(24., min(62., (hedef - 25) / (len(L) + .1))); return [(T * (.92 if i == 0 and T > 40 else 1.25 if i == 0 else 1.), e) for i, e in enumerate(L)]


class Savas:
    """bütün oyunu önceden oynatır: her karede sahip değişimleri + olay listesi"""
    BARIS = [("ru", "ua"), ("il", "ps"), ("am", "az"), ("in", "pk"), ("kr", "kp"), ("cn", "tw"), ("rs", "xk"), ("cy", "cyn"), ("il", "lb"), ("il", "ir"), ("il", "sy"), ("gr", "tr"), ("cy", "tr"), ("am", "tr"), ("tr", "cyn")]     # gerçek gerginlikler: birbirine saldırmaz

    def __init__(s, h, tohum, hedef, donus=True):
        rg = s.rg = np.random.default_rng(tohum); s.h = h; M, N = h.M, h.N; A = h.alan; own = h.S0.copy(); canli = np.ones(M, bool); form = rg.normal(0, .35, M); guc = np.zeros(M); kalkan = np.zeros(M)
        kod = {u[0]: i for i, u in enumerate(h.uye)}; bar = np.zeros((M, M), bool)
        if h.tur == "ulke":
            for a, b in s.BARIS:
                if a in kod and b in kod: bar[kod[a], kod[b]] = bar[kod[b], kod[a]] = True
        s.olay, s.fark, s.pay = [], [], []; ilk = np.bincount(own, A, M); ort = A.sum() / M; f = 0; t = 0.; T = turlar(M, hedef); eleme = []; HZ = max(120, N // 9); dus = {}; s.saat = []; lider = -1; lid_t = -99
        def fetih(hedefh, yeni):
            own[hedefh] = yeni; return hedefh
        donecek = max(4, M // 3) if donus and M > 6 else -1; tn = 0; cark_t = 26.
        s.giris = 4.0; bas = s.giris; i = 0
        while i < len(T):
            sure, e = T[i]; bit = bas + sure; s.saat.append((bas, bit, e)); s.olay.append((bas, "tur", i + 1)); uyari = False
            while t < bit:
                t = f / FPS; deg = []; al = np.bincount(own, A, M)
                if t >= s.giris:
                    if f % 15 == 0: form += -.035 * form + rg.normal(0, .15, M)
                    kc = canli.sum(); o2 = A.sum() / max(1, kc); g = .95 if i == 0 else .42 if kc > 2 else .12
                    p = np.exp(form) * np.clip(o2 / np.maximum(al, 1), .04, 30) ** g * np.where(guc > t, 2.6, 1.); p = np.where(al < A.mean() * 7, p * 5, p); de = p * np.where(kalkan > t, 6., 1.)
                    c = rg.integers(0, N, HZ); k = h.K[c, (rg.random(HZ) * h.derece[c]).astype(int)]; a, b = own[c], own[k]; m = (a != b); c, k, a, b = c[m], k[m], a[m], b[m]
                    if len(c):
                        nb = h.K[k]; no = np.where(nb >= 0, own[nb], -1); des = (no == a[:, None]).sum(1) / h.derece[k]; sav = (no == b[:, None]).sum(1) / h.derece[k]
                        q = p[a] / (p[a] + de[b]); q = np.clip(1.5 * q ** 2.2 * (.25 + 1.6 * des) * (1.35 - .9 * sav), 0, .95); q[~canli[b]] = 1.; q[~canli[a]] = 0; q[bar[a, b] & canli[b]] = 0; q[canli[b] & (np.bincount(own, minlength=M)[b] <= 5)] = 0      # süre dolmadan kimse haritadan silinmez
                        m = rg.random(len(c)) < q; k, a = k[m], a[m]; own[k] = a; deg += list(zip(k.tolist(), a.tolist()))
                    for v in [v for v in dus]:      # elenenin toprağı komşulara akar
                        ic = np.nonzero(own == v)[0]
                        if not len(ic): dus.pop(v); continue
                        nb = h.K[ic]; no = np.where(nb >= 0, own[nb], -1); ok = (no >= 0) & canli[np.maximum(no, 0)]; var = ok.any(1)
                        zor = t - dus[v] > 2.6
                        for j in np.nonzero(var & (rg.random(len(ic)) < (.16 if not zor else .7)))[0]: y = int(rg.choice(no[j][ok[j]])); own[ic[j]] = y; deg.append((int(ic[j]), y))
                    if f % 6 == 0:
                        L = int(np.argmax(np.where(canli, al, -1)))
                        if L != lider and t - lid_t > 9 and al[L] > 1.03 * (al[lider] if lider >= 0 else 0): s.olay.append((t, "lider", L)); lider = L; lid_t = t
                    # kader çarkı: her turun ortasında, son turlara doğru biraz seyrek
                    if t > cark_t and bit - t > 15 and t - bas > 6 and kc > 2 and not dus:
                        ad_ = np.nonzero(canli)[0]; w = 1 / np.sqrt(np.maximum(al[ad_], 1)); v = int(rg.choice(ad_, p=w / w.sum())); tip = "hucum" if rg.random() < .68 else "kalkan"; s.olay.append((t, "cark", (v, tip, [int(x) for x in ad_])))
                        cark_t = t + max(48., sure * 1.6); (guc if tip == "hucum" else kalkan)[v] = 0; s.bek = (t + 5.2, v, tip)
                    if getattr(s, "bek", None) and t >= s.bek[0]: _, v, tip = s.bek; (guc if tip == "hucum" else kalkan)[v] = t + 13; s.bek = None
                    if not uyari and bit - t <= 10: uyari = True; r = sorted(np.nonzero(canli)[0], key=lambda v: al[v]); s.olay.append((t, "tehlike", [int(v) for v in r[:max(2, e + 1)]]))
                s.fark.append(deg); s.pay.append(np.where(canli, al, 0).astype(np.float32)); f += 1; t = f / FPS
            al = np.bincount(own, A, M); r = sorted(np.nonzero(canli)[0], key=lambda v: al[v])[:e]
            for v in r: canli[v] = False; dus[int(v)] = t; eleme.append(int(v))
            s.olay.append((t, "elendi", ([int(v) for v in r], int(canli.sum())))); form[~canli] = 0; bas = t; i += 1
            if canli.sum() == 1: break
            if canli.sum() <= donecek and i < len(T) and t > 90:      # tek seferlik geri dönüş
                donecek = -1; ad_ = eleme[-min(8, len(eleme)):]; v = int(rg.choice(ad_[:-1] if len(ad_) > 1 else ad_)); s.olay.append((t + 3.4, "donus", (v, [int(x) for x in ad_])))
                for _ in range(int(9.2 * FPS)):     # çark dönerken toprak dağılımı biter, savaş durur
                    t = f / FPS; deg = []
                    for w in list(dus):
                        ic = np.nonzero(own == w)[0]
                        if not len(ic): dus.pop(w); continue
                        nb = h.K[ic]; no = np.where(nb >= 0, own[nb], -1); ok = (no >= 0) & canli[np.maximum(no, 0)]
                        for j in np.nonzero(ok.any(1) & (rg.random(len(ic)) < .2))[0]: y = int(rg.choice(no[j][ok[j]])); own[ic[j]] = y; deg.append((int(ic[j]), y))
                    s.fark.append(deg); s.pay.append(np.where(canli, np.bincount(own, A, M), 0).astype(np.float32)); f += 1
                t = f / FPS; ev = np.nonzero(h.S0 == v)[0]; mrk = h.H[ev].mean(0); hd = A.sum() / (canli.sum() + 1) * .8; sir = np.argsort(((h.H - mrk) ** 2).sum(1)); n = int(np.searchsorted(np.cumsum(A[sir]), hd)) + 1; sec = sir[:n]; own[sec] = v; canli[v] = True; eleme.remove(v); form[v] = .5; s.fark[-1] = s.fark[-1] + [(int(x), v) for x in sec]; T.insert(i, (T[i][0], 1)); bas = t; s.olay.append((t, "dondu", v))
        s.sampiyon = int(np.nonzero(canli)[0][0]); s.eleme = eleme + [s.sampiyon]; s.olay.append((t, "sampiyon", s.sampiyon)); kal = np.nonzero(own != s.sampiyon)[0]; mrk = h.H[own == s.sampiyon].mean(0); dd = np.sqrt(((h.H[kal] - mrk) ** 2).sum(1)); dd = dd / (dd.max() + 1e-6) if len(dd) else dd
        s.bit = t; n = int(16 * FPS)
        for j in range(n):
            u = j / FPS / 3.2; x = kal[(dd <= u) & (dd > u - 1 / FPS / 3.2)] if j else kal[dd <= 0]; own[x] = s.sampiyon; s.fark.append([(int(v), s.sampiyon) for v in x]); s.pay.append(np.where(canli, np.bincount(own, A, M), 0).astype(np.float32))
        s.kare = len(s.fark); s.sure = s.kare / FPS; s.olay.sort(key=lambda o: o[0]); s.alan0 = ilk
