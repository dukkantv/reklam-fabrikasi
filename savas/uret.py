# Fetih videosu üretimi.  python savas/uret.py <harita|sirada> [kare sn sn ...]     SESSIZ_TEST=1: sessiz, klon sesi gerekmez. TOHUM=sayı: farklı maç
import functools, json, math, os, subprocess, sys, datetime as dt
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURA); OUT = os.path.join(BURA, "out"); sys.path[:0] = [BURA, KOK, os.path.join(KOK, "yeni_format"), os.path.join(KOK, "golge")]
import cv2, numpy as np
import fetih, anlatim
from cizer import Cizer, W, H
SIRA = ["marmara", "avrupa", "ege", "guneyamerika", "icanadolu", "afrika", "karadeniz", "asya", "akdeniz", "kuzeyamerika", "doguanadolu", "okyanusya", "guneydogu", "turkiye", "dunya"]      # iki seri dönüşümlü; finaller en sonda
HEDEF = dict(turkiye=1230, dunya=1530, avrupa=760, asya=760, afrika=760)
SESSIZ = bool(os.environ.get("SESSIZ_TEST"))
# 25 Ara 2026: Avrupa maçında finale Ermenistan ile KKTC kaldı, Ermenistan bütün haritayı (Türkiye dahil) aldı; video yayından çekildi. Siyasi
# tartışma çıkaracak final olmasın (Levent: siyasetten uzak): son ikide bu ülkelerden biri ya da aralarında gerginlik olan bir çift varsa sıradaki tohuma geçilir.
UYGUNSUZ = {"am", "gr", "cy", "il", "ps", "ru", "ua"}
def uygun_tohum(ad, tohum):
    h = fetih.Harita(ad)
    if h.tur != "ulke": return tohum
    for t in range(tohum, tohum + 80):
        e = tuple(h.uye[i][0] for i in fetih.Savas(h, t, HEDEF.get(ad, 570)).eleme[-2:])
        if not UYGUNSUZ & set(e) and e not in fetih.Savas.BARIS and e[::-1] not in fetih.Savas.BARIS: return t
        print(f"tohum {t} atlandı (final {e[0]}-{e[1]})", flush=True)
    return tohum


class Video:
    def __init__(s, ad, tohum):
        s.ad = ad; s.h = fetih.Harita(ad); s.S = fetih.Savas(s.h, tohum, HEDEF.get(ad, 570)); s.tohum = tohum; b = s.h.baslik; il = s.h.tur == "il"; from bilgi import guzel; n = s.h.M
        kis = lambda x: " ".join(w[0] + w[1:].replace("I", "ı").replace("İ", "i").lower() for w in x.split())
        s.yer = {"turkiye": "Türkiye'nin seksen bir ili", "dunya": "Dünyanın bütün ülkeleri"}.get(ad) or (kis(b) if il else f"{kis(b)} kıtası"); s.temiz = kis(b); o = "İL" if il else "ÜLKE"
        s.ust = {"turkiye": "81 İL KAPIŞIYOR", "dunya": "DÜNYA KAPIŞIYOR"}.get(ad, b + (" KAPIŞIYOR" if len(b) < 13 else "")); s.kanca = (b if ad not in ("turkiye", "dunya") else ("81 İL SAVAŞIYOR" if il else "BÜTÜN DÜNYA KAPIŞIYOR"), f"{n} {o}  ·  1 ŞAMPİYON")
        j = [a for a in SIRA if (a in ("turkiye", "marmara", "ege", "icanadolu", "karadeniz", "akdeniz", "doguanadolu", "guneydogu")) == il]; k = j.index(ad); sn = json.load(open(f"{BURA}/veri/{j[k + 1]}.json", encoding="utf-8"))["baslik"] if k + 1 < len(j) else None
        yn = kis(sn) if sn else ""; s.kart = ("SIRADAKİ KAPIŞMA", "81 İL TEK HARİTADA!" if sn == "TÜRKİYE" else "BÜTÜN DÜNYA TEK HARİTADA!" if sn == "DÜNYA" else sn) if sn else ("TEŞEKKÜRLER!", "RÖVANŞ İSTEYEN YORUMA YAZSIN")
        s.kapanis = (("Sıradaki maç en büyüğü: seksen bir il tek haritada! " if sn == "TÜRKİYE" else "Sıradaki maç en büyüğü: bütün dünya tek haritada! " if sn == "DÜNYA" else f"Sıradaki kapışma: {yn}! ") + "Abone ol, kaçırma!") if sn else "Rövanş istiyorsan yorumlara yaz! Abone olmayı unutma!"
        if os.environ.get("CANLI"):      # canlı yayın maratonu: sıradaki maç + "sohbete yaz"
            k = CANLI_SIRA.index(ad); sn = json.load(open(f"{BURA}/veri/{CANLI_SIRA[k + 1]}.json", encoding="utf-8"))["baslik"] if k + 1 < len(CANLI_SIRA) else None
            s.kart = ("BİRAZDAN YENİ MAÇ", "81 İL TEK HARİTADA!" if sn == "TÜRKİYE" else sn) if sn else ("MARATON BİTTİ", "KATILAN HERKESE TEŞEKKÜRLER!")
            s.kapanis = ("Birazdan en büyük maç: seksen bir il tek haritada! Tahminini sohbete yaz!" if sn == "TÜRKİYE" else f"Birazdan yeni maç: {kis(sn)}! Tahminini sohbete yaz!") if sn else "Maratonun sonuna geldik! Katılan herkese teşekkürler! Abone olmayı unutma!"
