"""Haftalık rakip verisi (30 Kas 2026, Levent: "her hafta rakiplerin ve YouTube'un en çok izlenen videolarına bak,
nasıl başarılı olduklarını öğren, eksiklerini gör, bizim kanallara uyarla").

Ne yapar (YouTube Data API, YT_API_KEY; haftada ~2.500 birim):
1) Her kanalımızın konusundaki aramalarda son 6 ayın en çok izlenen videoları (Türkiye, Türkçe).
2) Bu aramalarda öne çıkan rakip kanalları bulur; her birinin son 50 videosunu çeker.
3) "Sıra dışı başarı" puanı: videonun izlenmesi / o kanalın orta değer (medyan) izlenmesi.
   Büyük kanalın her videosu çok izlenir; asıl ders, bir kanalın KENDİ ortalamasının 3-10 katı izlenen videolarıdır
   (konu/başlık/kapak işe yaramış demektir).
Çıktı: rapor/rakip_veri.json (kasa ile şifreli saklanır). Analizi haftalık Claude görevi yapar.
"""
import datetime as dt
import json
import os
import re
import statistics
import urllib.parse
import urllib.request

KOK = os.path.dirname(os.path.abspath(__file__))
CIKTI = os.path.join(KOK, os.environ.get("RAKIP_CIKTI", "rapor/rakip_veri.json"))
BOLGE = os.environ.get("RAKIP_BOLGE", "TR")      # global araştırma için ör. US
DIL = os.environ.get("RAKIP_DIL", "tr")          # global araştırma için ör. en
API = "https://www.googleapis.com/youtube/v3"
ANAHTAR = os.environ.get("YT_API_KEY", "").strip()

# Kanal → arama ifadeleri (insanların gerçekten yazdığı aramalar). Haftalık görev bu listeyi güncelleyebilir:
# rapor/rakip_aramalar.json varsa onu kullanır.
ARAMALAR = {
    "gizlitarih": ["osmanlı tarihi belgesel", "tarihin çözülemeyen gizemleri", "uyumadan önce tarih belgeseli",
                   "antik uygarlıklar gizemi", "osmanlı padişahlarının sırları"],
    "dramabite": ["ibretlik hikayeler", "duygusal hikaye", "gerçek hayat hikayesi pişmanlık",
                  "sesli hikaye dinle"],
    "dukkantv": ["youtube kanal büyütme", "youtube shorts izlenme artırma", "youtube para kazanma şartları",
                 "youtube algoritması nasıl çalışır"],
    "kasakurgu": ["katili bul bilmece", "dedektif bilmecesi", "polisiye zeka sorusu", "çözülemeyen gizemli olaylar"],
    "ilturnuva": ["ülkeler savaşı simülasyon", "harita savaşı", "marble race countries", "iller savaşı"],
}
AY = 6


def get(yol, **p):
    p["key"] = ANAHTAR
    url = f"{API}/{yol}?" + urllib.parse.urlencode(p)
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.loads(r.read())


def sure_sn(iso):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    g, s, d, n = (int(x or 0) for x in m.groups())
    return g * 86400 + s * 3600 + d * 60 + n


def videolar(idler):
    sonuc = {}
    idler = list(dict.fromkeys(idler))
    for i in range(0, len(idler), 50):
        for v in get("videos", part="snippet,statistics,contentDetails", id=",".join(idler[i:i + 50]),
                     maxResults=50).get("items", []):
            st, sn = v.get("statistics", {}), v["snippet"]
            yas = max(1, (dt.datetime.now(dt.timezone.utc)
                          - dt.datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))).days)
            izl = int(st.get("viewCount", 0))
            sonuc[v["id"]] = {
                "id": v["id"], "baslik": sn["title"], "kanal": sn["channelTitle"], "kanal_id": sn["channelId"],
                "yayin": sn["publishedAt"][:10], "sure_sn": sure_sn(v["contentDetails"].get("duration")),
                "izlenme": izl, "begeni": int(st.get("likeCount", 0)), "yorum": int(st.get("commentCount", 0)),
                "gunluk_izlenme": round(izl / yas), "etiketler": (sn.get("tags") or [])[:12],
                "aciklama_bas": (sn.get("description") or "")[:200],
                "kapak": (sn.get("thumbnails", {}).get("high") or {}).get("url"),
            }
    return sonuc


