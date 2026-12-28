# -*- coding: utf-8 -*-
# Destekli canlı maç (27 Ara 2026, Levent: "destek sistemi"): maç hazır video değildir, yayın sırasında hesaplanır. Sohbete şehrini yazan ilini güçlendirir.
import collections, inspect, json, math, multiprocessing as mp, os, random, re, subprocess, sys, textwrap, time
from multiprocessing import shared_memory
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURA); sys.path[:0] = [BURA, f"{KOK}/savas", f"{KOK}/yeni_format"]; os.environ["CANLI"] = "1"
import cv2, numpy as np
import fetih, sunucu_yayin as sy
from sunucu_yayin import W, H, FPS, SR, MW, MH, SU_Y, N_SES, cl, yaz
HEDEF = {"turkiye": 1230}; SIRA = ["marmara", "ege", "icanadolu", "akdeniz", "karadeniz", "guneydogu", "doguanadolu", "turkiye"]; HIZ = 25.; TAU = 24.


# ---------------------------------------------------------------- motor
def _kaynak():
    """savas/fetih.py'nin kuralları aynen kullanılır; yalnız her karede durup izleyici desteğini hesaba katar"""
    k = textwrap.dedent(inspect.getsource(fetih.Savas.__init__))
    def d(a, b, n=1):
        nonlocal k
        assert k.count(a) == n, (a, k.count(a)); k = k.replace(a, b)
    d("def __init__(", "def oyna("); d("p = np.where(al < A.mean() * 7, p * 5, p); de =", "p = np.where(al < A.mean() * 7, p * 5, p); p = p * s.destek(t); de =")
    d("s.pay.append(np.where(canli, al, 0).astype(np.float32)); f += 1; t = f / FPS", "s.pay.append(np.where(canli, al, 0).astype(np.float32)); f += 1; t = f / FPS; yield")
    d("s.pay.append(np.where(canli, np.bincount(own, A, M), 0).astype(np.float32)); f += 1", "s.pay.append(np.where(canli, np.bincount(own, A, M), 0).astype(np.float32)); f += 1; yield")
    d("s.fark[-1] = s.fark[-1] + [(int(x), v) for x in sec]", "s.sonra = [(int(x), v) for x in sec]"); d("v = int(rg.choice(ad_[:-1] if len(ad_) > 1 else ad_))", "v = s.donen(rg, ad_[:-1] if len(ad_) > 1 else ad_)")
    d("s.fark.append([(int(v), s.sampiyon) for v in x]); s.pay.append(np.where(canli, np.bincount(own, A, M), 0).astype(np.float32))", "s.fark.append([(int(v), s.sampiyon) for v in x]); s.pay.append(np.where(canli, np.bincount(own, A, M), 0).astype(np.float32)); yield")
    d("s.kare = len(s.fark); s.sure = s.kare / FPS; s.olay.sort(key=lambda o: o[0]); s.alan0 = ilk", "return"); return k
_ns = dict(vars(fetih)); exec(_kaynak(), _ns)


class CanliSavas(fetih.Savas):
    oyna = _ns["oyna"]; giris = 4.; bit = 1e9; sure = 1e9; kare = 10 ** 9; sampiyon = -1
    def __init__(s, h, tohum, hedef): s.olay, s.saat, s.fark, s.pay = [], [], [], []; s.h = h; s.alan0 = np.bincount(h.S0, h.alan, h.M); s.yuk = np.zeros(h.M); s.yt = 0.; s.top = np.zeros(h.M); s.kisi = {}; s.don = np.zeros(h.M); s.sonra = []; s.f = 0; s.g = s.oyna(h, tohum, hedef)
    def carpan(s): return 1 + 1.7 * (1 - np.exp(-s.yuk / 2.6))
    def destek(s, t): s.yuk *= math.exp(-max(0, t - s.yt) / TAU); s.yt = t; return s.carpan()
    def donen(s, rg, L): w = np.array([1 + 1.5 * s.don[i] for i in L]); return int(rg.choice(L, p=w / w.sum()))
    def ver(s, kim, i, guc=1.):
        """izleyicinin desteği. Aynı kişi 25 sn'de bir tam sayılır; peş peşe yazmak az etkiler, herkes aynı haktadır"""
        t = s.f / FPS; o = s.kisi.get(kim, -99); w = guc * (1. if t - o >= HIZ else .15); s.kisi[kim] = t if w >= guc else o; s.top[i] += 1
        if s.pay and s.pay[-1][i] <= 0 and t > 1: s.don[i] += w
        else: s.yuk[i] += w
        return w
    def adim(s):
        """bir kare ilerler → (sahip değişimleri, paylar) ya da None (maç bitti)"""
        try: next(s.g)
        except StopIteration: return None
        s.f += 1; d = s.sonra + s.fark[-1]; s.sonra = []; p = s.pay[-1]; s.fark[-1] = 0
        if len(s.pay) > 400: s.pay[len(s.pay) - 400] = None
        return d, p