CANLI_SIRA = ["marmara", "ege", "icanadolu", "akdeniz", "karadeniz", "guneydogu", "doguanadolu", "turkiye"]
CANLI_KOD = ["-vf", "scale=1280:720:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30", "-g", "60", "-keyint_min", "60", "-sc_threshold", "0", "-b:v", "3000k", "-minrate", "3000k", "-maxrate", "3000k", "-bufsize", "6000k", "-x264-params", "nal-hrd=cbr", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2"]
def canli_kodla(gir, cik, ek=()):
    """bütün parçalar birebir aynı ayarda: bilgisayar yayında yeniden kodlamaz, sadece gönderir (YouTube: 720p, sabit hız, 2 sn anahtar kare)"""
    subprocess.run(["ffmpeg", "-v", "error", "-y", *gir, *CANLI_KOD, *ek, "-movflags", "+faststart", cik], check=True)
def bekleme(sn=180):
    """yayın başı geri sayım ekranı: arkada sessiz harita savaşı, önde sayaç"""
    from cizer import BEY, ALT, SY
    V = Video("turkiye", 4242); c = Cizer(V); os.makedirs(OUT, exist_ok=True); ol = V.S.olay; V.S.olay = []; karistir(V, [], f"{OUT}/b.wav"); V.S.olay = ol; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-ss", "4", "-t", str(sn), "-i", f"{OUT}/b.wav", "-map", "0:v", "-map", "1:a", *CANLI_KOD, "-af", f"volume=0.6,afade=t=out:st={sn - 2}:d=2", "-shortest", "-movflags", "+faststart", f"{OUT}/canli.mp4"], stdin=subprocess.PIPE)
    import cairocffi as cairo
    c.olaylar = lambda T: None
    for f in range(sn * 30):
        im = cv2.convertScaleAbs(c.kare(int(V.S.giris * 30) + 30 + f), alpha=.34); k = sn - f / 30; k = math.ceil(k); sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c.c = cairo.Context(sf)
        c.yaz("İLLER SAVAŞI", 960, 190, 130, BEY, ol=20); c.yaz("YAYIN BİRAZDAN BAŞLIYOR", 960, 320, 70, ALT, ol=14); c.yaz(f"{k // 60}:{k % 60:02d}", 960, 550, 260, BEY, ol=26); c.kut(330, 730, 1260, 170, 30, (.80, .10, .16), .96); c.yaz("8 MAÇ: 7 BÖLGE + 81 İL FİNALİ", 960, 785, 56, BEY, mx=1180); c.yaz("Hangi şehirdensin? Sohbete yaz!", 960, 853, 46, ALT, mx=1180)
        sf.flush(); g = np.frombuffer(sf.get_data(), np.uint8).reshape(H, W, 4); im = cv2.add(cv2.multiply(im, cv2.cvtColor(255 - g[..., 3], cv2.COLOR_GRAY2BGR), scale=1 / 255), g[..., :3])
        if len(sys.argv) > 2: cv2.imwrite(f"{OUT}/b.jpg", im); p.stdin.close(); p.wait(); return
        p.stdin.write(im.tobytes())
    p.stdin.close(); assert p.wait() == 0
_c = {}
def kare(V, SZ, bas, t):
    """her süreç kendi Cizer'ını tutar; parça başında oraya kadar sessizce ilerler"""
    k = V.ad
    if k not in _c: _c[k] = Cizer(V); _c[k].sozler = SZ
    f = min(V.S.kare - 1, int(round(t * 30))); return _c[k].kare(f)
def parca(a):
    try: return parca_(a)
    except BaseException as e: import traceback; raise RuntimeError(traceback.format_exc()[-1500:]) from None      # CairoError geri taşınamadığı için havuz kilitleniyordu (23 Ara 2026)
def parca_(a):
    ad, tohum, SZ, x, y, yol = a; cv2.setNumThreads(1); V = Video(ad, tohum); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "22", "-preset", "veryfast", "-threads", "1", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-pix_fmt", "yuv420p", yol], stdin=subprocess.PIPE)
    for n in range(x, y): p.stdin.write(kare(V, SZ, 0, n / 30).tobytes())
    p.stdin.close(); assert p.wait() == 0; return yol


SES = os.environ.get("SAVAS_SES", "/tmp/savas_ses")
def soz_uret(a):
    """tek söz: klon spiker; bozuksa bir kez daha dener. Sonuç dosyada saklanır (iş yarıda kalırsa tekrar üretilmez)"""
    i, n, m = a; import hashlib; yol = f"{SES}/{hashlib.md5(m.encode()).hexdigest()[:16]}"
    if os.path.exists(yol + ".npy"): return yol
    try:
        os.cpu_count = lambda: 2; import kit, film; iyi = None
        for dn in range(int(os.environ.get("SOZ_DENEME", 2))):
            w = f"{yol}.{os.getpid()}.wav"; x, kay = kit.seslendir("spiker", m, w, 1.04 if len(m) > 60 else 1.0)
            for _ in range(3):      # klon model yüklenemezse (iki süreç aynı anda açılınca oluyor) başka sesle devam etme, yeniden dene (23 Ara 2026)
                if kay != "edge": break
                import time; time.sleep(6); x, kay = kit.seslendir("spiker", m, w, 1.04 if len(m) > 60 else 1.0)
            if kay == "edge": raise RuntimeError("klon ses açılamadı")
            d = film._duy(w); k, r = film.zamanla(m.split(), d, .05, len(x) / kit.SR - .05)
            if d:      # "Köprüköy" yazıya "Köprü köy" diye dökülür: boşluksuz harf benzerliği de geçerli (24 Ara 2026)
                r2 = __import__("difflib").SequenceMatcher(None, "".join(film.sade(z[0]) for z in d), "".join(film.sade(z) for z in m.split()), autojunk=False).ratio()
                if r2 > r + .08: k = [["", d[0][1], 0], ["", 0, d[-1][2]]]
                r = max(r, r2)
            p0, p1 = max(0, k[0][1] - .05), min(len(x) / kit.SR, k[-1][2] + .16); uz = (p1 - p0) / len(m); p = r - (.4 if uz > .13 or uz < .03 else 0)
            if iyi is None or p > iyi[0]: iyi = (p, x[int(p0 * kit.SR):int(p1 * kit.SR)].copy(), r)
            if os.path.exists(w): os.remove(w)
            if p > .75: break
        print(f"söz {i + 1}/{n} %{iyi[2] * 100:.0f} {len(iyi[1]) / kit.SR:.1f} sn · {m[:70]}", flush=True); np.save(yol + ".npy", iyi[1] if iyi[0] >= .5 else np.zeros(0, np.float32)); return yol
    except Exception as e: print("söz atlandı:", m[:50], str(e)[:200], flush=True); return None
def seslendir(L):
    """[(t, metin)] → [(t, bitiş, metin, ses)]"""
    import kit
    if SESSIZ: return [(t, t + anlatim.sure(m), m, None) for t, m in L]
    from multiprocessing import get_context
    os.makedirs(SES, exist_ok=True); tek = list(dict.fromkeys(m for _, m in L)); C = []
    for m in tek:      # SES_YENILE="baş1|baş2": bu sözler saklı sesten değil, yeniden üretilir
        y = f"{SES}/{__import__('hashlib').md5(m.encode()).hexdigest()[:16]}.npy"
        if os.environ.get("SES_YENILE") and any(b in m for b in os.environ["SES_YENILE"].split("|")) and os.path.exists(y): os.remove(y); print("yeniden:", m[:60], flush=True)
    with get_context("spawn").Pool(2 if (os.cpu_count() or 2) >= 4 else 1) as hv: R = dict(zip(tek, hv.map(soz_uret, [(i, len(tek), m) for i, m in enumerate(tek)], chunksize=1)))
    for t, m in L:
        x = np.load(R[m] + ".npy") if R[m] else np.zeros(0)
        if len(x) < 1000: continue
        x = x.astype(np.float32).copy(); f = kit.SR // 100; x[:f] *= np.linspace(0, 1, f); x[-4 * f:] *= np.linspace(1, 0, 4 * f); g = x[np.abs(x) > .01]; x = np.tanh(x * .14 / (np.sqrt((g ** 2).mean()) + 1e-6) * 1.1) / 1.1; C.append([t, m, x])
    son = 0.; Y = []       # gerçek sürelerle çakışmayı gider: en çok 2,2 sn kayar, sığmazsa atılır
    for t, m, x in C:
        b = max(t, son + .12)
        if b - t > 2.2: continue
        son = b + len(x) / kit.SR; Y.append((b, son, m, x))
    print(f"söz: {len(L)} yazıldı, {len(Y)} kullanıldı"); return Y
def karistir(V, Y, yol):
    import kit
    from kit import SR, note, hz, sfx_whoosh, sfx_thud, sfx_pop, sfx_tick, sfx_ding
    S = V.S; D = S.sure; m = kit.Mix(D); mz = kit.Mix(D); rg = np.random.default_rng(2)
    for a, b, _, x in Y:
        if x is not None: m.add(x, a)
    # müzik: 4 ölçülük davul + bas + telli motif; tehlike anında trampet sıklaşır, finalde tona yükselir
    t_ = np.arange(int(.28 * SR)) / SR; kick = (np.sin(2 * np.pi * (48 * t_ + 60 * (1 - np.exp(-t_ * 30)) / 30)) * np.exp(-t_ * 13)).astype(np.float32); n_ = int(.16 * SR); sn = (rg.standard_normal(n_) * np.exp(-np.arange(n_) / SR * 26)).astype(np.float32); hh = (np.diff(rg.standard_normal(int(.05 * SR) + 1)) * np.exp(-np.arange(int(.05 * SR)) / SR * 90)).astype(np.float32)
    BPM = 122; q = 60 / BPM; kok = [(45, 0), (45, 0), (41, 1), (43, 1), (45, 0), (48, 1), (43, 1), (40, 1)]; olc = {}
    def olcu(k, tip, fin):
        if (k, tip, fin) in olc: return olc[k, tip, fin]
        x = kit.Mix(4 * q + 1.2); r, mj = kok[k]; r += 2 * fin; ac = (r + 12, r + 15 + mj, r + 19)
        for b in range(4): x.add(kick * .55, b * q); x.add(hh * .10, (b + .5) * q)
        for b in (1, 3): x.add(sn * .16, b * q)
        if tip == 2: [x.add(sn * (.05 + .006 * j), j * q / 4) for j in range(16)]
        for j in range(8): x.add(note(hz(r - 12), q * .45, "saw" if False else "pad", .16, a=.005, r=.08), j * q / 2)
        [x.add(note(hz(z), 4 * q, "pad", .035, a=.05, r=.4), 0) for z in ac]
        if tip: [x.add(note(hz(ac[z] + 12), .32, "piano", .07, a=.003, r=.2), j * q / 2) for j, z in enumerate((0, 1, 2, 1, 0, 2, 1, 2))]
        olc[k, tip, fin] = x.buf.copy(); return olc[k, tip, fin]
    t = S.giris; n = 0
    while t < S.bit - .5:
        s = next(((a, b, e) for a, b, e in S.saat if a <= t < b), None); fin = int((S.pay[int(t * 30)] > 0).sum() == 2); tip = 2 if s and s[1] - t < 10 else 1 if n % 16 >= 4 else 0; mz.add(olcu(n % 8, tip, fin), t); t += 4 * q; n += 1
    ack = [note(hz(z), 2.6, "pad", .06, a=.02, r=1.2) for z in (57, 61, 64, 69)]
    for j in range(5): [mz.add(x, S.bit + .2 + j * 2.6) for x in ack]
    fx = lambda x, a, v: m.add(x * v, max(0, a)); alk = np.convolve(rg.standard_normal(int(6 * SR)), np.ones(9) / 9, "same").astype(np.float32) * np.exp(-np.linspace(0, 3, int(6 * SR))) * np.minimum(1, np.linspace(0, 12, int(6 * SR))) * (.6 + .4 * np.abs(rg.standard_normal(int(6 * SR))))
    for j in range(V.h.M): fx(sfx_pop(420 + 500 * j / V.h.M, .08), .4 + 2.6 * j / V.h.M, .12 if V.h.M < 30 else .04)
    tik = sfx_tick()
    for t, tip, x in S.olay:
        if tip == "elendi" and x[1] > 1: fx(sfx_thud(.7), t, .9); fx(sfx_whoosh(.7), t + .1, .5); [fx(tik, t - j, .8 + .2 * (5 - j)) for j in range(1, 6)]
        elif tip in ("cark", "donus"):
            su = 4.6 if tip == "cark" else 5.; nn = min(12, len(x[-1])); fx(sfx_whoosh(.5), t, .4); j, on = 0, 1e9
            for z in np.arange(0, su, .01):
                d = int(5 * nn * (1 - z / su) ** 3)
                if d != on: fx(tik, t + z, .5); on = d
            fx(sfx_ding(), t + su, .5)
        elif tip == "lider" and t > 20: fx(sfx_ding(), t, .16)
        elif tip == "dondu": fx(sfx_thud(.6), t, .8)
        elif tip == "sampiyon": fx(sfx_thud(.9), t, 1.); fx(alk, t + .1, .55); [fx(note(hz(z), .5, "piano", .3, a=.003, r=.4), t + .13 * j, .8) for j, z in enumerate((69, 73, 76, 81))]
    if SESSIZ: return
    zf = cv2.blur(np.abs(m.buf).reshape(-1, 1), (1, 6001)).ravel(); m.buf[:len(mz.buf)] += mz.buf * np.where(zf[:len(mz.buf)] > .01, .30, .62).astype(np.float32); m.save(yol + ".ham.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", yol + ".ham.wav", "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false,afade=t=out:st={D - 1.2:.2f}:d=1.2", "-ar", "48000", "-ac", "2", yol], check=True); os.remove(yol + ".ham.wav")


