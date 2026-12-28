# -*- coding: utf-8 -*-
"""YouTube yayınının derslerini bütün canlı yayınların ortak defterine bağlar (28 Ara 2026).
  python canli/uzman/ortak_ders.py al     yayından önce: ortak dersler dersler.json'a yazılır
  python canli/uzman/ortak_ders.py ver    yayından sonra: yalnız bu yayının yeni ölçümleri gönderilir
Kişi adı ve mesaj metni gönderilmez. Servise ulaşılamazsa yayın kendi dersleriyle sürer."""
import hashlib, json, os, sys, urllib.request
B = os.path.dirname(os.path.abspath(__file__)); D, O, U = f"{B}/dersler.json", "/tmp/ders_once.json", "https://canli-beyin.dukkan-tvstudio.workers.dev"
oku = lambda y: json.load(open(y, encoding="utf-8")) if os.path.exists(y) else {}
def cagir(yol, veri=None):
    g = hashlib.sha256(("canli|" + os.environ.get("TELEGRAM_BOT_TOKEN", "")).encode()).hexdigest()[:48]
    return json.loads(urllib.request.urlopen(urllib.request.Request(U + yol, data=json.dumps(veri).encode() if veri else None, headers={"content-type": "application/json", "user-agent": "canli-yayin", "x-gizli": g}), timeout=15).read())
def al():
    d, o = oku(D), cagir("/ders")
    for a in ("tur", "soz"):
        for k, v in o.get(a, {}).items():
            if v.get("n", 0) >= 1: d.setdefault(a, {})[k] = v
    json.dump(d, open(D, "w", encoding="utf-8"), ensure_ascii=False); json.dump(d, open(O, "w", encoding="utf-8")); print("ortak dersler alındı:", {a: len(o.get(a, {})) for a in ("tur", "soz")})
def ver():
    d, o = oku(D), oku(O); g = {"oyun": "iller", "platform": "youtube"}
    if d.get("yayin") == o.get("yayin"): return print("yeni ders yok")
    for a in ("tur", "soz"):
        g[a] = {}
        for k, v in d.get(a, {}).items():
            e = o.get(a, {}).get(k, {"n": 0, "e": 0}); n = v["n"] - e["n"] * .9
            if v != e and n > .5: g[a][k] = [round(v["e"] * v["n"] - e["e"] * e["n"] * .9, 3), round(n)]
    y = d["yayin"][-1]; g["yayin"] = {"id": "yt" + y["t"], "dk": y["dk"], "ort": y["ort"], "tepe": y["tepe"], "mesaj": y["mesaj"]}; cagir("/ders", g); print("ortak deftere yazıldı:", len(g["tur"]), "tür,", len(g["soz"]), "söz")
if __name__ == "__main__":
    try: {"al": al, "ver": ver}[sys.argv[1]]()
    except Exception as e: print("ortak ders:", type(e).__name__, str(e)[:120])
