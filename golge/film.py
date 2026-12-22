# Gölge videosunun ses + zaman + görüntü hattı: satırları Levent'in ücretsiz klon sesiyle okur, kelimeleri zamana oturtur, müzik/efekt ekler, kareleri çizer.
import difflib, json, os, re, subprocess, sys
import numpy as np
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURA)
sys.path[:0] = [BURA, KOK, os.path.join(KOK, "yeni_format")]
import kit
from kit import SR, note, hz, sfx_whoosh, sfx_thud, sfx_pop, sfx_tick, sfx_ding, sfx_shutter
from turkce_sayi import duzelt
from motor import ayikla, an, sade

SESSIZ = bool(os.environ.get("SESSIZ_TEST")); TARZ = "dedektif"
_w = None
def _duy(yol):
    global _w
    if _w is None:
        from faster_whisper import WhisperModel
        _w = WhisperModel("small", device="cpu", compute_type="int8")
    # dosya yolu yerine 16 kHz dizi: PyAV sürüm uyuşmazlığı (metadata_errors) işi durdurmasın
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", yol, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
    g, _ = _w.transcribe(x, language="tr", word_timestamps=True); return [(x.word.strip(), x.start, x.end) for s in g for x in s.words]
def _harfler(kel): return [(sade(p), i) for i, k in enumerate(kel) for p in duzelt(k).split() if sade(p)]
def zamanla(kel, duyulan, bas, son):
    """beklenen kelimeleri duyulan kelimelerle eşler; eşleşmeyeni harf sayısına göre araya yerleştirir → ([[k,bas,son]], eşleşme oranı)"""
    A = _harfler(kel); B = [(sade(p), s, e) for w, s, e in duyulan for p in duzelt(w).split() if sade(p)]; z = [None] * len(A); iy = 0.
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, [a[0] for a in A], [b[0] for b in B], autojunk=False).get_opcodes():
        if op == "equal":
            for q in range(a1 - a0): z[a0 + q] = B[b0 + q][1:]; iy += 1
        elif op == "replace" and a1 - a0 == b1 - b0:
            for q in range(a1 - a0):
                r = difflib.SequenceMatcher(None, A[a0 + q][0], B[b0 + q][0]).ratio(); iy += r if r > .55 else 0; z[a0 + q] = B[b0 + q][1:]
    i = 0
    while i < len(A):       # boşlukları harf oranıyla doldur
        if z[i]: i += 1; continue
        j = i
        while j < len(A) and not z[j]: j += 1
        s = z[i - 1][1] if i else bas; e = z[j][0] if j < len(A) else son; e = max(e, s + .05 * (j - i)); top = sum(len(A[q][0]) + 1 for q in range(i, j)); u = s
        for q in range(i, j): g = (e - s) * (len(A[q][0]) + 1) / top; z[q] = (u, u + g); u += g
        i = j
    out = []; onc = bas
    for k, w in enumerate(kel):
        p = [z[q] for q in range(len(A)) if A[q][1] == k]; s, e = (p[0][0], p[-1][1]) if p else (onc, onc + .05); s = max(s, onc); e = max(e, s + .04); out.append([w, s, e]); onc = s
    return out, iy / max(1, len(A))