def kapak(V, yol):
    """haritanın kendisi + dev konu yazısı (16 Ara 2026 kuralı: kapak konuyu göstersin). Şampiyonu ELE VERMEZ: 1. turun ortasından kare"""
    c = Cizer(V); T = V.S.giris + 16; c.ilerle(int(T * 30)); z = 1.22 * min(1280 / V.h.w, 720 / V.h.h) if V.h.w > 1400 else 1.02; h = V.h; A = np.float32([[z, 0, 640 - h.w / 2 * z], [0, z, 470 - h.h / 2 * z]]); v = cv2.warpAffine(h.hm, A, (1280, 720), flags=0); cv = cv2.warpAffine(h.cev, A, (1280, 720), borderMode=cv2.BORDER_REPLICATE); im = cv2.resize(c.zem, (1280, 720)); im[cv > 127] = (62, 50, 44); L = np.zeros((h.N + 1, 3), np.uint8); L[1:] = np.clip(c.renk[c.own] * 1.05, 0, 255)[:, ::-1]; ow = np.zeros(h.N + 1, np.int16); ow[1:] = c.own + 1
    k = v > 0; g = np.zeros_like(k); g[12:] = k[:-12]; im[g & ~k] = (15, 8, 4); im[k] = L[v][k]; o = ow[v]; e = np.zeros((720, 1280), np.uint8); e[:, 1:] |= o[:, 1:] != o[:, :-1]; e[1:] |= o[1:] != o[:-1]; e = cv2.GaussianBlur(cv2.dilate(e * 255, np.ones((3, 3), np.uint8)), (3, 3), 0); im = np.maximum(im, e[..., None]); im[:330] = (im[:330] * np.linspace(.28, 1, 330)[:, None, None]).astype(np.uint8)
    import cairocffi as cairo; sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1280, 720); c.c = cairo.Context(sf); b1 = {"turkiye": "81 İL KAPIŞIYOR", "dunya": "TÜM DÜNYA KAPIŞIYOR"}.get(V.ad, V.h.baslik.replace(" BÖLGESİ", "") + " KAPIŞIYOR"); c.yaz(b1, 640, 108, 150, (1, 1, 1), ol=26, mx=1210); il = h.tur == "il"; m = "TEK HARİTA → 1 ŞAMPİYON" if V.ad == "turkiye" else f"{h.M} {'İL' if il else 'ÜLKE'} → 1 ŞAMPİYON"; g = c.tw(m, 70) + 70; c.kut(640 - g / 2, 196, g, 98, 22, (.86, .10, .16), 1, (1, 1, 1), 6); c.yaz(m, 640, 245, 70, (1, .85, .25))
    if c.bay:      # ülkelerde büyük bayraklar
        t = [i for i in np.argsort(-V.S.alan0)][:40]; o2 = [i for i, u in enumerate(h.uye) if u[0] in ("tr", "br", "us", "de", "fr", "gb", "jp", "ar", "eg", "ng", "au", "mx", "it", "es", "sa", "za", "dz", "ma", "kr", "co", "ca", "nz", "az")]; o2 = ([i for i in o2 if h.uye[i][0] == "tr"] + [i for i in o2 if h.uye[i][0] != "tr"] + [i for i in t if i not in o2])[:6]
        for j, i in enumerate(o2): c.bayrak(int(i), 140 + 200 * j, 620, 150)
    else:
        for i, q in c.et.items():
            x, y = A[0, 0] * q[0] + A[0, 2], A[1, 1] * q[1] + A[1, 2]; b = min(58, math.sqrt(q[2]) * z / 4.4)
            gw = c.tw(c.ad(i), b) / 2 + 12; x = min(max(x, gw), 1280 - gw)
            if 325 < y < 690 and b > (17 if h.M < 30 else 19): c.yaz(c.ad(i), x, y, b, (1, 1, 1), ol=max(5, b * .24))
    sf.flush(); fg = np.frombuffer(sf.get_data(), np.uint8).reshape(720, 1280, 4).astype(np.float32); cv2.imwrite(yol, np.clip(im * (1 - fg[..., 3:] / 255) + fg[..., :3], 0, 255).astype(np.uint8), [1, 90])