class Vitrin:
    """çizer süreçlerinde maçın aynası"""
    giris = 4.; bit = 1e9; sure = 1e9; kare = 10 ** 9; sampiyon = -1
    def __init__(s, h): s.olay, s.saat, s.fark, s.pay = [], [], [], []; s.alan0 = np.bincount(h.S0, h.alan, h.M)
def video(ad):
    """uret.Video'nun yazıları (başlık, sıradaki maç) — maçı önceden oynatmadan"""
    import uret; es = uret.fetih.Savas; uret.fetih.Savas = lambda h, t, g: Vitrin(h)
    try: return uret.Video(ad, 1)
    finally: uret.fetih.Savas = es


def cizici(ad, no, kac, boru, adlar, say):
    """ayrı süreç: her kac karede birini çizer, paylaşılan belleğe koyar; geride kalırsa kare atlar"""
    import cizer; cv2.setNumThreads(1); V = video(ad); S = V.S; ALT = cizer.ALT
    class C(cizer.Cizer):
        dst = None
        def etiketler(s, T):
            super().etiketler(T)
            if s.dst is None: return
            for i in np.argsort(-s.dst)[:6]:
                q = float(s.dst[i]); i = int(i)
                if q < .12 or i not in s.et: continue
                e = s.et[i]; x, y = s.A[0, 0] * e[0] + s.A[0, 2], s.A[1, 1] * e[1] + s.A[1, 2]; b = 26 + 10 * min(1, q); y -= 40 + b * .8 + 4 * math.sin(T * 7 + i); m = f"DESTEK x{1 + q:.1f}".replace(".", ","); g = s.tw(m, b) + 26; x = cl(x, g / 2 + 6, cizer.PX - g / 2 - 6); y = max(130, y); s.kut(x - g / 2, y - b * .75, g, b * 1.5, b * .4, (.10, .62, .28), .95, (1, 1, 1), 3); s.yaz(m, x, y, b)
    c = C(V); B = [shared_memory.SharedMemory(name=a) for a in adlar]; boru.send("hazir"); f = -1; j = 0
    try:
        while True:
            P = [boru.recv()]
            while boru.poll(): P.append(boru.recv())
            for x in P:
                if x is None: return
                fk, py, ol, sa, bit, sz, ds = x; S.fark.append(fk); S.pay.append(py); f += 1
                if f > 700: S.pay[f - 700] = None; S.fark[f - 700] = 0
                if ol is not None: S.olay[:] = ol
                if sa is not None: S.saat[:] = sa
                if bit: S.bit = bit
                if sz is not None: c.sozler = sz
                c.dst = ds
            if f % kac != no and len(P) < 2: c.ilerle(f); continue
            im = cv2.resize(c.kare(f), (MW, MH), interpolation=cv2.INTER_AREA); np.frombuffer(B[j].buf, np.uint8, MW * MH * 3).reshape(MH, MW, 3)[:] = im
            with say.get_lock(): 
                if f > say[0]: say[0] = f; say[1] = no * 3 + j
            j = (j + 1) % 3
    except (EOFError, KeyboardInterrupt): pass


class Ressam:
    def __init__(s, ad, kac=2):
        c = mp.get_context("spawn"); s.kac = kac; s.B = [shared_memory.SharedMemory(create=True, size=MW * MH * 3) for _ in range(3 * kac)]; s.say = c.Array("l", [-1, 0]); s.P = []; s.son = None; s.gor = -1; s.cizilen = 0; s.hz = 0
        for i in range(kac): a, b = c.Pipe(); p = c.Process(target=cizici, args=(ad, i, kac, b, [x.name for x in s.B[3 * i:3 * i + 3]], s.say), daemon=True); p.start(); b.close(); s.P.append((p, a))
    def hazir(s):
        while s.hz < s.kac and s.P[s.hz][1].poll(): s.P[s.hz][1].recv(); s.hz += 1
        return s.hz == s.kac
    def yolla(s, x):
        for p, a in s.P:
            if not p.is_alive(): raise RuntimeError("çizer süreci durdu")
            a.send(x)
    def al(s, K):
        f, j = s.say[0], s.say[1]
        if f > s.gor: K[0:MH, 0:MW] = np.frombuffer(s.B[j].buf, np.uint8, MW * MH * 3).reshape(MH, MW, 3); s.gor = f; s.cizilen += 1
    def kapat(s):
        for p, a in s.P:
            try: a.send(None); a.close()
            except OSError: pass
        for p, _ in s.P: p.join(3); p.is_alive() and p.kill()
        for b in s.B:
            try: b.close()
            except BufferError: pass
            try: b.unlink()
            except FileNotFoundError: pass


