# Ücretsiz ses klonu: Chatterbox Multilingual (Resemble AI, MIT lisans, Türkçe destekli, ticari kullanım serbest).
# Levent'in kayıtlarından (sesler/klon/<tarz>.wav|mp3) sıfır-örnekli klonla seslendirir. GitHub'ın ücretsiz
# sunucusunda CPU ile çalışır; ElevenLabs gerekmez.
# Kullanım:
#   python ucretsiz_ses.py deneme                 -> her tarz için örnek cümleleri okur, Telegram'a yollar
#   python ucretsiz_ses.py oku <tarz> "<metin>" cikti.wav
import difflib, os, re, sys, time, glob, subprocess

import torch

_yukle = torch.load
torch.load = lambda *a, **k: _yukle(*a, **{**k, "map_location": torch.device("cpu")})  # GPU'da kaydedilmiş ağırlıklar

KOK = os.path.dirname(os.path.abspath(__file__))
KLASOR = os.path.join(KOK, "sesler", "klon")

# Tarz -> (referans dosya adı, exaggeration, cfg_weight, temperature). exaggeration: duygu/enerji; cfg: tempo-ritim bağlılığı
# 24 Kas 2026: Levent 4 tarzda ayrı kayıt yaptı (sesler/klon/belgesel|neseli|gizemli|spiker.flac). Ayarlar test edildi,
# Levent beğendi ("daha önceki klondan güzel"). ElevenLabs kredisi bitince bütün anlatımlar bu seslerle yapılır.
TARZLAR = {
    "rakam":    ("belgesel", 0.40, 0.50, 0.7),   # sadece deneme: tarih/rakam okuma testi (belgesel sesiyle)
    "belgesel": ("belgesel", 0.40, 0.50, 0.7),   # Gizli Tarih: sakin, ağır belgesel anlatıcı
    "neseli":   ("neseli", 0.65, 0.35, 0.8),     # Çarşı Ligi / skeç / liste videoları: hızlı, neşeli
    "gizemli":  ("gizemli", 0.45, 0.50, 0.7),    # gizem, gerilim, "Ne Olur?" karanlık senaryolar
    "spiker":   ("spiker", 0.80, 0.30, 0.8),     # 81 İl Turnuvası: coşkulu maç spikeri
    "hikaye":   ("belgesel", 0.55, 0.45, 0.75),  # Drama Bite: sıcak, duygulu (belgesel kaydından)
    "dedektif": ("gizemli", 0.50, 0.45, 0.7),
    "drama":    ("gizemli", 0.65, 0.40, 0.8),    # Drama Bite kıssa/aile dramı: daha dramatik, duygulu anlatıcı (18 Ara 2026)    # Kasa Kurgu: gergin, merak uyandıran
    "samimi":   ("neseli", 0.50, 0.40, 0.75),    # Kasa Kurgu günlük seri: arkadaşla konuşur gibi
    # 26 Kas 2026 (Levent: "bazı yerlerde yavaş, bazı yerlerde hızlı, bazı yerlerde heyecanlı, sohbet eder gibi"):
    # uzun eğitim videolarında her cümlenin tonu ayrı seçilir (yeni_format/uzun.py → ton_sec).
    "sohbet_sakin":   ("belgesel", 0.38, 0.50, 0.70),  # önemli rakam/bilgi: yavaş, vurgulu
    "sohbet_merak":   ("gizemli", 0.55, 0.45, 0.75),   # soru: merak uyandıran
    "sohbet_hizli":   ("neseli", 0.55, 0.35, 0.80),    # sıralama/liste: tempolu
    "sohbet_heyecan": ("spiker", 0.70, 0.35, 0.80),    # uyarı, şaşırtıcı bilgi: heyecanlı
}

