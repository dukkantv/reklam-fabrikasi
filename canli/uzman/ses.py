# -*- coding: utf-8 -*-
"""Canlı yayın uzmanı: Levent'in klon sesiyle EKSİKSİZ konuşma (28 Ara 2026, Levent: "kelimeler tam eksiksiz çıksın").

Eski üretimde iki kusur vardı: (1) Chatterbox aynı ses birimini iki kez üretince cümleyi zorla bitiriyordu (kelime yutma),
(2) kesme noktası Whisper'ın tahmini kelime sonuna göreydi (1.573 parçanın 533'ünde son hece kesikti).
Burada: üretim döngüsü kendi denetimimizle yürür, uçlar gerçek ses enerjisine göre kesilir, her cümle dinletilip kelime kelime ölçülür.

  python canli/uzman/ses.py paket <sözler.json> <parça> <toplam> <klasör>     toplu üretim
  python canli/uzman/ses.py olc                                               hız/kalite ölçümü
"""
import copy, difflib, json, os, re, subprocess, sys, time
import numpy as np
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(os.path.dirname(BURA)); sys.path[:0] = [BURA, KOK]
import kirp
SR = 24000
# tarz: (kayıt, duygu, metne bağlılık, sıcaklık)
TARZ = {"sunucu": ("spiker", .55, .45, .65), "cosku": ("spiker", .75, .38, .70), "sakin": ("belgesel", .45, .50, .65), "sicak": ("neseli", .50, .45, .65)}
HARF = str.maketrans("âîûÂÎÛ", "aiuAİU")


def kucuk(m): return m.replace("İ", "i").replace("I", "ı").lower()
def sade(m): return re.sub(r"[^a-zçğıöşü ]", "", kucuk(m).translate(HARF))
def okunus(m):
    """yazıyı ağızdan çıkacak hâle getirir: rakam, kısaltma, kesme işareti, yabancı ad"""
    from turkce_sayi import duzelt
    m = re.sub(r"[’`]", "'", m); m = re.sub(r"(?i)youtube", "Yutup", m); m = re.sub(r"(?i)tiktok", "Tik Tok", m); m = re.sub(r"\b(\d{1,2})[:.]00\b", r"\1", m); m = re.sub(r"\b(\d{1,2}):(\d{2})\b", r"\1 \2", m); m = re.sub(r"\bx(\d+),(\d)\b", r"\1 buçuk kat" if False else r"\1,\2 kat", m); m = duzelt(m); m = m.replace("'", "")
    m = re.sub(r"[\U0001F000-\U0001FAFF☀-➿️]", "", m); m = re.sub(r"\s*[;:]\s*", ", ", m); m = re.sub(r"\.{2,}|…", ",", m); return re.sub(r"\s+", " ", m).strip()


