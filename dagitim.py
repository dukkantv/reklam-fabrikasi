"""Dağıtım denetimi (26 Ara 2026): bir kanalın videoları birden izlenmez olduysa nedenini gösterir.

Her kanal için son 21 günün izlenmesini kaynağına göre (Shorts akışı, arama, önerilen, kanal sayfası...) gün gün,
son 25 yüklemenin de YouTube'daki durumunu (reddedilme, yaş sınırı, ülke engeli, çocuk içeriği) yazar -> rapor/dagitim.json.
Kullanım: Actions -> Kanal Ayar -> komut=dagitim. YouTube'un günlük tablosu 2-3 gün geriden gelir; güncel sayaç "izl" alanındadır.
"""
import datetime
import json
import os

from yt_ortak import KOK, analiz, erisim_anahtari, kanallar, yt

BUGUN = datetime.date.today()
BAS = str(BUGUN - datetime.timedelta(days=21))


def kanal(k):
    tok = erisim_anahtari(k)
    c = yt(tok, "channels", part="contentDetails,status,statistics,brandingSettings", mine="true")["items"][0]
    son = {"kanal_durumu": c["status"], "abone": c["statistics"].get("subscriberCount"),
           "ayar": {a: c["brandingSettings"]["channel"].get(a) for a in ("country", "defaultLanguage", "keywords")}}
    r = analiz(tok, BAS, str(BUGUN), "views,engagedViews,estimatedMinutesWatched", dimensions="day,insightTrafficSourceType")
    son["kaynak"] = r.get("rows", [])
    up = c["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [i["contentDetails"]["videoId"] for i in yt(tok, "playlistItems", part="contentDetails", maxResults=25, playlistId=up)["items"]]
    son["videolar"] = []
    for v in yt(tok, "videos", part="snippet,status,statistics,contentDetails", id=",".join(ids))["items"]:
        s, d = v["status"], v["contentDetails"]
        son["videolar"].append({
            "id": v["id"], "baslik": v["snippet"]["title"][:70], "zaman": s.get("publishAt") or v["snippet"]["publishedAt"],
            "gizlilik": s["privacyStatus"], "yukleme": s.get("uploadStatus"), "ret": s.get("rejectionReason") or s.get("failureReason"),
            "yapay": s.get("containsSyntheticMedia"), "cocuk": s.get("madeForKids"), "yas": d.get("contentRating"),
            "ulke_engeli": d.get("regionRestriction"), "telifli": d.get("licensedContent"), "sure": d["duration"],
            "dil": v["snippet"].get("defaultAudioLanguage"), "kategori": v["snippet"].get("categoryId"),
            "etiket": len(v["snippet"].get("tags", [])), "izl": int(v.get("statistics", {}).get("viewCount", 0))})
    return son


if __name__ == "__main__":
    S = {"tarih": datetime.datetime.utcnow().isoformat(timespec="minutes") + "Z", "kanallar": {}}
    for k in [x for x in kanallar() if not x.startswith("ig_")]:   # ig_* Instagram izinleridir
        try:
            S["kanallar"][k] = kanal(k)
            print(k, "tamam")
        except Exception as e:
            S["kanallar"][k] = {"hata": str(e)[:300]}
            print(k, "HATA", str(e)[:200])
    json.dump(S, open(os.path.join(KOK, "rapor", "dagitim.json"), "w", encoding="utf-8"), ensure_ascii=False)