ORNEK = {
    "rakam": "29 Mayıs 1453'te II. Mehmet İstanbul'u fethetti. XIX. yüzyılda nüfus %40 arttı. 1914-1918 arasında 2. Dünya Savaşı değil, I. Dünya Savaşı yaşandı. M.Ö. 2560 yılında piramit bitti. Saat 19:30'da 1,5 milyon kişi izledi.",
    "belgesel": "Mayıs 1481. Dünyanın en korkulan hükümdarı, ordusunun başında sefere çıkıyor. Hedefini kimse bilmiyor. Ve birkaç gün sonra, bir çadırda, sessizce ölüyor.",
    "neseli": "Ve top bırakıldı! Simitçi Kedi önde, Kokoreç Ejderha hemen arkasında! Bu nasıl bir maç böyle, inanılır gibi değil!",
    "hikaye": "Annesi kapıyı açtığında karşısında yıllardır görmediği oğlunu buldu. Bir an konuşamadı. Sonra gözleri doldu ve sadece sarıldı.",
    "samimi": "Bugün kasada beş yüz lira var. Hedef elli bin. Biliyorum, çılgınca görünüyor ama dur, sana bugün ne yaptığımı anlatayım.",
    "gizemli": "Kimse o kuleye yıllardır girmemişti. Peki ışığı kim yakmıştı? Ve neden tam o gece?",
    "spiker": "Ve karşınızda büyük final! Bursa ile Trabzon sahaya çıkıyor! Toplar hazır, tribünler dolu, başlıyoruz!",
    "dedektif": "Kapı içeriden kilitliydi. Anahtar kilitte duruyordu. Peki katil bu odadan nasıl çıktı? Cevap, gözünüzün önündeydi.",
}

_model = None


def model():
    global _model
    if _model is None:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        torch.set_num_threads(os.cpu_count() or 4)
        _model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
        import turkce_sozluk; turkce_sozluk.modele_tak()      # Türkçe büyük/küçük harf: Isparta "isparta" okunmasın (29 Ara 2026)
    return _model


def referans(tarz):
    tarz = tarz if tarz in TARZLAR else "belgesel"
    """Tarzın kendi kaydı yoksa genel örneğe (sesler/levent_ornek.mp3) düşer. 16 sn'lik temiz wav'a çevirir."""
    ad = TARZLAR[tarz][0]
    adaylar = [p for p in glob.glob(os.path.join(KLASOR, ad + ".*")) if not p.endswith(".enc")] \
        or [os.path.join(KOK, "sesler", "levent_ornek.mp3")]   # .enc: kasa.py şifreli kopyası
    hedef = f"/tmp/ref_{tarz}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", adaylar[0], "-t", "16", "-ac", "1", "-ar", "24000",
                    "-af", "highpass=f=70,loudnorm=I=-18:TP=-2", hedef], check=True)
    return hedef, os.path.basename(adaylar[0])


def cumleler(metin, sinir=220):
    """Sesin tek nefeste okuyacağı parçalar. Çok uzun cümle virgülden bölünür; tek başına kalan kısacık son söz öncekine eklenir
    (model en çok çok kısa ve çok uzun parçalarda şaşırıyor)."""
    parca, son = [], ""
    L = []
    for c in re.split(r"(?<=[.!?…])\s+", metin.strip()):
        while len(c) > max(sinir, 60) * 1.2:
            k = max(c.rfind(", ", 40, max(sinir, 60)), c.rfind("; ", 40, max(sinir, 60)))
            if k < 0:
                break
            L.append(c[:k + 1]); c = c[k + 2:]
        L.append(c)
    if sinir > 60 and len(L) > 1 and len(L[-1]) < 25:
        L[-2:] = [L[-2] + " " + L[-1]]
    for c in L:
        if son and len(son) + len(c) > sinir:
            parca.append(son); son = c
        else:
            son = (son + " " + c).strip()
    return parca + ([son] if son else [])


# 25 Ara 2026: klon bazen cümleyi tekrarlıyor ya da uyduruyordu (uyku belgeselinde üç sahne). KULAK_KONTROL=1 iken her parça
# Whisper'a dinletilir; metne uymuyorsa yeniden okunur, olmazsa cümle cümle okunur, en iyi okuma kalır. Yine de uymayanlar SORUN'da.
_son_soz = [None]       # _dinle'nin son okumada duyduğu son sözün bitiş saniyesi
KULAK_ESIK, SORUN, _kulak = 0.90, [], None      # ölçüm: temiz sahneler 0,93–1,00, bozuk üç sahne 0,49 / 0,72 / 0,79


def _sade(t):
    from turkce_sayi import duzelt
    t = duzelt(t).replace("İ", "i").replace("I", "ı").lower().replace("â", "a").replace("î", "i").replace("û", "u")
    return re.sub(r"[^a-zçğıöşü]", "", t)


