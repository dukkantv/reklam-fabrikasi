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
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(os.path.dirname(BURA)); sys.path[:0] = [KOK]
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
    def __init__(s, hizli=False, nicem=False, tur=None):
        import torch; s.T = torch; yuk = torch.load; torch.load = lambda *a, **k: yuk(*a, **{**k, "map_location": torch.device("cpu")})
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        torch.set_num_threads(int(os.environ.get("IPLIK", os.cpu_count() or 4))); s.m = ChatterboxMultilingualTTS.from_pretrained("cpu"); s.K = {}; s.hizli = hizli
        if hizli:
            from huggingface_hub import hf_hub_download; from safetensors.torch import load_file; from chatterbox.models.s3gen import S3Gen
            g = S3Gen(meanflow=True); g.load_state_dict(load_file(hf_hub_download("ResembleAI/chatterbox-turbo", "s3gen_meanflow.safetensors")), strict=True); s.g = g.eval()
        else: s.g = s.m.s3gen
        t = s.m.t3; s.t3 = t; s.L = t.tfmr; s.bak = {}
        for k in (9, 12, 13):      # metin–ses hizasını yalnız bu üç katman gösterir; ötekiler hızlı dikkat kullanır
            a = s.L.layers[k].self_attn; a.config = copy.copy(a.config); a.config._attn_implementation = "eager"; a.register_forward_hook(lambda mod, g_, c, k=k: s.bak.__setitem__(k, c[1]) if isinstance(c, tuple) and len(c) > 1 and c[1] is not None else None)
        s.L.config._attn_implementation = "sdpa"
        if nicem: s.t3.tfmr = s.L = torch.ao.quantization.quantize_dynamic(s.L, {torch.nn.Linear}, dtype=torch.qint8)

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
            x = s.m.tokenizer.text_to_tokens(punc_norm(metin), language_id="tr"); x = T.cat([x, x]); x = F.pad(F.pad(x, (1, 0), value=t.hp.start_text_token), (0, 1), value=t.hp.stop_text_token)
            bos = t.hp.start_speech_token * T.ones_like(x[:, :1]); g, kl = t.prepare_input_embeds(t3_cond=c.t3, text_tokens=x, speech_tokens=bos, cfg_weight=bag); i, j = kl, kl + x.shape[1]; S = j - i
            be = t.speech_emb(T.tensor([[t.hp.start_speech_token]])) + t.speech_pos_emb.get_fixed_embedding(0); g = T.cat([g, T.cat([be, be])], 1); n = g.shape[1]; mk = T.full((n, n), float("-inf")).triu(1)[None, None]
            o = s.L(inputs_embeds=g, attention_mask=mk.expand(2, 1, n, n), use_cache=True); gec = o.past_key_values; h = o[0][:, -1:]; U = []; yer = 0; bit = None; tekrar = 0; eos = t.hp.stop_speech_token; gor = T.zeros(t.speech_head.out_features, dtype=T.bool); kuyruk = 0.; geri = 0.; en = int(25 * (1.6 + .125 * len(metin)))
            for f in range(en):
                a = T.stack([s.bak[12][0, 15], s.bak[13][0, 11], s.bak[9][0, 2]]).mean(0)[-1, i:j]; p = int(a.argmax())
                if -4 < p - yer < 9: yer = p
                if bit is None and yer >= S - 3: bit = f
                if bit is not None: kuyruk = max(kuyruk, 0) + float(a[-3:].max()); geri += float(a[:-5].max()) if S > 6 else 0
                z = t.speech_head(h)[:, -1]; q = z[0] + bag * (z[0] - z[1]); q = T.where(gor, T.where(q > 0, q / 2., q * 2.), q) / sic
                if bit is None and S > 5: q[eos] = -1e9
                if U and tekrar >= 11: q[U[-1]] = -1e9      # yarım saniyeden uzun aynı ses: takılmayı kır (cümleyi KESME)
                if bit is not None and (kuyruk > 11 or geri > 7): break
                r = T.softmax(q, -1); r = T.where(r < .05 * r.max(), 0., r); y = int(T.multinomial(r, 1)); 
                if y == eos: break
                tekrar = tekrar + 1 if U and U[-1] == y else 0; U.append(y); gor[y] = True; e = t.speech_emb(T.tensor([[y]])) + t.speech_pos_emb.get_fixed_embedding(f + 1); o = s.L(inputs_embeds=T.cat([e, e]), past_key_values=gec, use_cache=True); gec = o.past_key_values; h = o[0][:, -1:]
            return [u for u in U if u < 6561], bit is not None

    def dalga(s, U, tarz):
        T = s.T
        with T.inference_mode(): w, _ = s.g.inference(speech_tokens=T.tensor(U), ref_dict=s.ses(tarz).gen); w = w.squeeze(0).cpu().numpy(); return s.m.watermarker.apply_watermark(w, sample_rate=SR).astype(np.float32)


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
    def duy(s, x, sr=SR, ipucu=None):
        from scipy.signal import resample_poly; y = resample_poly(x, 2, 3).astype(np.float32) if sr == 24000 else x; y = np.concatenate([np.zeros(4800, np.float32), y, np.zeros(6400, np.float32)]); return " ".join(q.text.strip() for q in s.M.transcribe(y, language="tr", beam_size=5, condition_on_previous_text=False, initial_prompt=ipucu)[0])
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


