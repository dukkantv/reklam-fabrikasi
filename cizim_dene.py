"""Çizim servislerini dener: her servis için 2 resim, süre ölçer. Çıktı: cikti/dene/*.jpg"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import belgesel as b
import cizim_servis as cs

os.makedirs("cikti/dene", exist_ok=True)
istemler = [("tarih", "Ottoman palace treasury room with a large pear-shaped diamond in a glass case, candle light"),
            ("dedektif", "a wet umbrella leaning against a door in a dim apartment hallway, rain outside")]
servisler = {"horde": cs.resim_horde, "yerel": cs.resim_yerel, "cf": b.resim_cf}
for ad in sys.argv[1:] or ["horde", "yerel"]:
    for i, (tur, nesne) in enumerate(istemler, 1):
        prompt = f"{nesne}, clearly visible as the main subject. {b.STILLER[tur]}. {b.ORTAK}"
        t0 = time.time()
        ok = servisler[ad](prompt, f"cikti/dene/{ad}_{i}.jpg", 1000 + i)
        print(f"SONUC {ad} {i} {'TAMAM' if ok else 'OLMADI'} {time.time() - t0:.0f} sn")