def _dinle(dalga, sr):
    """Duyulan yazı; Whisper çalışmazsa None (okuma olduğu gibi kabul edilir, ses üretimi bu yüzden durmaz)."""
    global _kulak
    if _kulak is False:
        return None
    try:
        import torchaudio as ta
        if _kulak is None:
            from faster_whisper import WhisperModel
            _kulak = WhisperModel(os.environ.get("KULAK_MODEL", "medium"), device="cpu", compute_type="int8")
        x = ta.functional.resample(dalga.cpu().float(), sr, 16000).squeeze(0).numpy()
        L = list(_kulak.transcribe(x, language="tr", condition_on_previous_text=False, word_timestamps=True)[0])
        soz = [k for b in L for k in (b.words or []) if re.search(r"\w", k.word)]
        _son_soz[0] = soz[-1].end if soz else None
        return " ".join(b.text.strip() for b in L)
    except Exception as e:
        print("Kulak kontrolü çalışmadı, okumalar denetimsiz sürüyor:", str(e)[:200], flush=True)
        _kulak = False
        return None


def _bloklar(a, b):
    """(en uzun fazlalık, en uzun eksiklik) harf olarak: tekrar edilen ya da yutulan söz. Harf harf yanlış duyma bunu büyütmez."""
    L = [m for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks() if m.size >= 3 or m.size == 0]
    ek = eksik = pa = pb = 0
    for m in L:
        x, y = m.a - pa, m.b - pb; ek, eksik = max(ek, y - x), max(eksik, x - y); pa, pb = m.a + m.size, m.b + m.size
    return ek, eksik


def _puan(metin, duyulan, sure):
    """0–1: duyulan yazı metne ne kadar benziyor. 8 harften uzun tekrar/atlama (25 Ara 2026 ölçümü: temiz sahnelerde en çok 5) ve
    çok uzun süren okuma (Whisper tekrarı yutabiliyor) puanı eşiğin altına indirir."""
    a, b = _sade(metin), _sade(duyulan)
    p = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
    if max(_bloklar(a, b)) >= 8:
        p -= 0.12
    return p * 0.85 if sure > 0.13 * len(a) + 1.5 else p


def kuyruk_kes(w, sr, son_soz):
    """1 Oca 2027: klon bazen son sözden sonra kısa bir mırıltı/çıtırtı ekliyor (Çırağan denemesinde 14 satırın çoğunda).
    Son sözün bitişinden sonra, arada en az 0,12 sn sessizlik bırakıp başlayan ses atılır. Son sözün kendisine dokunmaz."""
    if not son_soz:
        return w
    x = w.squeeze(0).cpu().numpy(); n = int(sr * 0.01)
    if len(x) < n * 20:
        return w
    import numpy as np
    k = len(x) // n; e = np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1) + 1e-12)
    dolu = e > max(np.percentile(e, 95) * 0.03, 1e-4)          # konuşma düzeyinin ~30 dB altı sessizlik sayılır
    i = min(int(son_soz * 100), k - 1)
    bas = max(0, i - 25)                                        # Whisper sınırı 0,2 sn kadar kayabilir: biraz geriden bak
    bitis = None
    for j in range(bas, k):
        if not dolu[j:j + 12].any():                            # ilk 0,12 sn'lik sessizlik
            if j >= i - 12:
                bitis = j; break
    if bitis is None or not dolu[bitis:].any():
        return w                                                # arkada fazladan ses yok
    u = min(len(x), (bitis + 8) * n); y = x[:u].copy(); f = min(len(y), int(sr * 0.05)); y[-f:] *= np.linspace(1, 0, f)
    print(f"kulak: son sözden sonraki {(len(x) - u) / sr:.2f} sn fazlalık atıldı", flush=True)
    return torch.from_numpy(y).unsqueeze(0)


def _denetimli(uret, sr, c, ic=False):
    en_iyi, onceki, kisa = (-1.0, None, ""), None, len(_sade(c)) < 12      # çok kısa sözü Whisper şaşırıyor: yalnız süresine bakılır
    for dn in range(3):
        w = uret(c); duyulan = c if kisa else _dinle(w, sr)
        if duyulan is None:
            return 1.0, w, ""
        p = _puan(c, duyulan, w.shape[-1] / sr)
        if p >= KULAK_ESIK and not kisa:
            w = kuyruk_kes(w, sr, _son_soz[0])
        if p > en_iyi[0]:
            en_iyi = (p, w, duyulan)
        if p >= KULAK_ESIK:
            break
        print(f"kulak: deneme {dn + 1} %{p * 100:.0f}, {w.shape[-1] / sr:.1f} sn | {c[:70]} → {duyulan[:200]}", flush=True)
        if onceki and p >= 0.7 and difflib.SequenceMatcher(None, _sade(onceki), _sade(duyulan), autojunk=False).ratio() >= 0.97:
            return en_iyi      # iki okuma da birebir aynı duyuluyor: okuma hatası değil, yabancı ad/kısaltma farkı
        onceki = duyulan
    alt = cumleler(c, 1)
    if en_iyi[0] < KULAK_ESIK and not ic and len(alt) > 1:      # cümle cümle okut
        L = [_denetimli(uret, sr, x, True) for x in alt]
        p = sum(x[0] * len(y) for x, y in zip(L, alt)) / sum(map(len, alt))
        if p > en_iyi[0]:
            bos = torch.zeros(1, int(sr * 0.25)); T = [t for x in L for t in (x[1], bos)][:-1]
            en_iyi = (p, torch.cat(T, dim=1), " ".join(x[2] for x in L))
    if not ic and en_iyi[0] < KULAK_ESIK:
        SORUN.append((round(en_iyi[0], 2), c, en_iyi[2])); print(f"kulak: SORUN %{en_iyi[0] * 100:.0f} | {c} → {en_iyi[2]}", flush=True)
    return en_iyi