def iyi_uret(K, Q, metin, tarz="sunucu", deneme=4, esik=.93):
    """eksiksiz çıkana kadar okutur, en iyisini verir → (ses, bilgi)"""
    ok = okunus(metin); ipucu = None; en = (-9, None, {})
    for d in range(deneme):
        U, tam = K.birim(ok, tarz, sic=TARZ[tarz][3] - .05 * (d > 1), tohum=1000 * d + len(ok) * 7 + 3)
        if len(U) < 6: continue
        x = uclar(K.dalga(U, tarz)); 
        if len(x) < 2400: continue
        y = Q.duy(x); r, kay = Q.puan(metin, y); su = len(x) / SR; hz = su / max(6, len(sade(ok).replace(" ", ""))); p = r - .12 * len(kay) - (.2 if not tam else 0) - (.25 if hz > .135 or hz < .042 else 0) - (.15 if kesik(x) > -20 else 0)
        if p > en[0]: en = (p, x, {"puan": round(r, 3), "kayip": kay, "tam": tam, "sure": round(su, 2), "duyulan": y, "deneme": d + 1, "kesik": round(kesik(x), 1)})
        if r >= esik and not kay and p >= esik - .02: break
    return (duzey(en[1]) if en[1] is not None else None), en[2]


DENEME = ["Hoş geldin Ayşe, hangi şehirden izliyorsun?", "Boğazım kurudu, şuradan bir çay söyleyen olsa da içsek!", "Afyonkarahisar liderliği kaptırdı, Kütahya farkı kapatıyor!", "Şanlıurfa'dan Göbeklitepe, yaklaşık on iki bin yıllık bir tarih demek.",
          "Mehmet, geçen yayında da buradaydın, seni unutmadım!", "Çanakkale, Tekirdağ, Kırklareli, Edirne; Trakya bu akşam çok güçlü.", "Yüz yirmi üç kişi olduk, maşallah, ev sahibi gibi oturun.", "Zonguldak deyince aklıma kömür gelir, ama Ereğli'nin çileği de meşhurdur."]
