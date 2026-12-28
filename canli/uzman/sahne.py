# -*- coding: utf-8 -*-
"""Dikey sahne + uzman sunucu (28 Ara 2026). Oyun: savas/ motoru (izleyici destekli il savaşı). Beyin: canli/uzman/beyin.py.
Rakip dersi: en çok izlenen "ülkeni yaz" yayınları dikey; tek kural, yazana anında kişisel tepki. Burada: şehrini yaz → sunucu atkısını takar,
memleketinden bir şey anlatır, ilin haritada güçlenir."""
import collections, json, math, multiprocessing as mp, os, random, re, subprocess, sys, threading, time, urllib.request
from multiprocessing import shared_memory
BURA = os.path.dirname(os.path.abspath(__file__)); CAN = os.path.dirname(BURA); KOK = os.path.dirname(CAN); sys.path[:0] = [BURA, CAN, f"{KOK}/savas", f"{KOK}/yeni_format", KOK]; os.environ["CANLI"] = "1"
import cv2, numpy as np, cairocffi as cairo
import sunucu_yayin as sy
W, H = sy.W, sy.H = 720, 1280
import destek as ds, beyin as by
from sunucu_yayin import FPS, SR, N_SES, F, F2, ALT, BEY, KIR, cl, yaz
KX, KY = 720, 431; SUY, SUW, SUH = 92, 360, 331; HRY = SUY + SUH; SRY = HRY + KY; SRH = 66; ALY = SRY + SRH      # harita boyu, sunucu, harita üstü, sıralama, alt bölüm
KOYU, MAVI = (.035, .045, .085), (.09, .12, .22)


def cizici(ad, no, kac, boru, adlar, say):
    """ayrı süreç: haritayı çizer (yan panel ve yazılar olmadan), dikey sahnedeki yerine göre keser"""
    import cizer; cv2.setNumThreads(1); V = ds.video(ad); S = V.S
    class C(cizer.Cizer):
        dst = None
        def panel(s, T): pass
        def ust(s, T): pass
        def alt(s, T): pass
        def olaylar(s, T):
            tut = S.olay; S.olay = [o for o in tut if not (o[1] == "cark" and T - o[0] > 5.15)]; s.c.save(); s.c.translate(0, 48); super().olaylar(T); s.c.restore(); S.olay = tut
            for o in tut:
                u = T - o[0]
                if o[1] == "cark" and 5.2 < u < 18.2: v, tip = o[2][0], o[2][1]; m = f"{'ÇİFT GÜÇ' if tip == 'hucum' else 'KALKAN'}: {s.ad(v)}  {math.ceil(18.2 - u)}"; g = s.tw(m, 40) + 44; s.kut(18, 896, g, 66, 16, (.035, .045, .085), .92, s.rk(v), 5); s.yaz(m, 40, 929, 40, (1., .80, .22), an=0)
        def etiketler(s, T):
            super().etiketler(T)
            if s.dst is None: return
            for i in np.argsort(-s.dst)[:7]:
                q = float(s.dst[i]); i = int(i)
                if q < .12 or i not in s.et: continue
                e = s.et[i]; x, y = s.A[0, 0] * e[0] + s.A[0, 2], s.A[1, 1] * e[1] + s.A[1, 2]; b = 32 + 12 * min(1, q); y -= 46 + b * .8 + 4 * math.sin(T * 7 + i); m = f"GÜÇ x{1 + q:.1f}".replace(".", ","); g = s.tw(m, b) + 28; x = cl(x, g / 2 + 6, cizer.PX - g / 2 - 6); y = max(170, y); s.kut(x - g / 2, y - b * .75, g, b * 1.5, b * .4, (.10, .62, .28), .95, (1, 1, 1), 3); s.yaz(m, x, y, b)
    c = C(V)
    if V.h.w <= 1400: c.taban *= .885; c.kam[2] = c.taban      # bölge haritaları dikey kesite sığsın
    B = [shared_memory.SharedMemory(name=a) for a in adlar]; boru.send("hazir"); f = -1; j = 0
    try:
        while True:
            P = [boru.recv()]
            while boru.poll(): P.append(boru.recv())
            for x in P:
                if x is None: return
                fk, py, ol, sa, bit, sz, dd = x; S.fark.append(fk); S.pay.append(py); f += 1
                if f > 700: S.pay[f - 700] = None; S.fark[f - 700] = 0
                if ol is not None: S.olay[:] = ol
                if sa is not None: S.saat[:] = sa
                if bit: S.bit = bit
                c.dst = dd
            if f % kac != no and len(P) < 2: c.ilerle(f); continue
            im = c.kare(f)[130:980, :cizer.PX]; im = cv2.resize(im, (KX, KY), interpolation=cv2.INTER_AREA); np.frombuffer(B[j].buf, np.uint8, KX * KY * 3).reshape(KY, KX, 3)[:] = im
            with say.get_lock():
                if f > say[0]: say[0] = f; say[1] = no * 3 + j
            j = (j + 1) % 3
    except (EOFError, KeyboardInterrupt): pass


class Ressam(ds.Ressam):
    def __init__(s, ad, kac=2):
        c = mp.get_context("spawn"); s.kac = kac; s.B = [shared_memory.SharedMemory(create=True, size=KX * KY * 3) for _ in range(3 * kac)]; s.say = c.Array("l", [-1, 0]); s.P = []; s.gor = -1; s.cizilen = 0; s.hz = 0
        for i in range(kac): a, b = c.Pipe(); p = c.Process(target=cizici, args=(ad, i, kac, b, [x.name for x in s.B[3 * i:3 * i + 3]], s.say), daemon=True); p.start(); b.close(); s.P.append((p, a))
    def al(s, K):
        f, j = s.say[0], s.say[1]
        if f > s.gor: K[HRY:HRY + KY, 0:KX] = np.frombuffer(s.B[j].buf, np.uint8, KX * KY * 3).reshape(KY, KX, 3); s.gor = f; s.cizilen += 1


CIZILMEZ = re.compile("[^\\u0020-\\u024F\\u1E00-\\u1EFF\\u2010-\\u2027\\u2030-\\u205E\\u20A0-\\u20BF\\u2190-\\u21FF]+")
def cizilir(m):
    """yazı tipinde olmayan harfler (emoji, süslü alfabe) kutu gibi çıkmasın: süslü harf düz harfe çevrilir, emoji atılır"""
    import unicodedata; m = str(m); y = unicodedata.normalize("NFKC", m) if CIZILMEZ.search(m) else m; return re.sub(r"\s{2,}", " ", CIZILMEZ.sub("", y)).strip() if CIZILMEZ.search(y) else y
class Kalem:
    """küçük yüzeylere çizer; her bölge ayrı ayrı yenilenir"""
    def __init__(s, w, h, alfa=False): s.w, s.h = w, h; s.sf = cairo.ImageSurface(cairo.FORMAT_ARGB32 if alfa else cairo.FORMAT_RGB24, w, h); s.c = cairo.Context(s.sf)
    tw = sy.Yazici.tw; kut = sy.Yazici.kut
    def yaz(s, m, *a, **k): return sy.Yazici.yaz(s, cizilir(m), *a, **k)
    def sar(s, m, *a, **k): return sy.Yazici.sar(s, cizilir(m), *a, **k)
    def zemin(s, a=KOYU, b=None):
        g = cairo.LinearGradient(0, 0, 0, s.h); g.add_color_stop_rgb(0, *a); g.add_color_stop_rgb(1, *(b or a)); s.c.set_source(g); s.c.rectangle(0, 0, s.w, s.h); s.c.fill()
    def al(s): s.sf.flush(); return np.frombuffer(s.sf.get_data(), np.uint8).reshape(s.h, s.w, 4)[..., :3]
    def al4(s): s.sf.flush(); return np.frombuffer(s.sf.get_data(), np.uint8).reshape(s.h, s.w, 4).astype(np.float32)


def koyu_mu(r): return .30 * r[0] + .59 * r[1] + .11 * r[2] < .55
class Atki:
    """yazılan şehrin atkısı: sunucunun boynuna iner. Renkler o ilin haritadaki rengi"""
    def __init__(s, w=SUW, h=SUH): s.w, s.h = w, h; s.k = w / 660; s.bel = {}; s.ad = None; s.t = 9.; s.resim = None
    def yap(s, ad, r):
        """r: (kırmızı, yeşil, mavi) 0-1"""
        if (ad, r) in s.bel: return s.bel[ad, r]
        k = s.k; K = Kalem(s.w, s.h, True); c = K.c; c.scale(k, k); o = (1., 1., 1.) if koyu_mu(r) else (.07, .09, .16); r2 = tuple(x * .72 for x in r)
        # sarkan uç
        c.save(); c.translate(232, 446); c.rotate(.10); c.set_source_rgba(0, 0, 0, .30); c.rectangle(-32, 4, 78, 190); c.fill(); g = cairo.LinearGradient(-38, 0, 38, 0); g.add_color_stop_rgb(0, *r2); g.add_color_stop_rgb(.4, *r); g.add_color_stop_rgb(1, *r2); c.set_source(g); c.rectangle(-38, 0, 76, 190); c.fill(); c.set_source_rgb(*o)
        for y in (70, 98): c.rectangle(-38, y, 76, 13)
        c.fill(); c.restore()
        # boynu saran bant (kavis)
        cx, cy, R = 334, 236, 232; a0, a1 = 2.52, .62
        def yay(R, gen, col, al=1.): c.new_path(); c.arc_negative(cx, cy, R, a0, a1); c.set_line_width(gen); c.set_source_rgba(*col, al); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        yay(R + 7, 84, (0, 0, 0), .28); yay(R, 84, r2); yay(R - 4, 70, r); yay(R - 35, 7, o, .95); yay(R + 33, 7, o, .95); yay(R - 17, 12, (1, 1, 1), .10)
        b = 58; m = ad.replace("i", "İ").upper(); G = K.tw(m, b, F); a_s, a_m = a0 - .22, 1.20; en = R * (a_s - a_m); orta = (a_s + a_m) / 2      # yazı sol omuzdan mikrofona kadar olan görünür yere sığar
        if G > en: b *= en / G; G = en
        c.select_font_face(F); c.set_font_size(b); u = -G / 2
        for h_ in m:
            g_ = c.text_extents(h_)[4]; a = orta - (u + g_ / 2) / (R + 1); c.save(); c.translate(cx + (R + b * .36) * math.cos(a), cy + (R + b * .36) * math.sin(a)); c.rotate(a - math.pi / 2); c.move_to(-g_ / 2, 0); c.text_path(h_); c.set_line_width(5); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgb(*(r2 if koyu_mu(r) else r)); c.stroke_preserve(); c.set_source_rgb(*o); c.fill(); c.restore(); u += g_
        q = K.al4().copy(); q[..., 3] /= 255; s.bel[ad, r] = q
        if len(s.bel) > 90: s.bel.pop(next(iter(s.bel)))
        return q
    def tak(s, ad, r):
        if ad != s.ad: s.resim = s.yap(ad, tuple(round(float(x), 2) for x in r)); s.t = 0.; s.ad = ad
    def al(s, dt):
        if s.resim is None: return None
        s.t += dt; u = min(1, s.t / .42); d = int((1 - (1 - (1 - u) ** 3 * (1 + 0))) * -150) if u < 1 else 0; y0, y1 = int(300 * s.k), s.h; q = s.resim
        if d: q = np.roll(q, d, 0); q[d:] = 0; a = max(0, y0 + d); return q[a:y1], a, y1
        return q[y0:y1], y0, y1