class Klon:
    def __init__(s, hizli=False, nicem=False, surum=None, adim=None, model=None):
        """hizli: az adımlı ses çözücü · nicem: sekiz bitlik hesap (hız) · surum: "v3" yeni ağırlıklar · adim: çözücü adımı"""
        import torch; s.T = torch; yuk = torch.load; torch.load = lambda *a, **k: yuk(*a, **{**k, "map_location": torch.device("cpu")})
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        torch.set_num_threads(int(os.environ.get("IPLIK", os.cpu_count() or 4))); s.m = model or ChatterboxMultilingualTTS.from_pretrained("cpu"); import turkce_sozluk; turkce_sozluk.modele_tak(); s.K = {}; s.hizli = hizli; s.adim = adim; surum = surum if surum is not None else os.environ.get("SES_SURUM", ""); s.surum = surum
        if surum == "v3":
            from huggingface_hub import hf_hub_download; from safetensors.torch import load_file; st = load_file(hf_hub_download("ResembleAI/chatterbox", "t3_mtl23ls_v3.safetensors")); st = st["model"][0] if "model" in st else st; s.m.t3.load_state_dict(st); s.m.t3.eval()
            if not hizli: s.m.s3gen.load_state_dict(load_file(hf_hub_download("ResembleAI/chatterbox", "s3gen_v3.safetensors")), strict=False); s.m.s3gen.eval()
        if hizli:
            from huggingface_hub import hf_hub_download; from safetensors.torch import load_file; from chatterbox.models.s3gen import S3Gen
            g = S3Gen(meanflow=True); g.load_state_dict(load_file(hf_hub_download("ResembleAI/chatterbox-turbo", "s3gen_meanflow.safetensors")), strict=True); s.g = g.eval()
        else: s.g = s.m.s3gen
        t = s.m.t3; s.t3 = t; s.L = t.tfmr; s.bak = {}
        for k in (9, 12, 13):      # metin–ses hizasını yalnız bu üç katman gösterir; ötekiler hızlı dikkat kullanır
            a = s.L.layers[k].self_attn; a.config = copy.copy(a.config); a.config._attn_implementation = "eager"; a.register_forward_hook(lambda mod, g_, c, k=k: s.bak.__setitem__(k, c[1]) if isinstance(c, tuple) and len(c) > 1 and c[1] is not None else None)
        s.L.config._attn_implementation = "sdpa"
        s.tip = torch.float32; ozellik = open("/proc/cpuinfo").read() if os.path.exists("/proc/cpuinfo") else ""
        if nicem == "oto": nicem = "bf16" if "avx512_bf16" in ozellik else "kanal"      # işlemci destekliyorsa kayıpsıza yakın bf16
        if nicem == "bf16": s.L.to(torch.bfloat16); s.tip = torch.bfloat16
        elif nicem:      # kanal kanal sekiz bit: tek ölçekli olandan çok daha az bozar
            from torch.ao.quantization import QConfig, MinMaxObserver, PlaceholderObserver, PerChannelMinMaxObserver; dar = "avx512_vnni" not in ozellik and "avx_vnni" not in ozellik
            qc = QConfig(activation=PlaceholderObserver.with_args(dtype=torch.quint8, quant_min=0, quant_max=127 if dar else 255, is_dynamic=True), weight=PerChannelMinMaxObserver.with_args(dtype=torch.qint8, qscheme=torch.per_channel_symmetric)) if nicem == "kanal" else torch.ao.quantization.default_dynamic_qconfig; s.t3.tfmr = s.L = torch.ao.quantization.quantize_dynamic(s.L, {torch.nn.Linear: qc})
        s.nicem = nicem

    def ses(s, tarz):
        """tarzın kaydı bir kez hazırlanır"""
        if tarz not in s.K:
            import ucretsiz_ses as u; ref, _ = u.referans({"spiker": "spiker", "neseli": "neseli", "belgesel": "belgesel", "gizemli": "gizemli"}[TARZ[tarz][0]]); s.m.DEC_COND_LEN = int((5 if s.hizli else 10) * SR); s.m.prepare_conditionals(ref, exaggeration=TARZ[tarz][1]); c = s.m.conds
            if s.hizli:
                import librosa; w, _ = librosa.load(ref, sr=SR); c.gen = s.g.embed_ref(w[:5 * SR], SR, device="cpu")
            s.K[tarz] = c
        return s.K[tarz]

    def birim(s, metin, tarz, duygu=None, bag=None, sic=None, tohum=None):
        """metin → ses birimleri. Metin bitmeden susmaz; metin bitince de uzatmaz."""
        T = s.T; F = T.nn.functional; from chatterbox.mtl_tts import punc_norm; _, d0, b0, s0 = TARZ[tarz]; bag = b0 if bag is None else bag; sic = s0 if sic is None else sic; c = s.ses(tarz); t = s.t3
        if tohum is not None: T.manual_seed(tohum)
        if duygu is not None and abs(float(c.t3.emotion_adv[0, 0, 0]) - duygu) > 1e-3: c = copy.copy(c); c.t3 = type(c.t3)(speaker_emb=c.t3.speaker_emb, cond_prompt_speech_tokens=c.t3.cond_prompt_speech_tokens, emotion_adv=duygu * T.ones(1, 1, 1))
        with T.inference_mode():
            # model yazıyı küçültürken I harfini i yapıyordu: Iğdır "iydir", Isparta "isparta" okunuyordu (28 Ara 2026)
            x = s.m.tokenizer.text_to_tokens(punc_norm(metin), language_id="tr"); x = T.cat([x, x]); x = F.pad(F.pad(x, (1, 0), value=t.hp.start_text_token), (0, 1), value=t.hp.stop_text_token)
            bos = t.hp.start_speech_token * T.ones_like(x[:, :1]); g, kl = t.prepare_input_embeds(t3_cond=c.t3, text_tokens=x, speech_tokens=bos, cfg_weight=bag); i, j = kl, kl + x.shape[1]; S = j - i
            be = t.speech_emb(T.tensor([[t.hp.start_speech_token]])) + t.speech_pos_emb.get_fixed_embedding(0); g = T.cat([g, T.cat([be, be])], 1); n = g.shape[1]; mk = T.full((n, n), float("-inf"), dtype=s.tip).triu(1)[None, None]
            o = s.L(inputs_embeds=g.to(s.tip), attention_mask=mk.expand(2, 1, n, n), use_cache=True); gec = o.past_key_values; h = o[0][:, -1:].float(); U = []; yer = 0; bit = None; tekrar = 0; eos = t.hp.stop_speech_token; gor = T.zeros(t.speech_head.out_features, dtype=T.bool); kuyruk = 0.; geri = 0.; en = int(25 * (1.6 + .125 * len(metin)))
            for f in range(en):
                a = T.stack([s.bak[12][0, 15], s.bak[13][0, 11], s.bak[9][0, 2]]).float().mean(0)[-1, i:j]; p = int(a.argmax())
                if -4 < p - yer < 9: yer = p
                if bit is None and yer >= S - 3: bit = f
                if bit is not None: kuyruk = max(kuyruk, 0) + float(a[-3:].max()); geri += float(a[:-5].max()) if S > 6 else 0
                z = t.speech_head(h)[:, -1]; q = z[0] + bag * (z[0] - z[1]); q = T.where(gor, T.where(q > 0, q / 2., q * 2.), q) / sic
                if bit is None and S > 5: q[eos] = -1e9
                if U and tekrar >= 11: q[U[-1]] = -1e9      # yarım saniyeden uzun aynı ses: takılmayı kır (cümleyi KESME)
                if bit is not None and (kuyruk > 11 or geri > 7 or f - bit > 22): break      # yazı biteli 0,9 sn oldu: gerisi soluk ve uğultu olur (28 Ara 2026)
                r = T.softmax(q, -1); r = T.where(r < .05 * r.max(), 0., r); y = int(T.multinomial(r, 1)); 
                if y == eos: break
                tekrar = tekrar + 1 if U and U[-1] == y else 0; U.append(y); gor[y] = True; e = t.speech_emb(T.tensor([[y]])) + t.speech_pos_emb.get_fixed_embedding(f + 1); o = s.L(inputs_embeds=T.cat([e, e]).to(s.tip), past_key_values=gec, use_cache=True); gec = o.past_key_values; h = o[0][:, -1:].float()
            return [u for u in U if u < 6561], bit is not None

    def dalga(s, U, tarz):
        T = s.T
        with T.inference_mode(): w, _ = s.g.inference(speech_tokens=T.tensor(U), ref_dict=s.ses(tarz).gen, n_cfm_timesteps=s.adim); w = w.squeeze(0).cpu().numpy(); return s.m.watermarker.apply_watermark(w, sample_rate=SR).astype(np.float32)