# ---------------------------------------------------------------- ses
class Karisim:
    """müzik + efekt + konuşma: kare kare karıştırır, konuşurken müziği kısar"""
    def __init__(s):
        import kit; from kit import note, hz, sfx_whoosh, sfx_thud, sfx_pop, sfx_tick, sfx_ding; s.fx = dict(whoosh=sfx_whoosh(.7), thud=sfx_thud(.8), tik=sfx_tick(), ding=sfx_ding(), pop=sfx_pop(620, .08)); rg = np.random.default_rng(2); n = 12 * SR; s.m = np.zeros(n, np.float32); s.e = np.zeros(n, np.float32); s.n = n; s.p = 0; s.kis = 1.; s.soz = None; s.si = 0
        t_ = np.arange(int(.28 * SR)) / SR; kick = (np.sin(2 * np.pi * (48 * t_ + 60 * (1 - np.exp(-t_ * 30)) / 30)) * np.exp(-t_ * 13)).astype(np.float32); n_ = int(.16 * SR); sn = (rg.standard_normal(n_) * np.exp(-np.arange(n_) / SR * 26)).astype(np.float32); hh = (np.diff(rg.standard_normal(int(.05 * SR) + 1)) * np.exp(-np.arange(int(.05 * SR)) / SR * 90)).astype(np.float32); q = 60 / 122; kok = [(45, 0), (45, 0), (41, 1), (43, 1), (45, 0), (48, 1), (43, 1), (40, 1)]; s.olc = {}; s.ol = 4 * q
        for fin in (0, 1):
            for tip in (0, 1, 2):
                for k in range(8):
                    x = kit.Mix(4 * q + 1.2); r, mj = kok[k]; r += 2 * fin; ac = (r + 12, r + 15 + mj, r + 19)
                    for b in range(4): x.add(kick * .55, b * q); x.add(hh * .10, (b + .5) * q)
                    for b in (1, 3): x.add(sn * .16, b * q)
                    if tip == 2: [x.add(sn * (.05 + .006 * j), j * q / 4) for j in range(16)]
                    for j in range(8): x.add(note(hz(r - 12), q * .45, "pad", .16, a=.005, r=.08), j * q / 2)
                    [x.add(note(hz(z), 4 * q, "pad", .035, a=.05, r=.4), 0) for z in ac]
                    if tip: [x.add(note(hz(ac[z] + 12), .32, "piano", .07, a=.003, r=.2), j * q / 2) for j, z in enumerate((0, 1, 2, 1, 0, 2, 1, 2))]
                    s.olc[k, tip, fin] = x.buf.astype(np.float32).copy()
        a = rg.standard_normal(6 * SR).astype(np.float32); s.fx["alkis"] = (np.convolve(a, np.ones(9) / 9, "same") * np.exp(-np.linspace(0, 3, len(a))) * np.minimum(1, np.linspace(0, 12, len(a))) * (.6 + .4 * np.abs(rg.standard_normal(len(a))))).astype(np.float32); s.nota = lambda z, g=.3: note(hz(z), .5, "piano", g, a=.003, r=.4)
    def _koy(s, B, x, ge, v):
        x = np.asarray(x, np.float32)[:s.n - SR]; i = (s.p + int(ge * SR)) % s.n; k = min(len(x), s.n - i); B[i:i + k] += x[:k] * v
        if k < len(x): B[:len(x) - k] += x[k:] * v
    def efekt(s, ad, ge=0., v=1.): s._koy(s.e, s.fx[ad] if isinstance(ad, str) else ad, max(0, min(ge, 9)), v)
    def olcu(s, k, tip, fin): s._koy(s.m, s.olc[k % 8, tip, fin], 0, 1.)
    def konus(s, x): s.soz, s.si = x, 0
    def al(s):
        """→ (1470 örnek mono karışım, o andaki konuşma parçası ya da None)"""
        i = np.arange(s.p, s.p + N_SES) % s.n; m, e = s.m[i], s.e[i]; s.m[i] = 0; s.e[i] = 0; s.p = (s.p + N_SES) % s.n; z = None
        if s.soz is not None:
            z = s.soz[s.si:s.si + N_SES]; s.si += N_SES
            if s.si >= len(s.soz): s.soz = None
        s.kis += ((.42 if z is not None else 1.) - s.kis) * .12; x = m * 1.05 * s.kis + e * .9
        if z is not None: x = x + np.pad(z, (0, N_SES - len(z))) * 1.45
        return np.tanh(x * 1.15) * .86, z


# ---------------------------------------------------------------- yayın
class Durum:
    """Beyin'in baktığı canlı sıralama"""
    def __init__(s, ad, S, V): s.ad = V.temiz if ad != "turkiye" else "81 il finali"; s.uye = [u[1] for u in V.h.uye]; s.S = S
    bit = property(lambda s: s.S.bit)
    def an(s, t): p = s.S.pay[-1] if s.S.pay else s.S.alan0; return p, [int(i) for i in np.argsort(-p) if p[i] > 0]


