# Levent'in isteğiyle (16 Ara 2026): mevcut videoların kapaklarını konuyu anlatan yeni kapakla değiştirir (tek sefer).
import json, os, sys
sys.path.insert(0, os.getcwd())
import kasa, kapak_seo, yt_kuyruk as q
kapak_seo._paketler()
import kapak_ciz
d = json.loads(kasa.coz_bayt(open("dal/kapak_yenile/plan.enc", "rb").read()))
n = 0
for a, (plan, uzun) in d.items():
    yol = next((p for p in (f"kuyruk/{a}.json", f"kuyruk/arsiv/{a}.json") if os.path.exists(p)), None)
    if not yol:
        print("kayit yok", a); continue
    k = json.load(open(yol, encoding="utf-8"))
    if not k.get("video_id") or not k.get("kapak"):
        print("atlandi", a, k.get("durum")); continue
    if k.get("kapak_plan") == plan:
        continue
    y = "/tmp/" + k["kapak"]
    kapak_ciz.ciz(k["kanal"], plan, y, dikey=not uzun)
    q.gh("release", "upload", "kuyruk", y, "--clobber")
    for x in ("kapak_tamam", "kapak_vazgec", "kapak_deneme", "kapak_yetki_yok"):
        k.pop(x, None)
    k.update(kapak_plan=plan, kapak_sessiz=True)
    json.dump(k, open(yol, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n += 1
print("yenilenen", n)
