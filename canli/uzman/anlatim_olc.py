# -*- coding: utf-8 -*-
"""Anlatım düzenlerini karşılaştırır: anlaşılma, doğallık, Levent'e benzerlik, kalınlık, iniş çıkış, duraklama.  python canli/uzman/anlatim_olc.py <düzen>"""
import json, os, subprocess, sys
import numpy as np, torch
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(os.path.dirname(BURA)); sys.path[:0] = [BURA, KOK]
ad = sys.argv[1]; os.environ["ANLATIM_YONETMEN"] = "0" if ad == "duz" else "1"
import ses as z, ucretsiz_ses as u, anlatim as an, librosa
M = {"tarih": ("belgesel", "Mayıs 1481. Dünyanın en korkulan hükümdarı, ordusunun başında sefere çıkıyor. Hedefini kimse bilmiyor. Vezirler bile sormaya cesaret edemiyor. Peki Fatih nereye gidiyordu? Üsküdar'dan yola çıkan ordu, Gebze yakınlarında durdu. Çünkü padişah hastaydı. Hekimler çadıra girip çıkıyor, ama kimse konuşmuyordu. Ve 3 Mayıs günü, kırk dokuz yaşında, sessizce öldü."),
     "hikaye": ("hikaye", "Yaşlı adam her sabah aynı banka oturur, yanına bir simit bırakırdı. Simidi hiç yemezdi. Bir gün küçük bir çocuk dayanamadı ve sordu. Amca, bu simit kimin? Adam uzun uzun denize baktı. Oğlumun, dedi. Ama oğlu yirmi yıl önce o denize açılmış, bir daha dönmemişti.")}
OZ = set(ad.split("+"))      # ör. ritim · ritim+hiz · ritim+kalin · ritim+gizem · duz+gizem · ritim+odasiz
if "duz" in OZ: os.environ["ANLATIM_YONETMEN"] = "0"
y0 = an.yon; an.yon = lambda c, ilk=False: (lambda d: (d[0] if "duygu" in OZ else 0, d[1] if "hiz" in OZ else 1.0, d[2]))(y0(c, ilk))
if "kalin" not in OZ: an.RENK = {k: (0, 1.5 if "sicak" in OZ else 0) for k in an.RENK}
if "odasiz" in OZ: an.ODA = False
if "gizem" in OZ: u.TARZLAR["belgesel"] = ("gizemli", .40, .5, .65); u.TARZLAR["hikaye"] = ("gizemli", .45, .5, .65)
from torchaudio.pipelines import SQUIM_SUBJECTIVE
Q = z.Kulak(); mos = SQUIM_SUBJECTIVE.get_model().eval(); os.makedirs("olc", exist_ok=True); w0 = librosa.load(u.referans("neseli")[0], sr=16000)[0]; rf = torch.from_numpy(librosa.load(u.referans("belgesel")[0], sr=16000)[0][:96000])[None]
m = u.model(); gomme = lambda w: torch.from_numpy(m.ve.embeds_from_wavs([w], sample_rate=16000)).mean(0); ben = [gomme(librosa.load(os.path.join(u.KLASOR, k + ".flac"), sr=16000)[0]) for k in ("belgesel", "gizemli", "neseli")]; R = []
for k, (tz, me) in M.items():
    for th in range(3):
        torch.manual_seed(50 + th); yol = f"olc/{ad}-{k}-{th}.wav"; u.oku(tz, me, yol); x = librosa.load(yol, sr=z.SR)[0]; g = librosa.load(yol, sr=16000)[0]; y = Q.duy(x); r, kay = Q.puan(me, y)
        P = [g[i:i + 96000] for i in range(0, len(g) - 48000, 96000)]
        with torch.inference_mode(): mo = [float(mos(torch.from_numpy(p)[None], rf)) for p in P]
        e = gomme(g); kim = np.mean([float(torch.nn.functional.cosine_similarity(e, b, 0)) for b in ben]); a = json.loads(subprocess.run(["node", os.path.join(BURA, "ses_analiz.js"), yol], capture_output=True, text=True).stdout.split(" ", 1)[1])
        R.append([r, len(kay), np.mean(mo), min(mo), kim] + [a[q] for q in ("perde", "yayilim", "susOrt", "susMax", "susPay", "hece")]); print(f"  {ad} {k}/{th} %{r * 100:.1f} {kay or ''} doğallık {np.mean(mo):.2f}/{min(mo):.2f} benzerlik {kim:.3f} {a} | {y}", flush=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", yol, "-c:a", "libopus", "-b:a", "64k", yol[:-3] + "ogg"], check=True)
A = np.array(R, float); s = A.mean(0); print(f"SONUC {ad:12s} anlaşılma %{s[0] * 100:.1f} kayıp {int(A[:, 1].sum())} doğallık {s[2]:.2f} en az {A[:, 3].min():.2f} benzerlik {s[4]:.3f} | kalınlık {s[5]:.0f} Hz iniş çıkış {s[6]:.1f} duraklama {s[7]:.2f} en uzun {s[8]:.2f} susma %{s[9]:.0f} hece {s[10]:.2f}", flush=True)
