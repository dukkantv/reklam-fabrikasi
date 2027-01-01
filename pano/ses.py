"""Pano film denemesi: senaryo satırlarını Levent'in ücretsiz klonuyla okur, kelime zamanlarını çıkarır."""
import json, os, sys
sys.path.insert(0, os.getcwd())
import ucretsiz_ses as u
S = json.load(open("pano/senaryo.json", encoding="utf-8")); os.makedirs("/tmp/pano", exist_ok=True); Z = {}
satirlar = [l for t in S["takes"] for l in t["lines"]]
for l in satirlar:
    u.oku("belgesel", l["spoken"], f"/tmp/pano/seg{l['id']:02d}.wav"); print("okundu", l["id"], flush=True)
print("SORUN:", u.SORUN)
from faster_whisper import WhisperModel
m = u._kulak if u._kulak else WhisperModel("medium", device="cpu", compute_type="int8")
for l in satirlar:
    g, _ = m.transcribe(f"/tmp/pano/seg{l['id']:02d}.wav", language="tr", word_timestamps=True, condition_on_previous_text=False, initial_prompt=l["spoken"])
    Z[l["id"]] = [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in g for w in s.words]
    print(l["id"], " ".join(w[0] for w in Z[l["id"]]))
json.dump({"kelimeler": Z, "sorun": u.SORUN}, open("/tmp/pano/kelimeler.json", "w", encoding="utf-8"), ensure_ascii=False)