def seslendir(SL, klasor, hiz=1.0, en_az=0):
    """her satıra S['x'] (ses), S['kel'], S['grup'], S['bas'], S['sure'] yazar. en_az (sn): video kısa kalırsa sahne aralarına düşünme payı ekler (en çok 0,9 sn/sahne)"""
    os.makedirs(klasor, exist_ok=True); t = 0.; oranlar = []
    for i, S in enumerate(SL):
        duz, S["grup"], n = ayikla(S["m"]); kel = duz.split(); yol = f"{klasor}/s{i:03d}.wav"
        if SESSIZ: x = np.zeros(int(SR * (.35 + len(duzelt(duz)) / 15.5)), np.float32); k, r = zamanla(kel, [], .05, len(x) / SR - .05); r = 1
        else:
            iyi = None
            for dn in range(3):
                if os.path.exists(yol): os.remove(yol)
                x, kay = S["oku"](duz, yol) if S.get("oku") else kit.seslendir(S.get("tarz", TARZ), duz, yol, hiz); d = _duy(yol); e = np.abs(x) > .02; a = np.argmax(e) / SR; b = len(x) / SR - np.argmax(e[::-1]) / SR
                k, r = zamanla(kel, d, a, b); uz = (b - a) / max(1, len(duzelt(duz)))       # normal okuma ~0,06-0,09 sn/harf; çok uzunsa model takılmıştır
                puan = r - (.4 if uz > .125 or uz < .035 else 0)
                if iyi is None or puan > iyi[0]: iyi = (puan, x, k, r, kay)
                print(f"ses {i + 1}/{len(SL)} deneme {dn + 1} [{kay}] eşleşme %{r * 100:.0f} {b - a:.1f} sn · {duz[:60]}", flush=True)
                if puan > .82: break
            _, x, k, r, kay = iyi
            # baş/son sessizliği ve sonda uydurulan fazlalığı kırp
            a = max(0, int((k[0][1] - .06) * SR)); b = min(len(x), int((k[-1][2] + .22) * SR)); x = x[a:b].copy(); f = SR // 100; x[:f] *= np.linspace(0, 1, f); x[-6 * f:] *= np.linspace(1, 0, 6 * f); k = [[w, max(0, s - a / SR), e - a / SR] for w, s, e in k]
            g = x[np.abs(x) > .01]; x = np.tanh(x * .12 / (np.sqrt((g ** 2).mean()) + 1e-6) * 1.1) / 1.1
        on = .10 if i == 0 else S.get("on", .14); ar = {"kanca": .30, "soru": S.get("say", 5) + .45, "suclu": .65, "acikla": .40, "kapanis": 1.1, "kart": .5}.get(S["s"], .24)
        S["x"] = x; S["kel"] = [[w, s + on, e + on] for w, s, e in k]; S["on"] = on; S["bas"] = t; S["sure"] = round((on + len(x) / SR + S.get("ara", ar)) * 30) / 30; t += S["sure"]; oranlar.append(r)
    if t < en_az:
        ek = min(.9, (en_az - t) / len(SL)); t = 0.
        for S in SL: S["bas"] = t; S["sure"] = round((S["sure"] + ek) * 30) / 30; t += S["sure"]
    print(f"ortalama ses eşleşmesi %{np.mean(oranlar) * 100:.0f}, en düşük %{min(oranlar) * 100:.0f}"); return t, oranlar

