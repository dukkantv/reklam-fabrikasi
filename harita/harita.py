"""Sessiz harita videosu: bir imparatorluğun sınırları yıl yıl (Gizli Tarih | History Maps).

Veri: aourednik/historical-basemaps (açık kaynak tarihî sınırlar; açıklamaya kaynak yazılır).
Çizim, yıl sayacı, olay yazıları ve müzik tamamen kodla üretilir (telif yok).

Kullanım:  python3 harita/harita.py harita/seriler/osmanli.json cikti/osmanli.mp4 [kare <yıl>...]
"""
import json
import math
import os
import subprocess
import sys
import urllib.request
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

KOK = os.path.dirname(os.path.abspath(__file__))
VERI = os.path.join(KOK, "veri")
W, H, FPS, SR = 1080, 1920, 30, 44100
URL = "https://raw.githubusercontent.com/aourednik/historical-basemaps/master/geojson/world_{}.geojson"

FONT_SAYI = os.path.join(KOK, "fonts", "Anton-Regular.ttf")   # OFL lisansı: fonts/OFL-Anton.txt
FONT_BASLIK = os.path.join(os.path.dirname(KOK), "arena", "fonts", "InterDisplay-Black.otf")
FONT_YAZI = os.path.join(os.path.dirname(KOK), "arena", "fonts", "InterDisplay-Bold.otf")

DENIZ = (14, 24, 38)
KARA = (52, 58, 66)
KARA_KENAR = (78, 86, 96)
ALTIN = (214, 175, 92)


def font(yol, boy):
    try:
        return ImageFont.truetype(yol, boy)
    except OSError:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", boy)


def dosya_adi(yil):
    return f"bc{-yil}" if yil < 0 else str(yil)


def basliklar(seri):
    """Küresel (İngilizce) kanal: büyük satır İngilizce ad, küçük satır İngilizce alt başlık.
    11 Ara 2026: ekranda Türkçe kalmadı (yabancı izleyici karışıklığı); alt satır seri["alt_en"] ya da 'Every Year'."""
    en = seri["baslik_en"].split(" · ")[0]
    return en.upper(), seri.get("alt_en", "Every Year")


def yil_yazi(yil):
    """Ekranda yıl: MÖ yıllar '500 BC' (11 Ara 2026: İngilizce kanal; ikinci satır yok)."""
    return (f"{-yil} BC", "") if yil < 0 else (str(yil), "")


def geojson(yil):
    os.makedirs(VERI, exist_ok=True)
    yol = os.path.join(VERI, f"world_{dosya_adi(yil)}.geojson")
    if not os.path.exists(yol):
        urllib.request.urlretrieve(URL.format(dosya_adi(yil)), yol)
    return json.load(open(yol, encoding="utf-8"))


class Izdusum:
    """Basit eşdikdörtgen izdüşüm; harita alanı ekranın ortasındaki kutuya sığdırılır."""

    def __init__(self, bolge, kutu):
        self.lon0, self.lon1, self.lat0, self.lat1 = bolge
        self.x0, self.y0, self.x1, self.y1 = kutu
        self.k = math.cos(math.radians((self.lat0 + self.lat1) / 2))
        gen = (self.lon1 - self.lon0) * self.k
        yuk = self.lat1 - self.lat0
        s = min((self.x1 - self.x0) / gen, (self.y1 - self.y0) / yuk)
        self.s = s
        self.ox = (self.x0 + self.x1) / 2 - (self.lon0 + self.lon1) / 2 * self.k * s
        self.oy = (self.y0 + self.y1) / 2 + (self.lat0 + self.lat1) / 2 * s

    def __call__(self, lon, lat):
        return (self.ox + lon * self.k * self.s, self.oy - lat * self.s)


def halkalar(geom):
    if geom["type"] == "Polygon":
        yield from geom["coordinates"][:1]
    elif geom["type"] == "MultiPolygon":
        for p in geom["coordinates"]:
            yield p[0]


def eslesir(props, adlar):
    return props.get("NAME") in adlar


def vasal_mi(props, adlar):
    return props.get("NAME") not in adlar and props.get("SUBJECTO") in adlar


def ulke_rengi(ad):
    import hashlib
    h = int(hashlib.md5((ad or "?").encode()).hexdigest()[:6], 16)
    import colorsys
    r, g, b = colorsys.hsv_to_rgb((h % 360) / 360, 0.42 + (h >> 9) % 20 / 100, 0.62 + (h >> 4) % 18 / 100)
    return int(r * 255), int(g * 255), int(b * 255)