def uclar(x, sr=SR, on=.06, arka=.16):
    """sessiz uçları atar; kelimenin sönen kuyruğuna dokunmaz, sonunu yumuşatır"""
    f = sr // 100; n = len(x) // f
    if n < 10: return x
    E = np.sqrt((x[:n * f].reshape(n, f) ** 2).mean(1)); es = max(.0022, np.percentile(E, 95) * .018); v = np.where(E > es)[0]
    if not len(v): return x[:0]
    # sondaki kopuk çıtırtı/soluk: ana konuşmadan 0,35 sn'den uzun sessizlikle ayrılmış, 0,18 sn'den kısa parça atılır
    B = np.split(v, np.where(np.diff(v) > 35)[0] + 1)
    while len(B) > 1 and len(B[-1]) < 18: B.pop()
    while len(B) > 1 and len(B[0]) < 10: B.pop(0)
    a, b = max(0, int(B[0][0] * f - on * sr)), min(len(x), int((B[-1][-1] + 1) * f + arka * sr)); y = x[a:b].copy(); k = min(len(y), int(.012 * sr)); y[:k] *= np.linspace(0, 1, k); k = min(len(y), int(.05 * sr)); y[-k:] *= np.linspace(1, 0, k) ** 1.5; return y
def kesik(x, sr=SR):
    """son 30 ms'nin konuşmaya göre düzeyi (dB); -20'den büyükse kelime sonu kesilmiş demektir"""
    f = sr // 100; r = np.sqrt((x ** 2).mean()) + 1e-9; return float(20 * np.log10(max(np.sqrt((x[-(k + 1) * f:len(x) - k * f] ** 2).mean()) for k in range(3)) / r + 1e-6))