def olc():
    import platform, resource; T0 = time.time()
    try: from huggingface_hub import list_repo_files; print("DEPO", [f for f in list_repo_files("ResembleAI/chatterbox") if f.endswith((".safetensors", ".pt"))])
    except Exception as e: print("depo listesi yok", e)
    print("MAKINE", platform.machine(), os.cpu_count(), subprocess.run("grep -m1 'model name' /proc/cpuinfo; grep -m1 -o 'avx512[a-z_]*\\|amx[a-z_]*\\|i8mm\\|bf16' /proc/cpuinfo", shell=True, capture_output=True, text=True).stdout.split("\n"))
    Q = Kulak(); import torch; os.makedirs("olc", exist_ok=True)
    def spk(K, x): import librosa; e = torch.from_numpy(K.m.ve.embeds_from_wavs([librosa.resample(x, orig_sr=SR, target_sr=16000)], sample_rate=16000)).mean(0); r = K.m.conds.t3.speaker_emb[0]; return float(torch.nn.functional.cosine_similarity(e, r.flatten(), 0))
    for ad, kw in (("eski", None), ("yeni", {}), ("yeni_nicem", {"nicem": True}), ("hizli_nicem", {"hizli": True, "nicem": True})):
        K = Klon(**(kw or {})); son = []
        for n, m in enumerate(DENEME):
            t = time.time(); ok = okunus(m)
            if kw is None:
                import ucretsiz_ses as u; ref, _ = u.referans("spiker"); K2 = K; from chatterbox.mtl_tts import ChatterboxMultilingualTTS as C
                if n == 0: K.asil = C.from_pretrained("cpu")
                t = time.time(); x = K.asil.generate(ok, language_id="tr", audio_prompt_path=ref, exaggeration=.8, cfg_weight=.3, temperature=.8).squeeze(0).numpy(); K.m.conds = K.asil.conds; tt = time.time() - t; tb = 0; U = [0]
            else: K.ses("sunucu"); t = time.time(); U, tam = K.birim(ok, "sunucu", tohum=n); tb = time.time() - t; x = K.dalga(U, "sunucu"); tt = time.time() - t; K.m.conds = K.K["sunucu"]
            t1 = time.time(); x = uclar(x); y = Q.duy(x); td = time.time() - t1; r, kay = Q.puan(m, y); su = len(x) / SR; son.append((r, len(kay), tt / su, tb / su)); print(f"  {ad} {n} puan %{r * 100:.0f} kayıp {kay} ses {su:.1f} sn üretim {tt:.1f} (birim {tb:.1f}) dinleme {td:.1f} kimlik {spk(K, x):.2f} kesik {kesik(x):.0f} | {y}", flush=True); ogg(duzey(x), f"olc/{ad}-{n}.ogg")
        print("SONUC", ad, "ortalama %", round(100 * float(np.mean([q[0] for q in son])), 1), "kayıp kelime", sum(q[1] for q in son), "üretim/ses", round(float(np.mean([q[2] for q in son])), 2), "birim/ses", round(float(np.mean([q[3] for q in son])), 2), "bellek MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, "geçen", round(time.time() - T0), flush=True); del K; import gc; gc.collect()


def paket(sozler, no, kac, klasor):
    """{anahtar: metin | [tarz, metin] | [tarz, metin, seçenek2...]} → klasor/<anahtar>.ogg + rapor-<no>.json"""
    J = json.load(open(sozler, encoding="utf-8")); L = list(J.items())[no::kac]; os.makedirs(klasor, exist_ok=True); K, Q = Klon(nicem=os.environ.get("NICEM") == "1"), Kulak(); R = {}; t0 = time.time()
    for n, (k, v) in enumerate(L):
        if os.path.exists(f"{klasor}/{k}.ogg"): continue
        tz, S = (v[0], v[1:]) if isinstance(v, list) else ("sunucu", [v]); en = (None, {"puan": -1, "kayip": ["?"] * 9}); 
        for m in S:
            x, b = iyi_uret(K, Q, m, tz); b["metin"] = m
            if x is not None and b["puan"] - .12 * len(b["kayip"]) > en[1]["puan"] - .12 * len(en[1]["kayip"]): en = (x, b)
            if en[1]["puan"] >= .93 and not en[1]["kayip"]: break
        if en[0] is None: print("ÇIKMADI", k, S, flush=True); continue
        ogg(en[0], f"{klasor}/{k}.ogg"); R[k] = en[1]; json.dump(R, open(f"{klasor}/rapor-{no}.json", "w"), ensure_ascii=False)
        print(f"{n + 1}/{len(L)} {k} %{en[1]['puan'] * 100:.0f} {en[1]['kayip'] or ''} {en[1]['sure']} sn d{en[1]['deneme']} · {en[1]['metin'][:70]} → {en[1]['duyulan'][:70] if en[1]['puan'] < .97 else 'tam'}   [{(time.time() - t0) / (n + 1):.0f} sn/söz]", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "olc": olc()
    elif sys.argv[1] == "paket": paket(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