def dunya_katmani(yil, seri, izd):
    """Dünya modu: her devlet kendi renginde; en büyük devletlerin adları etiket olarak döner."""
    d = geojson(yil)
    taban = Image.new("RGB", (W, H), DENIZ)
    ciz = ImageDraw.Draw(taban)
    alanlar = {}
    for f in d["features"]:
        if not f.get("geometry"):
            continue
        p = f["properties"]
        ad = p.get("NAME")
        devlet = bool(ad) and ad not in seri.get("etiket_disi", []) and not any(
            k in ad.lower() for k in ("hunter", "gatherer", "nomad", "farmer", "pastoral", "peoples", "culture",
                                      "tribes", "herders", "foragers", "fishers", "horticultur"))
        for h in halkalar(f["geometry"]):
            nok = [izd(x, y) for x, y in h]
            if len(nok) < 3:
                continue
            ciz.polygon(nok, fill=ulke_rengi(ad) if devlet else KARA, outline=(20, 26, 36))
            if devlet:
                # sadece görünen alandaki parçalar etiket adayı (görünmeyen devletin adı kenara yapışmasın)
                nok = [(min(max(x, 0), W), min(max(y, izd.y0), izd.y1)) for x, y in nok]
                xs, ys = [q[0] for q in nok], [q[1] for q in nok]
                a = 0.5 * abs(sum(xs[i] * ys[i - 1] - xs[i - 1] * ys[i] for i in range(len(nok))))
                if a > 900 and a > alanlar.get(ad, (0,))[0]:
                    alanlar[ad] = (a, sum(xs) / len(xs), sum(ys) / len(ys))
    etiketler = sorted(((a, ad, x, y) for ad, (a, x, y) in alanlar.items()), reverse=True)[:seri.get("etiket_sayi", 14)]
    return taban, etiketler


def katman(yil, seri, izd):
    """Bir yılın haritası: (taban resmi, imparatorluk maskesi, vasal maskesi)."""
    d = geojson(yil)
    adlar = set(seri["adlar"])
    taban = Image.new("RGB", (W, H), DENIZ)
    ciz = ImageDraw.Draw(taban)
    maske = Image.new("L", (W, H), 0)
    vasal = Image.new("L", (W, H), 0)
    cm, cv = ImageDraw.Draw(maske), ImageDraw.Draw(vasal)
    for f in d["features"]:
        if not f.get("geometry"):
            continue
        p = f["properties"]
        for h in halkalar(f["geometry"]):
            nok = [izd(x, y) for x, y in h]
            if len(nok) < 3:
                continue
            ciz.polygon(nok, fill=KARA, outline=KARA_KENAR)
            if eslesir(p, adlar):
                cm.polygon(nok, fill=255)
            elif seri.get("vasallar", True) and vasal_mi(p, adlar):
                cv.polygon(nok, fill=255)
    return taban, maske, vasal


def nokta_katmani(seri, izd, yil):
    """Veri setinde olmayan erken yıllar için (ör. 1299 Söğüt): başlangıç noktası çemberi."""
    maske = Image.new("L", (W, H), 0)
    for b in seri.get("baslangic", []):
        if b["yil_bas"] <= yil <= b["yil_son"]:
            x, y = izd(b["lon"], b["lat"])
            g = (yil - b["yil_bas"]) / max(1, b["yil_son"] - b["yil_bas"])
            r = (b["yaricap"] + (b.get("yaricap_son", b["yaricap"]) - b["yaricap"]) * g) * izd.s
            ImageDraw.Draw(maske).ellipse([x - r, y - r, x + r, y + r], fill=255)
    return maske


def boyali(taban, maske, vasal, renk, vasal_renk):
    resim = taban.copy()
    resim.paste(Image.new("RGB", (W, H), vasal_renk), (0, 0), vasal)
    resim.paste(Image.new("RGB", (W, H), renk), (0, 0), maske)
    # imparatorluğun kenarına ince parlak çizgi
    kenar = maske.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0)
    resim.paste(Image.new("RGB", (W, H), (255, 228, 200)), (0, 0), kenar)
    return resim


def ortala(ciz, metin, f, y, renk, golge=True):
    w = ciz.textlength(metin, font=f)
    if golge:
        ciz.text(((W - w) / 2 + 3, y + 3), metin, font=f, fill=(0, 0, 0))
    ciz.text(((W - w) / 2, y), metin, font=f, fill=renk)


