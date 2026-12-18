# Kıssadan Hisse — Drama Bite için çizgi film hikâye videosu (18 Ara 2026, Levent: "hep aynı tarz, insanlar sıkıldı").
# Hikâye (kissalar.json) -> Levent'in ücretsiz ses klonu ("hikaye" tarzı) -> cairo ile çizilen hareketli sahneler
# -> altyazı (konuşulan kelime sarı) -> kodla üretilen telifsiz müzik + çekiç sesi -> 1080x1920 mp4 + kapak.
# Kullanım:
#   python kissa/kissa.py [kissa_id]        (boşsa sıradaki kullanılmamış kıssa)
#   SES=tahmin python kissa/kissa.py civi   (ses klonu olmadan, okuma süresi tahminiyle hızlı önizleme)
import json, math, os, re, subprocess, sys, wave

import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
sys.path.insert(0, KOK)
import ciz  # noqa: E402

W, H, FPS = ciz.W, ciz.H, 30
CIKTI = os.path.join(BURA, "out")
FONT = os.path.join(KOK, "yeni_format", "fontlar")
SR = 24000
ALTIN, KOYU = (255, 196, 61), (34, 30, 40)


def buyuk(metin):
    """Türkçe büyük harf: i→İ, ı→I (Python'un upper()'ı 'i'yi 'I' yapar)."""
    return metin.replace("i", "İ").replace("ı", "I").upper()


def font(ad, boy):
    return ImageFont.truetype(os.path.join(FONT, ad), boy)


# ------------------------------------------------------------------ ses
def cumleler(metin):
    return [c.strip() for c in re.split(r"(?<=[.!?…])\s+(?=[A-ZÇĞİÖŞÜ\"“'])", metin.strip()) if c.strip()]


# 18 Ara 2026 (Levent: "kadının sesi ayrı, yaşlı kadının sesi ayrı, çocuğun sesi ayrı olmalı; daha dramatik, daha akıcı"):
# Anlatıcı = Levent'in klonu, "drama" tarzı. Tırnak içi konuşmalar = karakterin kendi sesi.
# Kadın/erkek temel ses: edge-tts (Emel/Ahmet, ücretsiz) ile 12 sn'lik örnek üretilir, chatterbox o örneği klonlar
# (duygu/abartı ayarı chatterbox'ta), sonra yaş/ton ffmpeg ile verilir (yaşlı: kalın+titrek+yavaş, çocuk: ince+hızlı).
SES_TIPI = {   # ses -> (temel, perde çarpanı, hız, titreme)
    "kadin_genc":  ("kadin", 1.00, 1.03, 0.0),
    "kadin_yasli": ("kadin", 0.90, 0.88, 0.10),
    "cocuk":       ("kadin", 1.30, 1.06, 0.0),
    "erkek":       ("erkek", 1.00, 1.02, 0.0),
    "erkek_yasli": ("erkek", 0.92, 0.88, 0.08),
}
TEMEL_ORNEK = {
    "kadin": ("tr-TR-EmelNeural", "Bu evde kimse benim emeğimi görmüyor. Sabahtan akşama kadar çalışıyorum, "
              "yine de bir teşekkür bile duymuyorum. Artık yoruldum, gerçekten çok yoruldum."),
    "erkek": ("tr-TR-AhmetNeural", "Bak oğlum, hayat sandığın kadar kolay değil. İnsan bazen kaybederek öğrenir. "
              "Ama düştüğün yerden kalkmasını bilirsen, kimse seni yenemez."),
}


def karakter_sesi(k, kid):
    """Karakterin ses tipi: kıssada 'ses' yazılıysa o, yoksa karakter tipinden tahmin."""
    if not kid or kid not in k.get("karakterler", {}):
        return None
    kar = k["karakterler"][kid]
    if kar.get("ses") in SES_TIPI:
        return kar["ses"]
    tip = kar.get("tip", kid)
    if tip in ("cocuk", "kiz"):
        return "cocuk"
    if tip == "kadin":
        return "kadin_yasli" if kar.get("kambur") else "kadin_genc"
    if tip == "yasli" or kar.get("kambur"):
        return "erkek_yasli"
    return "erkek"


