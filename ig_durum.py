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