def etiket_ciz(resim, etiketler, alfa):
    if not etiketler or alfa <= 0:
        return
    ciz = ImageDraw.Draw(resim, "RGBA")
    en_buyuk = etiketler[0][0] or 1
    dolu = []   # çizilen etiketlerin kutuları: üst üste binen küçük etiket atlanır
    for a, ad, x, y in etiketler:
        boy = int(max(16, min(44, 44 * (a / en_buyuk) ** 0.35)) * (W / 1920 if W > H else 1))
        f = font(FONT_YAZI, boy)
        w = ciz.textlength(ad, font=f)
        x = min(max(x, w / 2 + 12), W - w / 2 - 12)
        kutu = (x - w / 2 - 6, y - boy / 2 - 4, x + w / 2 + 6, y + boy / 2 + 4)
        if any(not (kutu[2] < k[0] or kutu[0] > k[2] or kutu[3] < k[1] or kutu[1] > k[3]) for k in dolu):
            continue
        dolu.append(kutu)
        ciz.text((x - w / 2, y - boy / 2), ad, font=f, fill=(255, 255, 255, int(235 * alfa)),
                 stroke_width=max(2, boy // 10), stroke_fill=(0, 0, 0, int(200 * alfa)))


def susle(resim, seri, yil, olay, olay_alfa):
    ciz = ImageDraw.Draw(resim, "RGBA")
    yatay = W > H
    tr_yil, en_yil = yil_yazi(yil)
    if yatay:
        ciz.rectangle([0, 0, W, 96], fill=(8, 12, 20, 225))
        b1, b2 = basliklar(seri)
        ciz.text((40, 18), b1, font=font(FONT_BASLIK, 44), fill=(255, 255, 255))
        bw = ciz.textlength(b2, font=font(FONT_YAZI, 32))
        ciz.text((W - 40 - bw, 28), b2, font=font(FONT_YAZI, 32), fill=ALTIN)
        # yıl: sol alt köşe
        ciz.rounded_rectangle([30, H - 230, 470, H - 40], 24, fill=(8, 12, 20, 215), outline=ALTIN + (255,), width=3)
        fy = font(FONT_SAYI, 120 if len(tr_yil) <= 4 else 96 if len(tr_yil) <= 7 else 80)
        w = ciz.textlength(tr_yil, font=fy)
        ciz.text((250 - w / 2, H - 222), tr_yil, font=fy, fill=(255, 255, 255))
        if en_yil:
            w = ciz.textlength(en_yil, font=font(FONT_YAZI, 30))
            ciz.text((250 - w / 2, H - 80), en_yil, font=font(FONT_YAZI, 30), fill=ALTIN)
        if olay and olay_alfa > 0:
            a = int(255 * olay_alfa)
            f1, f2 = font(FONT_BASLIK, 44), font(FONT_YAZI, 32)
            gen = ciz.textlength(olay["en"], font=f1) + 60
            ciz.rounded_rectangle([W - 30 - gen, H - 160, W - 30, H - 40], 24, fill=(8, 12, 20, int(215 * olay_alfa)))
            ciz.text((W - gen, H - 140), olay["en"], font=f1, fill=(255, 214, 140, a))
    else:
        ciz.rectangle([0, 0, W, 330], fill=(8, 12, 20, 235))
        ciz.rectangle([0, H - 470, W, H], fill=(8, 12, 20, 235))
        ciz.line([(90, 330), (W - 90, 330)], fill=ALTIN + (255,), width=3)
        ciz.line([(90, H - 470), (W - 90, H - 470)], fill=ALTIN + (255,), width=3)
        boy = 66
        b1, b2 = basliklar(seri)
        while boy > 34 and ciz.textlength(b1, font=font(FONT_BASLIK, boy)) > W - 70:
            boy -= 2
        ortala(ciz, b1, font(FONT_BASLIK, boy), 92 + (66 - boy) // 2, (255, 255, 255))
        ortala(ciz, b2, font(FONT_YAZI, 44), 186, ALTIN)
        ortala(ciz, tr_yil, font(FONT_SAYI, 230 if len(tr_yil) <= 4 else 170 if len(tr_yil) <= 7 else 140), H - 455, (255, 255, 255))
        if olay and olay_alfa > 0:
            a = int(255 * olay_alfa)
            f1, f2 = font(FONT_BASLIK, 50), font(FONT_YAZI, 38)
            for metin, f, y, renk in ((olay["en"], f1, H - 140, (255, 214, 140)),):
                while f.size > 30 and ciz.textlength(metin, font=f) > W - 60:
                    f = font(FONT_BASLIK, f.size - 2)
                w = ciz.textlength(metin, font=f)
                ciz.text(((W - w) / 2 + 2, y + 2), metin, font=f, fill=(0, 0, 0, a))
                ciz.text(((W - w) / 2, y), metin, font=f, fill=renk + (a,))
    if olay and olay_alfa > 0 and "_xy" in olay:   # olayın yeri: nabız gibi atan halka
        x, y = olay["_xy"]
        for r, al in ((34, 60), (22, 120), (11, 255)):
            ciz.ellipse([x - r, y - r, x + r, y + r], outline=(255, 214, 140, int(al * olay_alfa)), width=4)
    ciz.text((40 if not yatay else 500, H - 50 if not yatay else H - 34), seri.get("kunye", ""),
             font=font(FONT_YAZI, 22), fill=(120, 128, 140, 255))
    return resim


def zaman_cizelgesi(seri):
    """Her kare için (yıl, önceki anlık görüntü, sonraki, geçiş oranı, olay sırası).
    Zaman sabit hızla akar ama her olayın yılında ~1,4 sn durur; sonda 1,5 sn bekler."""
    yillar = seri["yillar"]
    bas, son = seri["yil_bas"], seri["yil_son"]
    olaylar = sorted(seri["olaylar"], key=lambda o: o["yil"])
    DUR, SON_BEK = 1.4, 1.5
    hareket = seri["sure_sn"] - DUR * len(olaylar) - SON_BEK
    hiz = (son - bas) / hareket          # yıl / sn
    plan = []                            # (süre, yıl_bas, yıl_son, olay_idx)
    y = bas
    for k, o in enumerate(olaylar):
        if o["yil"] > y:
            plan.append(((o["yil"] - y) / hiz, y, o["yil"], None))
        plan.append((DUR, o["yil"], o["yil"], k))
        y = o["yil"]
    if son > y:
        plan.append(((son - y) / hiz, y, son, None))
    plan.append((SON_BEK, son, son, None))
    kareler, son_olay = [], None
    for sure, y0, y1, ok in plan:
        n = max(1, int(round(sure * FPS)))
        for j in range(n):
            yil = int(round(y0 + (y1 - y0) * j / n))
            if ok is not None:
                son_olay = ok
            onceki = max([v for v in yillar if v <= yil] or [None]) if any(v <= yil for v in yillar) else None
            sonraki = min([v for v in yillar if v >= yil] or [yillar[-1]])
            if onceki is None:                 # ilk anlık görüntüden önce: imparatorluk sadece başlangıç çemberi
                oran = max(0.0, 1 - (sonraki - yil) / 25)   # son 25 yılda ilk haritaya yumuşak geçiş
                kareler.append((yil, None, sonraki, oran, son_olay))
                continue
            oran = 0.0 if sonraki == onceki else (yil - onceki) / (sonraki - onceki)
            kareler.append((yil, onceki, sonraki, oran, son_olay))
    seri["_olaylar_sirali"] = olaylar
    return kareler


def muzik(sure, olay_anlari, yol):
    """Kodla üretilen sakin, epik bir fon: düşük drone + yavaş akorlar + olaylarda davul vuruşu."""
    n = int(sure * SR)
    t = np.arange(n) / SR
    ses = np.zeros(n)
    akorlar = [(55.0, 82.41, 110.0), (49.0, 73.42, 98.0), (43.65, 65.41, 87.31), (49.0, 73.42, 98.0)]
    blok = 6.0
    for i in range(int(sure / blok) + 1):
        a, b = int(i * blok * SR), min(n, int((i + 1) * blok * SR) + SR)
        if a >= n:
            break
        tt = t[a:b] - t[a]
        zarf = np.minimum(1, tt / 1.5) * np.minimum(1, np.maximum(0, (blok + 1 - tt)) / 1.5)
        for f in akorlar[i % len(akorlar)]:
            for carpan, guc in ((1, 0.22), (2, 0.08), (3, 0.03)):
                ses[a:b] += guc * zarf * np.sin(2 * np.pi * f * carpan * tt + np.sin(2 * np.pi * 0.2 * tt) * 0.4)
    for an in olay_anlari:   # davul (timpani benzeri)
        a = int(an * SR)
        if a >= n:
            continue
        tt = np.arange(min(n - a, int(1.6 * SR))) / SR
        ses[a:a + len(tt)] += 0.9 * np.exp(-tt * 4) * np.sin(2 * np.pi * (70 - 25 * tt) * tt)
    ses = np.tanh(ses * 0.9)
    ses *= np.minimum(1, t / 1.0) * np.minimum(1, (sure - t) / 1.5)
    pcm = (ses / max(1e-6, np.abs(ses).max()) * 0.7 * 32767).astype(np.int16)
    with wave.open(yol, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def uret(seri_yolu, cikti, sadece_kareler=None):
    global W, H
    seri = json.load(open(seri_yolu, encoding="utf-8"))
    W, H = seri.get("boyut", [1080, 1920])
    yatay = W > H
    izd = Izdusum(seri["bolge"], (0, 96, W, H) if yatay else (20, 360, W - 20, H - 500))
    renk, vasal_renk = tuple(seri.get("renk", (178, 34, 46))), tuple(seri.get("vasal_renk", (120, 52, 60)))
    dunya = seri.get("mod") == "dunya"
    onbellek, etiket = {}, {}

    def resim_yil(y):
        if y not in onbellek:
            if dunya:
                onbellek[y], etiket[y] = dunya_katmani(y, seri, izd)
            else:
                taban, maske, vasal = katman(y, seri, izd)
                onbellek[y] = boyali(taban, maske, vasal, renk, vasal_renk)
            # bellek: en fazla 4 harita tut
            for eski in [k for k in onbellek if k not in (y,)][:-3]:
                onbellek.pop(eski, None)
        return onbellek[y]

    for o in seri["olaylar"]:
        if "lon" in o:
            o["_xy"] = izd(o["lon"], o["lat"])
    kareler = zaman_cizelgesi(seri)
    olaylar = seri["_olaylar_sirali"]
    ilk_kare = {}
    for i, k in enumerate(kareler):
        if k[4] is not None and k[4] not in ilk_kare:
            ilk_kare[k[4]] = i
    GOSTER = int(1.75 * FPS)   # olay yazısı yalnız duraklama boyunca (+0,35 sn) görünür; yıllar akarken eski olay kalmasın

    def olay_bul(i):
        ok = kareler[i][4]
        if ok is None:
            return None, 0
        g = (i - ilk_kare[ok]) / GOSTER
        if g >= 1:
            return None, 0
        return olaylar[ok], min(1, g * 8, (1 - g) * 5)

    def bos_taban():
        if "_bos" not in onbellek:
            taban, _, _ = katman(seri["yillar"][0], seri, izd)
            onbellek["_bos"] = taban
        return onbellek["_bos"]

    def kare(i):
        yil, a, b, oran, _ = kareler[i]
        if a is None:
            r = Image.blend(bos_taban(), resim_yil(b), oran) if oran > 0 else bos_taban()
        else:
            r = resim_yil(a) if oran <= 0 else Image.blend(resim_yil(a), resim_yil(b), oran)
        nm = nokta_katmani(seri, izd, yil)
        if nm.getbbox():
            r = r.copy()
            r.paste(Image.new("RGB", (W, H), renk), (0, 0), nm)
        if dunya:   # yakın olan anlık haritanın ülke adları (geçişte yumuşakça değişir)
            r = r.copy()
            if a is None:
                etiket_ciz(r, etiket.get(b), oran)
            else:
                etiket_ciz(r, etiket.get(a), max(0.0, 1 - oran * 2))
                etiket_ciz(r, etiket.get(b), max(0.0, oran * 2 - 1))
        o, al = olay_bul(i)
        return susle(r.copy(), seri, yil, o, al)

    if sadece_kareler:
        for y in sadece_kareler:
            i = next(j for j, k in enumerate(kareler) if k[0] >= int(y)) + int(0.5 * FPS)
            kare(i).save(f"{cikti}_{y}.jpg", quality=88)
        return
    os.makedirs(os.path.dirname(os.path.abspath(cikti)), exist_ok=True)
    wav = cikti + ".wav"
    olay_anlari = [ilk_kare[k] / FPS for k in sorted(ilk_kare)]
    muzik(seri["sure_sn"], olay_anlari, wav)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
                          cikti], stdin=subprocess.PIPE)
    for i in range(len(kareler)):
        p.stdin.write(kare(i).tobytes())
    p.stdin.close()
    p.wait()
    os.remove(wav)
    print("hazır:", cikti)


if __name__ == "__main__":
    kareler = sys.argv[4:] if len(sys.argv) > 3 and sys.argv[3] == "kare" else None
    uret(sys.argv[1], sys.argv[2], kareler)
