# -*- coding: utf-8 -*-
"""ortak ses paketinden (canli/sunucu/uzman_ses) TikTok sayfasının gerektirdiklerini seçer, telefon için küçültür → ses2.bin + ses2.json
  python sespaket.py <uzman_ses yolu (uzantısız)> <replik.json> <çıktı klasörü> [eski ses2 yolu (uzantısız)]"""
import concurrent.futures as cf, json, os, subprocess, sys
U, R, C = sys.argv[1:4]; J = json.load(open(U + ".json")); B = open(U + ".bin", "rb").read(); M = json.load(open(R, encoding="utf-8")); E = json.load(open(sys.argv[4] + ".json")) if len(sys.argv) > 4 else {}; EB = open(sys.argv[4] + ".bin", "rb").read() if E else b""
K = sorted(set(M["m"]) | set(E) | {f"{t}{i}" for i in range(len(M["ad"])) for t in ("hs", "du")}); yok = [k for k in K if k not in J]
def kucult(k):
    if k not in J: a, n = E[k]; return k, EB[a:a + n]                # yeni pakette yoksa eskisi kalır
    a, n = J[k]; return k, subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-ac", "1", "-ar", "48000", "-c:a", "libopus", "-b:a", "28k", "-application", "audio", "-map_metadata", "-1", "-f", "ogg", "pipe:1"], input=B[a:a + n], stdout=subprocess.PIPE, check=True).stdout
with cf.ThreadPoolExecutor(os.cpu_count()) as h: S = dict(h.map(kucult, [k for k in K if k in J or k in E]))
D, y = {}, 0
with open(f"{C}/ses2.bin", "wb") as f:
    for k in sorted(S): D[k] = [y, len(S[k])]; f.write(S[k]); y += len(S[k])
json.dump(D, open(f"{C}/ses2.json", "w"), separators=(",", ":")); print(len(D), "söz", round(y / 1e6, 1), "MB · yeni pakette olmayan", len(yok), yok[:12], "· hiç sesi olmayan", [k for k in K if k not in D][:12])
