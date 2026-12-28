# -*- coding: utf-8 -*-
"""Ses koşularından inen parçaları tek pakete koyar: canli/sunucu/uzman_ses.bin + uzman_ses.json {anahtar: [yer, boy]} (28 Ara 2026)
  python canli/uzman/birlestir.py <klasör> [<klasör2> ...]     sonraki koşu, aynı sözde daha iyiyse öncekinin yerine geçer"""
import glob, json, os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); H = f"{KOK}/canli/sunucu/uzman_ses"; not_ = lambda b: b.get("puan", 0) - .12 * len(b.get("kayip") or [])
V, B = {}, {}
if os.path.exists(H + ".json"):                              # eldeki paket (varsa) temel alınır
    d = open(H + ".bin", "rb").read(); V = {k: d[y:y + n] for k, (y, n) in json.load(open(H + ".json")).items()}; B = json.load(open(f"{KOK}/canli/uzman/ses_rapor.json", encoding="utf-8")) if os.path.exists(f"{KOK}/canli/uzman/ses_rapor.json") else {}
for kl in sys.argv[1:]:
    r = {}; yeni = 0
    for y in glob.glob(f"{kl}/**/rapor-*.json", recursive=True): r.update(json.load(open(y, encoding="utf-8")))
    for y in glob.glob(f"{kl}/**/*.ogg", recursive=True):
        k = os.path.basename(y)[:-4]; b = r.get(k)
        if b and (k not in B or b.get("metin") != B[k].get("metin") and not_(b) >= .8 or b.get("yine") and not_(b) >= .93 or not_(b) > not_(B[k])): V[k] = open(y, "rb").read(); B[k] = b; yeni += 1
    print(kl, "→", len(r), "söz,", yeni, "tanesi alındı")
for kl in sys.argv[1:]:                                      # yeniden dinleme sonuçları (ses.py denetle)
    for y in glob.glob(f"{kl}/**/denetim-*.json", recursive=True):
        for k, b in json.load(open(y, encoding="utf-8")).items(): k in B and B[k].update(b)
T = json.load(open(f"{KOK}/canli/uzman/tum_sozler.json", encoding="utf-8")); E, yer = {}, 0
with open(H + ".bin", "wb") as f:
    for k in sorted(V): E[k] = [yer, len(V[k])]; f.write(V[k]); yer += len(V[k])
json.dump(E, open(H + ".json", "w"), separators=(",", ":"))
import kirp; kirp.paket(H, B); E = json.load(open(H + ".json")); yer = os.path.getsize(H + ".bin")      # yeni gelenlerin soluk kuyruğu atılır
json.dump(B, open(f"{KOK}/canli/uzman/ses_rapor.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
Z = sorted((k for k in B if B[k]["puan"] < .93 or B[k].get("kayip") or B[k]["sure"] / kirp.harf(B[k]["metin"]) > .13), key=lambda k: not_(B[k])); print(f"paket {len(E)} söz, {yer / 1e6:.1f} MB · eksik {[k for k in T if k not in E][:40]} · tam {sum(1 for k in B if B[k]['puan'] >= .97 and not B[k].get('kayip'))} · zayıf {len(Z)}")
for k in Z: print(f"  {k} %{B[k]['puan'] * 100:.0f} {B[k].get('kayip') or ''} | {B[k]['metin']} | duyulan: {B[k].get('duyulan', '')}")
json.dump({k: T[k] for k in Z + [k for k in T if k not in E] if k in T}, open(f"{KOK}/canli/uzman/yeniden.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
