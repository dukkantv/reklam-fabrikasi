# İller Savaşı telefon oyununun klon ses paketi (23 Ara 2026).  python telefon/ses_paketi.py uret <parça> <toplam> → telefon/out/*.ogg   |   birlestir <klasör> → ses.bin + ses.json
import glob, json, os, re, subprocess, sys
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURA); OUT = f"{BURA}/out"
sys.path[:0] = [f"{KOK}/savas", f"{KOK}/lezzet"]
GENEL = {"d1": "Dikkat! Dev kaleye doğru geliyor!", "d2": "Bursa bölüğü sahaya indi!", "d3": "Trabzon da savaşa katıldı!", "d4": "Zırhı parçalanıyor, saldırın!", "d5": "Dev kapıya dayandı!", "d6": "Ankara, İzmir, Konya, hepsi hücumda!", "d7": "Ve dev yıkıldı!", "d8": "Günün kahramanı Bursa!", "d9": "Ama daha büyüğü yolda!",
 "basla": "Savaş başladı! Son kalan il şampiyon olacak!", "basla2": "Yeni maç başlıyor! Herkes hazır mı?", "hos": "Yayına yeni katılanlar, hoş geldiniz!", "k1": "Haritada bir karış toprak bile boş kalmıyor!", "k2": "Sıralama her saniye değişiyor!", "k3": "Arkadan gelenler liderin peşini bırakmıyor!", "k4": "Bu maçın sonunu kimse tahmin edemez!", "k5": "Büyük olmak yetmiyor, sınırı korumak lazım!", "k6": "Sınır boylarında çetin bir savaş var!",
 "k7": "Son sıradaki ilin hâlâ bir şansı var!", "k8": "Zaman daralıyor, küçük iller tehlikede!", "k9": "Lider rahat değil, arkadan gelenler var!", "k10": "Bir anda her şey tersine dönebilir!", "k11": "Her eleme haritayı baştan çiziyor!", "k12": "Ayakta kalan iller gittikçe büyüyor!",
 "son10": "Son on saniye!", "son10b": "Süre doluyor! En küçük olan elenecek!", "son3": "Üç il kaldı!", "son2": "Son iki il! Büyük final!", "son10il": "Son on il kaldı!", "yari": "Yarısı elendi, yarısı ayakta!", "coklu": "Birden fazla il elendi!", "cark": "Kader çarkı dönüyor!", "kiyasi": "Kıyasıya bir mücadele var!",
 "kucuk": "Küçük iller daha hırslı saldırıyor!", "sinir": "Sınırlar her an değişiyor!", "bekle": "Sıradaki maç birazdan başlıyor!", "tebrik": "Tebrikler! Bütün haritayı ele geçirdi!", "marmara": "Marmara Bölgesi kapışıyor!", "ege": "Ege Bölgesi kapışıyor!", "icanadolu": "İç Anadolu Bölgesi kapışıyor!", "akdeniz": "Akdeniz Bölgesi kapışıyor!", "karadeniz": "Karadeniz Bölgesi kapışıyor!", "guneydogu": "Güneydoğu Anadolu Bölgesi kapışıyor!", "doguanadolu": "Doğu Anadolu Bölgesi kapışıyor!", "turkiye": "Türkiye'nin seksen bir ili kapışıyor!"}
def sehir():   # Şehir Savaşı sunucusu (26 Ara 2026)
    J = json.load(open(f"{BURA}/sehir_replik.json", encoding="utf-8")); V = json.load(open(f"{BURA}/sehir_var.json")); L = {**J["m"], **{f"hs{i}": f"Hoş geldin {a}!" for i, a in enumerate(J["ad"])}, **{f"du{i}": f"{a}, duydum seni!" for i, a in enumerate(J["ad"])}}; return {k: m for k, m in L.items() if k not in V}   # yalnız eksikler
def sozler():
    if os.environ.get("PAKET") == "sehir": return sehir()
    if os.environ.get("PAKET") == "destek": return json.load(open(f"{BURA}/destek_replik.json", encoding="utf-8"))
    from bilgi import guzel
    L = dict(GENEL)
    for p, ad in json.load(open(f"{KOK}/savas/veri/turkiye.json", encoding="utf-8"))["uye"]:
        K = guzel(ad); L[f"g{p}"] = f"{K} güç kazandı!"; L[f"e{p}"] = f"{K} haritadan silindi!"; L[f"l{p}"] = f"{K} öne geçti!"; L[f"s{p}"] = f"Şampiyon {K}!"; L[f"t{p}"] = f"{K} son sırada, tehlikede!"
    return L