def _temel_ref(temel):
    hedef = f"/tmp/kissa_ref_{temel}.wav"
    if not os.path.exists(hedef):
        ses, yazi = TEMEL_ORNEK[temel]
        subprocess.run(["edge-tts", "--voice", ses, "--rate=-6%", "--text", yazi, "--write-media", hedef + ".mp3"],
                       check=True, timeout=90)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", hedef + ".mp3", "-ac", "1", "-ar", "24000",
                        "-af", "loudnorm=I=-18:TP=-2", hedef], check=True)
    return hedef


def _ton_ver(yol, ses):
    _, perde, hiz, titreme = SES_TIPI[ses]
    if perde == 1.0 and hiz == 1.0 and not titreme:
        return
    f = [f"asetrate={int(24000 * perde)}", "aresample=24000", f"atempo={hiz / perde:.4f}"]
    if titreme:
        f.append(f"vibrato=f=5.5:d={titreme}")
    if perde < 1:
        f.append("lowpass=f=7000")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", yol, "-af", ",".join(f), yol + ".t.wav"], check=True)
    os.replace(yol + ".t.wav", yol)


def _karakter_oku(metin, ses, yol):
    import torch
    import torchaudio as ta
    import ucretsiz_ses
    from turkce_sayi import duzelt
    temel = SES_TIPI[ses][0]
    bagir = metin.rstrip().endswith("!")
    try:
        ref = _temel_ref(temel)
        m = ucretsiz_ses.model()
        w = m.generate(duzelt(metin), language_id="tr", audio_prompt_path=ref,
                       exaggeration=0.85 if bagir else 0.6, cfg_weight=0.35 if bagir else 0.45, temperature=0.8)
        ta.save(yol, w, m.sr)
    except Exception as e:   # edge-tts'e ulaşılamazsa: Levent'in klonu, perdesi değiştirilerek
        print("karakter sesi yedeğe düştü:", e, flush=True)
        ucretsiz_ses.oku("drama", metin, yol)
        yedek = {"kadin_genc": 1.28, "kadin_yasli": 1.15, "cocuk": 1.5, "erkek": 1.0, "erkek_yasli": 0.92}[ses]
        SES_TIPI["_yedek"] = ("erkek", yedek, SES_TIPI[ses][2], SES_TIPI[ses][3])
        ses = "_yedek"
    _ton_ver(yol, ses)


def seslendir(parcalar, kimler=None):
    """parcalar: [metin,...], kimler: [ses tipi ya da None(anlatıcı),...] -> [(np.float32 dalga, süre)]"""
    mod = os.environ.get("SES", "klon")
    kimler = kimler or [None] * len(parcalar)
    os.makedirs(os.path.join(CIKTI, "ses"), exist_ok=True)
    sonuc = []
    if mod == "klon":
        import ucretsiz_ses
        for i, m in enumerate(parcalar):
            yol = os.path.join(CIKTI, "ses", f"c{i:02d}.wav")
            okunacak = m.replace("“", "").replace("”", "").replace('"', "")
            if kimler[i]:
                _karakter_oku(okunacak, kimler[i], yol)
            else:
                ucretsiz_ses.oku(os.environ.get("KISSA_TARZ", "drama"), okunacak, yol)
            # sessizlik kırp + 24 kHz mono
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", yol, "-af",
                            "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                            "silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5",
                            "-ac", "1", "-ar", str(SR), yol + ".k.wav"], check=True)
            with wave.open(yol + ".k.wav") as w:
                d = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
            sonuc.append((d, len(d) / SR))
            print(f"ses {i + 1}/{len(parcalar)} [{kimler[i] or 'anlatıcı'}]: {len(d) / SR:.1f} sn · {m[:50]}", flush=True)
    else:  # tahmin: ~14 harf/sn
        for m in parcalar:
            sure = max(1.0, len(m) / 14.0)
            sonuc.append((np.zeros(int(sure * SR), np.float32), sure))
    return sonuc


