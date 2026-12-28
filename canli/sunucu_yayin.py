# -*- coding: utf-8 -*-
# Yapay zekâ sunuculu canlı yayın (27 Ara 2026). Hazır maçı küçültüp ekrana koyar; yanına sunucuyu, sohbeti ve sunucunun cevabını ekler, YouTube'a yollar.
# Sunucu maçın klon sesli anlatımıyla ağzını oynatır, anlatımın boşluklarında sohbetteki izleyiciye klon sesle cevap verir. Sığmayan cevap yalnız yazılır.
import collections, json, math, os, queue, random, re, subprocess, threading, time, unicodedata
import cv2, numpy as np, cairocffi as cairo
BURA = os.path.dirname(os.path.abspath(__file__)); KAY = os.environ.get("SUNUCU_KAYNAK", os.path.join(BURA, "sunucu")); FF = "ffmpeg"
W, H, FPS, SR = 1280, 720, 30, 44100; MW, MH = 1024, 576; SU_Y = 236; N_SES = SR // FPS
F, F2 = "Inter Display Black", "Inter Display ExtraBold"; ALT, BEY, KIR = (1., .80, .22), (1, 1, 1), (.86, .10, .16)
yaz = lambda *a: print(*a, flush=True)
cl = lambda x, a=0., b=1.: a if x < a else b if x > b else x
def kat(s):
    s = s.replace("İ", "i").replace("I", "ı").lower()
    for a, b in zip("çğıöşüâîû", "cgiosuaiu"): s = s.replace(a, b)
    return s