class Kulak:
    """dinler ve kelime kelime ölçer"""
    def __init__(s, model=None): from faster_whisper import WhisperModel; s.M = WhisperModel(model or os.environ.get("KULAK", "large-v3-turbo"), device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("IPLIK", os.cpu_count() or 4)))
    def duy(s, x, sr=SR, ipucu=None, pencere=None, isin=5):
        from scipy.signal import resample_poly; y = resample_poly(x, 2, 3).astype(np.float32) if sr == 24000 else x; y = np.concatenate([np.zeros(4800, np.float32), y, np.zeros(6400, np.float32)]); return " ".join(q.text.strip() for q in s.M.transcribe(y, language="tr", beam_size=isin, condition_on_previous_text=False, initial_prompt=ipucu, **({"chunk_length": pencere} if pencere else {}))[0])
    @staticmethod
    def puan(metin, duyulan):
        """→ (harf benzerliği, kaybolan kelimeler). Kelime, duyulan yazıda benzeriyle yoksa kayıptır."""
        a, b = sade(okunus(metin)), sade(okunus(duyulan)); A = a.split(); bb = b.replace(" ", ""); r = max(difflib.SequenceMatcher(None, a.replace(" ", ""), bb, autojunk=False).ratio(), difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()); kay = []
        for w in A:
            if w in bb: continue
            e = max((sum(q.size for q in difflib.SequenceMatcher(None, w, bb[i:i + len(w) + 1], autojunk=False).get_matching_blocks()) / len(w) for i in range(0, max(1, len(bb) - len(w) + 2))), default=0)
            if e < (.6 if len(w) > 3 else .5): kay.append(w)
        return r, kay


def duzey(x):
    """konuşma düzeyi hep aynı (yaklaşık -18 dB), tepe yumuşak"""
    g = x[np.abs(x) > .01]; return np.tanh(x * .16 / (np.sqrt((g ** 2).mean()) + 1e-6) * 1.1).astype(np.float32) / 1.1 if len(g) else x
def ogg(x, yol, sr=SR): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-ar", "48000", "-c:a", "libopus", "-b:a", "40k", "-application", "audio", yol], input=x.astype("<f4").tobytes(), check=True)


def iyi_uret(K, Q, metin, tarz="sunucu", deneme=4, esik=.93, kay_=0):
    """eksiksiz çıkana kadar okutur, en iyisini verir → (ses, bilgi)"""
    ok = okunus(metin); ipucu = None; en = (-9, None, {})
    for d in range(deneme):
        U, tam = K.birim(ok, tarz, sic=TARZ[tarz][3] - .05 * (d > 1), tohum=1000 * d + len(ok) * 7 + 3 + kay_)
        if len(U) < 6: continue
        x = uclar(K.dalga(U, tarz)); x = kirp.temizle(x, metin, SR)[0] if len(x) > 2400 else x
        if len(x) < 2400: continue
        y = Q.duy(x); r, kay = Q.puan(metin, y); su = len(x) / SR; hz = su / max(6, len(sade(ok).replace(" ", ""))); p = r - .12 * len(kay) - (.2 if not tam else 0) - (.25 if hz > .135 or hz < .042 else 0) - (.15 if kesik(x) > -20 else 0)
        if p > en[0]: en = (p, x, {"puan": round(r, 3), "kayip": kay, "tam": tam, "sure": round(su, 2), "duyulan": y, "deneme": d + 1, "kesik": round(kesik(x), 1)})
        if r >= esik and not kay and p >= esik - .02: break
    return (duzey(en[1]) if en[1] is not None else None), en[2]