def main():
    a = sys.argv[1] if len(sys.argv) > 1 else "sirada"; dy = f"{BURA}/durum.json"; dr = json.load(open(dy)) if os.path.exists(dy) else {"yapilan": []}
    if a == "bekleme": return bekleme()
    if a == "sirada":
        k = [x for x in SIRA if x not in dr["yapilan"]]
        if not k: print("Seri bitti: bütün haritalar yayınlandı"); return
        a = k[0]
    os.makedirs(OUT, exist_ok=True); tohum = int(os.environ.get("TOHUM") or int(dt.datetime.now().strftime("%Y%m%d"))); tohum = uygun_tohum(a, tohum + (700 if os.environ.get("CANLI") else 0)); V = Video(a, tohum); S = V.S; B = json.load(open(f"{BURA}/veri/baskent.json", encoding="utf-8")); L = anlatim.sozler(V, tohum, B)
    if os.environ.get("CANLI"): L = [(t, m.replace("Hemen yorumlara yaz", "Hemen sohbete yaz").replace("hemen yorumlara yaz", "hemen sohbete yaz").replace("Yorumlara yaz", "Sohbete yaz").replace("Tahminini şimdi yaz", "Tahminini sohbete yaz")) for t, m in L]
    print(f"{a}: {V.h.M} yarışmacı, {S.sure / 60:.1f} dk, {len(L)} söz, tohum {tohum}", flush=True)
    if len(sys.argv) > 2 and sys.argv[2] == "metin": [print(f"{t:6.1f} {m}") for t, m in L]; return
    Y = seslendir(L); SZ = [(p, q, m) for p, q, m, _ in Y]
    if len(sys.argv) > 2 and sys.argv[2] == "kare":
        for t in map(float, sys.argv[3:]): cv2.imwrite(f"{OUT}/k_{t:06.1f}.jpg", kare(V, SZ, 0, t), [1, 88])
        kapak(V, f"{OUT}/kapak.jpg"); return
    if len(Y) < .6 * len(L): sys.exit("Seslerin çoğu bozuk, video üretilmedi")
    karistir(V, Y, f"{OUT}/a.wav"); n = max(2, os.cpu_count() or 2); bl = [round(S.kare * i / n) for i in range(n + 1)]; D = f"{OUT}/p"; os.makedirs(D, exist_ok=True)
    from multiprocessing import get_context
    with get_context("spawn").Pool(n) as hv: yol = hv.map(parca, [(a, tohum, SZ, bl[i], bl[i + 1], os.path.abspath(f"{D}/{i}.mp4")) for i in range(n)], chunksize=1)
    open(f"{D}/l.txt", "w").writelines(f"file '{y}'\n" for y in yol); ses = ["-i", f"{OUT}/a.wav", "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k"] if not SESSIZ else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{D}/l.txt"] + ses + ["-c:v", "copy", "-movflags", "+faststart", f"{OUT}/savas.mp4"], check=True); kapak(V, f"{OUT}/kapak.jpg")
    if os.environ.get("CANLI"): canli_kodla(["-i", f"{OUT}/savas.mp4"], f"{OUT}/canli.mp4"); json.dump({"ad": a, "sampiyon": V.h.uye[S.sampiyon][1], "sure": S.sure}, open(f"{OUT}/canli.json", "w")); print("Canlı parçası hazır"); return
    il = V.h.tur == "il"; from bilgi import guzel; adlar = ", ".join(guzel(u[1], V.h.tur) for u in V.h.uye); N = V.h.M
    bas = {"turkiye": "81 İl Tek Haritada Kapışıyor! Türkiye'nin Şampiyonu Hangi Şehir?", "dunya": f"{N} Ülke Tek Haritada Kapışıyor! Dünyanın Şampiyonu Kim?"}.get(a) or (f"{V.temiz} Kapışıyor! {N} İl, Tek Şampiyon: Senin Şehrin Kaçıncı?" if il else f"{V.temiz} Kapışıyor! {N} Ülke, Tek Şampiyon Kim Olacak?")
    bol = ["0:00 Başlangıç"]; tn = 0; z = lambda t: f"{int(t) // 60}:{int(t) % 60:02d}"; adim = max(1, len(S.saat) // 8)
    for i, (p, q, e) in enumerate(S.saat):
        if i and i % adim == 0 and p - tn > 25 and i < len(S.saat) - 1: bol.append(f"{z(p)} Tur {i + 1}: {int((S.pay[int(p * 30) + 5] > 0).sum())} {'il' if il else 'ülke'} kaldı"); tn = p
    bol.append(f"{z(S.saat[-1][0])} Büyük final")
    ack = f"{bas}\n\nKURAL: Sınırlar canlı savaşır. Kum saati bitince en küçük toprağı kalan elenir, toprağı komşularına dağılır. Kader çarkı çift güç veya kalkan verir. Bir de geri dönüş çarkı var: elenenlerden biri oyuna döner!\n\n⏱ BÖLÜMLER\n" + "\n".join(bol) + f"\n\n👇 {'Senin şehrin kaçıncı oldu' if il else 'Sen hangi ülkeyi tuttun'}? Yorumlara yaz!\n\nYarışmacılar: {adlar if N < 60 else str(N) + (' il' if il else ' ülke')}\n\nBu video bizim yazdığımız bir oyun simülasyonudur; sonuç rastgeledir, gerçek bir çatışmayı veya sınır görüşünü temsil etmez. Harita verisi: Natural Earth."
    et = (["iller savaşı", "81 il", "türkiye haritası", "şehirler kapışıyor", "iller kapışıyor", V.temiz.lower()] if il else ["ülkeler savaşı", "ülkeler kapışıyor", "dünya haritası", "country battle", "harita savaşı", V.temiz.lower() + " ülkeleri"]) + ["harita oyunu", "simülasyon", "kum saati", "eleme", "iller savaşı kanalı"]
    json.dump({"ad": a, "video": "savas/out/savas.mp4", "kapak": "savas/out/kapak.jpg", "baslik": bas[:100], "aciklama": ack[:4800], "etiketler": et, "sure_dk": round(S.sure / 60, 1), "sampiyon": V.h.uye[S.sampiyon][1]}, open(f"{OUT}/yayin.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("Bitti", bas)
if __name__ == "__main__": main()
