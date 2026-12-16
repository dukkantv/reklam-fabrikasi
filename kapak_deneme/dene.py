import json, os, sys
sys.path.insert(0, os.getcwd())
import kapak_seo as S
o = {}
for a in json.load(open("kapak_deneme/liste.json")):
    p = next((x for x in (f"kuyruk/{a}.json", f"kuyruk/arsiv/{a}.json") if os.path.exists(x)), None)
    k = json.load(open(p, encoding="utf-8"))
    _, _, kap, q = S.hazirla(k["kanal"], "", k["baslik"], k["aciklama"], "", kisa=not k.get("uzun"))
    o[a] = [k["baslik"], q["baslik"], q.get("plan"), bool(kap) and os.path.getsize(kap)]
    if q.get("plan"): k["kapak_plan"] = q["plan"]; json.dump(k, open(p, "w", encoding="utf-8"), ensure_ascii=False)
print("SONUC " + json.dumps(o, ensure_ascii=False))