DENEME = ["Hoş geldin Ayşe, hangi şehirden izliyorsun?", "Boğazım kurudu, şuradan bir çay söyleyen olsa da içsek!", "Afyonkarahisar liderliği kaptırdı, Kütahya farkı kapatıyor!", "Şanlıurfa'dan Göbeklitepe, yaklaşık on iki bin yıllık bir tarih demek.",
          "Mehmet, geçen yayında da buradaydın, seni unutmadım!", "Çanakkale, Tekirdağ, Kırklareli, Edirne; Trakya bu akşam çok güçlü.", "Yüz yirmi üç kişi olduk, maşallah, ev sahibi gibi oturun.", "Zonguldak deyince aklıma kömür gelir, ama Ereğli'nin çileği de meşhurdur."]
def olc():
    """düzenleri karşılaştırır: anlaşılırlık (kelime), doğallık puanı (torchaudio SQUIM, 1-5), kimlik benzerliği, hız"""
    import librosa, torch; from torchaudio.pipelines import SQUIM_SUBJECTIVE; T0 = time.time(); Q = Kulak(); os.makedirs("olc", exist_ok=True); mos = SQUIM_SUBJECTIVE.get_model().eval()
    C = DENEME + ["Bursa haritadan silindi, geçmiş olsun!", "Şampiyon Kahramanmaraş! Tebrikler!", "Dikkat, Gümüşhane tehlikede!", "Hoş geldin Zeynep!", "Teşekkür ederim Şükrü, ellerine sağlık!", "Bu maçın sonu karışacak gibi duruyor, çayları tazeleyin!"]
    import ucretsiz_ses as u
    for ad, kw in json.loads(os.environ.get("DUZEN") or '[["v2", {}], ["v2_hizli", {"hizli": true}], ["v3", {"surum": "v3"}], ["v3_hizli", {"surum": "v3", "hizli": true}], ["v3_nicem_hizli", {"surum": "v3", "hizli": true, "nicem": true}], ["v2_nicem_hizli", {"hizli": true, "nicem": true}]]'):
        try: K = Klon(**kw)
        except Exception as e: print("SONUC", ad, "yüklenemedi", str(e)[:300], flush=True); continue
        for tz in ("sunucu", "sicak"):
            son = []; K.ses(tz); r0 = K.K[tz].t3.speaker_emb.flatten(); rf = torch.from_numpy(librosa.load(u.referans({"spiker": "spiker", "neseli": "neseli", "belgesel": "belgesel"}[TARZ[tz][0]])[0], sr=16000)[0][:16000 * 6])[None]
            for n, m in enumerate(C if tz == "sunucu" else C[:6]):
                t = time.time(); U, tam = K.birim(okunus(m), tz, tohum=n + 11); tb = time.time() - t; x = K.dalga(U, tz); tt = time.time() - t; x = uclar(x); y = Q.duy(x); r, kay = Q.puan(m, y); su = len(x) / SR; z = librosa.resample(x, orig_sr=SR, target_sr=16000); e = torch.from_numpy(K.m.ve.embeds_from_wavs([z], sample_rate=16000)).mean(0); kim = float(torch.nn.functional.cosine_similarity(e, r0, 0))
                with torch.inference_mode(): mo = float(mos(torch.from_numpy(z)[None], rf))
                son.append((r, len(kay), mo, kim, tt / su, tb / su, kesik(x) > -20, su / len(sade(m)))); ogg(duzey(x), f"olc/{ad}-{tz}-{n}.ogg"); print(f"  {ad} {tz} {n} %{r * 100:.0f} {kay or ''} doğallık {mo:.2f} kimlik {kim:.2f} ses {su:.1f} üretim {tt:.1f} | {y}", flush=True)
            a = np.array(son, float); print(f"SONUC {ad:16s} {tz:7s} anlaşılma %{a[:, 0].mean() * 100:.1f} en kötü %{a[:, 0].min() * 100:.0f} kayıp {int(a[:, 1].sum())} DOĞALLIK {a[:, 2].mean():.2f} (en az {a[:, 2].min():.2f}) kimlik {a[:, 3].mean():.3f} üretim/ses {a[:, 4].mean():.2f} birim/ses {a[:, 5].mean():.2f} kesik {int(a[:, 6].sum())} harf başına {a[:, 7].mean():.3f} sn | geçen {time.time() - T0:.0f}", flush=True)
        del K; import gc; gc.collect()


