# -*- coding: utf-8 -*-
"""Sunucunun bütün hazır sözleri → tum_sozler.json {anahtar: [ses tarzı, metin, yedek metin...]}. Önce yayında en çok gerekenler."""
import json, os, sys
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(os.path.dirname(BURA)); sys.path[:0] = [f"{KOK}/telefon", f"{KOK}/savas", BURA]
import ses_paketi as sp; from bilgi import guzel
S = {k: v for k, v in json.load(open(f"{BURA}/sozler.json", encoding="utf-8")).items()}
YED = {"c": "Bakalım {} ne durumda!", "t": "Dikkat, {} tehlikede!", "e": "{} elendi, geçmiş olsun!", "s": "Şampiyonumuz {} oldu!", "g": "{} güçlendi, ilerliyor!", "l": "Yeni lider {}!"}
UY = {p: guzel(ad) for p, ad in json.load(open(f"{KOK}/savas/veri/turkiye.json", encoding="utf-8"))["uye"]}
os.environ.pop("PAKET", None); D = {**sp.sozler(), **json.load(open(f"{KOK}/telefon/destek_replik.json", encoding="utf-8"))}
SICAK = {"hos", "bekle", "bilgi", "al0", "al1", "al2", "son", "acilis"}
for k, m in D.items():
    if k in S or (k[0] == "d" and k[1:].isdigit()): continue
    v = ["sicak" if k in SICAK or k.startswith("dd") else "cosku" if k[1:].isdigit() and k[0] in "gelstc" or k in ("final", "donus", "dondu", "hucum", "kalkan", "cark", "tebrik", "basla", "basla2", "son2", "son3") else "sunucu", m]
    if k[0] in YED and k[1:] in UY: v.append(YED[k[0]].format(UY[k[1:]]))
    S[k] = v
R = json.load(open(f"{KOK}/canli/sunucu/replik.json", encoding="utf-8"))
for i, a in enumerate(R["ad"]): S[f"hs{i}"] = ["sicak", f"Hoş geldin {a}!"]; S[f"du{i}"] = ["sicak", f"{a}, duydum seni!"]
for k, m in R["m"].items():
    if k not in S: S[k] = ["sicak", m]
json.dump(S, open(f"{BURA}/tum_sozler.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0); print(len(S), "söz;", {t: sum(v[0] == t for v in S.values()) for t in ("sicak", "cosku", "sunucu", "sakin")}, "harf", sum(len(v[1]) for v in S.values()))
