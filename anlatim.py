# -*- coding: utf-8 -*-
"""Anlatım yönetmeni (30 Ara 2026, Levent: "tarihi, hikâyeyi en iyi anlatanlar nasıl yapıyorsa klon sesimi öğretmen edasıyla eğit").
Başkasının sesi kopyalanmaz; yalnız anlatım tekniği alınır. Ölçülen Türkçe tarih/hikâye anlatıcıları (docs: rapor/anlatim_olcum.json):
kalınlık ~104–122 Hz (bizimki ~133), ses iniş çıkışı 13–16 yarım ses (bizimki ~9–11), duraklama ortalama 0,4–0,5 sn, en uzunu ~1 sn.
Tek ses, tek kayıt korunur; cümleye göre yalnız duygu, hız ve susma payı biraz oynar (Levent 26 Kas'ta kayıt değiştiren çok tonlu anlatımı beğenmemişti).
ANLATIM_YONETMEN=0 → eski düz okuma."""
import os, re, subprocess
import numpy as np
from turkce_sozluk import kucuk

# tarz → (perde: yarım ses, sıcaklık: dB). Listede olmayan tarza (spiker, neşeli, sohbet_*) dokunulmaz.
RENK = {"belgesel": (-1.5, 1.5), "hikaye": (-1.0, 1.5), "gizemli": (-1.0, 1.5), "dedektif": (-1.0, 1.5), "drama": (-0.7, 1.0)}
DONUS = ("ama ", "fakat ", "ancak ", "oysa ", "meğer ", "işte ", "ne var ki ", "derken ", "ta ki ", "asıl ", "gerçek ")
SAYI = re.compile(r"\b(yüz|bin|milyon|milyar|yüzde|yılında|yüzyıl)")


def yon(c, ilk=False):
    """cümle → (duygu farkı, hız, sonraki susma sn)"""
    t = kucuk(c.strip()); n = len(t)
    if t.endswith("?"): y = (.12, .97, .60)                    # soru: merak uyandırır, cevaptan önce bekler
    elif t.endswith("!"): y = (.15, 1.02, .40)
    elif t.startswith(DONUS): y = (.12, .97, .50)              # dönüş noktası
    elif n < 45: y = (.05, .95, .50)                           # kısa vurucu cümle: ağır söylenir, ardından susulur
    elif SAYI.search(t): y = (.0, .96, .42)                    # tarih/rakam: öğretmen gibi ağır ve net
    else: y = (.03, 1.0, .35)
    return (y[0] + .06, y[1], y[2]) if ilk else y


def parcala(metin, sinir=170):
    """→ [(metin, duygu farkı, hız, susma)]; çok kısa cümle tek başına okutulmaz (model orada şaşırıyor)"""
    L = [c for c in re.split(r"(?<=[.!?…])\s+", metin.strip()) if c]; P = []
    for i, c in enumerate(L):
        d, h, s = yon(c, i == 0)
        if P and (len(P[-1][0]) < 32 or len(c) < 22) and len(P[-1][0]) + len(c) < sinir:
            o = P[-1]; P[-1] = [o[0] + " " + c, max(o[1], d), round((o[2] + h) / 2, 3), s]
        else: P.append([c, d, h, s])
    return P


def renklendir(x, sr, hiz=1.0, perde=0.0, sicak=0.0):
    """hız + perde (ses rengi korunur) + hafif sıcaklık"""
    f = []
    if abs(hiz - 1) > .004 or abs(perde) > .05: f.append(f"rubberband=tempo={hiz:.4f}:pitch={2 ** (perde / 12):.5f}:formant=preserved:pitchq=quality:transients=smooth")
    if sicak: f += [f"equalizer=f=170:t=q:w=0.9:g={sicak}", "equalizer=f=3800:t=q:w=1.2:g=-1"]
    if not f: return x
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", ",".join(f), "-f", "f32le", "-ar", str(sr), "-"], input=np.asarray(x, "<f4").tobytes(), capture_output=True)
    y = np.frombuffer(r.stdout, "<f4")
    if r.returncode or len(y) < len(x) * .5:
        print("anlatım: renk uygulanamadı, ses olduğu gibi kaldı:", r.stderr.decode()[-150:], flush=True); return x
    return y.copy()


def birlestir(L, sr):
    """[(dalga, susma)] → tek dalga: parçaların düzeyi yaklaştırılır, uçları yumuşar"""
    rms = [float(np.sqrt((x[np.abs(x) > .01] ** 2).mean())) if (np.abs(x) > .01).any() else .05 for x, _ in L]; h = float(np.median(rms)); Y = []
    for (x, s), r in zip(L, rms):
        x = x * np.clip(h / r, .75, 1.33); f = sr // 100; n = len(x) // f
        E = np.sqrt((x[:n * f].reshape(n, f) ** 2).mean(1)) if n else np.zeros(1); v = np.where(E > max(.003, np.percentile(E, 95) * .02))[0]
        if len(v): x = x[max(0, v[0] - 5) * f:min(len(x), (v[-1] + 14) * f)].copy()      # modelin kendi sessiz kuyruğu susma payına eklenmesin
        k = min(len(x) // 2, int(.05 * sr)); x[:k // 4] *= np.linspace(0, 1, k // 4); x[len(x) - k:] *= np.linspace(1, 0, k) ** 1.4
        Y += [x, np.zeros(int(s * sr), np.float32)]
    y = np.concatenate(Y[:-1]).astype(np.float32); t = np.abs(y).max(); y = y * (.95 / t) if t > .95 else y
    return y + oda(len(y), sr) if ODA else y


ODA = True


def oda(n, sr, db=-66):
    """çok hafif, kesintisiz oda sesi: cümle araları dijital boşluk gibi durmaz, geçişler yumuşar (ölçüm: doğallık puanı bundan düşüyordu)"""
    g = np.random.default_rng(7).standard_normal(n + 64); c = np.convolve(g, np.hanning(9) / np.hanning(9).sum(), "same")[:n]; return (c / c.std() * 10 ** (db / 20)).astype(np.float32)


def acik(tarz): return tarz in RENK and os.environ.get("ANLATIM_YONETMEN", "1") != "0"
