# -*- coding: utf-8 -*-
"""Türkçe okuma sınavı: düzenleri aynı zor cümlelerle karşılaştırır (29 Ara 2026).  python canli/uzman/turkce_olc.py <düzen>"""
import json, os, subprocess, sys, time, types
import numpy as np, torch
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(os.path.dirname(BURA)); sys.path[:0] = [BURA, KOK]
import ses as z, ucretsiz_ses as u, turkce_sozluk as sz, turkce_sayi as ts
C = [("belgesel", "Isparta'da ışıklar söndü, Iğdır'dan Irak sınırına kadar ıssız bir gece başladı."), ("belgesel", "29 Mayıs 1453'te II. Mehmet, İstanbul'un surlarından içeri girdi."),
     ("belgesel", "Sokollu Mehmed Paşa hâlâ hayattaydı; hikâyenin asıl kahramanı oydu."), ("belgesel", "Kâğıthane'deki dükkânın kârı, rüzgâr gibi uçup gitmişti."), ("gizemli", "Çağrı ağabey, dağın eteğindeki yağmurlu ağılda soğuktan titriyordu."),
     ("gizemli", "Peki, o şüpheli şişeyi köşke kim götürmüştü? Üçüncü uşak mı, yoksa çırağı mı?"), ("neseli", "WhatsApp'ta gelen linke dokunma, IBAN'ını ve SMS şifreni kimseye verme!"), ("neseli", "Google ve YouTube'un yeni kuralı, 2,5 milyon kanalı etkiliyor."),
     ("neseli", "Wi-Fi yavaşsa modemi kapat, 30 saniye bekle, sonra yeniden aç."), ("spiker", "Kahramanmaraş öne geçti, Afyonkarahisar yıkıldı, Şanlıurfa dakikalar içinde %40'ı kaptı!"),
     ("spiker", "Çanakkale, Kütahya, Gümüşhane, Kırklareli; dört şehir de elendi!"), ("belgesel", "BDDK'nın 15.12.2026 tarihli kararına göre 500 TL'ye kadar olan işlemlerde ücret alınmayacak."),
     ("gizemli", "Hizmetkârlar, hünkârın rüyasını duyunca birbirlerinin yüzüne bakakaldı."), ("belgesel", "Yağmur dindi. Herkes sustu. Çünkü artık söylenecek hiçbir şey kalmamıştı."),
     ("belgesel", "Anlatamadıklarını, gösteremediklerini, hatta düşünmekten bile korktuklarını o küçücük deftere yazmıştı."), ("neseli", "Bir gün, bir adam, bir kapının önünde durdu ve zile bastı.")]
if sys.argv[1] == "son": C = [("neseli", "BDDK'nın, SGK'nın ve TÜİK'in yeni kararı SMS'le duyuruldu."), ("neseli", "VPN'i kapat, QR kodu okut, sonra ATM'den 250 TL çek."), ("neseli", "iPhone'da Bluetooth'u kapat, iCloud yedeğini Gmail'e bağla."), ("neseli", "Shorts videon neden izlenmiyor? ChatGPT'ye sordum."),
     ("belgesel", "GPS'e göre köy 5 km uzaktaydı; saat 19.30'da kapıya vardı."), ("belgesel", "Nizam-ı Cedid ordusu, III. Selim'in 1793'te kurduğu orduydu."), ("belgesel", "ABD'nin haritasında nüfusun 1/3'ü bu kıyıda yaşıyordu.")]