def main():
    if not ANAHTAR:
        raise SystemExit("YT_API_KEY yok")
    aramalar = ARAMALAR
    ozel = os.path.join(KOK, os.environ.get("RAKIP_ARAMALAR", "rapor/rakip_aramalar.json"))
    if os.path.exists(ozel):
        aramalar = json.load(open(ozel, encoding="utf-8"))
    once = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=30 * AY)).strftime("%Y-%m-%dT00:00:00Z")
    veri = {"tarih": dt.date.today().isoformat(), "kanallar": {}}
    for kanal, sorgular in aramalar.items():
        bulunan, kanal_say = [], {}
        for q in sorgular:
            try:
                r = get("search", part="snippet", q=q, type="video", order="viewCount", regionCode=BOLGE,
                        relevanceLanguage=DIL, publishedAfter=once, maxResults=25)
            except Exception as e:
                print(f"arama hatası ({q}):", str(e)[:150])
                continue
            idler = [x["id"]["videoId"] for x in r.get("items", [])]
            for vid, v in videolar(idler).items():
                v["arama"] = q
                bulunan.append(v)
                kanal_say[v["kanal_id"]] = kanal_say.get(v["kanal_id"], 0) + v["izlenme"]
        # En çok izlenen 6 rakip kanal: son 50 videosu + sıra dışı başarı puanı
        rakipler = []
        for cid, _ in sorted(kanal_say.items(), key=lambda x: -x[1])[:6]:
            try:
                c = get("channels", part="snippet,statistics,contentDetails", id=cid)["items"][0]
                yukleme = c["contentDetails"]["relatedPlaylists"]["uploads"]
                pl = get("playlistItems", part="contentDetails", playlistId=yukleme, maxResults=50)
                son = list(videolar([x["contentDetails"]["videoId"] for x in pl.get("items", [])]).values())
                izl = [v["izlenme"] for v in son if v["izlenme"] > 0]
                medyan = statistics.median(izl) if izl else 0
                for v in son:
                    v["sira_disi"] = round(v["izlenme"] / medyan, 1) if medyan else 0
                rakipler.append({
                    "kanal": c["snippet"]["title"], "kanal_id": cid,
                    "abone": int(c["statistics"].get("subscriberCount", 0)),
                    "video_sayisi": int(c["statistics"].get("videoCount", 0)),
                    "medyan_izlenme": medyan,
                    "kisa_orani": round(sum(1 for v in son if v["sure_sn"] <= 180) / max(1, len(son)), 2),
                    "en_basarili": sorted(son, key=lambda v: -v["sira_disi"])[:8],
                    "en_zayif": sorted(son, key=lambda v: v["sira_disi"])[:3],
                })
            except Exception as e:
                print(f"kanal hatası ({cid}):", str(e)[:150])
        veri["kanallar"][kanal] = {
            "aramalar": sorgular,
            "en_cok_izlenen": sorted(bulunan, key=lambda v: -v["izlenme"])[:25],
            "en_hizli_buyuyen": sorted(bulunan, key=lambda v: -v["gunluk_izlenme"])[:15],
            "rakipler": rakipler,
        }
        print(f"{kanal}: {len(bulunan)} video, {len(rakipler)} rakip kanal")
    for ad in [a.strip() for a in os.environ.get("RAKIP_KANAL_ARA", "").split("|") if a.strip()]:
        try:   # isimle kanal bulma (ör. Levent'in diğer kanalları)
            r = get("search", part="snippet", q=ad, type="channel", maxResults=10)
            ids = ",".join(x["id"]["channelId"] for x in r.get("items", []))
            c = get("channels", part="snippet,statistics", id=ids) if ids else {"items": []}
            veri.setdefault("kanal_arama", {})[ad] = [
                {"id": x["id"], "ad": x["snippet"]["title"], "ozel_ad": x["snippet"].get("customUrl"),
                 "abone": x["statistics"].get("subscriberCount"), "video": x["statistics"].get("videoCount"),
                 "acilis": x["snippet"]["publishedAt"][:10]} for x in c.get("items", [])]
        except Exception as e:
            print("kanal arama hatası:", str(e)[:150])
    os.makedirs(os.path.dirname(CIKTI), exist_ok=True)
    json.dump(veri, open(CIKTI, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