if __name__ == "__main__":
    if sys.argv[1] == "uret":
        import numpy as np, lezzet_film as lf
        i, n = int(sys.argv[2]), int(sys.argv[3]); L = list(sozler().items())[i::n]; os.makedirs(OUT, exist_ok=True); R = lf.ses_uret([m for _, m in L]); eksik = []
        for k, m in L:
            if m not in R: eksik.append(m); continue
            x = R[m]; g = x[np.abs(x) > .01]; x = np.tanh(x * .16 / (np.sqrt((g ** 2).mean()) + 1e-6) * 1.1) / 1.1
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "44100", "-ac", "1", "-i", "-", "-ar", "48000", "-c:a", "libopus", "-b:a", "28k", "-application", "voip", f"{OUT}/{k}.ogg"], input=x.astype("<f4").tobytes(), check=True)
        print("TAMAM", len(L) - len(eksik), "eksik:", eksik)
    elif sys.argv[1] == "ek":   # ek <parça> <toplam> <anahtarlar>: zor cümleleri 3 söyleyişle üret, dinleme sınavında en anlaşılır olanı sakla
        import difflib, numpy as np, lezzet_film as lf; from faster_whisper import WhisperModel; from bilgi import guzel
        KAL = {"t": ["{} son sırada, tehlikede!", "Dikkat, {} elenmek üzere!"], "s": ["Bu maçın şampiyonu {}!", "Şampiyonumuz {} oldu!", "Ve kazanan il, {}!"], "e": ["{} haritadan silindi, geçmiş olsun!", "{} elendi!", "{} artık haritada yok!"], "g": ["{} güç kazandı, saldırıyor!", "{} güçlendi!", "{} şimdi daha güçlü!"], "l": ["{} öne geçti, dikkat!", "{} liderliği aldı!", "Yeni lider {}!"]}
        i, n = int(sys.argv[2]), int(sys.argv[3]); A = sys.argv[4].split(",")[i::n]; os.makedirs(OUT, exist_ok=True); UY = {p: guzel(ad) for p, ad in json.load(open(f"{KOK}/savas/veri/turkiye.json", encoding="utf-8"))["uye"]}
        if A:
            S = {k: [GENEL[k]] if k in GENEL else [c.format(UY[k[1:]]) for c in KAL[k[0]]] for k in A}; R = lf.ses_uret([m for v in S.values() for m in v]); M = WhisperModel("medium", compute_type="int8"); t = lambda m: re.sub(r"[^a-zçğıöşü ]", "", m.replace("İ", "i").replace("I", "ı").lower())
            for k, v in S.items():
                en = (-1,)
                for m in v:
                    if m not in R: continue
                    x = R[m]; g = x[np.abs(x) > .01]; x = np.tanh(x * .16 / (np.sqrt((g ** 2).mean()) + 1e-6) * 1.1) / 1.1; f = f"/tmp/{k}.ogg"
                    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "44100", "-ac", "1", "-i", "-", "-ar", "48000", "-c:a", "libopus", "-b:a", "28k", "-application", "voip", f], input=x.astype("<f4").tobytes(), check=True)
                    y = " ".join(q.text.strip() for q in M.transcribe(f, language="tr")[0]); ad = "" if k in GENEL else t(UY[k[1:]]); p = difflib.SequenceMatcher(None, t(m), t(y)).ratio() + (.5 if ad in t(y) else 0)
                    if p > en[0]: en = (p, m, y, open(f, "rb").read())
                print("EK", k, [round(en[0], 2), *en[1:3]]); open(f"{OUT}/{k}.ogg", "wb").write(en[3])
    elif sys.argv[1] == "birlestir":
        b = b""; J = {}
        for f in sorted(glob.glob(f"{sys.argv[2]}/**/*.ogg", recursive=True)): v = open(f, "rb").read(); J[os.path.basename(f)[:-4]] = [len(b), len(v)]; b += v   # aynı ad iki kez varsa sıralamada sonra gelen (zz-ek) kazanır
        open(f"{sys.argv[2]}/ses.bin", "wb").write(b); json.dump(J, open(f"{sys.argv[2]}/ses.json", "w")); print(len(J), "ses", len(b), "bayt; eksik:", sorted(set(sozler()) - set(J)))
    elif sys.argv[1] == "denetle":   # her cümleyi dinle, yazılandan uzaklaşanları ve süresi bozuk olanları bildir
        import difflib; from faster_whisper import WhisperModel
        M = WhisperModel("small", compute_type="int8"); L = sozler(); D = {}
        t = lambda m: re.sub(r"[^a-zçğıöşü ]", "", m.replace("İ", "i").replace("I", "ı").lower())
        for f in sorted(glob.glob(f"{sys.argv[2]}/**/*.ogg", recursive=True)):
            k = os.path.basename(f)[:-4]; s, b = M.transcribe(f, language="tr"); y = " ".join(x.text.strip() for x in s); D[k] = [round(b.duration, 2), round(difflib.SequenceMatcher(None, t(L[k]), t(y)).ratio(), 2), L[k], y]
        json.dump(D, open(f"{sys.argv[2]}/denetim.json", "w"), ensure_ascii=False)
        for k, v in sorted(D.items(), key=lambda q: q[1][1])[:45]: print(k, v)
        print("süre", min(v[0] for v in D.values()), max(v[0] for v in D.values()))
    else: L = sozler(); print(len(L), list(L.items())[-4:])
