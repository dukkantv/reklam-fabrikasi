# -*- coding: utf-8 -*-
"""Cümle bittikten sonra gelen soluk/uğultu kuyruğunu atar, cümle içindeki uzun duraklamayı kısaltır (28 Ara 2026).
Klon ses kısa cümlelerde ("Hoş geldin Can!") yazı bitince susmayıp 1-2 sn boşluk ve soluk ekliyordu. Kelime sonuna dokunmaz: kesim yalnız gerçek sessizlikte yapılır.
  python canli/uzman/kirp.py <uzman_ses yolu (uzantısız)>      → paketi yerinde temizler, değişenleri listeler"""
import json, os, re, subprocess, sys
import numpy as np
def harf(m): return max(5, len(re.sub(r"[^a-zçğıöşüâîû]", "", m.replace("I", "ı").replace("İ", "i").lower())))
def bolum(x, sr):
    """→ (parçalar [(bas, son)] örnek olarak, konuşma düzeyi dB, kare dB'leri)"""
    f = sr // 100; n = len(x) // f; d = 20 * np.log10(np.sqrt((x[:n * f].reshape(n, f) ** 2).mean(1)) + 1e-7); L = np.percentile(d[d > d.max() - 30], 75); v = np.where(d > max(L - 25, -50))[0]
    if not len(v): return [], L, d
    P = [[p[0], p[-1] + 1] for p in np.split(v, np.where(np.diff(v) > 14)[0] + 1)]      # 0,14 sn'den kısa sessizlik kelime içidir (p, t, k)
    P = [p for p in P if p[1] - p[0] >= 5 or d[p[0]:p[1]].max() > L - 10]; return P, L, d
def temizle(x, metin, sr=48000, en_dur=.42):
    """→ (temiz ses, neler yapıldı)"""
    P, L, d = bolum(x, sr); f = sr // 100
    if not P: return x, {}
    h = harf(metin); top = 0; kes = len(P); not_ = {}
    for i, (a, b) in enumerate(P):
        top += b - a
        if i + 1 < len(P):
            bos = P[i + 1][0] - b; kal = P[i + 1:]; ek = sum(q[1] - q[0] for q in kal); zayif = max(d[q[0]:q[1]].max() for q in kal) < L - 7
            # yazı buraya kadar söylenmiş (harf başına yeter süre) ve ardından belirgin boşluk varsa gerisi soluk/uğultudur
            q = P[i + 1]; tek = q[1] - q[0] < 24 and (i + 2 >= len(P) or P[i + 2][0] - q[1] >= 25)      # iki yanı boş, kısa, tek ses: kelime değil
            if top / 100 >= .058 * h and (bos >= 55 or bos >= 22 and (zayif or ek < 18 or tek)): kes = i + 1; break
    if kes < len(P): not_["kuyruk"] = round((P[-1][1] - P[kes - 1][1]) / 100, 2)
    P = P[:kes]; Y = []; son = len(d)
    for i, (a, b) in enumerate(P):
        a0 = max(0, a - (6 if i == 0 else 0)); e = b
        while e < min(son, b + 16) and d[e] > L - 42 and (e + 1 >= son or d[e] >= d[min(son - 1, e + 1)] - 6): e += 1      # sönen kelime sonu
        if i + 1 < len(P):
            bos = P[i + 1][0] - b; e = b
            if bos > en_dur * 100: not_["dur"] = round(max(not_.get("dur", 0), bos / 100), 2); Y += [x[a0 * f:(b + 20) * f] * np.r_[np.ones((b + 20 - a0) * f - 8 * f), np.linspace(1, .2, 8 * f)], x[(P[i + 1][0] - 16) * f:P[i + 1][0] * f] * np.linspace(.2, 1, 16 * f)]
            else: Y.append(x[a0 * f:P[i + 1][0] * f])
        else: e = min(son, max(e, b + 8)); Y.append(x[a0 * f:e * f])
    y = np.concatenate(Y).astype(np.float32); k = int(.006 * sr); y[:k] *= np.linspace(0, 1, k); k = min(len(y), int(.05 * sr)); y[-k:] *= np.linspace(1, 0, k) ** 1.4; return y, not_
def coz(b, sr=48000): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1", "-ar", str(sr), "pipe:1"], input=b, stdout=subprocess.PIPE).stdout, np.float32)
def yap(x, sr=48000, bit="40k"): return subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "pipe:0", "-c:a", "libopus", "-b:a", bit, "-application", "audio", "-f", "ogg", "pipe:1"], input=x.astype("<f4").tobytes(), stdout=subprocess.PIPE).stdout
def paket(H, R):
    import concurrent.futures as cf; J = json.load(open(H + ".json")); B = open(H + ".bin", "rb").read()
    def bir(k):
        a, n = J[k]; b = B[a:a + n]
        if k not in R or R[k].get("kirp"): return k, b, None, 0, 0
        x = coz(b); y, q = temizle(x, R[k]["metin"]); return (k, yap(y), q, len(x) / 48000, len(y) / 48000) if q or len(y) < len(x) - 4800 else (k, b, None, len(x) / 48000, len(x) / 48000)
    with cf.ThreadPoolExecutor(os.cpu_count()) as h: S = list(h.map(bir, sorted(J)))
    E, y = {}, 0
    with open(H + ".bin", "wb") as f:
        for k, b, q, a, c in S:
            E[k] = [y, len(b)]; f.write(b); y += len(b)
            if k in R: R[k]["kirp"] = 1; R[k]["sure"] = round(c or R[k]["sure"], 2); q and R[k].update({"kirpilan": q})
    json.dump(E, open(H + ".json", "w"), separators=(",", ":")); return S
if __name__ == "__main__":
    KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); H = sys.argv[1] if len(sys.argv) > 1 else f"{KOK}/canli/sunucu/uzman_ses"; r = f"{KOK}/canli/uzman/ses_rapor.json"; R = json.load(open(r, encoding="utf-8")); S = paket(H, R); D = [s for s in S if s[2] is not None]; json.dump(R, open(r, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(len(S), "söz,", len(D), "değişti; toplam", round(sum(s[3] for s in S) / 60, 1), "→", round(sum(s[4] for s in S) / 60, 1), "dk,", round(os.path.getsize(H + ".bin") / 1e6, 1), "MB")