class YouTubeSohbet:
    """sohbeti akıtarak okur (mesaj 1-2 saniyede gelir); olmazsa aralıklı sorguya döner. Süper sohbet ve hediyeleri de verir."""
    def __init__(s, cagir, yayin, mesaj, hediye, dur): s.cagir, s.y, s.m, s.h, s.dur = cagir, yayin, mesaj, hediye, dur; s.akis = True; s.kim = None; s.sf = None; s.sorgu = 0; s.gor = collections.deque(maxlen=900); s.sonm = time.time(); s.butce = int(os.environ.get("SOHBET_BUTCE", "4800")); s.kapali = False; threading.Thread(target=s.don, daemon=True).start()
    def isle(s, L):
        for q in L:
            i = q.get("id")
            if i in s.gor: continue
            s.gor.append(i); s.sonm = time.time(); d, a = q["snippet"], q["authorDetails"]; tip = d.get("type"); ad, kid = a.get("displayName", ""), a.get("channelId"); y = d.get("displayMessage") or d.get("textMessageDetails", {}).get("messageText", "")
            if tip == "textMessageEvent": s.m(ad, y, kid, bool(a.get("isChatOwner")))
            elif tip in ("superChatEvent", "superStickerEvent"): z = d.get("superChatDetails") or d.get("superStickerDetails") or {}; s.h(ad, kid, "Süper Sohbet", int(z.get("amountMicros", 0)) / 1e6, int(z.get("tier", 1)), z.get("userComment", ""))
            elif tip and ("gift" in tip.lower() or tip in ("newSponsorEvent", "memberMilestoneChatEvent")): s.h(ad, kid, "hediye" if "gift" in tip.lower() else "üyelik", 0, 2, "")
    def _akit(s):
        import yt_ortak; u = f"https://youtube.googleapis.com/youtube/v3/liveChat/messages/stream?part=id,snippet,authorDetails&maxResults=200&liveChatId={s.kim}" + (f"&pageToken={s.sf}" if s.sf else ""); s.sorgu += 1; t = time.time()
        with urllib.request.urlopen(urllib.request.Request(u, headers={"Authorization": "Bearer " + yt_ortak.erisim_anahtari("ilturnuva")}), timeout=35) as r:
            b = ""; cz = json.JSONDecoder()
            while not s.dur.is_set():
                x = r.read1(65536)
                if not x: break
                b += x.decode("utf-8", "ignore")
                while True:
                    b = b.lstrip(" \r\n\t,[]")
                    if not b.startswith("{"): break
                    try: j, n = cz.raw_decode(b)
                    except ValueError: break
                    b = b[n:]
                    if "error" in j: raise RuntimeError(str(j["error"])[:200])
                    s.sf = j.get("nextPageToken", s.sf); s.isle(j.get("items", []))
        return time.time() - t
    def aralik(s):
        """günlük sorgu hakkı (10.000 birim) bütün kanallarla ortaktır, her bağlantı 5 birim: sohbet sessizken seyrek, canlıyken aralıksız okunur; bütçe aşılmaz"""
        z = time.time() - s.sonm; g = .2 if z < 90 else 3. if z < 300 else 6.; k = s.butce - 5 * s.sorgu; return g if k > 900 else max(g, 12.) if k > 0 else 45.
    def don(s):
        hata = 0
        while not s.dur.is_set():
            try:
                if not s.kim:
                    s.kim = s.cagir("liveBroadcasts?part=snippet&id=" + s.y)["items"][0]["snippet"].get("liveChatId")
                    if not s.kim: s.dur.wait(15); continue
                    yaz("  Sohbet bağlandı")
                if s.akis: g = s._akit(); hata = 0; s.kapali = False; s.dur.wait(max(s.aralik(), 6 - g))      # bağlantı yaklaşık 10 sn açık kalır; hemen kapanırsa hak yakma
                else:
                    c = s.cagir(f"liveChat/messages?part=id,snippet,authorDetails&maxResults=200&liveChatId={s.kim}" + (f"&pageToken={s.sf}" if s.sf else "")); s.sorgu += 1; s.sf = c.get("nextPageToken"); s.isle(c.get("items", [])); hata = 0; s.kapali = False; s.dur.wait(max(c.get("pollingIntervalMillis", 5000) / 1000, 8 + s.aralik()))
            except Exception as e:
                hata += 1; m = str(e) + (e.read()[:200].decode("utf-8", "ignore") if hasattr(e, "read") else ""); yaz("  sohbet:", m[:180])
                if "quota" in m.lower(): s.kapali = True; yaz(f"  günlük sorgu hakkı bitti ({s.sorgu} bağlantı); 10 dk sonra yeniden denenecek"); s.dur.wait(600); continue
                if "ENDED" in m or "liveChatEnded" in m: return
                if s.akis and hata >= 2: s.akis = False; hata = 0; yaz("  akıtma olmadı, aralıklı okumaya geçildi")
                s.dur.wait(min(120, 4 * hata))


def buy(m): return m.replace("i", "İ").replace("ı", "I").upper()
def mi(ad):
    u = [h for h in by.kat(ad) if h in "aeiou"] or ["i"]; g = [h for h in ad.replace("I", "ı").replace("İ", "i").lower() if h in "aeıioöuüâ"] or ["i"]; return {"a": "mı", "ı": "mı", "â": "mı", "e": "mi", "i": "mi", "o": "mu", "u": "mu", "ö": "mü", "ü": "mü"}[g[-1]]