def karistir(SL, DUR, yol):
    rg = np.random.default_rng(3)
    def gok(d=1.9): x = np.cumsum(rg.standard_normal(int(d * SR))); x = x - np.convolve(x, np.ones(900) / 900, "same"); return (x / np.abs(x).max() * np.exp(-np.linspace(0, 5.5, len(x)))).astype(np.float32)
    m = kit.Mix(DUR); [m.add(S["x"], S["bas"] + S["on"]) for S in SL]; mz = kit.Mix(DUR); tt = 0.; n = 0; ak = [(38, 45, 50, 53), (36, 43, 48, 51), (34, 41, 46, 50), (33, 40, 45, 49)]
    while tt < DUR:
        for q in ak[n % 4]: mz.add(note(hz(q), 4.4, "pad", .07, a=.5, r=1.2), tt)
        for j, q in enumerate((74, 77, 81, 77, 74, 72, 69, 72)):
            if (n * 8 + j) % 3 != 2: mz.add(note(hz(q if n % 4 < 2 else q - 2), .5, "piano", .07, a=.004, r=.4), tt + j * .5)
        tt += 4.; n += 1
    tik = sfx_tick(); q = 0.
    while q < DUR: mz.add(tik * .22, q); q += .5
    zar = np.ones(len(mz.buf), np.float32); r = int(.04 * SR)
    def sus(a, c, v):
        i, j = max(r, int(a * SR)), min(len(zar) - r, int(c * SR))
        if j > i: zar[i:j] = v; zar[i - r:i] = np.linspace(1, v, r); zar[j:j + r] = np.linspace(v, 1, r)
    fx = lambda s, a, v=1.: m.add(s, max(0, a), v * .42)
    for S in SL:
        b = S["bas"]; tp = S["s"]; W = lambda k: b + an(S, k); son = b + S["kel"][-1][2]
        if tp == "kanca": fx(sfx_whoosh(.5), b, .8); fx(gok(), W(S.get("vur", "biri")), 1.1); fx(sfx_thud(.5), W(S.get("vur", "biri")), 1.3)
        elif tp == "yer":
            fx(sfx_whoosh(.4), b, .5)
            if S.get("cal"): fx(sfx_whoosh(.5), W(S["cal"]) - .45, 1.); fx(sfx_thud(.4), W(S["cal"]), 1.2)
            else: [fx(sfx_pop(520 + 70 * j, .1), W(x[1]) if len(x) > 1 and x[1] else b + .1 + .16 * j, .6) for j, x in enumerate(S.get("nesne", []))]
        elif tp in ("ifade", "masum"): fx(sfx_whoosh(.35), b, .6); fx(sfx_pop(520, .12), b + .3, .7)
        elif tp in ("ipucu", "acikla"): [(fx(sfx_shutter(), z, .6), fx(sfx_pop(600, .1), z + .05, .6)) for j, x in enumerate(S.get("nesne", [])) for z in [W(x[1]) if len(x) > 1 and x[1] else b + .05 + .16 * j]]
        elif tp == "soru":
            fx(sfx_whoosh(.5), b, .6); fx(sfx_thud(), W("kim"), .9); sus(son + .05, b + S["sure"] - .05, .12)
            for j in range(S.get("say", 5)): fx(tik, son + .15 + j, 3.); fx(sfx_thud(.2), son + .15 + j, .7)
        elif tp == "suclu": z = W(S.get("vur", 0)); fx(gok(), z, 1.2); fx(sfx_thud(.6), z, 1.5); sus(z - .35, z, .1)
        elif tp == "kapanis": z = W(S.get("vur", 1)); fx(gok(), z, .7); fx(sfx_thud(.5), z + .15, 1.7); fx(sfx_ding(), W(S.get("vur2", "kaç")), .7)
        elif tp == "kart": fx(gok(), b, 1.); fx(sfx_thud(.5), b, 1.2)
    if SESSIZ: return
    m.buf[:len(mz.buf)] += mz.buf * zar * .42; m.save(yol + ".ham.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", yol + ".ham.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false", "-ar", "48000", "-ac", "2", yol], check=True)

def _parca(a):
    ciz, i, x, y, w, h, yol = a; import cv2; cv2.setNumThreads(1)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "22", "-preset", "veryfast", "-threads", "1", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-pix_fmt", "yuv420p", yol], stdin=subprocess.PIPE)
    for n in range(x, y): p.stdin.write(ciz(n / 30).tobytes())
    p.stdin.close(); assert p.wait() == 0; return yol
def render(ciz, SL, w, h, ses, cikti, klasor):
    from multiprocessing import get_context
    os.makedirs(klasor, exist_ok=True); isler = [(ciz, i, round(S["bas"] * 30), round((S["bas"] + S["sure"]) * 30), w, h, os.path.abspath(f"{klasor}/p{i:03d}.mp4")) for i, S in enumerate(SL)]
    global _w; _w = None
    for S in SL: S.pop("x", None)
    # "spawn" şart: ses modeli (torch) yüklüyken fork edilen süreçler kilitleniyordu (21 Ara 2026 denemesi)
    with get_context("spawn").Pool(os.cpu_count() or 2) as hv: yol = hv.map(_parca, isler, chunksize=1)
    open(f"{klasor}/l.txt", "w").writelines(f"file '{y}'\n" for y in yol)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{klasor}/l.txt"] + (["-i", ses, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k"] if os.path.exists(ses) and not SESSIZ else []) + ["-c:v", "copy", "-movflags", "+faststart", cikti], check=True)
