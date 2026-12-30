# -*- coding: utf-8 -*-
"""Anlatım yönetmeni (30 Ara 2026, Levent: "tarihi, hikâyeyi en iyi anlatanlar nasıl yapıyorsa klon sesimi öğretmen edasıyla eğit").
Başkasının sesi kopyalanmaz; yalnız anlatım tekniği alınır: soru sorup beklemek, vurucu cümleden sonra susmak, tarih/rakamı sindirtmek.
Ses tek, kayıt tek kalır (Levent 26 Kas'ta kayıt değiştiren çok tonlu anlatımı beğenmemişti).

ÖLÇÜM (12 düzen, 72 okuma; doğallık 1–5): düz okuma 4,43 · yalnız susma payı 4,37 (6 okumanın 5'i 4,43+) (Levent beğenmedi).
Zarar verenler, YENİDEN EKLEME: hız değiştirme + tonlama süzgeci 3,43 · sesi sonradan kalınlaştırma 3,94 ve benzerlik %92 → %87 · aralara oda sesi 4,30 ·
duygu ayarını artırmak ses iniş çıkışını açmıyor. İniş çıkışı ve kalınlığı asıl belirleyen Levent'in KAYDI: gizemli kayıtla iniş çıkış 8,7 → 10.
İyi tarih anlatıcıları: 104–122 Hz, iniş çıkış 13–16 yarım ses, duraklama ortalama 0,4–0,5 sn, en uzunu ~1 sn (rapor/anlatim_olcum.json).
LEVENT'İN KARARI (30 Ara 2026): üç örneği dinledi (düz · susma paylı · gizemli kayıtla), "ilk ses daha güzel" dedi. Bu yüzden KAPALI; kullanılan
anlatım düz okumadır. Ona sormadan yeniden açma. Denemek için ANLATIM_YONETMEN=1."""
import os, re
import numpy as np
from turkce_sozluk import kucuk

TARZLAR = {"belgesel", "hikaye", "gizemli", "dedektif", "drama"}      # spiker, neşeli, sohbet_* kendi temposunda kalır
DONUS = ("ama ", "fakat ", "ancak ", "oysa ", "meğer ", "işte ", "ne var ki ", "derken ", "ta ki ", "asıl ", "gerçek ")
SAYI = re.compile(r"\b(yüz|bin|milyon|milyar|yüzde|yılında|yüzyıl)")


def sus(c):
    """cümleden sonra kaç saniye susulur"""
    t = kucuk(c.strip())
    if t.endswith("?"): return .60                 # soru: cevaptan önce bekler
    if t.startswith(DONUS): return .50             # dönüş noktası
    if len(t) < 45: return .50                     # kısa vurucu cümle
    if SAYI.search(t): return .42                  # tarih/rakam: dinleyen sindirsin
    return .40 if t.endswith("!") else .35


def parcala(metin, sinir=170):
    """→ [(metin, susma)]; çok kısa cümle tek başına okutulmaz (model orada şaşırıyor)"""
    P = []
    for c in [c for c in re.split(r"(?<=[.!?…])\s+", metin.strip()) if c]:
        if P and (len(P[-1][0]) < 32 or len(c) < 22) and len(P[-1][0]) + len(c) < sinir: P[-1] = (P[-1][0] + " " + c, sus(c))
        else: P.append((c, sus(c)))
    return P


def birlestir(L, sr):
    """[(dalga, susma)] → tek dalga: parçaların ses düzeyi yaklaştırılır, uçları yumuşar, modelin kendi sessiz kuyruğu susma payına eklenmez"""
    rms = [float(np.sqrt((x[np.abs(x) > .01] ** 2).mean())) if (np.abs(x) > .01).any() else .05 for x, _ in L]; h = float(np.median(rms)); Y = []; f = sr // 100
    for (x, s), r in zip(L, rms):
        x = x * np.clip(h / r, .75, 1.33); n = len(x) // f; E = np.sqrt((x[:n * f].reshape(n, f) ** 2).mean(1)) if n else np.zeros(1); v = np.where(E > max(.003, np.percentile(E, 95) * .02))[0]
        if len(v): x = x[max(0, v[0] - 5) * f:min(len(x), (v[-1] + 14) * f)].copy()
        k = min(len(x) // 2, int(.05 * sr)); x[:k // 4] *= np.linspace(0, 1, k // 4); x[len(x) - k:] *= np.linspace(1, 0, k) ** 1.4; Y += [x, np.zeros(int(s * sr), np.float32)]
    y = np.concatenate(Y[:-1]).astype(np.float32); t = np.abs(y).max(); return y * (.95 / t) if t > .95 else y


def acik(tarz): return tarz in TARZLAR and os.environ.get("ANLATIM_YONETMEN", "0") == "1"
