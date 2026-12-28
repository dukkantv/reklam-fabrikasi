# -*- coding: utf-8 -*-
"""Eldeki ses2 paketine yalnız eksik sözleri ekler, artık kullanılmayanları çıkarır.  python sesekle.py <uzman_ses yolu (uzantısız)> <sayfa klasörü>"""
import json, subprocess, sys
U, C = sys.argv[1:3]; oku = lambda y: (json.load(open(y + ".json")), open(y + ".bin", "rb").read())
(J, B), (E, EB) = oku(U), oku(C + "/ses2"); M = json.load(open(C + "/replik.json", encoding="utf-8")); K = set(M["m"]) | {k for k in E if k[:2] in ("hs", "du") and k[2:].isdigit()}; V = {k: EB[a:a + n] for k, (a, n) in E.items() if k in K}; yeni = [k for k in K if k not in V and k in J]
for k in yeni: V[k] = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-ac", "1", "-ar", "48000", "-c:a", "libopus", "-b:a", "24k", "-map_metadata", "-1", "-f", "ogg", "pipe:1"], input=B[J[k][0]:sum(J[k])], stdout=subprocess.PIPE, check=True).stdout
D, y = {}, 0
with open(C + "/ses2.bin", "wb") as f:
    for k in sorted(V): D[k] = [y, len(V[k])]; f.write(V[k]); y += len(V[k])
json.dump(D, open(C + "/ses2.json", "w"), separators=(",", ":")); print("eklenen", len(yeni), "· çıkan", len(set(E) - K), "· toplam", len(D), "· sessiz", [k for k in M["m"] if k not in D])
