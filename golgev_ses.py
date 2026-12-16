# Gölge Dedektif (Kasa Kurgu) denemesi: satırları Levent'in ücretsiz klon sesiyle okur, iki tekrar üretir, kelime zamanlarını çıkarır.
import json, os, subprocess
import ucretsiz_ses as u
K = "sesler/golgev2"
metin = json.load(open(f"{K}/metin.json", encoding="utf-8"))
TT = [int(os.environ['TEKRAR'][0])]
BOL = int(os.environ['TEKRAR'][1])
SATIR = [i for i in range(len(metin)) if i % 3 == BOL]
for i, m in enumerate(metin):
    if i not in SATIR: continue
    for t in TT:
        w = f"/tmp/j_{i}_{t}.wav"
        u.oku("dedektif", m, w)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-c:a", "flac", f"{K}/s{i}_{t}.flac"], check=True)
from faster_whisper import WhisperModel
wm = WhisperModel("medium", device="cpu", compute_type="int8")
out = {}
for i in SATIR:
    for t in TT:
        s, _ = wm.transcribe(f"/tmp/j_{i}_{t}.wav", language="tr", word_timestamps=True)
        out[f"{i}_{t}"] = [[x.word.strip(), round(x.start, 2), round(x.end, 2), round(x.probability, 2)] for g in s for x in g.words]
json.dump(out, open(f"{K}/zaman_{os.environ['TEKRAR']}.json", "w", encoding="utf-8"), ensure_ascii=False)
