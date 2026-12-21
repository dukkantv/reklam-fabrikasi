# İngilizce tester çağrı videosu: satırları Levent'in ücretsiz klon sesiyle İngilizce okur, kelime zamanlarını çıkarır.
# cfg_weight düşük = referans kaydın Türkçe aksanı daha az taşınır.
import json, subprocess
import torch, torchaudio as ta
import ucretsiz_ses as u
K = "sesler/tester_en"
metin = json.load(open(f"{K}/metin.json", encoding="utf-8"))
m = u.model(); ref, _ = u.referans("samimi")
CFG = [0.0, 0.0, 0.3, 0.3]
for i, s in enumerate(metin):
    for t, c in enumerate(CFG):
        torch.manual_seed(100 + t)
        parca = []
        for q in u.cumleler(s):
            parca += [m.generate(q, language_id="en", audio_prompt_path=ref, exaggeration=.55, cfg_weight=c, temperature=.7), torch.zeros(1, int(m.sr * .2))]
        w = f"/tmp/e_{i}_{t}.wav"; ta.save(w, torch.cat(parca[:-1], 1), m.sr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-c:a", "flac", f"{K}/s{i}_{t}.flac"], check=True)
from faster_whisper import WhisperModel
wm = WhisperModel("medium", device="cpu", compute_type="int8")
out = {}
for i in range(len(metin)):
    for t in range(len(CFG)):
        s, _ = wm.transcribe(f"/tmp/e_{i}_{t}.wav", language="en", word_timestamps=True)
        out[f"{i}_{t}"] = [[x.word.strip(), round(x.start, 2), round(x.end, 2), round(x.probability, 2)] for g in s for x in g.words]
json.dump(out, open(f"{K}/zaman.json", "w", encoding="utf-8"), ensure_ascii=False)