def cekic_sesi():
    n = int(0.16 * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(3)
    w = (np.sin(2 * np.pi * 1850 * t) * 0.5 + np.sin(2 * np.pi * 620 * t) * 0.6 + rng.normal(0, 0.5, n) * np.exp(-t * 90))
    return (w * np.exp(-t * 38) * 0.55).astype(np.float32)


def sokme_sesi():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = 900 + 1400 * t / 0.35
    w = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 38 * t))
    return (w * np.minimum(1, t * 40) * np.exp(-t * 6) * 0.18).astype(np.float32)


# ------------------------------------------------------------------ zaman çizelgesi
def plan_kur(k):
    sahneler = [dict(s) for s in k["sahneler"]]
    sahneler.append({"tur": "hisse", "metin": "Kıssadan hisse: " + k["hisse"], "zemin": sahneler[-1].get("zemin", "bahce"),
                     "isik": sahneler[-1].get("isik", "gunduz")})
    sahneler.append({"tur": "cta", "metin": k["cta"], "zemin": sahneler[-1]["zemin"], "isik": sahneler[-1]["isik"]})
    parcalar, sahip, kimler = [], [], []
    for si, s in enumerate(sahneler):
        tirnak_acik = False   # çok cümleli konuşma: “Yeter artık! Bundan sonra ... yiyeceksin!” -> ikisi de karakterin
        for c in cumleler(s["metin"]):
            parcalar.append(c)
            sahip.append(si)
            konusuyor = (tirnak_acik or "“" in c or c.startswith('"')) and s.get("konusan")
            kimler.append(karakter_sesi(k, s["konusan"]) if konusuyor and s.get("tur") not in ("hisse", "cta") else None)
            if "“" in c or "”" in c:
                tirnak_acik = c.rfind("“") > c.rfind("”")
    sesler = seslendir(parcalar, kimler)
    t = 0.25
    cumle_zaman = []
    for i, (d, sure) in enumerate(sesler):
        son_cumle = i + 1 == len(sesler) or sahip[i + 1] != sahip[i]
        cumle_zaman.append((t, t + sure, parcalar[i], sahip[i]))
        # akıcılık: cümle arası kısa; anlatıcıdan karaktere geçişte kısa bir nefes
        degisim = i + 1 < len(sesler) and kimler[i + 1] != kimler[i]
        t += sure + (0.38 if son_cumle else (0.2 if degisim else 0.1))
    toplam = t + 1.2
    for si, s in enumerate(sahneler):
        s["bas"] = 0.0 if si == 0 else next(c[0] for c in cumle_zaman if c[3] == si) - 0.3
    for si, s in enumerate(sahneler):
        s["bit"] = sahneler[si + 1]["bas"] if si + 1 < len(sahneler) else toplam
    return sahneler, cumle_zaman, sesler, toplam


# ------------------------------------------------------------------ yazı katmanları (PIL, önbellekli)
_onbellek = {}


def _konturlu(d, xy, metin, f, renk, kalin=7, golge=True):
    if golge:
        d.text((xy[0] + 4, xy[1] + 6), metin, font=f, fill=(0, 0, 0, 120), stroke_width=kalin, stroke_fill=(0, 0, 0, 120))
    d.text(xy, metin, font=f, fill=renk, stroke_width=kalin, stroke_fill=(20, 16, 24, 255))


def satirla(metin, f, gen):
    kelimeler, satirlar, s = metin.split(), [], ""
    for k in kelimeler:
        dene = (s + " " + k).strip()
        if f.getlength(dene) > gen and s:
            satirlar.append(s)
            s = k
        else:
            s = dene
    return satirlar + ([s] if s else [])


