"""Instagram hesaplarının durumunu okur (hiçbir şey yayınlamaz/değiştirmez): profil, sınır, son paylaşımlar."""
import datetime as dt
from ig_ortak import API, ig_hesap
from yt_ortak import istek

for kanal in ["dukkantv", "dramabite", "kasakurgu", "gizlitarih", "ilturnuva"]:
    print("=" * 70, kanal)
    try:
        h = ig_hesap(kanal)
    except Exception as e:
        print("ANAHTAR HATA", e); continue
    tok, ig = h["token"], h["ig_id"]
    print("PROFIL", istek(f"{API}/{ig}?fields=username,name,biography,website,followers_count,follows_count,media_count&access_token={tok}")[2])
    print("SINIR", istek(f"{API}/{ig}/content_publishing_limit?fields=config,quota_usage&access_token={tok}")[2])
    print("SAYFA", istek(f"{API}/{h['sayfa_id']}?fields=name,about,description,username,followers_count,link&access_token={tok}")[2])
    kod, _, r = istek(f"{API}/{ig}/media?fields=timestamp,caption,media_product_type,permalink,like_count,comments_count&limit=12&access_token={tok}")
    for m in (r or {}).get("data", []):
        _, _, ins = istek(f"{API}/{m['id']}/insights?metric=views,reach&access_token={tok}")
        v = {x["name"]: x["values"][0]["value"] for x in (ins or {}).get("data", [])} if isinstance(ins, dict) else ins
        print("MEDYA", m["timestamp"], m.get("media_product_type"), v, m.get("permalink"), "|", (m.get("caption") or "").replace("\n", " / ")[:160])
    if kod != 200:
        print("MEDYA HATA", kod, r)

# İsteğe bağlı: uzun videonun fragmanını yapıp Instagram'a YAYINLAMADAN dener (kapsayıcı açılır, yayınlanmaz)
import os, sys, time, json
if len(sys.argv) > 1 and sys.argv[1]:
    import kasa, yt_kuyruk
    kayit = json.load(open(sys.argv[1]))
    kasa.gh("release", "download", "kuyruk", "-p", kayit["dosya"], "-D", "/tmp", "--clobber")
    f = yt_kuyruk.meta_video(kayit, "/tmp/" + kayit["dosya"])
    print("FRAGMAN", f, os.path.getsize(f) // 1048576, "MB")
    print("ACIKLAMA", repr(yt_kuyruk.ig_aciklama(kayit)))
    h = ig_hesap(kayit["kanal"])
    url, ad = kasa.gecici_yukle(f)
    try:
        kod, _, kap = istek(f"{API}/{h['ig_id']}/media", veri={"media_type": "REELS", "video_url": url,
                                                               "caption": "test", "access_token": h["token"]})
        print("KAPSAYICI", kod, kap)
        for _ in range(30):
            time.sleep(10)
            d = istek(f"{API}/{kap['id']}?fields=status_code,status&access_token={h['token']}")[2]
            if d.get("status_code") in ("FINISHED", "ERROR", "EXPIRED"):
                break
        print("FRAGMAN SONUC (yayınlanmadı):", d)
    finally:
        kasa.gecici_sil(ad)