class Yuz:
    """sunucu.js'in küçük Python karşılığı: katmanları birleştirir, başı ve ağzı oynatır"""
    KUTU = (215, 0, 215 + 660, 608)
    atki = None
    def __init__(s, w, h):
        s.w, s.h = w, h; J = s.J = json.load(open(f"{KAY}/sunucu.json")); o = lambda f: cv2.imread(f"{KAY}/{f}", -1).astype(np.float32); x0, y0, x1, y1 = s.KUTU; s.k = k = w / (x1 - x0)
        def kes(a): return cv2.resize(a[y0:y1, x0:x1], (w, h), interpolation=cv2.INTER_AREA)
        def on(a): a = a.copy() if a.shape[2] == 4 else np.dstack([a, np.full(a.shape[:2], 255, np.float32)]); a[..., :3] *= a[..., 3:] / 255; return a
        s.arka = kes(o("arka.webp")[..., :3]); s.adam = kes(on(o("adam.webp"))); m = on(o("mik.webp")); s.mik = kes(m); d = cv2.resize(cv2.imread(f"{KAY}/derin.png").astype(np.float32) / 255, (J["W"], J["H"])); d = kes(d); s.der, s.bas, s.gov = d[..., 2], d[..., 1], d[..., 0]
        def atlas(f, g, B):
            a = on(o(f)); cw, ch, n, r = g; X0, Y0 = (B[0] - x0) * k, (B[1] - y0) * k; X1, Y1 = (B[2] - x0) * k, (B[3] - y0) * k; X = (round(X0), round(Y0), round(X1), round(Y1)); L = [cv2.resize(a[(i // n) * ch:(i // n) * ch + ch, (i % n) * cw:(i % n) * cw + cw], (X[2] - X[0], X[3] - X[1]), interpolation=cv2.INTER_AREA) for i in range(n * r) if (i // n) * ch < a.shape[0]]
            q = np.minimum(1, np.minimum(np.linspace(0, 1, X[2] - X[0]), np.linspace(1, 0, X[2] - X[0])) * 9)[None] * np.minimum(1, np.minimum(np.linspace(0, 1, X[3] - X[1]), np.linspace(1, 0, X[3] - X[1])) * 9)[:, None]; return X, L, q[..., None].astype(np.float32)
        s.ag = atlas("agiz.webp", J["ag"], J["AB"]); s.gz = atlas("goz.webp", J["gz"], J["GB"]); s.Y, s.X = np.mgrid[0:h, 0:w].astype(np.float32); s.piv = ((540 - x0) * k, (J["agz"][1] + 102 - y0) * k)
        s.agw = np.zeros(9, np.float32); s.b = np.zeros(5); s.v = np.zeros(5); s.hd = np.zeros(5); s.t = 0.; s.hT = 0.; s.kirp = 1.5; s.kt = -9; s.en = s.enY = 0.; s.hal = -1; s.halB = 0; yy = np.linspace(-.5, .5, h)[:, None]; xx = np.linspace(-.5, .5, w)[None]; s.vin = (1 - .20 * np.clip((np.hypot(xx, yy) * 1.3 - .46) / .6, 0, 1) ** 2)[..., None].astype(np.float32)
    def tepki(s, i, u=1.3): s.hal, s.halB = i, s.t + u      # 2 aşağı bak, 3 şaşır, 4 gergin
    def ciz(s, o, tip, dt, konus):
        s.t += dt; t = s.t; r = random.random; s.en += (o - s.en) * min(1, dt * 16); s.enY += (o - s.enY) * min(1, dt * 3); h = np.zeros(9, np.float32)
        def kar(i, j, w): h[i] += 1 - w; h[j] += w
        if tip == 1: q = o * 2.1; kar(0, 5 + 2, q) if q < 1 else kar(7, 8, min(1, q - 1))
        elif tip == -1: q = o * 2.1; kar(0, 5, q) if q < 1 else kar(5, 6, min(1, q - 1))
        else: q = min(3.999, o * 4.2); kar(int(q), int(q) + 1, q - int(q))
        s.agw += (h - s.agw) * (1 - math.exp(-dt * 30))
        if t > s.hT: g = 1 if konus else .6; s.hT = t + (.4 + r() if konus else 1.1 + r() * 2.2); s.hd = np.array([(r() - .5) * .15 * g, (r() - .35) * .05 * g, (r() - .5) * .075 * g, (r() - .5) * 11 * g, (r() - .5) * 5 * g])
        K = 52 if konus else 26; f = (s.hd - s.b) * K - s.v * 2 * math.sqrt(K) * .82; s.v += f * dt; s.b += s.v * dt
        a = s.adam.copy(); X, L, q = s.ag; I = np.argsort(-s.agw)[:3]; T = float(s.agw[I].sum()) or 1; m = sum(L[i] * (float(s.agw[i]) / T) for i in I); p = a[X[1]:X[3], X[0]:X[2]]; p += (m - p) * q
        gi, gw = (s.hal, 1.) if t < s.halB else (-1, 0.)
        if t > s.kirp: s.kt = t; s.kirp = t + 1.8 + r() * 3.4
        if t - s.kt < .2: gi, gw = (1 if .04 < t - s.kt < .14 else 0), 1.
        if gi >= 0: X, L, q = s.gz; p = a[X[1]:X[3], X[0]:X[2]]; p += (L[gi] - p) * q * gw
        yaw, pit, rol, tx, ty = s.b; k = s.k; nef = math.sin(t * 1.55); dz = (s.der - .4286) * s.J["kz"] * k; B = s.bas; ga = 2.2 * math.sin(t * .43) * k
        rx = s.X - ga - (tx + 1.6 * math.sin(t * .73)) * k * B - (yaw + .012 * math.sin(t * .61)) * dz * B; ry = s.Y - 1.2 * nef * k - (ty + (s.en - s.enY) * 7 - 1.1 * nef) * k * B - (pit + (s.en - s.enY) * .045) * dz * B; an = -(rol + .006 * math.sin(t * .9)) * B; cx, cy = s.piv; rx, ry = cx + (rx - cx) - an * -(ry - cy), cy + (ry - cy) + an * -(rx - cx) * -1
        a = cv2.remap(a, rx.astype(np.float32), ry.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); z = s.arka * (1 + .03 * math.sin(t * 9.1) * math.sin(t * 2.3) + .10 * s.en); g = z * (1 - a[..., 3:] / 255) + a[..., :3] * (1.10 + .08 * s.en); 
        if s.atki is not None: q, y0, y1 = s.atki; g[y0:y1] = g[y0:y1] * (1 - q[..., 3:]) + q[..., :3]      # şehir atkısı (28 Ara 2026)
        g = g * (1 - s.mik[..., 3:] / 255) + s.mik[..., :3]; return np.clip(g * s.vin, 0, 255).astype(np.uint8)


class Agiz:
    """sesten ağız açıklığı ve ünlü rengi (kare kare)"""
    def __init__(s): s.pk = .05; s.hf = collections.deque(maxlen=90); s.w = np.hanning(1024).astype(np.float32); f = np.fft.rfftfreq(1024, 1 / SR); s.a, s.o, s.y = (f > 220) & (f < 550), (f >= 550) & (f < 1300), (f > 1600) & (f < 3200); s.tip = 0
    def __call__(s, x):
        x = x[:1024].astype(np.float32); x = np.pad(x, (0, 1024 - len(x))); E = np.abs(np.fft.rfft(x * s.w)); a, o, y = (float(np.sqrt((E[m] ** 2).sum())) for m in (s.a, s.o, s.y)); g = (a + o + .6 * y) / 260; s.pk = max(s.pk * .9985, g, .05); v = cl((g / s.pk - .16) / .60); fr = o / (a + o + 1e-6); hf = y / (a + o + y + 1e-6)
        if v > .12:
            s.hf.append(hf); L = sorted(s.hf); s.tip = -1 if hf > L[int(len(L) * .75)] else 1 if hf < L[int(len(L) * .3)] and fr < .5 else 0
        return min(1, v ** .75 * (.5 + .8 * fr)), s.tip


class Mac:
    """maçın o anki gerçek sıralaması: aynı tohumla aynı oyunu yeniden hesaplar"""
    def __init__(s, ad, tohum=751):
        import sys; sys.path.insert(0, os.path.join(os.path.dirname(BURA), "savas")); os.environ["CANLI"] = "1"; import uret; V = uret.Video(ad, tohum); s.ad = V.temiz if ad != "turkiye" else "81 il finali"; s.uye = [u[1] for u in V.h.uye]; s.pay = np.asarray(V.S.pay, np.float32)[::30]; s.sure = V.S.sure; s.giris = V.S.giris; s.bit = V.S.bit
    def an(s, t): p = s.pay[int(cl(t, 0, len(s.pay) - 1))]; return p, [int(i) for i in np.argsort(-p) if p[i] > 0]


class _Kotu:
    """küfür ve bağlantı süzgeci. Eski düzen i/ı harflerini bir saydığı için "amin", "Amine", "sıkıldım", "götür" gibi temiz sözleri de siliyordu (28 Ara 2026)."""
    D = re.compile(r"(https?:|www\.|\.com\b|\.net\b|t\.me/|\b(amk\w*|amq\w*|am[ıi]na\w*|am[ıi]nı\w*|aq+|oç|oçlar\w*|sik(e\w*|i[kmşy]\w*|ti\w*|ler\w*)?|sıktır(?!ma)\w*|piç\w*|orospu\w*|yavşak\w*|göt(ün\w*|üm\w*|ü|e|ten|ler\w*|veren\w*|lek\w*)?|ibne\w*|kahpe\w*|pezevenk\w*)\b)")
    def search(s, m): return s.D.search((m or "").replace("İ", "i").replace("I", "ı").lower())
KOTU = _Kotu()
OLMAZ = re.compile(r"asker|ordu|takım|\bbina|kule|taraf|füze|bir ya da iki|saf(ın|lar)|orta hat|kanat|topa|\btop|şehirlerden biri|bu şehirlerin|kaleye|çayını alan|meydan|savunma|sahaya|toz yuttum|şehir tamamen|savaştan sonra|gözüm hem|savaşa göz|yönetiyorum", re.I); SERBEST = {"mac", "tarafin", "siyaset", "asker", "yemek", "saka", "ozledim"}
DUZ = {"skor", "encok"}
class Beyin:
    def __init__(s, bolge):
        from bilgi import SIMGE, ek; s.R = json.load(open(f"{KAY}/replik.json", encoding="utf-8")); s.V = json.load(open(f"{KAY}/ses2.json")); s.B = open(f"{KAY}/ses2.bin", "rb").read(); s.N = [(a, re.compile(b), c) for a, b, c in json.load(open(f"{KAY}/niyet.json", encoding="utf-8"))]; s.ek = ek
        s.ad = {kat(a): i for i, a in enumerate(s.R["ad"])}; s.son = collections.deque(maxlen=60); s.gor = set(); s.mac = None; s.t = 0.; s.bolge = bolge; from bilgi import guzel; s.guzel = guzel; T = json.load(open(os.path.join(os.path.dirname(BURA), "savas", "veri", "turkiye.json"), encoding="utf-8"))["uye"]; s.il = {kat(u[1]): u[1] for u in T}; s.sim = {u[1]: SIMGE.get(u[0]) for u in T}
        for a, b in (("izmit", "KOCAELİ"), ("adapazari", "SAKARYA"), ("antep", "GAZİANTEP"), ("gaziantep", "GAZİANTEP"), ("urfa", "ŞANLIURFA"), ("sanliurfa", "ŞANLIURFA"), ("maras", "KAHRAMANMARAŞ"), ("kahramanmaras", "KAHRAMANMARAŞ"), ("afyonkarahisar", "AFYON"), ("icel", "MERSİN"), ("antakya", "HATAY")):
            u = next((x for x in s.il.values() if x == b or kat(b).endswith(kat(x)) or kat(x).endswith(kat(b))), None)
            if u: s.il[a] = u
    def soz(s, g):
        L = [k for k in s.R["d"].get(g, []) if g in SERBEST or not OLMAZ.search(s.R["m"][k])]; u = [k for k in L if k not in s.son] or L
        if not u: return None
        v = [k for k in u if k in s.V] or u; k = random.choice(v); s.son.append(k); return k
    def bul(s, m):
        w = re.findall(r"[a-z]+", kat(m).replace("'", " ").replace("’", " "))
        for x in w:
            if x in s.il and x not in ("van", "ordu", "mus", "agri", "batman", "tokat", "bolu") or (x in s.il and len(w) <= 3): return s.il[x]
        for x in w:
            for son in ("liyim", "luyum", "liyiz", "luyuz", "dan", "den", "tan", "ten", "da", "de", "li", "lu", "nin", "nun", "yi", "yu", "ya", "ye", "in", "im", "um", "spor"):
                k = x[:-len(son)]
                if x.endswith(son) and k in s.il and (len(k) > 4 or k in ("bolu", "kars", "rize", "bursa", "adana", "izmir", "konya", "sivas") or son in ("liyim", "luyum", "liyiz", "luyuz", "dan", "den", "tan", "ten", "li", "lu")): return s.il[k]
    def il_soz(s, u):
        g = s.guzel(u); p, r = s.mac.an(s.t); sm = s.sim.get(u); onsoz = f"{sm} şehri {g}! " if sm and random.random() < .6 else ""
        if u not in s.mac.uye: y = next((b for b, L in s.bolge.items() if u in L), None); return onsoz + f"{g} bu maçta yok, " + (f"sahnesi {y} maçında ve 81 il finalinde!" if y else "81 il finalinde sahnede!")
        i = s.mac.uye.index(u)
        if s.t >= s.mac.bit: return onsoz + (f"Şampiyon {g}, tebrikler!" if r and r[0] == i else f"{g} bu maçta elendi, sıradaki maça bakalım!")
        if i not in r: return onsoz + f"{g} bu maçta elendi, geçmiş olsun."
        n = r.index(i) + 1; y = f"%{100 * p[i] / max(1, p.sum()):.1f}".replace(".", ","); return onsoz + (f"{g} şu an lider, haritanın {y} kadarı onda!" if n == 1 else f"{g} şu an {n}. sırada, haritanın {y} kadarı onda.")
    def cevap(s, ad, m):
        """→ (yazı, [ses anahtarları], önem) ya da None"""
        ad = re.sub(r"^@", "", ad)[:18]; m = m[:120]
        if KOTU.search(m) or KOTU.search(ad) or not m.strip(): return None
        q = kat(m).strip(); yeni = ad not in s.gor; s.gor.add(ad); o = next((x for x in re.sub(r"[^\w ]|\d|_", " ", ad).split() if len(x) > 1), ""); i = s.ad.get(kat(o)); P = []; h = f"{'hs' if yeni else 'du'}{i}"; u = s.bul(m); nt = next((a for a, b, c in s.N if b.search({"m": m, "s": q}.get(c, q + m))), None); on = 1
        if nt in ("acil", "olum", "uzuntu"): k = s.soz(nt); return f"{ad}, {s.R['m'][k][0].lower() if s.R['m'][k][0] != 'İ' else 'i'}{s.R['m'][k][1:]}", [k], 3
        if h in s.V and (yeni or random.random() < .5): P.append(h)
        if u and nt not in ("istanbul", "baskent", "osmanli", "bursa") or (u and nt == "bursa"): y = lambda u=u: s.il_soz(u); k = s.soz("memleket"); P += [k] if k and random.random() < .55 else []; on = 2
        elif nt in ("skor", "encok"):
            def y():
                p, r = s.mac.an(s.t); return f"Şu an {s.guzel(s.mac.uye[r[0]])} önde" + (f", peşinde {s.guzel(s.mac.uye[r[1]])} var!" if len(r) > 1 else "!")
        elif nt in ("nasil", "sure"): y = "Kum saati bitince toprağı en küçük olan il elenir, son kalan şampiyon olur. Sen ilini yaz, sırasını söyleyeyim!"
        elif nt == "adin": y = "Ben İller Savaşı'nın yapay zekâ sunucusuyum."; 
        elif nt == "neredesin": y = "Haritanın tam başındayım!"
        else:
            k = s.soz(nt or ("soru" if "?" in m else "genel")) or s.soz("genel"); y = s.R["m"][k]; P.append(k)
            if yeni and nt == "selam": y += " Hangi şehirdensin?"
        if yeni and h not in s.V and not (P and P[0].startswith("selam")) and len(P) == 0: k = s.soz("hosgeldin"); P = [k] if k else []
        def yazi():      # sıralama bilgisi ekrana geldiği anda hesaplanır
            z = y() if callable(y) else y; z = re.sub(r"^Hoş geldin,\s*", "", z)
            if yeni: return f"Hoş geldin {ad}! " + ({"i": "İ", "ı": "I"}.get(z[0]) or z[0].upper()) + z[1:]
            if not u and not re.match(r"(Allah|Türkiye|İstanbul|Cumhuriyet|Çanakkale|Malazgirt|Kızılırmak|Bursa|Osmanlı|Atatürk|Dünya|Ay,)", z): z = {"I": "ı", "İ": "i"}.get(z[0], z[0].lower()) + z[1:]
            return f"{ad}, {z}"
        return yazi, P, on
    def ses(s, k):
        a, n = s.V[k]; r = subprocess.run([FF, "-v", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1", "-ar", str(SR), "pipe:1"], input=s.B[a:a + n], stdout=subprocess.PIPE); x = np.frombuffer(r.stdout, np.float32).copy(); g = x[np.abs(x) > .01]
        return x * (.15 / (float(np.sqrt((g ** 2).mean())) + 1e-6)) if len(g) else x


class Yazici:
    def __init__(s): s.sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); s.c = cairo.Context(s.sf)
    def tw(s, m, b, f=F): s.c.select_font_face(f); s.c.set_font_size(b); return s.c.text_extents(m)[4]
    def yaz(s, m, x, y, b, r=BEY, f=F, mx=None, an=0):
        w = s.tw(m, b, f)
        if mx and w > mx: b *= mx / w; w = mx
        s.c.set_font_size(b); s.c.move_to(x - an * w, y); s.c.set_source_rgb(*r); s.c.show_text(m); return w
    def kut(s, x, y, w, h, r, col, a=1.):
        c = s.c; c.new_path(); c.arc(x + w - r, y + r, r, -1.571, 0); c.arc(x + w - r, y + h - r, r, 0, 1.571); c.arc(x + r, y + h - r, r, 1.571, 3.1416); c.arc(x + r, y + r, r, 3.1416, 4.712); c.close_path(); c.set_source_rgba(*col, a); c.fill()
    def sar(s, m, b, g, f=F2, en=9):
        L, y = [], ""
        for w in m.split():
            while s.tw(w, b, f) > g and len(w) > 4: w = w[:-1]
            z = (y + " " + w).strip()
            if s.tw(z, b, f) > g: L.append(y); y = w
            else: y = z
        L.append(y); return L[:en]
    def al(s): s.sf.flush(); return np.frombuffer(s.sf.get_data(), np.uint8).reshape(H, W, 4)[..., :3]
    def sohbet(s, M):
        x0 = MW; s.c.set_source_rgb(.035, .045, .085); s.c.rectangle(x0, SU_Y, W - x0, H - SU_Y); s.c.fill(); s.c.set_source_rgb(*ALT); s.c.rectangle(x0, SU_Y, W - x0, 3); s.c.fill(); s.yaz("SOHBET", x0 + 14, SU_Y + 30, 20, ALT); y = H - 10
        if not M:
            for j, z in enumerate(("Hangi", "şehirdensin?", "Sohbete yaz!")): s.yaz(z, x0 + (W - x0) / 2, 420 + 40 * j, 30, BEY if j < 2 else ALT, an=.5, mx=230)
        for ad, m in reversed(M):
            L = s.sar(m, 17, W - x0 - 40, F2, 4); h = 30 + 21 * len(L)
            if y - h < SU_Y + 40: break
            s.kut(x0 + 8, y - h, W - x0 - 16, h - 6, 9, (.09, .115, .20)); s.yaz(ad, x0 + 18, y - h + 19, 15, (.55, .75, 1.), F, W - x0 - 40)
            for j, z in enumerate(L): s.yaz(z, x0 + 18, y - h + 39 + 21 * j, 17, BEY, F2)
            y -= h
        return s.al()[SU_Y:H, MW:W].copy()
    def alt(s, m, soru=True):
        c = s.c; g = cairo.LinearGradient(0, MH, 0, H); g.add_color_stop_rgb(0, .07, .09, .17); g.add_color_stop_rgb(1, .035, .045, .085); c.set_source(g); c.rectangle(0, MH, MW, H - MH); c.fill(); c.set_source_rgb(*ALT); c.rectangle(0, MH, MW, 3); c.fill()
        if m:
            s.kut(18, MH + 16, 104, 28, 7, ALT); s.yaz("SUNUCU", 70, MH + 37, 19, (.10, .06, .02), an=.5)
            for b in (32, 28, 25, 22):
                L = s.sar(m, b, MW - 40, F2)
                if len(L) * b * 1.2 <= 92: break
            for j, z in enumerate(L[:4]): s.yaz(z, 20, MH + 52 + b * (.92 + 1.2 * j), b, BEY, F2)
        else: s.yaz("HANGİ ŞEHİRDENSİN?", MW / 2, MH + 66, 50, BEY, an=.5); s.yaz("Sohbete yaz, sunucu şehrinin sırasını söylesin!", MW / 2, MH + 112, 30, ALT, F2, an=.5)
        return s.al()[MH:H, 0:MW].copy()
    def etiket(s):
        s.c.set_source_rgb(0, 0, 0); s.c.paint(); m = "YAPAY ZEKÂ SUNUCU"; b = 15; w = s.tw(m, b) + 18; s.kut(2, 2, w, 25, 6, ALT); s.yaz(m, 11, 20, b, (.10, .06, .02)); return s.al()[0:29, 0:int(w) + 4].copy()


def tara(yol):
    """maçtaki anlatım (altyazı kutusu) aralıkları, saniye"""
    p = subprocess.Popen([FF, "-v", "error", "-i", yol, "-an", "-vf", "scale=1280:720,crop=60:2:443:701,fps=10", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"], stdout=subprocess.PIPE); a = np.frombuffer(p.stdout.read(), np.uint8).reshape(-1, 2 * 60, 3).astype(np.float32); p.wait(); r = a.mean(1); v = a.std(1).max(1); d = (r[:, 0] < 13) & (r[:, 1] < 17) & (r[:, 2] < 27) & (v < 4); L = []; b = None
    for i, x in enumerate(list(d) + [False]):
        if x and b is None: b = i / 10
        if not x and b is not None:
            if i / 10 - b > .5: L.append((b, max(b + .3, i / 10 - .25)))
            b = None
    return L


class Yayin:
    def __init__(s, L, cagir=None, yayin_id=None):
        s.L = L; import sys; sys.path[:0] = [os.path.join(os.path.dirname(BURA), "savas")]
        BL = [a for a, _, _ in L if a not in ("bekleme", "turkiye")]; s.M = {a: Mac(a) for a, _, _ in L if a != "bekleme"}; s.B = Beyin({m.ad: set(m.uye) for a, m in s.M.items() if a != "turkiye"}); s.B.mac = next(iter(s.M.values())); s.S = {}
        for a, y, d in L:
            s.S[a] = tara(y) if a != "bekleme" else []; q = s.M.get(a); yaz(f"  {a}: {d:.1f} sn, {len(s.S[a])} anlatım" + (f", hesap {q.sure:.1f} sn" if q else ""))
        s.yuz = Yuz(W - MW, SU_Y); s.agz = Agiz(); s.agz2 = Agiz(); s.Y = Yazici(); s.et = s.Y.etiket(); s.soh = collections.deque(maxlen=9); s.kuy = collections.deque(); s.kl = threading.Lock(); s.calan = None; s.cagir = cagir; s.id = yayin_id; s.dur = threading.Event(); s.sayac = collections.Counter(); s.hazir = queue.Queue(maxsize=2); s.kirli = True; s.soz_bit = 0
        threading.Thread(target=s.hazirla, daemon=True).start()
        if cagir and yayin_id: s.sohbet_ac(cagir, yayin_id)
    def sohbet_ac(s, cagir, yayin_id): s.cagir, s.id = cagir, yayin_id; threading.Thread(target=s.dinle, daemon=True).start()
    def mesaj(s, ad, m):
        s.sayac["mesaj"] += 1; c = s.B.cevap(ad, m)
        if not c: s.sayac["süzülen"] += 1; return
        with s.kl:
            s.soh.append((re.sub(r"^@", "", ad)[:22], m[:110])); s.kirli = True; s.kuy.append((c[2], time.time(), c))
            while len(s.kuy) > 8: s.kuy.remove(min(s.kuy, key=lambda q: (q[0], q[1])))
    def hazirla(s):      # sıradaki cevabın sesini önceden açar
        while not s.dur.is_set():
            if s.hazir.full() or not s.kuy: time.sleep(.1); continue
            with s.kl: q = max(s.kuy, key=lambda q: (q[0], -q[1])); s.kuy.remove(q)
            if time.time() - q[1] > 75: s.sayac["geciken"] += 1; continue
            m, P, _ = q[2]
            try: X = [s.B.ses(k) for k in P if k in s.B.V]; x = np.concatenate([np.concatenate([a, np.zeros(int(.12 * SR), np.float32)]) for a in X]) if X else None
            except Exception as e: yaz("ses:", e); x = None
            s.hazir.put((m, x))
    def dinle(s):
        kim = None; sf = None; bas = time.time(); hata = 0
        while not s.dur.is_set():
            try:
                if not kim:
                    kim = s.cagir("liveBroadcasts?part=snippet&id=" + s.id)["items"][0]["snippet"].get("liveChatId")
                    if not kim: s.dur.wait(20); continue
                    yaz("  Sohbet bağlandı")
                c = s.cagir(f"liveChat/messages?part=snippet,authorDetails&maxResults=200&liveChatId={kim}" + (f"&pageToken={sf}" if sf else "")); sf = c.get("nextPageToken"); hata = 0
                for q in c.get("items", []):
                    d, a = q["snippet"], q["authorDetails"]
                    if d.get("type") == "textMessageEvent" and (not a.get("isChatOwner") or os.environ.get("SAHIP_OKU")) and time.time() - bas > -1: s.mesaj(a.get("displayName", ""), d.get("displayMessage") or d.get("textMessageDetails", {}).get("messageText", ""))
                s.dur.wait(max(c.get("pollingIntervalMillis", 5000) / 1000, 9 if c.get("items") else 15))      # YouTube günlük sorgu hakkını koru
            except Exception as e:
                hata += 1; yaz("  sohbet okunamadı:", str(e)[:160]); s.dur.wait(min(300, 20 * hata))
                if "quota" in str(e).lower(): yaz("  sorgu hakkı bitti, sohbet kapandı"); return
    def _yolla(s, key, adres):
        r, w = os.pipe(); os.set_blocking(w, True); c = ["-hide_banner", "-loglevel", "error", "-thread_queue_size", "64", "-probesize", "32", "-analyzeduration", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0", "-thread_queue_size", "512", "-probesize", "32", "-analyzeduration", "1", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", f"pipe:{r}", "-c:v", "libx264", "-preset", "veryfast", "-tune", "zerolatency" if os.environ.get("HIZLI") else "film", "-profile:v", "high", "-pix_fmt", "yuv420p", "-g", "60", "-keyint_min", "60", "-sc_threshold", "0", "-b:v", "3500k", "-minrate", "3500k", "-maxrate", "3500k", "-bufsize", "7000k", "-x264-params", "nal-hrd=cbr", "-c:a", "aac", "-b:a", "128k"]
        p = subprocess.Popen([FF, "-y", *c, *(["-f", "flv", "-flvflags", "no_duration_filesize", adres + key] if key else [adres])], stdin=subprocess.PIPE, stderr=subprocess.PIPE, pass_fds=(r,)); os.close(r); p.hata = []; threading.Thread(target=lambda: [p.hata.append(x.decode("utf-8", "ignore").strip().replace(key or "\0", "****")) for x in p.stderr], daemon=True).start()
        q = queue.Queue(maxsize=60)
        def ses():
            try:
                while (x := q.get()) is not None: os.write(w, x)
            except OSError: pass
            finally: os.close(w)
        vq = queue.Queue(maxsize=45)      # görüntü de kendi sırasından akar: ffmpeg açılışta sesi beklerken program kilitlenmesin
        def goruntu():
            try:
                while (x := vq.get()) is not None: p.stdin.write(x); s.son_kare = time.time()
                p.stdin.close()
            except (OSError, ValueError): p.koptu = True
        p.koptu = False
        def bekci():      # internet ya da kodlayıcı donarsa 40 sn sonra bağlantıyı düşür, yeniden kurulsun
            while p.poll() is None and not s.dur.is_set():
                if time.time() - s.son_kare > 40: yaz("  40 sn'dir kare gitmiyor"); p.kill(); return
                time.sleep(2)
        s.son_kare = time.time(); threading.Thread(target=ses, daemon=True).start(); threading.Thread(target=goruntu, daemon=True).start(); threading.Thread(target=bekci, daemon=True).start(); s.p = p; return p, q, vq
    def birak(s):
        """sunucusuz yayına geçmeden önce yayın hattını boşaltır"""
        s.dur.set()
        for p in [getattr(s, "p", None), *getattr(s, "okur", [])]:
            try: p.kill(); p.wait(10)
            except Exception: pass
    def calistir(s, key, adres, bas=0., gercek=True, rapor=10):
        """→ gelinen saniye (yayın saati). gercek=False: beklemeden, olabildiğince hızlı"""
        top = sum(d for _, _, d in s.L); p, sq, vq = s._yolla(key, adres); K = np.zeros((H, W, 3), np.uint8); n = 0; t0 = time.time(); g = 0.; ypan = None; apan = s.Y.alt(None); K[MH:H, 0:MW] = apan; yazi_bit = 0; simdi = None; son = t0; kop = 0; sonkop = -9999; gec = 0.; ilk = True; suz = 0; s.t_yayin = bas
        for ad, yol, d in s.L:
            if g + d <= bas + .2: g += d; continue
            ic = max(0., bas - g); s.B.mac = s.M.get(ad) or next(iter(s.M.values())); A = s.S[ad]; ss = ["-ss", f"{ic:.3f}"] if ic else []
            v = subprocess.Popen([FF, "-v", "error", *ss, "-i", yol, "-an", "-vf", f"scale={MW}:{MH}:flags=area", "-r", str(FPS), "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"], stdout=subprocess.PIPE, bufsize=MW * MH * 3 * 4); u = subprocess.Popen([FF, "-v", "error", *ss, "-i", yol, "-vn", "-f", "s16le", "-ac", "2", "-ar", str(SR), "pipe:1"], stdout=subprocess.PIPE, bufsize=1 << 18); s.okur = [v, u]; f = 0; bos = b"\0" * (N_SES * 4)
            while True:
                x = v.stdout.read(MW * MH * 3)
                if len(x) < MW * MH * 3: break
                y = u.stdout.read(N_SES * 4); y = (y + bos)[:N_SES * 4]; t = ic + f / FPS; s.B.t = t; s.t_yayin = g + t; K[0:MH, 0:MW] = np.frombuffer(x, np.uint8).reshape(MH, MW, 3); au = np.frombuffer(y, np.int16).reshape(-1, 2).astype(np.float32) / 32768; an = any(a <= t < b for a, b in A[max(0, suz - 1):suz + 2]) if A else False
                while suz < len(A) and A[suz][1] < t: suz += 1
                # cevap: anlatım boşluğuna sığarsa sesli, değilse yazılı
                if simdi is None and not s.hazir.empty() and g + t > yazi_bit: simdi = [*s.hazir.get(), g + t, 0, False]; simdi[0] = simdi[0]() if callable(simdi[0]) else simdi[0]; K[MH:H, 0:MW] = s.Y.alt(simdi[0]); s.yuz.tepki(2, 1.1); yazi_bit = g + t + 4.5 + len(simdi[0]) * .035
                o, tip, kon = (*s.agz(au.mean(1)), True) if an else (0., 0, False)
                if simdi is not None:
                    m, z, b0, i, bas_ = simdi
                    if z is not None and not bas_:
                        sir = next((a for a, b in A if a > t), 1e9); sg = len(z) / SR
                        if not an and sir - t > sg + .1: simdi[4] = True; yazi_bit = max(yazi_bit, g + t + sg + 1.2)
                        elif g + t - b0 > 7: s.sayac["yalnız yazı"] += 1; simdi = None      # boşluk çıkmadı
                    elif z is not None:
                        q = z[i:i + N_SES]; o, tip = s.agz2(q); kon = True; au = au * .45; au[:len(q)] += np.tanh(q * 1.5)[:, None]; simdi[3] += N_SES
                        if simdi[3] >= len(z): s.sayac["sesli"] += 1; simdi = None
                    elif g + t > yazi_bit: s.sayac["yalnız yazı"] += 1; simdi = None
                if simdi is None and yazi_bit and g + t > yazi_bit and s.hazir.empty(): K[MH:H, 0:MW] = apan; yazi_bit = 0
                if f % 2 == 0: K[0:SU_Y, MW:W] = s.yuz.ciz(o, tip, 2 / FPS, kon); e = s.et; yy = SU_Y - e.shape[0] - 4; xx = MW + (W - MW - e.shape[1]) // 2; q = K[yy:yy + e.shape[0], xx:xx + e.shape[1]]; mk = e.max(2) > 3; q[mk] = e[mk]
                if s.kirli: s.kirli = False; K[SU_Y:H, MW:W] = s.Y.sohbet(list(s.soh))
                try:
                    if p.koptu or p.poll() is not None: raise BrokenPipeError
                    sq.put(np.clip(au * 32767, -32768, 32767).astype(np.int16).tobytes(), timeout=45); vq.put(K.tobytes(), timeout=45)
                except (BrokenPipeError, queue.Full, OSError):
                    if not key: raise
                    kop = kop + 1 if n - sonkop < 60 * FPS else 1; sonkop = n; yaz("  Bağlantı koptu, yeniden bağlanılıyor", " ".join(p.hata[-2:])[:200]); p.kill()
                    if kop > 4: raise RuntimeError("bağlantı kurulamadı")
                    time.sleep(min(20, 3 * kop)); p, sq, vq = s._yolla(key, adres); t0 = time.time() - n / FPS
                if os.environ.get("KARE") and n % 1200 == 600: os.makedirs(os.environ["KARE"], exist_ok=True); cv2.imwrite(f"{os.environ['KARE']}/{n // 1200:02d}.jpg", K, [1, 80])
                if os.environ.get("BOZ") and g + t > float(os.environ["BOZ"]): raise RuntimeError("bilerek bozuldu (deneme)")
                n += 1; f += 1; fark = t0 + n / FPS - time.time()
                if gercek and fark > 0: time.sleep(fark)
                elif gercek: gec = max(gec, -fark)
                if rapor and time.time() - son > rapor: son = time.time(); yaz(f"  YAYINDA {(g + t) / 60:.1f} / {top / 60:.1f} dk  {ad}  gecikme {max(0, -fark):.1f} sn  {dict(s.sayac)}")
            v.kill(); u.kill(); bas = 0.; g += d; suz = 0; bas = g
        sq.put(None); vq.put(None)
        try: p.wait(60)
        except subprocess.TimeoutExpired: p.kill()
        s.dur.set(); yaz(f"  bitti: {n} kare, en çok gecikme {gec:.1f} sn, {dict(s.sayac)}"); return g