def altyazi_katman(metin, aktif):
    """aktif: şu an okunan kelimenin sırası. Döner: (RGBA dizi, x, y)"""
    anahtar = ("alt", metin, aktif)
    if anahtar in _onbellek:
        return _onbellek[anahtar]
    f = font("InterDisplay-Black.otf", 66)
    satirlar = satirla(metin, f, 900)
    if len(satirlar) > 3:
        f = font("InterDisplay-Black.otf", 56)
        satirlar = satirla(metin, f, 940)
    yuk = 84 if f.size == 66 else 72
    im = Image.new("RGBA", (W, yuk * len(satirlar) + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sira = 0
    for si, satir in enumerate(satirlar):
        x = (W - f.getlength(satir)) / 2
        for kel in satir.split():
            renk = (255, 214, 64, 255) if sira == aktif else (255, 255, 255, 255)
            _konturlu(d, (x, 10 + si * yuk), kel, f, renk)
            x += f.getlength(kel + " ")
            sira += 1
    sonuc = (np.array(im), 0, 1585 - (im.height - 40) // 2)
    _onbellek[anahtar] = sonuc
    return sonuc


def ust_katman(baslik):
    anahtar = ("ust", baslik)
    if anahtar in _onbellek:
        return _onbellek[anahtar]
    im = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f1 = font("InterDisplay-Black.otf", 40)
    yazi = "KISSADAN HİSSE"
    gen = f1.getlength(yazi) + 70
    d.rounded_rectangle(((W - gen) / 2, 95, (W + gen) / 2, 160), 33, fill=KOYU + (235,), outline=ALTIN + (255,), width=4)
    d.text((W / 2, 128), yazi, font=f1, fill=ALTIN + (255,), anchor="mm")
    baslik = buyuk(baslik)
    boy = 74
    while boy > 46 and font("InterDisplay-Black.otf", boy).getlength(baslik) > 980:
        boy -= 2
    f2 = font("InterDisplay-Black.otf", boy)
    _konturlu(d, ((W - f2.getlength(baslik)) / 2, 182), baslik, f2, (255, 255, 255, 255), 8)
    sonuc = (np.array(im), 0, 0)
    _onbellek[anahtar] = sonuc
    return sonuc


def etiket_katman(yazi):
    anahtar = ("etk", yazi)
    if anahtar in _onbellek:
        return _onbellek[anahtar]
    f = font("InterDisplay-Black.otf", 70)
    gen = int(f.getlength(yazi)) + 90
    im = Image.new("RGBA", (gen + 20, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 18, gen + 10, 128), 28, fill=(214, 48, 49, 245), outline=(255, 255, 255, 255), width=6)
    d.text(((gen + 20) / 2, 73), yazi, font=f, fill=(255, 255, 255, 255), anchor="mm")
    sonuc = (np.array(im), (W - im.width) // 2, 430)
    _onbellek[anahtar] = sonuc
    return sonuc


def hisse_katman(hisse):
    anahtar = ("hisse", hisse)
    if anahtar in _onbellek:
        return _onbellek[anahtar]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, H), fill=(15, 12, 20, 150))
    f = font("InterDisplay-Black.otf", 72)
    satirlar = satirla(hisse, f, 800)
    yuk = 92 * len(satirlar) + 240
    y0 = 560
    d.rounded_rectangle((80, y0, W - 80, y0 + yuk), 46, fill=(255, 248, 235, 252), outline=ALTIN + (255,), width=10)
    fb = font("InterDisplay-Black.otf", 52)
    d.text((W / 2, y0 + 80), "KISSADAN HİSSE", font=fb, fill=(214, 48, 49, 255), anchor="mm")
    d.line((W / 2 - 170, y0 + 130, W / 2 + 170, y0 + 130), fill=ALTIN + (255,), width=6)
    for i, s in enumerate(satirlar):
        d.text((W / 2, y0 + 200 + i * 92), s, font=f, fill=KOYU + (255,), anchor="mm")
    sonuc = (np.array(im), 0, 0)
    _onbellek[anahtar] = sonuc
    return sonuc


def bindir(kare, katman, alfa=1.0, olcek=1.0):
    dizi, x, y = katman
    if olcek != 1.0:
        im = Image.fromarray(dizi)
        yeni = im.resize((max(1, int(im.width * olcek)), max(1, int(im.height * olcek))), Image.BILINEAR)
        x += (im.width - yeni.width) // 2
        y += (im.height - yeni.height) // 2
        dizi = np.array(yeni)
    h, w = dizi.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    parca = dizi[y0 - y:y1 - y, x0 - x:x1 - x]
    a = parca[:, :, 3:4].astype(np.float32) / 255 * alfa
    hedef = kare[y0:y1, x0:x1]
    hedef[:] = (hedef * (1 - a) + parca[:, :, :3] * a).astype(np.uint8)


# ------------------------------------------------------------------ sahne çizimi
def _ara(deger, p):
    if isinstance(deger, list):
        return deger[0] + (deger[1] - deger[0]) * p
    return deger


def sahne_ciz(c, s, t, yerel, p, konusan, onceki):
    zemin, isik = s.get("zemin", "bahce"), s.get("isik", "gunduz")
    kam = s.get("kamera", {})
    z = 1.45 + (kam.get("yakin", 0.06)) * ciz.yumusak(p)
    z *= kam.get("olcek", 1.0)
    odak_x = kam.get("x", 0.5) * W
    odak_y = kam.get("y", ciz.YER - 330)
    c.save()
    c.translate(W / 2, 905)
    c.scale(z, z)
    c.translate(-odak_x, -odak_y)
    ciz.zemin(c, zemin, t, isik)
    sirali = []
    for n in s.get("nesneler", []):
        sirali.append((n.get("y", 0), "n", n))
    for k in s.get("kisiler", []):
        sirali.append((k.get("y", 0) + 0.5, "k", k))
    for _, tur, o in sorted(sirali, key=lambda a: a[0]):
        if tur == "n":
            x = o["x"] * W
            yer = ciz.YER + o.get("y", 0)
            if o["tip"] == "cit":
                ilerle = ciz.yumusak(min(1, p / o.get("hiz", 0.8)))
                ciz.cit(c, x - o.get("gen", 560) / 2, x + o.get("gen", 560) / 2, yer,
                        civi=int(round(_ara(o.get("civi", 0), ilerle))), delik=int(round(_ara(o.get("delik", 0), ilerle))),
                        isik=isik, vurgu=o.get("vurgu", 0) * (0.5 + 0.5 * math.sin(t * 5)))
            elif o["tip"] == "agac":
                ciz.agac(c, x, yer, _ara(o.get("boy", 1.0), ciz.yumusak(p)), t, meyve=o.get("meyve", False), isik=isik)
            elif o["tip"] == "fidan":
                ciz.fidan(c, x, yer, _ara(o.get("boy", 1.0), ciz.yumusak(p)), t)
            elif o["tip"] == "kaya":
                dx = _ara(o.get("kay", 0), ciz.yumusak(max(0, (p - 0.2) / 0.7))) * W
                ciz.kaya(c, x + dx, yer, o.get("boy", 1.0))
            elif o["tip"] == "sofra":
                ciz.sofra(c, x, yer, o.get("boy", 1.0), t)
            elif o["tip"] == "kese":
                ciz.kese(c, x, yer, o.get("boy", 0.8), t)
            elif o["tip"] == "kirik":
                ciz.kirik_tabak(c, x, yer, o.get("boy", 1.0), t)
            elif o["tip"] == "tahta_tabak":
                ciz.tahta_tabak(c, x, yer, o.get("boy", 1.0), t)
    for _, tur, o in sorted(sirali, key=lambda a: a[0]):
        if tur != "k":
            continue
        kid = o["id"]
        x0 = o["x"]
        if "git" in o:
            gp = ciz.yumusak(min(1, p / o.get("git_sure", 0.55)))
            x = (x0 + (o["git"] - x0) * gp) * W
            yuruyor = gp < 0.98
        else:
            x, yuruyor = x0 * W, False
        poz = o.get("poz", "dur") if (not yuruyor or o.get("poz") in ("itme", "kucak")) else "yuru"
        yon = o.get("yon", 1)
        if yuruyor and "git" in o:
            yon = 1 if o["git"] > x0 else -1
        ciz.kisi(c, onceki["karakterler"][kid], x, t + sum(map(ord, kid)) % 7, poz=poz,
                 duygu=o.get("duygu", "notr"), yon=yon, konus=(konusan == kid or (o.get("konus") and konusan == "*")),
                 olcek=o.get("olcek", 1.0), nesne=o.get("nesne"), yuru_hiz=1.0 if yuruyor else 0.0)
    c.restore()
    ciz.gece_karartma(c, isik)


def kare_ciz(sahneler, k, t, cumle):
    si = max(i for i, s in enumerate(sahneler) if s["bas"] <= t)
    s = sahneler[si]
    yerel = t - s["bas"]
    p = yerel / max(0.1, s["bit"] - s["bas"])
    yuzey = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(yuzey)
    temel = s
    if s.get("tur") in ("hisse", "cta"):
        temel = dict(next(x for x in reversed(sahneler) if x.get("tur") not in ("hisse", "cta")))
        temel["bas"], temel["bit"] = s["bas"], s["bit"]
    konusan = None
    if cumle and cumle[3] == si:
        konusan = cumle_konusan(cumle[2], s)
    sahne_ciz(c, temel, t, yerel, min(1, p) if s.get("tur") not in ("hisse", "cta") else 1.0, konusan, k)
    yuzey.flush()
    kare = np.ndarray((H, W, 4), np.uint8, yuzey.get_data())[:, :, 2::-1].copy()
    # kısa geçiş: sahne başında koyudan açılma
    if si > 0 and yerel < 0.22 and s.get("tur") != "cta":
        kare = (kare * (0.35 + 0.65 * yerel / 0.22)).astype(np.uint8)
    if s.get("tur") in ("hisse", "cta"):
        hp = min(1, (t - next(x for x in sahneler if x.get("tur") == "hisse")["bas"]) / 0.5)
        bindir(kare, hisse_katman(k["hisse"]), alfa=hp, olcek=0.9 + 0.1 * ciz.yumusak(hp))
    else:
        bindir(kare, ust_katman(k["baslik"]))
        if s.get("yazi"):
            ep = min(1, yerel / 0.35)
            olc = 0.6 + 0.4 * ciz.yumusak(ep) + 0.06 * math.sin(min(1, ep) * math.pi)
            bindir(kare, etiket_katman(s["yazi"]), alfa=min(1, ep * 2), olcek=olc)
    if cumle and s.get("tur") != "hisse":
        bas, bit, metin, _ = cumle
        kelimeler = metin.split()
        oran = (t - bas) / max(0.1, bit - bas)
        agir = np.cumsum([len(w) + 2 for w in kelimeler]) / sum(len(w) + 2 for w in kelimeler)
        aktif = int(np.searchsorted(agir, oran))
        katman = altyazi_katman(metin, min(aktif, len(kelimeler) - 1))
        if s.get("tur") == "cta":
            katman = (katman[0], katman[1], 1640)
        bindir(kare, katman)
    return kare


def cumle_konusan(metin, s):
    """Tırnak içindeki konuşmalarda konuşan karakterin ağzı oynar (sahnede 'konusan' belirtilir)."""
    if ("“" in metin or "”" in metin or '"' in metin) and s.get("konusan"):
        return s["konusan"]
    return "*"   # tırnaksız cümle: yalnız "konus": true olan karakterin ağzı oynar


# ------------------------------------------------------------------ çıktı
def ses_karistir(sesler, cumle_zaman, sahneler, toplam, k):
    n = int((toplam + 0.5) * SR)
    anlat = np.zeros(n, np.float32)
    for (d, _), (bas, _, _, _) in zip(sesler, cumle_zaman):
        i = int(bas * SR)
        anlat[i:i + len(d)] += d[:n - i]
    efekt = np.zeros(n, np.float32)
    tak, gic = cekic_sesi(), sokme_sesi()
    for s in sahneler:
        for o in s.get("kisiler", []):
            kt = sum(map(ord, o["id"])) % 7
            if o.get("poz") == "cekic" and s.get("ses", "cekic") == "cekic":
                tt = s["bas"] + 0.3
                while tt < s["bit"] - 0.2:
                    faz = ((tt + kt) * 2.2) % 1.0
                    if abs(faz - 0.25) < 1 / (2.2 * FPS * 2):
                        i = int(tt * SR)
                        efekt[i:i + len(tak)] += tak[:n - i]
                        tt += 0.3
                    tt += 1 / (2.2 * FPS * 4)
            if o.get("poz") == "egil" and s.get("ses") == "sokme":
                tt = s["bas"] + 0.5
                while tt < s["bit"] - 0.6:
                    i = int(tt * SR)
                    efekt[i:i + len(gic)] += gic[:n - i]
                    tt += 1.4
    import muzik
    muzik_yol = os.path.join(CIKTI, "muzik.wav")
    muzik.uret(toplam + 1, muzik_yol, bpm=k.get("bpm", 78), tohum=k.get("tohum", 11))
    with wave.open(muzik_yol) as w:
        m = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            m = m.reshape(-1, 2).mean(axis=1)
        msr = w.getframerate()
    m = np.interp(np.arange(n) * msr / SR, np.arange(len(m)), m).astype(np.float32)
    m = m / (np.abs(m).max() + 1e-6) * 0.09
    # konuşma varken müzik kısılır (ducking)
    zarf = np.convolve(np.abs(anlat), np.ones(2400) / 2400, mode="same")
    m *= np.where(zarf > 0.01, 0.55, 1.0)
    son = anlat + efekt * 0.8 + m
    son[-int(1.0 * SR):] *= np.linspace(1, 0, int(1.0 * SR))
    son = np.clip(son, -1, 1)
    yol = os.path.join(CIKTI, "karisim.wav")
    with wave.open(yol, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((son * 32767).astype(np.int16).tobytes())
    return yol


def kapak_ciz(sahneler, k, hedef):
    s = next((x for x in sahneler if x.get("kapak")), sahneler[0])
    t = (s["bas"] + s["bit"]) / 2
    yuzey = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(yuzey)
    s = dict(s, kamera=dict(s.get("kamera", {}), olcek=1.12, y=ciz.YER - 380))
    sahne_ciz(c, s, t, 1.0, 0.7, None, k)
    yuzey.flush()
    kare = np.ndarray((H, W, 4), np.uint8, yuzey.get_data())[:, :, 2::-1].copy()
    im = Image.fromarray(kare).convert("RGBA")
    d = ImageDraw.Draw(im)
    # üstte koyu degrade + 2-3 kelimelik kanca (4:5 kırpmaya sığar: y 240..1680)
    deg = Image.new("RGBA", (W, 700), (0, 0, 0, 0))
    dd = ImageDraw.Draw(deg)
    for y in range(700):
        dd.line((0, y, W, y), fill=(10, 8, 14, int(200 * (1 - y / 700))))
    im.alpha_composite(deg, (0, 0))
    f1 = font("InterDisplay-Black.otf", 44)
    yazi = "KISSADAN HİSSE"
    gen = f1.getlength(yazi) + 70
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(((W - gen) / 2, 290, (W + gen) / 2, 360), 35, fill=KOYU + (240,), outline=ALTIN + (255,), width=4)
    d.text((W / 2, 326), yazi, font=f1, fill=ALTIN + (255,), anchor="mm")
    boy = 118
    while boy > 70 and len(satirla(buyuk(k["kapak"]), font("InterDisplay-Black.otf", boy), 980)) > 2:
        boy -= 4
    f2 = font("InterDisplay-Black.otf", boy)
    for i, satir in enumerate(satirla(buyuk(k["kapak"]), f2, 980)[:2]):
        renk = (255, 255, 255, 255) if i == 0 else (255, 214, 64, 255)
        _konturlu(d, ((W - f2.getlength(satir)) / 2, 390 + i * 130), satir, f2, renk, 10)
    im.convert("RGB").save(hedef, quality=92)


def main():
    kissalar = json.load(open(os.path.join(BURA, "kissalar.json"), encoding="utf-8"))
    durum_yol = os.path.join(BURA, "durum.json")
    durum = json.load(open(durum_yol, encoding="utf-8")) if os.path.exists(durum_yol) else {"kullanilan": []}
    istek = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("KISSA", "")).strip()
    if istek and istek != "sirada":
        k = next(x for x in kissalar if x["id"] == istek)
    else:
        kalan = [x for x in kissalar if x["id"] not in durum["kullanilan"]]
        if not kalan:
            raise SystemExit("Kıssa stoğu bitti: kissa/kissalar.json'a yeni kıssa ekle")
        k = kalan[0]
    print("Kıssa:", k["id"], "·", k["baslik"])
    os.makedirs(CIKTI, exist_ok=True)
    sahneler, cumle_zaman, sesler, toplam = plan_kur(k)
    print(f"Süre: {toplam:.1f} sn, {len(sahneler)} sahne, {len(cumle_zaman)} cümle")
    ses = ses_karistir(sesler, cumle_zaman, sahneler, toplam, k)
    video = os.path.join(CIKTI, "kissa.mp4")
    sadece = os.environ.get("KARELER")  # önizleme: "3,10,25" saniyelerindeki kareleri png yaz
    if sadece:
        for sn in sadece.split(","):
            tt = float(sn)
            cz = next((c for c in cumle_zaman if c[0] <= tt <= c[1]), None)
            Image.fromarray(kare_ciz(sahneler, k, tt, cz)).save(os.path.join(CIKTI, f"kare_{tt:05.1f}.png"))
        kapak_ciz(sahneler, k, os.path.join(CIKTI, "kapak.jpg"))
        return
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", ses, "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
                           video], stdin=subprocess.PIPE)
    kare_sayi = int(toplam * FPS)
    for f in range(kare_sayi):
        tt = f / FPS
        cz = next((c for c in cumle_zaman if c[0] <= tt <= c[1] + 0.15), None)
        ff.stdin.write(kare_ciz(sahneler, k, tt, cz).tobytes())
        if f % 300 == 0:
            print(f"kare {f}/{kare_sayi}", flush=True)
    ff.stdin.close()
    assert ff.wait() == 0, "ffmpeg hatası"
    kapak_ciz(sahneler, k, os.path.join(CIKTI, "kapak.jpg"))
    json.dump({"video": video, "kapak": os.path.join(CIKTI, "kapak.jpg"), "id": k["id"], "baslik": k["yt_baslik"],
               "aciklama": k["aciklama"] + "\n\nBu hikâye halk kıssalarından uyarlanmıştır. 💬 Sen olsan ne yapardın? "
               "Yorumlara yaz.\n\n#kıssadanhisse #hikaye #animasyon #shorts",
               "etiketler": ",".join(k["etiketler"])},
              open(os.path.join(CIKTI, "yayin.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump({"cumleler": cumle_zaman, "toplam": toplam}, open(os.path.join(CIKTI, "plan.json"), "w"), ensure_ascii=False)
    with open(os.path.join(CIKTI, "altyazi.txt"), "w", encoding="utf-8") as f:
        for b, e, m, _ in cumle_zaman:
            f.write(f"{b:6.2f}-{e:6.2f}  {m}\n")
    print("Bitti:", video)


if __name__ == "__main__":
    main()