def paket(sozler, no, kac, klasor):
    """{anahtar: metin | [tarz, metin] | [tarz, metin, seçenek2...]} → klasor/<anahtar>.ogg + rapor-<no>.json"""
    # 28 Ara 2026 ölçümü: hızlı çözücü %99,9 anlaşılma, doğallık 4,42 (ağır çözücü 4,36)
    J = json.load(open(sozler, encoding="utf-8")); L = list(J.items())[no::kac]; os.makedirs(klasor, exist_ok=True); K, Q = Klon(hizli=True, nicem=os.environ.get("NICEM") == "1"), Kulak(); R = {}; t0 = time.time(); yine = "yeniden" in sozler; ko = int(os.environ.get("GITHUB_RUN_ID", "0")) % 9973 if yine else 0      # yeniden okumada başka tohumlar
    for n, (k, v) in enumerate(L):
        if os.path.exists(f"{klasor}/{k}.ogg"): continue
        tz, S = (v[0], v[1:]) if isinstance(v, list) else ("sunucu", [v]); en = (None, {"puan": -1, "kayip": ["?"] * 9}); 
        for m in S:
            x, b = iyi_uret(K, Q, m, tz, deneme=9 if yine else 4, kay_=ko); b["metin"] = m; yine and b.update({"yine": 1})
            if x is not None and b["puan"] - .12 * len(b["kayip"]) > en[1]["puan"] - .12 * len(en[1]["kayip"]): en = (x, b)
            if en[1]["puan"] >= .93 and not en[1]["kayip"]: break
        if en[0] is None: print("ÇIKMADI", k, S, flush=True); continue
        ogg(en[0], f"{klasor}/{k}.ogg"); R[k] = en[1]; json.dump(R, open(f"{klasor}/rapor-{no}.json", "w"), ensure_ascii=False)
        print(f"{n + 1}/{len(L)} {k} %{en[1]['puan'] * 100:.0f} {en[1]['kayip'] or ''} {en[1]['sure']} sn d{en[1]['deneme']} · {en[1]['metin'][:70]} → {en[1]['duyulan'][:70] if en[1]['puan'] < .97 else 'tam'}   [{(time.time() - t0) / (n + 1):.0f} sn/söz]", flush=True)


def denetle(no, kac, H, klasor):
    """hazır paketi baştan dinler: kırpılan sözlerde kelime kaybı var mı → klasor/denetim-<no>.json"""
    J = json.load(open(H + ".json")); B = open(H + ".bin", "rb").read(); R = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ses_rapor.json"), encoding="utf-8")); Q = Kulak(); D = {}; os.makedirs(klasor, exist_ok=True); t0 = time.time()
    for n, k in enumerate(sorted(k for k in J if k in R)[no::kac]):
        a, b = J[k]; x = kirp.coz(B[a:a + b], 16000); y = Q.duy(x, 16000); r, kay = Q.puan(R[k]["metin"], y); D[k] = {"puan": round(r, 3), "kayip": kay, "duyulan": y}; json.dump(D, open(f"{klasor}/denetim-{no}.json", "w"), ensure_ascii=False)
        if r < .93 or kay: print(f"{k} %{R[k]['puan'] * 100:.0f} → %{r * 100:.0f} {kay or ''} {R[k]['metin'][:60]} → {y[:60]}", flush=True)
    print("bitti", len(D), round(time.time() - t0), "sn")


if __name__ == "__main__":
    if sys.argv[1] == "denetle": denetle(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5])
    elif sys.argv[1] == "olc": olc()
    elif sys.argv[1] == "paket": paket(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
