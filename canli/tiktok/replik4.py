# -*- coding: utf-8 -*-
"""Şehir Savaşı artık iki takım: KIRMIZI ve YEŞİL (28 Ara 2026, Levent).  python replik4.py <yayındaki replik.json>
Eski dört takımın sözlerinden iki yeni takımın sözlerini türetir, replik.json'u yerinde günceller, yeni sözleri ../uzman/sehir2.json'a yazar."""
import json, os, sys
R = json.load(open(sys.argv[1], encoding="utf-8")); T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../uzman/tum_sozler.json"), encoding="utf-8")); Y = {}
assert len(next(iter(R["t"].values()))) == 4, "zaten iki takım"
for g, L in R["t"].items():
    yeni = [[], []]
    for i, k in enumerate(L[0]):
        for t, (B, b) in enumerate((("Kırmızı", "kırmızı"), ("Yeşil", "yeşil"))):
            m = R["m"][k].replace("Sarı kırmızı", B).replace("sarı kırmızı", b); n = f"{g}{i}_{'ky'[t]}"; Y[n] = [T.get(k, ["cosku"])[0], m]; yeni[t].append(n)
    for q in L:
        for k in q: R["m"].pop(k)
    R["t"][g] = yeni
R["m"].update({k: v[1] for k, v in Y.items()}); json.dump(R, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
json.dump(Y, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../uzman/sehir2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0); print(len(Y), *[v[1] for v in Y.values()][:40], sep="\n")