def oku(tarz, metin, cikti):
    import torchaudio as ta
    tarz = tarz if tarz in TARZLAR else "belgesel"
    m = model()
    ref, _ = referans(tarz)
    _, ex, cfg, sic = TARZLAR[tarz]
    from turkce_sayi import duzelt  # klon rakam okuyamaz: "1453" -> "bin dört yüz elli üç" (28 Kas 2026)
    metin = duzelt(metin)
    parcalar = []
    uret = lambda c: m.generate(c, language_id="tr", audio_prompt_path=ref, exaggeration=ex, cfg_weight=cfg, temperature=sic)
    import importlib.util as _iu      # kökteki anlatim.py (savas/anlatim.py ile karışmasın: lezzet/savas sys.path'e savas/ ekliyor — 31 Ara 2026)
    _sp = _iu.spec_from_file_location("anlatim_kok", os.path.join(os.path.dirname(os.path.abspath(__file__)), "anlatim.py")); anlatim = _iu.module_from_spec(_sp); _sp.loader.exec_module(anlatim)
    if anlatim.acik(tarz):      # öğretmen edası: soru, dönüş noktası ve vurucu cümleden sonra susar (anlatim.py)
        L = []
        for c, sus in anlatim.parcala(metin):
            alt = cumleler(c)
            for i, a in enumerate(alt):
                w = _denetimli(uret, m.sr, a)[1] if os.environ.get("KULAK_KONTROL") == "1" else uret(a)
                L.append((w.squeeze(0).cpu().numpy(), sus if i == len(alt) - 1 else 0.2))
        ta.save(cikti, torch.from_numpy(anlatim.birlestir(L, m.sr)).unsqueeze(0), m.sr)
        return cikti
    for c in cumleler(metin):
        w = _denetimli(uret, m.sr, c)[1] if os.environ.get("KULAK_KONTROL") == "1" else uret(c)
        parcalar += [w, torch.zeros(1, int(m.sr * 0.25))]
    ta.save(cikti, torch.cat(parcalar[:-1], dim=1), m.sr)
    return cikti


def telegram(dosya, yazi):
    import requests
    t, c = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip(), os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not t:
        return
    mp3 = dosya.rsplit(".", 1)[0] + ".mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dosya, "-b:a", "128k", mp3], check=True)
    with open(mp3, "rb") as f:
        requests.post(f"https://api.telegram.org/bot{t}/sendAudio", data={"chat_id": c, "caption": yazi},
                      files={"audio": f}, timeout=120)


if __name__ == "__main__":
    if sys.argv[1] == "deneme":
        os.makedirs("/tmp/klon", exist_ok=True)
        t0 = time.time(); model(); print(f"Model yüklendi: {time.time() - t0:.0f} sn")
        secim = sys.argv[2:]  # örn. "python ucretsiz_ses.py deneme rakam" -> sadece o örnek
        for tarz, metin in ORNEK.items():
            if secim and tarz not in secim:
                continue
            t0 = time.time()
            f = oku(tarz, metin, f"/tmp/klon/{tarz}.wav")
            sure = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                        capture_output=True, text=True).stdout)
            gecen = time.time() - t0
            _, kaynak = referans(tarz)
            print(f"{tarz}: {sure:.1f} sn ses, {gecen:.0f} sn sürdü (x{gecen / sure:.1f}) · referans: {kaynak}")
            telegram(f, f"🎙 Ücretsiz klon · {tarz} (referans: {kaynak}) · {sure:.0f} sn ses {gecen:.0f} sn'de")
    elif sys.argv[1] == "oku":
        oku(sys.argv[2], sys.argv[3], sys.argv[4])