if sys.argv[1] == "son2": C = [("neseli", "VPN'i kapat, sonra yeniden bağlan."), ("neseli", "Önce ay klaud yedeğini aç, sonra telefonu kapat."), ("neseli", "Önce aykılaud yedeğini aç, sonra telefonu kapat."), ("neseli", "Önce iCloud yedeğini aç, sonra Bluetooth'u kapat.")]
ad = sys.argv[1]; T0 = time.time(); os.makedirs("olc", exist_ok=True); yazi = lambda m: ts.duzelt(m)
esk = types.ModuleType("eski_sayi"); esk.__dict__["__name__"] = "eski_sayi"; exec(open(os.path.join(BURA, "eski_sayi.py"), encoding="utf-8").read(), esk.__dict__)
m = u.model(); K = None
if ad == "eski": import chatterbox.mtl_tts as cb; exec(open(os.path.join(BURA, "eski_punc.py"), encoding="utf-8").read(), cb.__dict__); yazi = esk.duzelt
elif ad in ("metin", "son", "son2"): pass
else: K = z.Klon(model=m, surum="v3" if ad == "v3" else "")
if ad == "sapkasiz": sz.SAPKA = False
s = m.tokenizer.text_to_tokens("hâlâ kâğıt î û ığ şü.", language_id="tr"); print("BİRİMLER", s.tolist(), "→", m.tokenizer.decode(s[0]) , "bilinmeyen:", m.tokenizer.tokenizer.token_to_id("[UNK]"), flush=True)
from torchaudio.pipelines import SQUIM_SUBJECTIVE; import librosa
Q = z.Kulak(); mos = SQUIM_SUBJECTIVE.get_model().eval(); R = []; Rf = {}
for n, (tz, me) in enumerate(C):
    ref, _ = u.referans(tz); _, ex, cfg, sic = u.TARZLAR[tz]
    if tz not in Rf: w = librosa.load(ref, sr=16000)[0]; Rf[tz] = (torch.from_numpy(w[:96000])[None], torch.from_numpy(m.ve.embeds_from_wavs([w], sample_rate=16000)).mean(0))
    for th in range(3):
        torch.manual_seed(100 * th + n); t = time.time(); ok = yazi(me)
        if K is None: x = m.generate(ok, language_id="tr", audio_prompt_path=ref, exaggeration=ex, cfg_weight=cfg, temperature=sic).squeeze(0).numpy()
        else: z.TARZ["o_" + tz] = (u.TARZLAR[tz][0], ex, cfg, sic); U, _ = K.birim(ok, "o_" + tz); x = z.uclar(K.dalga(U, "o_" + tz))
        t = time.time() - t; su = len(x) / z.SR; y = Q.duy(x); r, kay = Q.puan(me, y); g = librosa.resample(x, orig_sr=z.SR, target_sr=16000); e = torch.from_numpy(m.ve.embeds_from_wavs([g], sample_rate=16000)).mean(0)
        with torch.inference_mode(): mo = float(mos(torch.from_numpy(g)[None], Rf[tz][0]))
        kim = float(torch.nn.functional.cosine_similarity(e, Rf[tz][1], 0)); R.append((r, len(kay), mo, kim, t / su)); z.ogg(z.duzey(x), f"olc/{ad}-{n:02d}-{th}.ogg")
        print(f"  {ad} {n:02d}/{th} %{r * 100:.0f} {kay or ''} doğallık {mo:.2f} kimlik {kim:.2f} {su:.1f} sn | {y}", flush=True)
a = np.array(R); print(f"SONUC {ad:9s} anlaşılma %{a[:, 0].mean() * 100:.2f} en kötü %{a[:, 0].min() * 100:.0f} %93 altı {int((a[:, 0] < .93).sum())}/{len(a)} kayıp kelime {int(a[:, 1].sum())} doğallık {a[:, 2].mean():.2f} kimlik {a[:, 3].mean():.3f} üretim/ses {a[:, 4].mean():.1f} | {time.time() - T0:.0f} sn", flush=True)
if K is not None:      # yeni döngü kurulduktan sonra modelin kendi üretimi de çalışıyor mu (kıssa karakter sesleri onu kullanıyor)
    try: x = m.generate(ts.duzelt("Kapıyı açtım, içeride kimse yoktu."), language_id="tr", audio_prompt_path=u.referans("belgesel")[0]).squeeze(0).numpy(); print("KENDİ ÜRETİMİ:", round(len(x) / z.SR, 1), "sn", Q.duy(x), flush=True)
    except Exception as e: print("KENDİ ÜRETİMİ BOZUK:", repr(e)[:400], flush=True)
os.environ["KULAK_KONTROL"] = "1"; u.oku("belgesel", "Mayıs 1481. Dünyanın en korkulan hükümdarı sefere çıkıyor. Hedefini kimse bilmiyor. Isparta'da mı, Iğdır'da mı?", "/tmp/oku.wav"); w = librosa.load("/tmp/oku.wav", sr=z.SR)[0]; print("OKU:", round(len(w) / z.SR, 1), "sn", Q.duy(w), flush=True)