SEN = ["ŞEHRİNİ YAZ, ATKISINI TAKAYIM!", "Şehrini yaz, ilin haritada güçlensin!", "Bana soru sor, sesli cevap vereyim!", "Şehrini yaz, sana memleketinden bir şey anlatayım!"]
HAZIR = {"acil", "olum", "uzuntu", "selam", "iyiaksam", "gunaydin", "iyigece", "veda", "tesekkur", "dua", "cuma", "bayram", "dogumgunu", "yilbasi", "masallah", "insallah", "robot", "adin", "siyaset", "kavga", "ozur", "evet", "hayir", "asker", "skor", "encok"}      # bunlara hazır söz hem daha hızlı hem güvenli
class UzmanYayin(ds.DestekYayin):
    def __init__(s, sira=None, sayim=None, hedef=None, platform="youtube", kanal="İller Savaşı", konusan=0, sinama=False):
        s.sira = sira or ds.SIRA; s.sayim = sayim; s.hedef = hedef; s.V = {a: ds.video(a) for a in ds.SIRA}; s.B = sy.Beyin({s.V[a].temiz: {u[1] for u in s.V[a].h.uye} for a in ds.SIRA if a != "turkiye"}); s.D = {}
        for ad in ("destek_ses", "uzman_ses"):      # ses paketleri: sonraki öncekinin yerine geçer
            if not os.path.exists(f"{sy.KAY}/{ad}.json"): continue
            J = json.load(open(f"{sy.KAY}/{ad}.json")); b = open(f"{sy.KAY}/{ad}.bin", "rb").read(); o = len(s.B.B); s.B.B += b
            for k, (a, n) in J.items(): s.D[k] = "D" + k; s.B.V["D" + k] = [a + o, n]
        s.Dm = json.load(open(f"{sy.KAY}/destek_replik.json", encoding="utf-8")); s.C = by.bilgi_oku(); s.plaka = {u[1]: u[0] for u in s.V["turkiye"].h.uye}; s.ders = by.dersler_oku()
        s.H = by.Hafiza(platform, os.environ.get("HAFIZA_DOSYA")); s.Y2 = by.Yonetmen(s.C, platform, s.ders); s.DF = by.Defter(); s.P = by.PLATFORM[platform]; s.kanal = kanal
        s.A = by.Akil(f"{kanal}: 81 ilin haritada kapıştığı canlı oyun. İzleyici sohbete şehrini yazınca sunucu o şehrin atkısını takar, il haritada güçlenir. Kum saati bitince toprağı en küçük il elenir, son kalan şampiyon olur. Önce yedi bölge, en son 81 il finali.")
        s.yuz = sy.Yuz(SUW, SUH); s.atk = Atki(); s.agz = sy.Agiz(); s.soh = collections.deque(maxlen=6); s.kl = threading.Lock(); s.dur = threading.Event(); s.sayac = collections.Counter(); s.gelen = collections.deque(); s.K = ds.Karisim(); s.oz = {}; s.kuy = []; s.birikim = collections.Counter(); s.S = None; s.cagir = None; s.id = None; s.okur = []; s.t_yayin = 0.; s.B.mac = None; s.lig = collections.Counter(); s.ad = s.sira[0]; s.no = 0
        s.sira = list(s.sira); s.asil = len(s.sira); s.rovans = 0; s.son_an = 0.; s.bil = {}; s.bil_lider = None
        s.t = s.z = 0.; s.soz_son = 0.; s.bal = None; s.bal_bit = 0.; s.bal_en = 0.; s.bal_k = None; s.sr = None; s.srk = set(); s.hd = {"n": 0, "top": 10, "altin": -1., "bas": 0., "uyar": False}; s.anilan = collections.deque(maxlen=60); s.sonra = []; s.akq = collections.deque(); s.dusunen = {}; s.canli = None; s.konusan = konusan; s.kc = {}; s.kb = Kalem(360, SUH); s.ks = Kalem(W, SRH); s.ka = Kalem(W, H - ALY); s.kc_ = Kalem(W, 54, True); s.kh = Kalem(W, SUY); s.sinama = sinama; s.izl = 0; s.ip = 0; s.son_tepki = -99.; s.hizli = collections.defaultdict(lambda: collections.deque(maxlen=6)); s.kapanis = False
        for k in [f"dd{i}" for i in range(16)] + [f"k{i}" for i in range(1, 13)]: s.ses_al([k])
    # --- yardımcılar
    G = lambda s, u: s.B.guzel(u)
    def var(s, k): return k in s.D or k in s.B.V
    def birini(s, L): L = [k for k in L if s.var(k)]; u = [k for k in L if k not in s.anilan] or L; k = random.choice(u) if u else None; k and s.anilan.append(k); return [k] if k else []
    def adses(s, k, tur="hs"):
        """kişinin adının sesi varsa anahtarı"""
        i = s.B.ad.get(by.kat(k.gor.split()[0])); return [f"{tur}{i}"] if i is not None and s.var(f"{tur}{i}") else []
    def renk(s, u):
        import colorsys; h = (sum(ord(c) * (i + 3) for i, c in enumerate(u)) * 47 % 360) / 360; pl = s.plaka.get(u, "00")
        OZEL = {"16": (.05, .48, .28), "61": (.50, .10, .20), "34": (.72, .08, .12), "35": (.05, .38, .70), "06": (.10, .20, .55), "42": (.05, .50, .30), "55": (.80, .08, .12), "01": (.08, .30, .66), "38": (.80, .12, .10), "33": (.80, .14, .16), "07": (.82, .16, .14), "27": (.70, .10, .14), "26": (.70, .08, .14), "25": (.10, .32, .66), "58": (.74, .10, .14), "41": (.05, .44, .28), "54": (.05, .46, .26), "28": (.06, .48, .28), "52": (.42, .16, .52), "53": (.04, .42, .34), "10": (.72, .10, .12)}
        return OZEL.get(pl) or colorsys.hsv_to_rgb(h, .78, .62)
    def atki(s, u): s.atk.tak(s.G(u), s.renk(u)); s.yuz.tepki(3, .5)
    def soyle(s, on, P, omur, alt=None, serit=None, kim=None, canli=None, bas=None, alt2=None):
        """on: önem · P: ses anahtarları · omur: bu süre içinde söylenmezse düşer · alt: maç anlatımı · serit: kişiye cevap · canli: o an üretilen ses no"""
        s.kuy.append(dict(on=on, t=s.z, son=s.z + omur, P=list(P), m=serit if serit is not None else alt, cevap=serit is not None, kim=kim, canli=canli, bas=bas, alt2=alt2, toplu=None)); s.kuy.sort(key=lambda q: (-q["on"], q["t"]))
        while len(s.kuy) > 18: s.kuy.pop()
    # --- gelenler
    def sohbet_ac(s, cagir, yayin_id): s.cagir, s.id = cagir, yayin_id; s.okuyan = YouTubeSohbet(cagir, yayin_id, s.mesaj, s.hediye_geldi, s.dur); threading.Thread(target=s.izleyen, daemon=True).start()
    def hazirla(s):
        """konuşma makineleriyle bağı kurar; planlı yayında saat gelmeden çağrılır (hızlılar seçilir, ötekiler erkenden bırakılır)"""
        if s.konusan and not s.canli:
            import konusmaci; s.canli = konusmaci.Istek(s.konusan)
    def sagir(s): return bool(getattr(getattr(s, "okuyan", None), "kapali", False))      # sohbet geçici okunamıyor: soru sorma, yazmaya çağırma
    def izleyen(s):
        while not s.dur.wait(60):
            try: x = s.cagir("videos?part=liveStreamingDetails&id=" + s.id).get("items") or [{}]; n = int(x[0].get("liveStreamingDetails", {}).get("concurrentViewers", 0)); s.izl = n; s.DF.izleyen(s.z, n)
            except Exception as e: yaz("  izleyici sayısı:", str(e)[:80])
    def mesaj(s, ad, m, kid=None, sahip=False):
        s.sayac["mesaj"] += 1
        if sy.KOTU.search(m) or sy.KOTU.search(ad) or not m.strip(): s.sayac["süzülen"] += 1; return
        with s.kl: s.soh.append((by.goster(ad), cizilir(m)[:90] or ":)")); s.gelen.append((ad, m[:200], kid or ad, sahip))
    def hediye_geldi(s, ad, kid, tur, tutar=0, kademe=1, yazi=""):
        """hediye, süper sohbet, üyelik: adıyla teşekkür + iltifat. Oyunda üstünlük SAĞLAMAZ (kural: parayla avantaj yok)."""
        if sy.KOTU.search(ad): ad = "Dostum"
        k = s.H.kisi(kid, ad, s.z); k.hediye += 1; k.son = s.z; s.sayac["hediye"] += 1; s.Y2.son["hediye"] = s.z; b = 3 if kademe >= 5 else 2 if kademe >= 3 else 1; P = s.adses(k, "du") + s.birini({1: [f"tk{i}" for i in range(1, 9)], 2: [f"to{i}" for i in range(1, 6)], 3: ["tb1", "tb2", "tb3"]}[b]); T = s.C["tepki"]; s.K.efekt("ding", 0, .5); b > 1 and s.K.efekt("alkis", .1, .5); s.soyle(11, P, 60, serit=lambda: T.get(P[-1], "Çok teşekkür ederim!") if P else "Çok teşekkür ederim!", kim=k, bas=f"{buy(k.gor)} · {buy(tur)}")
        if yazi and not sy.KOTU.search(yazi): s.gelen.append((ad, yazi, kid, False))
    def isle(s):
        while s.akq: s.akil_geldi(*s.akq.popleft())
        while s.gelen:
            with s.kl: ad, m, kid, sahip = s.gelen.popleft()
            k = s.H.kisi(kid, ad, s.z); yeni, ara = k.n == 0, s.z - k.son; k.n += 1; k.son = s.z; s.DF.mesaj(s.z); q = by.kat(m); h = s.hizli[k.id]; h.append(s.z); sel = len(h) == 6 and s.z - h[0] < 18
            if yeni and k.izin: s.sayac["tanınan"] += 1
            if re.search(r"beni hatirla|beni unutma|unutma beni", q): s.H.izin(k); s.sayac["hatırla"] += 1; s.soyle(4, s.adses(k, "du") + ["kayit"], 60, serit=f"Tamamdır, seni deftere yazdım! Gelecek yayında adınla karşılayacağım.", kim=k, alt2="Silmek için: beni unut"); continue
            if re.search(r"beni (unut|sil)\b|beni hatirlama", q): s.H.unut(k); k.anma = k.olay = 9e9; s.soyle(4, ["sildim"], 60, serit="Tamam, seni defterden sildim. İstediğin zaman yine beklerim!", kim=k); continue
            if s.sr and s.z < s.sr["bit"] and s.sr["re"].search(q): s.bildi(k); continue
            u = s.B.bul(m)
            if u and re.search(r"gorusuruz|yalan|hile|istanbul'?u|savas|zafer", q): u = None
            bl = next((v for a, v in ds.BOLGE.items() if a in q), None)
            if bl and re.search(r"ne zaman|kacta|kac dakika|sira|ne vakit|olur mu|sonra", q): s.soyle(3, [], 40, serit=s.program(bl), kim=k); continue
            if u: s.destekle(k, u, q, yeni); continue
            if sel: continue
            s.sohbetle(k, m, q, yeni, ara)
    def program(s, bl):
        i = s.sira.index(bl) if bl in s.sira else -1; A = ds.ADI[bl]
        if i < 0: return f"{A} bu yayında yok."
        if s.S is not None and i < s.no: return f"{A} maçı oynandı, illeri 81 il finalinde yine sahnede!"
        if s.S is not None and i == s.no: return f"{A} maçı şu anda oynanıyor!"
        dk = sum((s.hedef or ds.HEDEF.get(a, 570)) + 16 for a in s.sira[s.no:i]) + ((s.sayim[1] if s.sayim else 0) if s.S is None else 0) - s.t; return f"{A} maçı yaklaşık {max(1, round(dk / 60))} dakika sonra başlayacak!"
    def yer(s, x):
        p, r = s.B.mac.an(0); return f"Güç x{s.S.carpan()[x]:.1f} · ".replace(".", ",") + ("LİDER!" if r[0] == x else f"{r.index(x) + 1}. sırada") if x in r else "Elendi, çark dönebilir"
    def hedefe(s, n=1):
        h = s.hd
        if s.z < h["altin"]: return
        h["n"] += n
        if h["n"] >= h["top"]:
            h["altin"] = s.z + 60; g = s.z - h["bas"]; h["top"] = int(cl(round(h["top"] * cl(400 / max(60, g), .6, 1.8)), 8, 300)); h["n"] = 0; h["bas"] = s.z + 60; h["uyar"] = False; s.sayac["altın dakika"] += 1; s.K.efekt("ding", 0, .6); s.K.efekt("alkis", .2, .4); s.soyle(9, ["hd1"], 12, "ALTIN DAKİKA! Şimdi yazılan her destek iki kat sayılıyor!"); s.sonra2 = s.z + 60
        elif h["n"] >= h["top"] * .72 and not h["uyar"] and h["top"] - h["n"] > 0: h["uyar"] = True; s.soyle(4, ["hd2"], 15, f"Hedefe {h['top'] - h['n']} destek kaldı, haydi göreyim sizi!")
    sonra2 = 0.
    def destekle(s, k, u, q, yeni):
        ilk = k.sehir != u; donen = yeni and k.izin and k.yayin > 1; k.sehir = u; k.destek += 1; pl, g = s.plaka[u], s.G(u); s.atki(u); s.lig[u] += 1; s.hedefe(); s.sayac["destek"] += 1; s.K.efekt("pop", 0, .5); bas = f"{buy(k.gor)} · {buy(g)}"; C = s.C["il"][pl]; altin = s.z < s.hd["altin"]
        x = s.B.mac.uye.index(u) if s.B.mac and u in s.B.mac.uye else None
        if x is None or s.S is None or s.S.bit < 1e8:
            s.birikim[u] += 1; s.sayac["sonraya"] += 1; y = next((ds.ADI[a] for a in s.sira[s.no + (1 if s.S is not None else 0):] if a != "turkiye" and u in [z[1] for z in s.V[a].h.uye]), None) or ("81 il finali" if s.no < len(s.sira) - 1 else None); dr = f"Desteğin {y} maçına yazıldı" if y and y != "81 il finali" else "Desteğin 81 il finaline yazıldı" if y else "Gelecek yayında yine bekleriz"
        else: s.S.ver(k.id, x, 2. if altin else 1.); dr = lambda x=x: s.yer(x)
        soru = re.search(r"kacinci|kac(ta|inci)|sirada|ne durumda|nasil gidiyor", q)
        if donen: P = s.adses(k, "du") + s.birini(["yine1", "yine2", "yine3"]); m = f"Yine geldin, ne iyi ettin! {k.yayin}. yayınında da {g} atkısı boynumda!"
        elif soru and x is not None and s.S is not None: P = [f"c{pl}", "r?"]; m = f"{g} cephesine bakalım!"
        elif ilk:
            b = next((z for z in random.sample("by", 2) if f"{z}{pl}" not in s.anilan), random.choice("by")); s.anilan.append(f"{b}{pl}"); P = (s.adses(k) if yeni else []) + ([f"{b}{pl}"] if s.var(f"{b}{pl}") else [f"g{pl}"]); m = C[b]; w = k.gor.split()[0]
            if yeni and not s.adses(k) and s.canli and s.canli.acik() and not s.canli.bek and w != "Dostum" and re.fullmatch(r"[A-Za-zÇĞİÖŞÜçğıöşüâîû]{3,11}", w) and re.search(r"[aeıioöuüâî]", w.lower()):      # adı hazır seslerde yok: karşılamayı o an kendi adıyla söyle
                s.soyle(5, [], 70, serit=f"Hoş geldin {w}! {m}", kim=k, bas=bas, alt2=dr, canli=s.canli.iste(f"Hoş geldin {w}! {m}", "sicak")); s.bal = (bas, f"Hoş geldin! {g} atkını taktım...", dr if isinstance(dr, str) else dr(), True); s.bal_k = None; s.bal_bit = s.z + 5; return
        else:
            es = next((z for z in s.kuy if z["toplu"] and z["toplu"][0] == u), None)
            if es: n = es["toplu"][1] + 1; es["toplu"] = (u, n); es["m"] = f"{n} destek birden {g} iline geldi! Maşallah!"; es["bas"] = f"{buy(g)} TARAFTARI"; return
            if s.z - s.son_tepki < 9 and len(s.kuy) > 3: return      # atkı ve etiket zaten tepki; sesi boğma
            P = [f"g{pl}"] + (["r?"] if random.random() < .4 and x is not None else []); m = random.choice([f"{g} seninle güçlendi, eline sağlık!", f"Bir destek daha! {g} sana güveniyor!", f"{g} için {k.destek}. desteğin, helal olsun!"])
        s.soyle(4 if ilk or yeni else 3, P, 75, serit=m, kim=k, bas=bas, alt2=dr); z = next((z for z in s.kuy if z["kim"] is k and z["t"] == s.z), None)
        if z and not ilk and not donen: z["toplu"] = (u, 1)
        if z: z["x"] = x
    def oyun_ozet(s, k):
        if s.S is None: return "Yayın birazdan başlıyor, geri sayım var."
        p, r = s.B.mac.an(0); kl = s.S.saat[-1][1] - s.t if s.S.saat else 0; t = max(1, p.sum()); m = f"{s.V[s.ad].temiz} maçı, {len(r)} il kaldı. Lider {s.G(s.B.mac.uye[r[0]])}. " + (f"İkinci {s.G(s.B.mac.uye[r[1]])}. En zayıf {s.G(s.B.mac.uye[r[-1]])}. " if len(r) > 1 else "") + (f"Elemeye {int(kl)} saniye. " if kl > 0 else "")
        if k.sehir in s.B.mac.uye: x = s.B.mac.uye.index(k.sehir); m += f"Kişinin ili {s.G(k.sehir)} " + (f"{r.index(x) + 1}. sırada." if x in r else "bu maçta elendi.")
        return m
    def sohbetle(s, k, m, q, yeni, ara):
        nt = next((a for a, b, c in s.B.N if b.search({"m": m, "s": q}.get(c, q + m))), None); s.sayac["sohbet"] += 1
        if nt not in ("acil", "olum") and re.search(r"ayrildim|ayrildik|bosandi|terk etti|kovuldum|hastayim|hastanede|cok uzgun|agladim|agliyorum", q): nt = "uzuntu"
        if nt not in HAZIR and s.A.acik() and (s.z - k.cevap > 14 or yeni) and len(s.dusunen) < 4 and len(q) > 1:
            k.cevap = s.z; s.dusunen[k.id] = (k.gor, m[:60], s.z); g = s.C["il"][s.plaka[k.sehir]]["g"] if k.sehir else ""; o = tuple(k.sonlar); k.sonlar.append(m[:120]); oz = s.oyun_ozet(k); a = (m, s.G(k.sehir) if k.sehir else None, o, oz, g, yeni, yeni and k.izin)
            threading.Thread(target=lambda: s.akq.append((k, m, nt, yeni, s.A.sor(*a))), daemon=True).start()
            if len(s.kuy) < 4: s.soyle(4, s.adses(k) if yeni else s.adses(k, "du") if random.random() < .6 else [], 10, serit=f"“{m[:74].strip()}”", kim=k, bas=f"{buy(k.gor)} YAZDI")
            return
        k.sonlar.append(m[:120]); s.hazir_cevap(k, m, yeni)
    def hazir_cevap(s, k, m, yeni):
        (s.B.gor.discard if yeni else s.B.gor.add)(k.gor); c = s.B.cevap(k.gor, m)      # yayında zaten konuşan kişiye ikinci kez "hoş geldin" denmez
        if c: s.soyle(5 if c[2] > 2 else 3, c[1], 60, serit=c[0], kim=k)
    def akil_geldi(s, k, m, nt, yeni, y):
        s.dusunen.pop(k.id, None)
        if y is None: s.hazir_cevap(k, m, yeni); return
        if y == "GEC": s.soyle(3, ["gec"], 45, serit=s.C["tepki"]["gec"], kim=k); return
        s.sayac["doğaçlama"] += 1; ad = k.gor.split()[0]; yz = y.replace("{AD}", ad); yz = buy(yz[0]) + yz[1:] if yz[0] != "i" else "İ" + yz[1:]; no = s.canli.iste(yz, "sicak") if s.canli and s.canli.acik() else None
        if no is None: s.soyle(4, s.adses(k, "du") if random.random() < .5 else [], 60, serit=yz, kim=k)
        else:
            s.soyle(5, [], 70, serit=yz, kim=k, canli=no)
            if s.K.soz is None and not s.kuy[1:] and ("?" in m or nt == "soru") and random.random() < .5: s.soyle(3, s.birini(["dusun"]), 5, serit="Güzel soru, bir düşüneyim!", kim=k)
    # --- bilgi sorusu
    def soru_bas(s):
        L = [i for i in range(len(s.C["soru"])) if i not in s.srk and (s.var(f"q{i}") or s.sinama)]
        if not L: return False
        i = random.choice(L); s.srk.add(i); S = s.C["soru"][i]; s.sr = {"i": i, "s": S["s"], "re": re.compile(S["d"]), "bit": s.z + 62, "dogru": [], "c": S["c"]}; s.K.efekt("ding", 0, .5); s.sayac["soru"] += 1; s.soyle(8, ["sr0", f"q{i}", "sr1"], 20, S["s"], bas="BİLGİ SORUSU"); return True
    def bildi(s, k):
        if k in s.sr["dogru"]: return
        s.sr["dogru"].append(k); k.dogru += 1; n = len(s.sr["dogru"]); s.sayac["doğru cevap"] += 1; u = k.sehir; s.hedefe()
        if u: s.atki(u); x = s.B.mac.uye.index(u) if s.B.mac and u in s.B.mac.uye else None; s.S is not None and x is not None and s.S.ver(k.id + ":s", x, 1.5) or s.birikim.update({u: 1})
        o = s.bil.setdefault(k.id, [k, 0, 0.]); o[1] += {1: 3, 2: 2}.get(n, 1); o[2] = s.z; L = s.bilgeler()      # ilk bilen 3, ikinci 2, sonrakiler 1 puan
        if L[0][0].id != s.bil_lider and (len(L) < 2 or L[0][1] > L[1][1]):
            if s.bil_lider and L[0][0] is k: s.soyle(6, s.adses(k, "du") + s.birini(["bl2"]), 30, serit=f"Bilgi sıralamasında yeni lider sensin: {o[1]} puan!", kim=k)
            s.bil_lider = L[0][0].id
        if k.dogru in (3, 6, 10, 15): s.soyle(5, s.adses(k, "du") + s.birini(["bl4"]), 30, serit=f"{k.dogru}. doğru cevabın! Bugün hiç şaşmıyorsun!", kim=k)
        if n <= 3: s.soyle(7, s.adses(k, "du") + ["sr2" if n == 1 else "sr4"], 25, serit="DOĞRU! " + ("İlk bilen sen oldun, maşallah!" if n == 1 else f"{n}. bilen sensin!") + (f" {s.G(u)} güç kazandı!" if u else " Şehrini de yaz, ilin güç kazansın!"), kim=k, bas=f"{buy(k.gor)} BİLDİ")
    def soru_bit(s):
        q, s.sr = s.sr, None; n = len(q["dogru"]); s.soyle(8, ([] if n else ["sr3"]) + [f"a{q['i']}"], 25, q["c"], bas=f"{n} KİŞİ BİLDİ" if n else "CEVAP", alt2=s.ilk3())
    def bilgeler(s): return sorted(s.bil.values(), key=lambda z: (-z[1], z[2]))
    def ilk3(s): L = s.bilgeler()[:3]; return "SIRALAMA  " + "  ".join(f"{i + 1}. {k.gor.split()[0]} {p}" for i, (k, p, _) in enumerate(L)) if L else None
    def uzat(s):
        """büyük final bitti, salon hâlâ doluysa dağılma: rövanş oynat (rakip incelemesi: uzun yayın daha çok öneriliyor)"""
        if s.rovans >= int(os.environ.get("ROVANS_EN", "2")) or s.sira[-1] != "turkiye" or (s.hedef and os.environ.get("ROVANS") != "1") or (s.son_an and time.time() + 28 * 60 > s.son_an): return False
        return os.environ.get("ROVANS") == "1" and s.rovans < 1 or sum(s.z - k.son < 600 for k in s.H.K.values()) >= 2 or s.izl >= 4
    # --- anlatım
    def taraftar(s, u): return sorted([k for k in s.H.K.values() if k.sehir == u and s.z - k.son < 900], key=lambda k: (k.olay, -k.destek))
    def kisisel(s, u, tepki, m, on=6):
        for k in s.taraftar(u)[:1]:
            if s.z - k.olay < 140: return
            k.olay = s.z; s.sayac["kişisel haber"] += 1; s.soyle(on, s.adses(k, "du") + [tepki], 9, serit=m, kim=k); return True
    def olay(s, t, tip, x):
        S, K = s.S, s.K; U = s.V[s.ad].h.uye; pl = lambda i: U[i][0]; G = lambda i: s.G(U[i][1]); n = int((S.pay[-1] > 0).sum())
        if tip == "lider" and t > 14:
            K.efekt("ding", 0, .16)
            if not s.kisisel(U[x][1], "gozaydin", f"Gözün aydın! {G(x)} liderliğe oturdu!"): s.soyle(5, [f"l{pl(x)}"], 4, f"{G(x)} öne geçti!")
        elif tip == "tehlike":
            [K.efekt("tik", 10 - j - .02, .8 + .2 * (5 - j)) for j in range(5, 0, -1) if 10 - j < 9]; i = x[0]
            if not s.kisisel(U[i][1], "moral", f"{G(i)} tehlikede! Bir destek daha yaz, kurtaralım!", 7): s.soyle(6, [f"t{pl(i)}" if s.var(f"t{pl(i)}") else "son10"], 3, f"{G(i)} tehlikede! Kurtarmak için şehrini yaz!")
        elif tip == "elendi":
            v, kl = x; K.efekt("thud", 0, .9); K.efekt("whoosh", .1, .5); z = next((i for i in v if s.taraftar(U[i][1])), None)
            if kl > 1 and not (z is not None and s.kisisel(U[z][1], "gecmis", f"Geçmiş olsun, {G(z)} elendi. Ama geri dönüş çarkı var!", 8)): s.soyle(8, [f"e{pl(v[0])}"] if len(v) == 1 else ["coklu"], 4, f"{G(v[0])} haritadan silindi!" if len(v) == 1 else ", ".join(G(i) for i in v[:4]) + (" ve diğerleri" if len(v) > 4 else "") + " elendi!")
            if kl in (2, 3, 10): s.soyle(7, [{2: "final", 3: "son3", 10: "son10il"}[kl]], 9, {2: "BÜYÜK FİNAL! Desteğinizi esirgemeyin!", 3: "Üç il kaldı!", 10: "Son on il kaldı!"}[kl])
        elif tip in ("cark", "donus"):
            s.soyle(9, ["cark" if tip == "cark" else "donus"], 3, "Kader çarkı dönüyor!" if tip == "cark" else "Durun, bitmedi! Geri dönüş çarkı dönüyor!"); su = 4.6 if tip == "cark" else 5.; nn = min(12, len(x[-1])); K.efekt("whoosh", 0, .4); on = 1e9
            for z in np.arange(0, su, .01):
                d = int(5 * nn * (1 - z / su) ** 3)
                if d != on: K.efekt("tik", z, .5); on = d
            K.efekt("ding", su, .5)
            if tip == "cark": s.sonra.append((t + 4.8, "carkson", x))
        elif tip == "carkson": s.soyle(9, [f"g{pl(x[0])}", "hucum" if x[1] == "hucum" else "kalkan"], 4, f"{G(x[0])}: " + ("çift güç zamanı!" if x[1] == "hucum" else "kalkan devrede!")); s.atki(U[x[0]][1])
        elif tip == "dondu": K.efekt("thud", 0, .8); s.soyle(9, ["dondu"], 5, f"İnanılmaz! {G(x)} geri döndü!"); s.atki(U[x][1])
        elif tip == "sampiyon":
            s.kuy = [q for q in s.kuy if q["on"] in (3, 4, 5) and q["cevap"]]; K.efekt("thud", 0, 1.); K.efekt("alkis", .1, .55); [K.efekt(K.nota(z), .13 * j, .8) for j, z in enumerate((69, 73, 76, 81))]; s.atki(U[x][1]); s.soyle(10, [f"s{pl(x)}", "tebrik"], 6, f"ŞAMPİYON {buy(G(x))}! Tebrikler!", bas="ŞAMPİYON"); s.kisisel(U[x][1], "sampiyonum", f"{G(x)} şampiyon oldu, bu gece rahat uyu!", 9)
            if s.no == len(s.sira) - 1 and s.uzat(): s.rovans += 1; s.sira.append("turkiye"); s.sayac["rövanş"] += 1; s.soyle(8, s.birini(["rv2"]), 20, "Siz gitmeyince ben de gidemiyorum: RÖVANŞ geliyor!", bas="RÖVANŞ")
            elif s.no < len(s.sira) - 1: s.soyle(8, ["bekle"], 15, f"Sırada {ds.ADI[s.sira[s.no + 1]]} var! Ayrılmayın!")
            s.sampiyon = getattr(s, "sampiyon", []) + [U[x][1]]
    def bosluk(s):
        """söyleyecek olay yokken yönetmenin hamlesi"""
        S = s.S; p = S.pay[-1]; r = [int(i) for i in np.argsort(-p) if p[i] > 0]; t = max(1, p.sum()); U = s.V[s.ad].h.uye; n = len(r); kl = S.saat[-1][1] - s.t if S.saat else 99; yak = n > 1 and (p[r[0]] - p[r[1]]) / t < .03; akt = [k for k in s.H.K.values() if s.z - k.son < 600 and k.n >= 3 and s.z - k.anma > 420 and k.sehir]
        tur = s.Y2.sec(s.z, {"soru": not s.sagir() and s.sr is None and kl > 14 and n > 2 and s.z > 90, "rakip": n > 2, "kisi": bool(akt), "lig": sum(s.lig.values()) > 5, "bilge": bool(s.bil) and s.sr is None, "davet": not s.sagir(), "abone": s.z > 300, "begeni": s.z > 150, "hatirla": not s.sagir() and s.z > 260 and len(s.H.K) > 0, "hediye": s.z > 600}); s.DF.hamle(s.z, tur or "anlatım")
        if tur == "soru" and s.soru_bas(): return
        if tur == "kisi": k = random.choice(akt); k.anma = s.z; s.atki(k.sehir); s.soyle(2, s.adses(k, "du") + s.birini(["kal1", "kal2"]), 6, serit=f"{s.G(k.sehir)} için {k.destek} destek verdin; bu masanın gediklisi oldun!", kim=k); return
        if tur == "bilge":
            h = s.Y2.soz("bilge", lambda x: s.var(x["k"]))
            if h: s.soyle(1, [h["k"]], 5, s.ilk3(), bas="BİLGİ YARIŞI", alt2="Sıradaki soruyu bil, sıralamaya gir!"); return
        if tur == "bilgi":
            Z = [k.sehir for k in s.H.K.values() if k.sehir and s.z - k.son < 900]; A = [U[i][1] for i in r]; u = random.choice(Z) if Z and random.random() < .5 else random.choice(A); b = random.choice("by"); pl = s.plaka[u]; ka = f"{b}{pl}"
            if s.var(ka) and ka not in s.anilan: s.anilan.append(ka); s.atki(u); s.soyle(1, [ka], 4, s.C["il"][pl][b], bas=buy(s.G(u))); return
        if tur == "rakip":
            i = 0 if yak else min(range(n - 1), key=lambda j: p[r[j]] - p[r[j + 1]]); a, b = s.G(U[r[i]][1]), s.G(U[r[i + 1]][1]); h = s.Y2.soz("rakip", lambda x: s.var(x["k"])); 
            if h: s.soyle(2, [h["k"]], 5, f"{a} {mi(a)}, {b} {mi(b)}? Tarafını yaz!", bas="BURUN BURUNA"); return
        if tur in s.C["hamle"] and tur != "soru":
            KS = {"me3": kl < 24, "me4": s.ad != "turkiye", "me5": s.ad != "turkiye", "me6": yak, "ab3": s.kanal == "İller Savaşı", "me8": True}; h = s.Y2.soz(tur, lambda x: s.var(x["k"]) and KS.get(x["k"], True))
            if h: s.DF.H[-1] = (*s.DF.H[-1][:2], h["k"]); s.soyle(1, [h["k"]], 4, h["e"] or h["m"]); return
        L = [(f"dd{i}", s.Dm[f"dd{i}"]) for i in range(16)] + [(k, m) for k, m in s.GEN.items()]; L = [q for q in L if q[0] not in s.anilan and s.var(q[0]) and not (n < 5 and q[0] in ("k7", "k8", "k9", "k3", "kucuk"))]
        if L: k, m = random.choice(L); s.anilan.append(k); s.soyle(1, [k], 3, m)
    def konusma(s, T):
        """sıradaki sözü seçer, sesini başlatır, balona yazar"""
        s.kuy = [q for q in s.kuy if q["son"] > s.z]
        if s.canli:
            for n, (x, b) in s.canli.al().items():
                q = next((q for q in s.kuy if q["canli"] == n), None)
                if q: q["ses"] = x; q["canli"] = -1; q["son"] = s.z + 40; x is not None and s.sayac.update({"canlı ses": 1})
        if s.K.soz is not None or T < s.soz_son + .3: return
        bekl = sum(q["cevap"] for q in s.kuy); hz = T >= s.bal_bit - 1.2 or (bekl > 1 and T >= s.bal_en)
        q = next((q for q in s.kuy if (q["canli"] is None or q["canli"] == -1) and (not q["cevap"] or hz or q["on"] >= 6)), None)
        if q is None: return
        s.kuy.remove(q); P = q["P"]
        if "r?" in P: x = q.get("x"); r = s.B.mac.an(0)[1] if s.B.mac else []; P = [z for z in ([f"r{r.index(x) + 1}" if z == "r?" and x in r else z for z in P]) if z != "r?"]
        x = q.get("ses") if q.get("ses") is not None else s.ses_al(P) if P else None; su = len(x) / SR if x is not None else 0; x is not None and s.K.konus(x); s.soz_son = T + (su or (1. if q["cevap"] else .5)); s.sayac["söz"] += 1; m = q["m"]() if callable(q["m"]) else q["m"]
        if m:
            m = re.sub(r"^%s, " % re.escape(q["kim"].gor), "", m) if q["kim"] else m; m = re.sub(r"^Hoş geldin [^!]{1,20}! (?=.*hoş geldin)", "", m, flags=re.I); m = buy(m[0]) + m[1:]; bas = q["bas"] or ((buy(q["kim"].gor) + (f" · {buy(s.G(q['kim'].sehir))}" if q["kim"].sehir else "")) if q["kim"] else None); a2 = q["alt2"]() if callable(q["alt2"]) else q["alt2"]
            s.bal = (bas, m, a2, q["cevap"]); s.bal_k = None; ok = 2.2 + len(m) * .055; s.bal_bit = T + max(su + 1.2, ok + 2.2 if q["cevap"] else ok); s.bal_en = T + max(su + .4, ok); q["cevap"] and s.yuz.tepki(2, .7)
        if q["cevap"] and q["kim"] and q["kim"].sehir: s.atki(q["kim"].sehir)      # kiminle konuşuyorsa onun atkısı boynunda
        if q["cevap"]: s.sayac["cevap"] += 1; s.sayac["sesli cevap"] += x is not None; s.son_tepki = s.z
    # --- çizim
    def ciz_balon(s, T):
        """sunucunun yanındaki konuşma balonu: söylediği her şey burada okunur"""
        K = s.kb; K.zemin((.05, .06, .12), (.035, .045, .085)); c = K.c; w, h = K.w, K.h; ip = s.bal is None; bas, m, a2, cev = s.bal or (None, None, None, False)
        if ip and s.sr: bas, m, a2, cev = f"BİLGİ SORUSU · {max(0, math.ceil(s.sr['bit'] - s.z))} sn", s.sr["s"], "Cevabını sohbete yaz!", True
        elif ip and s.kapanis: bas, m, a2 = None, "Kendinize iyi bakın, görüşmek üzere!", None
        elif ip and s.sagir(): bas, m, a2 = None, "Sohbeti kısa bir süre okuyamıyorum; maç bütün hızıyla sürüyor!", None
        elif ip: bas, m, a2 = None, SEN[s.ip % len(SEN)], f"{s.izl} kişi birlikte izliyoruz" if s.izl > 9 else None
        c.new_path(); c.move_to(2, 150); c.line_to(22, 132); c.line_to(22, 170); c.close_path(); c.set_source_rgb(1, 1, 1); c.fill(); K.kut(16, 14, w - 28, h - 30, 24, (1, 1, 1)); y = 30; g = w - 64
        if bas: b = 22; gw = min(g, K.tw(bas, b, F)); K.kut(30, 28, gw + 24, 34, 10, (.86, .10, .16) if cev else (.10, .16, .34)); K.yaz(bas, 42, 52, b, BEY, F, g); y = 72
        alt_ = 44 if a2 else 8
        for b in (38, 35, 32, 29, 26, 24, 22):
            L = K.sar(m, b, g, F2, 12)
            if len(L) * b * 1.2 <= h - 30 - y - alt_: break
        yy = y + max(0, (h - 30 - y - alt_ - len(L) * b * 1.2) / 2) + b * .95
        for j, z in enumerate(L): K.yaz(z, 34, yy + j * b * 1.2, b, (.06, .08, .15), F2)
        if a2: K.yaz(a2, 34, h - 34, 22, (.05, .52, .26), F, g)
        return K.al()
    def ciz_ust(s):
        K = s.kh; K.zemin((.10, .13, .26), (.05, .06, .12)); K.yaz("81 İL CANLI", W / 2, 40, 34, ALT, F, an=.5); K.yaz("ŞEHRİNİ YAZ, SUNUCU ATKISINI TAKSIN", W / 2, 74, 24, BEY, F2, an=.5, mx=W - 30); return K.al()
    def ciz_cip(s):
        """haritanın üstündeki yarı saydam bilgi: maç adı, kalan il, ortak hedef"""
        K = s.kc_; c = K.c; c.save(); c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.restore(); ad = buy(s.V[s.ad].temiz) if s.ad != "turkiye" else "RÖVANŞ" if s.no >= s.asil else "81 İL FİNALİ"; ad = ad.replace(" BÖLGESİ", ""); maci = s.S is not None and not s.kapanis; n = int((s.S.pay[-1] > 0).sum()) if s.S is not None and s.S.pay else 0; b = 23
        if maci: g = K.tw(ad, b, F) + 24; K.kut(8, 8, g, 38, 10, (.05, .06, .12), .88); K.yaz(ad, 20, 35, b, BEY); m = f"KALAN {n}/{len(s.V[s.ad].h.uye)}"; g2 = K.tw(m, 20, F) + 20; K.kut(14 + g, 8, g2, 38, 10, KIR, .95); K.yaz(m, 24 + g, 34, 20, BEY)
        if s.kapanis: return K.al4().copy()
        h = s.hd; al = s.z < h["altin"]; m = f"ALTIN DAKİKA {int(h['altin'] - s.z)} sn · İKİ KAT" if al else f"HEDEF {h['n']}/{h['top']}"; g = max(150, K.tw(m, 20, F) + 24); x = W - g - 8; K.kut(x, 8, g, 38, 10, (.62, .44, .04) if al else (.05, .06, .12), .92); o = 1. if al else h["n"] / h["top"]; o > .02 and not al and K.kut(x, 38, max(10, g * o), 8, 4, ALT); K.yaz(m, x + g / 2, 33, 20, BEY, an=.5); return K.al4().copy()
    def ciz_sira(s):
        K = s.ks; K.zemin((.07, .09, .17), KOYU); S = s.S
        if S is None or not S.pay: K.yaz("SOHBETE ŞEHRİNİ YAZ!", W / 2, 46, 38, ALT, an=.5); return K.al()
        if s.kapanis: K.yaz("YENİ YAYIN: CUMA VE PAZAR 20:00" if s.kanal == "İller Savaşı" else "TEŞEKKÜRLER, GÖRÜŞÜRÜZ!", W / 2, 45, 32, ALT, an=.5, mx=W - 30); return K.al()
        p = S.pay[-1]; U = s.V[s.ad].h.uye; r = [int(i) for i in np.argsort(-p) if p[i] > 0]; t = max(1, p.sum()); kl = S.saat[-1][1] - s.t if S.saat and S.bit > 1e8 else None; ac = kl is not None and 0 <= kl <= 10; x = 8; K.kut(x, 7, 112, 52, 12, KIR if ac else (.13, .17, .32)); K.yaz(f"{max(0, math.ceil(kl))} sn" if kl is not None and kl < 900 else "BİTTİ" if S.bit < 1e8 else "...", x + 56, 34, 26, BEY, an=.5); K.yaz("ELEME" if kl is not None else "", x + 56, 53, 14, (1, .85, .5), F2, an=.5); x += 120; son = r[-1] if len(r) > 3 else None; Q = r[:3] + ([son] if son is not None else []); g = (W - x - 8) / max(3, len(Q)) - 5
        for j, i in enumerate(Q): sn = i == son; col = s.renk(U[i][1]); K.kut(x, 7, g, 52, 12, (.34, .05, .09) if sn else (.11, .14, .25)); K.kut(x, 7, 8, 52, 4, col); K.yaz(f"{r.index(i) + 1}. {buy(s.G(U[i][1]))}", x + 15, 31, 20, BEY, F, g - 20); K.yaz(("TEHLİKEDE " if sn else "") + f"%{100 * p[i] / t:.1f}".replace(".", ","), x + 15, 52, 17, ALT if not sn else (1, .6, .6), F2, g - 20); x += g + 5
        return K.al()
    def ciz_alt(s):
        """telefonda bu bölgenin üstüne YouTube sohbeti biner; büyük ekranda bilgi verir"""
        K = s.ka; K.zemin((.05, .065, .13), (.02, .025, .05)); K.yaz("ŞEHRİNİ YAZ!", W / 2, 62, 60, BEY, an=.5); K.yaz("Atkısını takayım, ilin güçlensin · Soru sor, cevap vereyim", W / 2, 98, 23, ALT, F2, an=.5, mx=W - 30); y = 116; K.kut(12, y, 336, 232, 18, (.08, .10, .20)); bg = bool(s.bil) and (s.sr is not None or int(s.z / 14) % 2 == 1)      # şehir desteği ile bilgi sıralaması dönüşümlü
        L = [(k.gor, p, (.16, .36, .62)) for k, p, _ in s.bilgeler()[:5]] if bg else [(s.G(u), n, s.renk(u)) for u, n in s.lig.most_common(5)]; K.yaz("BİLGİ SIRALAMASI" if bg else "BU GECE EN ÇOK DESTEK", 28, y + 32, 20, ALT); top = max(1, L[0][1]) if L else 1
        for j, (u, n, r) in enumerate(L): yy = y + 44 + j * 37; K.kut(28, yy, max(14, 304 * n / top), 30, 8, r); K.yaz(f"{j + 1}. {u}", 38, yy + 22, 19, BEY, F, 236); K.yaz(str(n), 326, yy + 22, 19, BEY, F, an=1)
        if not L: K.yaz("İlk destek senden gelsin!", 180, y + 130, 24, BEY, F2, an=.5, mx=300)
        K.kut(360, y, 348, 232, 18, (.08, .10, .20)); K.yaz("SOHBET", 376, y + 32, 20, ALT); yy = y + 222
        with s.kl: M = list(s.soh)
        for ad, m in reversed(M):
            L = K.sar(m, 21, 312, F2, 2); h = 27 + 25 * len(L)
            if yy - h < y + 40: break
            K.yaz(ad, 376, yy - h + 20, 17, (.55, .75, 1.), F, 312); [K.yaz(z, 376, yy - h + 43 + 25 * j, 21, BEY, F2) for j, z in enumerate(L)]; yy -= h
        if s.dusunen: g = list(s.dusunen.values())[-1]; K.kut(360, y - 0, 348, 40, 12, (.10, .30, .55)); K.yaz(f"{g[0]} soruyor, cevap geliyor...", 374, y + 27, 18, BEY, F2, 320)
        return K.al()
    # --- ana döngü
    def calistir(s, key, adres, gercek=True, rapor=10, bitis=None, kum=0.):
        p, sq, vq = s._yolla(key, adres); s.Kr = K = np.zeros((H, W, 3), np.uint8); n = 0; t0 = time.time(); kop = 0; sonkop = -9999; son = t0; gec = 0.; ist = collections.Counter(); s.hd["bas"] = s.z = getattr(s, 'z_ek', 0.); s.soz_son = s.bal_en = s.bal_bit = s.z; s.Y2.son = {k: v + s.z for k, v in s.Y2.son.items()}; K[0:SUY] = s.ciz_ust(); K[SRY:ALY] = s.ciz_sira(); K[ALY:H] = s.ciz_alt(); s.et = s.etiket(); cip = None; alfa = None
        s.hazirla()
        def gonder():
            nonlocal p, sq, vq, n, t0, kop, sonkop, son, gec, cip, alfa
            s.z = getattr(s, 'z_ek', 0.) + n / FPS; x, z = s.K.al(); o, tip = s.agz(z) if z is not None and len(z) else (0., 0)
            if n % 2 == 0:
                s.yuz.atki = s.atk.al(2 / FPS); K[SUY:HRY, 0:SUW] = s.yuz.ciz(o, tip, 2 / FPS, z is not None); e = s.et; yy = HRY - e.shape[0] - 5; q = K[yy:yy + e.shape[0], 6:6 + e.shape[1]]; mk = e.max(2) > 3; q[mk] = e[mk]
            if s.bal is not None and s.z > s.bal_bit: s.bal = None; s.ip += 1
            if n % 6 == 0:
                an = (id(s.bal), s.ip, s.sr and (s.sr["i"], int(s.sr["bit"] - s.z)))
                if an != s.bal_k: s.bal_k = an; K[SUY:HRY, SUW:W] = s.ciz_balon(s.z)
            if n % 10 == 1: a = s.ciz_cip(); cip = a[..., :3]; alfa = 1 - a[..., 3:] / 255
            if n % 10 == 4: K[SRY:ALY] = s.ciz_sira()
            if n % 20 == 7: K[ALY:H] = s.ciz_alt()
            if s.bal is None and s.sr is None and n % 240 == 0: s.ip += 1
            if s.sr and s.z > s.sr["bit"] and s.K.soz is None: s.soru_bit()
            if s.sonra2 and s.z > s.sonra2: s.sonra2 = 0.; s.soyle(4, ["hd3"], 10, "Altın dakika bitti, elinize sağlık! Yenisi için yazmaya devam!")
            G = K
            if cip is not None: G = K.copy(); a = G[HRY:HRY + 54].astype(np.float32); a *= alfa; a += cip; G[HRY:HRY + 54] = a.astype(np.uint8)
            a = (np.clip(x, -1, 1) * 32767).astype(np.int16)
            try:
                if p.koptu or p.poll() is not None: raise BrokenPipeError
                sq.put(np.repeat(a, 2).tobytes(), timeout=45); vq.put(G.tobytes(), timeout=45)
            except (BrokenPipeError, sy.queue.Full, OSError):
                if not key: raise
                kop = kop + 1 if n - sonkop < 60 * FPS else 1; sonkop = n; yaz("  Bağlantı koptu, yeniden bağlanılıyor", " ".join(p.hata[-2:])[:200]); p.kill()
                if kop > 4: raise RuntimeError("bağlantı kurulamadı")
                time.sleep(min(20, 3 * kop)); p, sq, vq = s._yolla(key, adres); t0 = time.time() - n / FPS
            if os.environ.get("KARE") and n % 900 == 450: os.makedirs(os.environ["KARE"], exist_ok=True); cv2.imwrite(f"{os.environ['KARE']}/{int(os.environ.get('KARE_BAS', 0)) + n // 900:03d}.jpg", G, [1, 80])
            if os.environ.get("BOZ") and n / FPS > float(os.environ["BOZ"]): raise RuntimeError("bilerek bozuldu (deneme)")
            n += 1; fark = t0 + n / FPS - time.time()
            if gercek and fark > 0: time.sleep(fark)
            elif gercek: gec = max(gec, -fark)
            if rapor and time.time() - son > rapor: son = time.time(); yaz(f"  YAYINDA {n / FPS / 60:.1f} dk  {s.ad} {s.t:.0f} sn  gecikme {max(0, -fark):.1f}  çizim {ist['c'] / max(1, ist['k']) * FPS:.0f}/sn  izleyen {s.izl}  {dict(s.sayac)}"); ist.clear()
        R = Ressam(s.sira[0]); s.R = R
        def ekran(m1, m2, sn):
            """harita yerine yazılı ekran (geri sayım, kapanış)"""
            Q = Kalem(KX, KY); Q.zemin((.08, .10, .24), (.03, .04, .09)); Q.yaz(m1, KX / 2, 90, 52, ALT, an=.5, mx=KX - 40)
            if sn is not None: Q.yaz(f"{int(sn) // 60}:{int(sn) % 60:02d}", KX / 2, 250, 150, BEY, an=.5)
            L = m2 if isinstance(m2, list) else [m2]
            for j, m in enumerate(L): Q.yaz(m, KX / 2, (320 if sn is not None else 150) + 44 * j, 34 if sn is not None else 32, BEY if j or sn is None else ALT, F2, an=.5, mx=KX - 40)
            return Q.al().copy()
        try:
            if s.sayim:
                sur = s.sayim if isinstance(s.sayim, (int, float)) else s.sayim[1]; s.sayim = (None, sur); f = 0; s.B.mac = ds.Durum(s.sira[0], ds.CanliSavas(s.V[s.sira[0]].h, 1, 570), s.V[s.sira[0]]); s.soyle(9, ["acilis"], 30, "Hoş geldiniz! Bu gece sonucu siz belirliyorsunuz!"); AC = ["da6", "dd2", "so1", "da3", "dd3", "be1", "da1", "ha1", "so12"]
                while f < sur * FPS:
                    s.t = f / FPS
                    if f % FPS == 0: K[HRY:HRY + KY] = ekran("YAYIN BİRAZDAN BAŞLIYOR", ["7 bölge + 81 il finali", "Şimdiden şehrini yaz, ilin güçlü başlasın!"], sur - f / FPS)
                    if f % 58 == 0: s.K.olcu(f // 58, 0, 0)
                    s.isle(); s.konusma(s.z)
                    if s.z - s.soz_son > 7 and s.K.soz is None and not s.kuy and AC and sur - s.t > 12: k = AC.pop(0); h = next((x for v in s.C["hamle"].values() for x in v if x["k"] == k), None); s.soyle(1, [k], 6, (h["e"] or h["m"]) if h else s.Dm.get(k))
                    gonder(); f += 1
            for s.no, s.ad in enumerate(s.sira):
                s.t_yayin = kum; kum += s.uzun.get(s.ad, 600.) if hasattr(s, "uzun") else 600.; h = s.V[s.ad].h; S = ds.CanliSavas(h, random.SystemRandom().randrange(1 << 30), s.hedef or ds.HEDEF.get(s.ad, 570)); s.B.mac = ds.Durum(s.ad, S, s.V[s.ad]); s.S = S; s.kuy = [q for q in s.kuy if q["cevap"]]; s.t = 0.; s.sonra = []; oi = 0; si = 0; bg = False; olc = 0; sonraki = None; b0 = time.time()
                for i, u in enumerate(h.uye):
                    if s.birikim[u[1]]: S.yuk[i] += min(4, s.birikim[u[1]]); S.top[i] += s.birikim[u[1]]; s.birikim[u[1]] = 0
                while not R.hazir():
                    s.isle(); s.konusma(s.z); gonder()
                    if time.time() - b0 > 60: raise RuntimeError("çizer hazırlanamadı")
                import datetime as dt; gn = s.C.get("gun", {}).get((dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=3)).strftime("%m-%d"), [])
                if gn and s.no % 2 == 0: g_ = gn[(s.no // 2) % len(gn)]; s.sonra.append((26., "gun", g_))
                if s.no >= s.asil: s.soyle(8, s.birini(["rv1"]), 12, "RÖVANŞ! 81 il yeniden sahada!")
                else: s.soyle(8, [s.ad, "basla"], 12, {"turkiye": "BÜYÜK FİNAL! Türkiye'nin 81 ili kapışıyor!"}.get(s.ad, f"{s.V[s.ad].temiz} kapışıyor! Son kalan il şampiyon!")); s.sonra.append((13., "kural", None)); bos_t = 18.
                while (a := S.adim()) is not None:
                    s.t = t = S.f / FPS; s.isle(); yo = ys = None
                    if len(S.olay) != oi:
                        for o in S.olay[oi:]: s.sonra.append(o)
                        oi = len(S.olay); yo = list(S.olay)
                    if len(S.saat) != si: si = len(S.saat); ys = list(S.saat)
                    for o in sorted([o for o in s.sonra if o[0] <= t], key=lambda o: o[0]):
                        s.sonra.remove(o)
                        if o[1] == "gun": s.soyle(4, [o[2]["k"]], 25, o[2]["m"])
                        elif o[1] == "kural":
                            if s.no % 2 == 0: s.soyle(7, ["dd12", "dd0"], 8, "Kum saati bitince en küçük il elenir. Şehrini yaz, ilin güçlensin!")
                            else: s.soyle(7, ["hd0"], 8, "Ortak hedef dolunca ALTIN DAKİKA başlıyor, bütün destekler iki kat!")
                        else: s.olay(*o)
                    kl = S.saat[-1][1] - t if S.saat else 99; fin = int((a[1] > 0).sum() == 2)
                    if t >= S.giris + olc * s.K.ol and S.bit > 1e8: s.K.olcu(olc, 2 if 0 < kl < 10 else 1 if olc % 16 >= 4 else 0, fin); olc += 1
                    if s.sr is None and s.H.K and not s.sagir() and S.bit > 1e8 and 16 < kl < 900 and s.z > 100 and s.z - s.Y2.son["soru"] > 250 and s.K.soz is None and int((a[1] > 0).sum()) > 2 and s.soru_bas(): s.Y2.son["soru"] = s.z; s.DF.hamle(s.z, "soru")      # sohbet yoğunken de soru vakti kaçmaz
                    if t > bos_t and s.K.soz is None and not s.kuy and s.z - s.soz_son > 2.2 and S.bit > 1e8: s.bosluk(); bos_t = t + random.uniform(3.5, 7.5)
                    s.konusma(s.z); R.yolla((a[0], a[1], yo, ys, S.bit if S.bit < 1e8 and not bg else None, None, (S.carpan() - 1).astype(np.float32) if S.f % 6 == 0 else None)); bg = bg or S.bit < 1e8; c0 = R.cizilen; R.al(K); ist["c"] += R.cizilen - c0; ist["k"] += 1
                    if S.bit < 1e8 and sonraki is None and s.no + 1 < len(s.sira): sonraki = Ressam(s.sira[s.no + 1]); s.R2 = sonraki
                    gonder()
                    if bitis and n / FPS > bitis: raise StopIteration
                yaz(f"  {s.ad} bitti: {S.f / FPS:.0f} sn, şampiyon {h.uye[S.sampiyon][1]}, destek {int(S.top.sum())}"); R.kapat()
                if sonraki is not None: R = s.R = sonraki
            # kapanış: gecenin yıldızları
            s.kapanis = True; Y = sorted([k for k in s.H.K.values() if k.destek], key=lambda k: -k.destek)[:5]; L = s.lig.most_common(1); s.soyle(9, ["yild"], 30, "Gecenin yıldızları ekranda! Destek veren herkese koca bir alkış!")
            if L: s.soyle(8, ["birinci", f"g{s.plaka[L[0][0]]}"], 30, f"Bu gece en çok desteği {s.G(L[0][0])} aldı: {L[0][1]} destek!", bas="GECENİN ŞEHRİ"); s.atki(L[0][0])
            if (Z := s.bilgeler()[:1]): s.soyle(7, s.birini(["bl3"]), 30, f"Gecenin bilgesi {Z[0][0].gor}: {Z[0][1]} puan! Kocaman bir alkış!", bas="GECENİN BİLGESİ")
            s.soyle(3, ["ab3" if s.kanal == "İller Savaşı" else "ab2"], 40, "Her Cuma ve Pazar 20:00'de buradayız, yerini ayırıyorum!" if s.kanal == "İller Savaşı" else "Zili açın, yeni yayında kapınızı ben çalayım!"); s.soyle(2, ["son"], 40, "Yayınımızın sonuna geldik. Destek veren herkese teşekkürler!"); K[HRY:HRY + KY] = ekran("GECENİN YILDIZLARI", [f"{i + 1}. {k.gor}" + (f" · {s.G(k.sehir)}" if k.sehir else "") + f" · {k.destek} destek" for i, k in enumerate(Y)] or ["Bir dahaki yayında ilk yıldız sen ol!"], None); f = 0; s.K.efekt("alkis", 0, .5)
            while f < 26 * FPS:
                if f % 58 == 0: s.K.olcu(f // 58, 0, 0)
                s.isle(); s.konusma(s.z); gonder(); f += 1
        except StopIteration: pass
        finally:
            for r in (R, getattr(s, "R2", None)):
                try: r and r.kapat()
                except Exception: pass
        sq.put(None); vq.put(None)
        try: p.wait(60)
        except subprocess.TimeoutExpired: p.kill()
        s.dur.set(); yaz(f"  bitti: {n} kare, en çok gecikme {gec:.1f} sn, {dict(s.sayac)}"); s.topla()
    def etiket(s):
        """YAPAY ZEKÂ SUNUCU etiketi hep görünür"""
        K = Kalem(190, 30); K.c.set_source_rgb(0, 0, 0); K.c.paint(); w = K.tw("YAPAY ZEKÂ SUNUCU", 15) + 18; K.kut(2, 2, w, 25, 6, ALT); K.yaz("YAPAY ZEKÂ SUNUCU", 11, 20, 15, (.10, .06, .02)); return K.al()[0:29, 0:int(w) + 4].copy()
    def topla(s):
        """yayın bitti: hafıza (izinliler), dersler, şehir ligi"""
        try:
            s.canli and s.canli.kapat(); n = s.H.kaydet(); D = s.DF.dersle(s.ders); D["yayin"][-1].update({"kanal": s.kanal, "kisi": len(s.H.K), **{a: s.sayac[b] for a, b in (("destek", "destek"), ("cevap", "cevap"), ("sesli", "sesli cevap"), ("dogaclama", "doğaçlama"), ("dogru", "doğru cevap"))}}); json.dump(D, open(f"{BURA}/dersler.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
            try: J = json.load(open(f"{BURA}/lig.json", encoding="utf-8"))
            except Exception: J = {"il": {}, "sampiyon": {}}
            for u, v in s.lig.items(): J["il"][u] = J["il"].get(u, 0) + v
            for u in getattr(s, "sampiyon", []): J["sampiyon"][u] = J["sampiyon"].get(u, 0) + 1
            json.dump(J, open(f"{BURA}/lig.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0); yaz(f"  hafızada izinli {n} kişi; dersler ve şehir ligi yazıldı; yapay zekâ: {dict(s.A.say)}, orta {sorted(s.A.sure)[len(s.A.sure) // 2] if s.A.sure else 0:.1f} sn; sohbet {s.okuyan.sorgu if hasattr(s, 'okuyan') else 0} bağlantı")
        except Exception as e: import traceback; traceback.print_exc()
    def birak(s): sy.Yayin.birak(s)
    def devral(s, eski):
        """hata sonrası yeniden başlarken kişileri, destekleri ve günlüğü korur"""
        s.H, s.lig, s.DF, s.sayac, s.srk, s.canli, s.A = eski.H, eski.lig, eski.DF, eski.sayac, eski.srk, eski.canli, eski.A; s.soh = eski.soh; s.sampiyon = getattr(eski, "sampiyon", []); s.bil, s.bil_lider, s.rovans, s.son_an = eski.bil, eski.bil_lider, eski.rovans, eski.son_an; s.z_ek = eski.z + getattr(eski, "z_ek", 0.)