BOLGE = {"marmara": "marmara", "ege": "ege", "ic anadolu": "icanadolu", "akdeniz": "akdeniz", "karadeniz": "karadeniz", "guneydogu": "guneydogu", "dogu anadolu": "doguanadolu", "doguanadolu": "doguanadolu", "icanadolu": "icanadolu", "81 il": "turkiye", "final": "turkiye"}
ADI = {"marmara": "Marmara", "ege": "Ege", "icanadolu": "İç Anadolu", "akdeniz": "Akdeniz", "karadeniz": "Karadeniz", "guneydogu": "Güneydoğu", "doguanadolu": "Doğu Anadolu", "turkiye": "81 il finali"}
class DestekYayin(sy.Yayin):
    def __init__(s, sira=None, bekleme=None, hedef=None):
        s.sira = sira or SIRA; s.bekleme = bekleme; s.hedef = hedef; s.V = {a: video(a) for a in set(s.sira) | set(SIRA)}; s.B = sy.Beyin({s.V[a].temiz: {u[1] for u in s.V[a].h.uye} for a in SIRA if a != "turkiye"}); D = json.load(open(f"{sy.KAY}/destek_ses.json")); s.Dm = json.load(open(f"{sy.KAY}/destek_replik.json", encoding="utf-8")); b = open(f"{sy.KAY}/destek_ses.bin", "rb").read(); o = len(s.B.B); s.B.B += b; s.D = {k: "D" + k for k in D}
        for k, (a, n) in D.items(): s.B.V["D" + k] = [a + o, n]
        s.plaka = {u[1]: u[0] for u in s.V["turkiye"].h.uye}; s.yuz = sy.Yuz(W - MW, SU_Y); s.agz = sy.Agiz(); s.Y = sy.Yazici(); s.et = s.Y.etiket(); s.soh = collections.deque(maxlen=9); s.kl = __import__("threading").Lock(); s.dur = __import__("threading").Event(); s.sayac = collections.Counter(); s.kirli = True; s.gelen = collections.deque(); s.K = Karisim(); s.oz = {}; s.kuy = []; s.birikim = collections.Counter(); s.S = None; s.cagir = None; s.id = None; s.okur = []; s.t_yayin = 0.; s.B.mac = None; s.alti = []; s.soz_son = 0.; s.yazi_bit = 0.; s.yazi_en = 0.; s.t = 0.; os.environ['SAHIP_OKU'] = '1'
        for k in [f"dd{i}" for i in range(16)] + [f"k{i}" for i in range(1, 13)]: s.ses_al([k])
    # --- sohbet
    def mesaj(s, ad, m):
        s.sayac["mesaj"] += 1; ad = re.sub(r"^@", "", ad)[:22]
        if sy.KOTU.search(m) or sy.KOTU.search(ad) or not m.strip(): s.sayac["süzülen"] += 1; return
        with s.kl: s.soh.append((ad, m[:110])); s.kirli = True; s.gelen.append((ad, m[:120]))
    def ses_al(s, P):
        """anahtarlar → tek ses dizisi (açılmış hâli saklanır)"""
        X = []
        for k in P:
            k = s.D.get(k, k)
            if k not in s.B.V: continue
            if k not in s.oz: s.oz[k] = s.B.ses(k)
            X += [s.oz[k], np.zeros(int(.10 * SR), np.float32)]
        return np.concatenate(X) if X else None
    def soyle(s, on, P, omur, alt=None, serit=None):
        """on: önem. alt: harita altyazısı, serit: alttaki cevap yazısı"""
        s.kuy.append([on, s.t, s.t + omur, P, alt, serit]); s.kuy.sort(key=lambda q: (-q[0], q[1]))
        while len(s.kuy) > 14: s.kuy.pop()
    def isle(s):
        """sohbeti ana döngüde işler: destek + cevap"""
        while s.gelen:
            with s.kl: ad, m = s.gelen.popleft()
            q = sy.kat(m); u = s.B.bul(m); soru = "?" in m or re.search(r"\b(kacinci|ne zaman|sence|kazanir|yener|neden|nerede)", q); bl = next((v for k, v in BOLGE.items() if k in q), None)
            if bl and re.search(r"ne zaman|kacta|kac dakika|sira|ne vakit|olur mu|sonra", q): s.soyle(2, [], 40, serit=s.program(ad, bl)); continue
            if u and re.search(r"gorusuruz|yalan|hile", q): u = None
            if u:
                k = s.B.mac.uye.index(u) if u in s.B.mac.uye else None; g = s.B.guzel(u); pl = s.plaka[u]; yeni = ad not in s.B.gor; s.B.gor.add(ad); h = (f"Hoş geldin {ad}! " if yeni else f"{ad}, "); i = s.B.ad.get(sy.kat(re.sub(r"[^\w ]|\d|_", " ", ad).split()[0] if re.sub(r"[^\w ]|\d|_", " ", ad).split() else "")); sl = [f"hs{i}"] if yeni and f"hs{i}" in s.B.V else []
                if k is None or s.S is None: s.birikim[u] += 1; y = next((ADI[a] for a in s.sira[s.no:] if a != "turkiye" and u in [z[1] for z in s.V[a].h.uye]), None); s.soyle(2, sl + (["al0"] if not sl else []), 45, serit=h + (f"{g} bu maçta yok. " if s.S is not None else "") + f"Desteğini {g} için yazdım, " + (f"{y} maçında ilin güçlü başlayacak!" if y else "81 il finalinde ilin güçlü başlayacak!") if s.no < len(s.sira) - 1 or y else h + f"{g} bu maçta yok."); s.sayac["sonraya"] += 1; continue
                s.S.ver(ad, k); s.sayac["destek"] += 1; p, r = s.B.mac.an(0); ca = f"x{s.S.carpan()[k]:.1f}".replace(".", ","); s.K.efekt("pop", 0, .5)
                if s.t >= 0 and s.S.bit < 1e8: s.soyle(2, sl, 30, serit=h + f"bu maç bitti, desteğin için sağ ol!"); continue
                if k in r:
                    n = r.index(k) + 1; ys = lambda k=k, on=h + f"{g} senin desteğinle güçlendi!", g=g: on + s.yer(k); P = sl + ([f"c{pl}" if f"c{pl}" in s.D else f"g{pl}", f"r{n}"] if soru else [f"g{pl}"] + ([f"r{n}"] if random.random() < .6 else []))
                else: ys = lambda y=h + f"{g} elendi ama desteğin boşa gitmedi: geri dönüş çarkında şansı arttı!": y; P = sl + ["al0"]
                es = next((z for z in s.kuy if z[0] == 3 and z[5] and z[5][1] == k), None)      # aynı ile üst üste destek: tek cevapta topla
                if es: es[5] = (es[5][0] + 1, k, lambda k=k, g=g, c=es[5][0] + 1: f"{c} destek birden {g} iline geldi!" + s.yer(k)); es[3] = [f"g{pl}"] if k in r else ["al0"]
                else: s.soyle(3, P, 60, serit=(1, k, ys))
                continue
            c = s.B.cevap(ad, m)
            if c: s.soyle(4 if c[2] > 2 else 2, c[1], 60, serit=c[0])
    def yer(s, k):
        p, r = s.B.mac.an(0); return f" Gücü x{s.S.carpan()[k]:.1f}, ".replace(".", ",") + ("şu an lider!" if r[0] == k else f"şu an {r.index(k) + 1}. sırada.") if k in r else ""
    def program(s, ad, bl):
        i = s.sira.index(bl) if bl in s.sira else -1
        if i < 0: return f"{ad}, {ADI[bl]} bu yayında yok."
        if i < s.no: return f"{ad}, {ADI[bl]} maçı oynandı, illeri 81 il finalinde yine sahnede!"
        ac = s.bekleme[1] if s.bekleme and s.S is None else 0.
        if i == s.no and not ac: return f"{ad}, {ADI[bl]} maçı şu anda oynanıyor!"
        dk = sum((s.hedef or HEDEF.get(a, 570)) + 16 for a in s.sira[s.no:i]) + ac - s.t; return f"{ad}, {ADI[bl]} maçı yaklaşık {max(1, round(dk / 60))} dakika sonra başlayacak!"
    # --- anlatım
    def olay(s, t, tip, x):
        S, K = s.S, s.K; pl = lambda i: s.V[s.ad].h.uye[i][0]; G = lambda i: s.B.guzel(s.V[s.ad].h.uye[i][1]); n = int((S.pay[-1] > 0).sum())
        if tip == "lider" and t > 14: s.soyle(5, [f"l{pl(x)}"], 4, f"{G(x)} öne geçti!"); K.efekt("ding", 0, .16)
        elif tip == "tehlike": k = f"t{pl(x[0])}"; s.soyle(6, [k if s.D.get(k) else "son10"], 3, f"{G(x[0])} tehlikede! Destek için şehrini yaz!"); [K.efekt("tik", 10 - j - .02, .8 + .2 * (5 - j)) for j in range(5, 0, -1) if 10 - j < 9]
        elif tip == "elendi":
            v, kl = x; K.efekt("thud", 0, .9); K.efekt("whoosh", .1, .5)
            if kl > 1: s.soyle(8, [f"e{pl(v[0])}"] if len(v) == 1 else ["coklu"], 4, f"{G(v[0])} haritadan silindi!" if len(v) == 1 else "Birden fazla il elendi!")
            if kl in (2, 3, 10): s.soyle(7, [{2: "final", 3: "son3", 10: "son10il"}[kl]], 9, {2: "Büyük final başladı, desteğinizi esirgemeyin!", 3: "Üç il kaldı!", 10: "Son on il kaldı!"}[kl])
        elif tip in ("cark", "donus"):
            s.soyle(9, ["cark" if tip == "cark" else "donus"], 3, "Kader çarkı dönüyor!" if tip == "cark" else "Geri dönüş çarkı dönüyor!"); su = 4.6 if tip == "cark" else 5.; nn = min(12, len(x[-1])); K.efekt("whoosh", 0, .4); on = 1e9
            for z in np.arange(0, su, .01):
                d = int(5 * nn * (1 - z / su) ** 3)
                if d != on: K.efekt("tik", z, .5); on = d
            K.efekt("ding", su, .5)
            if tip == "cark": s.sonra.append((t + 4.8, "carkson", x))
        elif tip == "carkson": s.soyle(9, [f"g{pl(x[0])}", "hucum" if x[1] == "hucum" else "kalkan"], 4, f"{G(x[0])}: " + ("çift güç zamanı!" if x[1] == "hucum" else "kalkan devrede!"))
        elif tip == "dondu": K.efekt("thud", 0, .8); s.soyle(9, ["dondu"], 5, f"İnanılmaz! {G(x)} geri döndü!")
        elif tip == "sampiyon":
            s.kuy = [q for q in s.kuy if q[0] in (2, 3, 4)]; K.efekt("thud", 0, 1.); K.efekt("alkis", .1, .55); [K.efekt(K.nota(z), .13 * j, .8) for j, z in enumerate((69, 73, 76, 81))]; s.soyle(10, [f"s{pl(x)}", "tebrik"], 6, f"Şampiyon {G(x)}! Tebrikler!"); s.soyle(9, ["bekle" if s.no < len(s.sira) - 1 else "son"], 15, "Sıradaki maç birazdan başlıyor!" if s.no < len(s.sira) - 1 else "Destek veren herkese teşekkürler!")
    def bosluk(s):
        """anlatacak olay yoksa sohbet havası"""
        L = [(f"dd{i}", s.Dm[f"dd{i}"]) for i in range(16)] + [(k, m) for k, m in s.GEN.items()]; n = int((s.S.pay[-1] > 0).sum()); L = [q for q in L if q[0] not in s.anilan and s.D.get(q[0]) and not (n < 5 and q[0] in ("k7", "k8", "k9", "k3", "kucuk"))] or [(f"dd{i}", s.Dm[f"dd{i}"]) for i in range(4)]; k, m = random.choice(L); s.anilan.append(k); s.soyle(1, [k], 2, m)
    GEN = {"k1": "Haritada bir karış toprak bile boş kalmıyor!", "k2": "Sıralama her saniye değişiyor!", "k3": "Arkadan gelenler liderin peşini bırakmıyor!", "k4": "Bu maçın sonunu kimse tahmin edemez!", "k5": "Büyük olmak yetmiyor, sınırı korumak lazım!", "k6": "Sınır boylarında çetin bir savaş var!", "k7": "Son sıradaki ilin hâlâ bir şansı var!", "k8": "Zaman daralıyor, küçük iller tehlikede!", "k9": "Lider rahat değil, arkadan gelenler var!", "k10": "Bir anda her şey tersine dönebilir!", "k11": "Her eleme haritayı baştan çiziyor!", "k12": "Ayakta kalan iller gittikçe büyüyor!", "kiyasi": "Kıyasıya bir mücadele var!", "kucuk": "Küçük iller daha hırslı saldırıyor!", "sinir": "Sınırlar her an değişiyor!"}
    def konusma(s, T):
        """sıradaki sözü başlatır; → harita altyazısı değiştiyse yeni liste"""
        s.kuy = [q for q in s.kuy if q[2] > s.t]
        if s.K.soz is not None or T < s.soz_son + .3 or not s.kuy: return None
        q = next((q for q in s.kuy if q[0] >= 5 or q[0] == 1 or T >= s.yazi_bit - 1.5 or (sum(bool(z[5]) for z in s.kuy) > 1 and T >= s.yazi_en)), None)
        if q is None: return None
        s.kuy.remove(q)
        if isinstance(q[5], tuple): r = s.B.mac.an(0)[1]; q[3] = [(f"r{r.index(q[5][1]) + 1}" if q[5][1] in r else "") if re.fullmatch(r"r\d+", z) else z for z in q[3]]
        x = s.ses_al(q[3]) if q[3] else None; su = len(x) / SR if x is not None else 0
        if x is not None: s.K.konus(x)
        s.soz_son = T + su; s.sayac["söz"] += 1
        if q[5]:
            m = q[5][2] if isinstance(q[5], tuple) else q[5]; m = m() if callable(m) else m; s.Kr[MH:H, 0:MW] = s.Y.alt(m); s.yazi_bit = T + max(su + 2, 7 + len(m) * .05); s.yazi_en = T + max(su + .5, 3.2 + len(m) * .02); s.yuz.tepki(2, 1.1); s.sayac["cevap"] += 1; s.sayac["sesli cevap"] += x is not None
            if x is None: s.soz_son = T + 1.
        if q[4]: s.alti = [(s.t, s.t + max(su, 1.6), q[4])]; return s.alti
    def serit_bos(s):
        """alttaki bant boşken: nasıl destek verilir + en çok destek alanlar"""
        c = s.Y; c.alt(None); g = c.c; g.set_source_rgb(.045, .06, .115); g.rectangle(0, MH + 3, MW, H - MH - 3); g.fill(); c.yaz("ŞEHRİNİ YAZ, İLİN GÜÇLENSİN!", MW / 2, MH + 58, 46, sy.BEY, an=.5, mx=MW - 40)
        L = [int(i) for i in np.argsort(-s.S.top)[:3] if s.S.top[i] > 0] if s.S is not None else []; m = "EN ÇOK DESTEK:  " + "   ".join(f"{s.B.guzel(s.V[s.ad].h.uye[i][1])} {int(s.S.top[i])}" for i in L) if L else "Sonuç canlı belli oluyor, sohbete şehrini yaz!"; c.yaz(m, MW / 2, MH + 110, 28, sy.ALT, sy.F2, an=.5, mx=MW - 40); return c.al()[MH:H, 0:MW].copy()
    # --- ana döngü
    def calistir(s, key, adres, gercek=True, rapor=10, bitis=None, kum=0.):
        p, sq, vq = s._yolla(key, adres); s.Kr = K = np.zeros((H, W, 3), np.uint8); n = 0; t0 = time.time(); kop = 0; sonkop = -9999; son = t0; gec = 0.; s.no = 0; s.ad = s.sira[0]; s.anilan = collections.deque(maxlen=22); s.sonra = []; ist = collections.Counter()
        def gonder():
            nonlocal p, sq, vq, n, t0, kop, sonkop, son, gec
            x, z = s.K.al(); o, tip = s.agz(z) if z is not None and len(z) else (0., 0)
            if n % 2 == 0: K[0:SU_Y, MW:W] = s.yuz.ciz(o, tip, 2 / FPS, z is not None); e = s.et; yy = SU_Y - e.shape[0] - 4; xx = MW + (W - MW - e.shape[1]) // 2; q = K[yy:yy + e.shape[0], xx:xx + e.shape[1]]; mk = e.max(2) > 3; q[mk] = e[mk]
            if s.kirli: s.kirli = False; K[SU_Y:H, MW:W] = s.Y.sohbet(list(s.soh))
            a = (np.clip(x, -1, 1) * 32767).astype(np.int16); 
            try:
                if p.koptu or p.poll() is not None: raise BrokenPipeError
                sq.put(np.repeat(a, 2).tobytes(), timeout=45); vq.put(K.tobytes(), timeout=45)
            except (BrokenPipeError, sy.queue.Full, OSError):
                if not key: raise
                kop = kop + 1 if n - sonkop < 60 * FPS else 1; sonkop = n; yaz("  Bağlantı koptu, yeniden bağlanılıyor", " ".join(p.hata[-2:])[:200]); p.kill()
                if kop > 4: raise RuntimeError("bağlantı kurulamadı")
                time.sleep(min(20, 3 * kop)); p, sq, vq = s._yolla(key, adres); t0 = time.time() - n / FPS
            if os.environ.get("KARE") and n % 900 == 450: os.makedirs(os.environ["KARE"], exist_ok=True); cv2.imwrite(f"{os.environ['KARE']}/{n // 900:02d}.jpg", K, [1, 80])
            if os.environ.get("BOZ") and n / FPS > float(os.environ["BOZ"]): raise RuntimeError("bilerek bozuldu (deneme)")
            n += 1; fark = t0 + n / FPS - time.time()
            if gercek and fark > 0: time.sleep(fark)
            elif gercek: gec = max(gec, -fark)
            if rapor and time.time() - son > rapor: son = time.time(); yaz(f"  YAYINDA {n / FPS / 60:.1f} dk  {s.ad} {s.t:.0f} sn  gecikme {max(0, -fark):.1f}  çizim {ist['c'] / max(1, ist['k']) * FPS:.0f}/sn  {dict(s.sayac)}"); ist.clear()
        R = Ressam(s.sira[0]); s.R = R; kum += s.bekleme[1] if s.bekleme else 0.
        def bekle_ekrani():
            v = subprocess.Popen([sy.FF, "-v", "error", "-i", s.bekleme[0], "-an", "-vf", f"scale={MW}:{MH}:flags=area", "-r", str(FPS), "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"], stdout=subprocess.PIPE, bufsize=MW * MH * 12); s.okur = [v]; s.B.mac = Durum(s.sira[0], CanliSavas(s.V[s.sira[0]].h, 1, 570), s.V[s.sira[0]]); K[MH:H, 0:MW] = s.serit_bos(); f = 0; s.soyle(9, ["acilis", "dd0"], 30)
            while len(x := v.stdout.read(MW * MH * 3)) == MW * MH * 3:
                K[0:MH, 0:MW] = np.frombuffer(x, np.uint8).reshape(MH, MW, 3); s.t = f / FPS
                if f % 58 == 0: s.K.olcu(f // 58, 0, 0)
                s.isle(); s.konusma(n / FPS)
                if s.yazi_bit and n / FPS > s.yazi_bit: s.yazi_bit = 0; K[MH:H, 0:MW] = s.serit_bos()
                if f % 900 == 899: s.soyle(1, [random.choice(["dd0", "dd2", "dd3", "dd5"])], 5)
                gonder(); f += 1
            v.kill()
        try:
            if s.bekleme: bekle_ekrani()
            for s.no, s.ad in enumerate(s.sira):
                s.t_yayin = kum; kum += s.uzun.get(s.ad, 600.) if hasattr(s, "uzun") else 600.; h = s.V[s.ad].h; S = CanliSavas(h, random.SystemRandom().randrange(1 << 30), s.hedef or HEDEF.get(s.ad, 570)); s.B.mac = Durum(s.ad, S, s.V[s.ad]); s.S = S; s.kuy = [q for q in s.kuy if q[0] in (2, 3, 4) and not isinstance(q[5], tuple)]; s.t = 0.; s.anilan.clear(); s.sonra = []; oi = 0; si = 0; bg = False; olc = 0; sonraki = None; b0 = time.time()
                for i, u in enumerate(h.uye):      # bekleyen destekler
                    if s.birikim[u[1]]: S.yuk[i] += min(4, s.birikim[u[1]]); S.top[i] += s.birikim[u[1]]; s.birikim[u[1]] = 0
                while not R.hazir():
                    gonder()
                    if time.time() - b0 > 60: raise RuntimeError("çizer hazırlanamadı")
                s.soyle(8, [s.ad, "basla"], 12, {"turkiye": "Türkiye'nin 81 ili kapışıyor!"}.get(s.ad, f"{s.V[s.ad].temiz} kapışıyor!") + " Son kalan il şampiyon olacak!"); s.sonra.append((13., "kural", None)); bos_t = 18.; alti = None
                while (a := S.adim()) is not None:
                    s.t = t = S.f / FPS; s.isle(); yo = ys = None
                    if len(S.olay) != oi:
                        for o in S.olay[oi:]: s.sonra.append(o)
                        oi = len(S.olay); yo = list(S.olay)
                    if len(S.saat) != si: si = len(S.saat); ys = list(S.saat)
                    for o in sorted([o for o in s.sonra if o[0] <= t], key=lambda o: o[0]):
                        s.sonra.remove(o)
                        if o[1] == "kural": s.soyle(7, ["dd12", "dd0"], 8, "Kum saati bitince en küçük il elenir. Şehrini yaz, ilin güçlensin!")
                        else: s.olay(*o)
                    kl = S.saat[-1][1] - t if S.saat else 99; fin = int((a[1] > 0).sum() == 2)
                    if t >= S.giris + olc * s.K.ol and S.bit > 1e8: s.K.olcu(olc, 2 if 0 < kl < 10 else 1 if olc % 16 >= 4 else 0, fin); olc += 1
                    if t > bos_t and s.K.soz is None and not s.kuy and n / FPS - s.soz_son > 3.5 and S.bit > 1e8: s.bosluk(); bos_t = t + random.uniform(6, 11)
                    al = s.konusma(n / FPS); R.yolla((a[0], a[1], yo, ys, S.bit if S.bit < 1e8 and not bg else None, al, (S.carpan() - 1).astype(np.float32) if S.f % 6 == 0 or al else None)); bg = bg or S.bit < 1e8; c0 = R.cizilen; R.al(K); ist["c"] += R.cizilen - c0; ist["k"] += 1
                    if S.bit < 1e8 and sonraki is None and s.no + 1 < len(s.sira): sonraki = Ressam(s.sira[s.no + 1]); s.R2 = sonraki
                    if (s.yazi_bit and n / FPS > s.yazi_bit and not any(q[5] for q in s.kuy)) or (not s.yazi_bit and S.f % 90 == 1): s.yazi_bit = 0; K[MH:H, 0:MW] = s.serit_bos()
                    gonder()
                    if bitis and n / FPS > bitis: raise StopIteration
                yaz(f"  {s.ad} bitti: {S.f / FPS:.0f} sn, şampiyon {h.uye[S.sampiyon][1]}, destek {int(S.top.sum())}"); R.kapat(); s.uzunluk = S.f / FPS
                if sonraki is not None: R = s.R = sonraki
        except StopIteration: pass
        finally:
            for r in (R, getattr(s, "R2", None)):
                try: r and r.kapat()
                except Exception: pass
        sq.put(None); vq.put(None)
        try: p.wait(60)
        except subprocess.TimeoutExpired: p.kill()
        s.dur.set(); yaz(f"  bitti: {n} kare, en çok gecikme {gec:.1f} sn, {dict(s.sayac)}")
