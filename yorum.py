"""Yorumlara bilgisayarsız cevap (30 Kas 2026, Levent: "bilgisayar kapalı olsa da olsun").

İki adım (ikisi de GitHub'da çalışır, kanal izinleri burada):
  topla  → YouTube (tüm kanallar) + Instagram + Facebook sayfaları + Google Play uygulamalarındaki cevaplanmamış yorumları rapor/yorum_bekleyen.json'a yazar.
  gonder → rapor/yorum_cevap.json'daki cevapları gönderir, sonucu rapor/yorum_gunluk.json'a işler.
Cevapları buluttaki Claude görevi yazar (bekleyen dosyayı okur, cevap dosyasını yazar → push → gonder).

YouTube API kotası proje başına günlük 10.000 birim; video yüklemek 1.600 birim, yorum cevabı 50 birim.
Yüklemeler aksamasın diye bir çalışmada en fazla AZAMI_YT cevap gönderilir.

Kullanım: python3 yorum.py topla | gonder
"""
import datetime as dt
import json
import os
import sys
import urllib.parse

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KOK)
from yt_ortak import erisim_anahtari, istek, kanal_bilgi, kanallar, yt  # noqa: E402

BEKLEYEN = os.path.join(KOK, "rapor", "yorum_bekleyen.json")
CEVAP = os.path.join(KOK, "rapor", "yorum_cevap.json")
GUNLUK = os.path.join(KOK, "rapor", "yorum_gunluk.json")
GERI_BILDIRIM = os.path.join(KOK, "rapor", "uygulama_geri_bildirim.json")   # Play yorumları arşivi (180 gün)
GUN = 3                 # son kaç günün yorumları
KANAL_BASI = 25         # kanal başına en fazla bekleyen yorum
AZAMI_YT = 20           # bir çalışmada en fazla YouTube cevabı (kota: 20 × 50 = 1.000 birim)
INGILIZCE = {"historymaps", "ringout"}


def oku(yol, bos):
    try:
        return json.load(open(yol, encoding="utf-8"))
    except Exception:
        return bos


def yaz(yol, veri):
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    json.dump(veri, open(yol, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def gunluk():
    g = oku(GUNLUK, {"islenen": {}})
    sinir = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=21)).isoformat()
    g["islenen"] = {k: v for k, v in g["islenen"].items() if v.get("zaman", "") >= sinir}   # dosya büyümesin
    return g


def yt_topla(islenen):
    sonuc, hatalar = [], []
    sinir = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=GUN)
    for k in kanallar():
        if k.startswith(("ig_", "tt_")):
            continue
        try:
            bilgi = kanal_bilgi(k)
            if bilgi.get("istemci") != "masaustu" and not bilgi.get("yorum_izni"):   # yorum izni henüz alınmamış kanal (24 Ara 2026: yeni Dedektif Gölge kanalı)
                print(f"YouTube {k}: yorum izni yok, atlandı (yt_izin2.py)")
                continue
            token = erisim_anahtari(k)
            kid = bilgi["kanal_id"]
            veri = yt(token, "commentThreads", part="snippet,replies", allThreadsRelatedToChannelId=kid,
                      order="time", maxResults=100, textFormat="plainText")
        except Exception as e:
            hatalar.append(f"YouTube {k}: {str(e)[:160]}")
            continue
        videolar, adet = {}, 0
        for t in veri.get("items", []):
            ust = t["snippet"]["topLevelComment"]
            s = ust["snippet"]
            zaman = dt.datetime.fromisoformat(s["publishedAt"].replace("Z", "+00:00"))
            if zaman < sinir:
                continue
            if (s.get("authorChannelId") or {}).get("value") == kid or ust["id"] in islenen:
                continue
            cevaplar = (t.get("replies") or {}).get("comments", [])
            if any((c["snippet"].get("authorChannelId") or {}).get("value") == kid for c in cevaplar):
                continue
            videolar.setdefault(s.get("videoId"), None)
            sonuc.append({"platform": "youtube", "kanal": k, "kanal_ad": bilgi.get("ad", k), "id": ust["id"],
                          "video_id": s.get("videoId"), "yazar": s.get("authorDisplayName", ""),
                          "metin": s.get("textDisplay", "")[:600], "tarih": s["publishedAt"],
                          "dil": "en" if k in INGILIZCE else "tr"})
            adet += 1
            if adet >= KANAL_BASI:
                break
        ids = [v for v in videolar if v]
        if ids:   # video başlıkları: cevap yazarken bağlam
            try:
                bas = {v["id"]: v["snippet"]["title"] for v in
                       yt(token, "videos", part="snippet", id=",".join(ids[:50]))["items"]}
                for y in sonuc:
                    if y["kanal"] == k:
                        y["video_baslik"] = bas.get(y["video_id"], "")
            except Exception:
                pass
    return sonuc, hatalar


def ig_kanallari():
    for f in sorted(os.listdir(os.path.join(KOK, "tokens"))):
        if f.startswith("ig_") and f.endswith(".json"):
            yield f[3:-5]


def ig_topla(islenen):
    from ig_ortak import API, ig_hesap
    sonuc, hatalar = [], []
    sinir = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=GUN)
    for k in ig_kanallari():
        try:
            h = ig_hesap(k)
        except Exception as e:
            hatalar.append(f"Instagram {k}: anahtar açılamadı ({str(e)[:80]})")
            continue
        if not h:
            continue
        alan = ("id,caption,timestamp,comments_count,comments.limit(50){id,text,username,timestamp,"
                "replies{username}}")
        kod, _, veri = istek(f"{API}/{h['ig_id']}/media?fields={urllib.parse.quote(alan, safe='(),{}.')}"
                             f"&limit=12&access_token={h['token']}")
        if kod != 200:
            hatalar.append(f"Instagram {k}: yorumlar okunamadı ({str(veri)[:160]})")
            continue
        adet = 0
        for m in veri.get("data", []):
            for c in (m.get("comments") or {}).get("data", []):
                zaman = dt.datetime.fromisoformat(c["timestamp"].replace("+0000", "+00:00"))
                if zaman < sinir or c["id"] in islenen or c.get("username") == h.get("kullanici"):
                    continue
                if any(r.get("username") == h.get("kullanici") for r in (c.get("replies") or {}).get("data", [])):
                    continue
                sonuc.append({"platform": "instagram", "kanal": k, "kanal_ad": "@" + h.get("kullanici", k),
                              "id": c["id"], "yazar": c.get("username", ""), "metin": c.get("text", "")[:600],
                              "tarih": c["timestamp"], "video_baslik": (m.get("caption") or "").split("\n")[0][:120],
                              "dil": "tr"})
                adet += 1
            if adet >= KANAL_BASI:
                break
    return sonuc, hatalar


def fb_topla(islenen):
    """Facebook sayfalarındaki (Reels/video) cevaplanmamış yorumlar. Sayfa anahtarı ig_<kanal> dosyasında."""
    from ig_ortak import API, ig_hesap
    sonuc, hatalar = [], []
    sinir = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=GUN)
    for k in ig_kanallari():
        try:
            h = ig_hesap(k)
        except Exception:
            continue
        if not h or not h.get("sayfa_id"):
            continue
        alan = "id,description,created_time,comments.limit(50){id,message,from,created_time,comments{from}}"
        kod, _, veri = istek(f"{API}/{h['sayfa_id']}/videos?fields={urllib.parse.quote(alan, safe='(),{}.')}"
                             f"&limit=12&access_token={h['token']}")
        if kod != 200:
            hatalar.append(f"Facebook {k}: yorumlar okunamadı ({str(veri)[:160]})")
            continue
        adet = 0
        for v in veri.get("data", []):
            for c in (v.get("comments") or {}).get("data", []):
                zaman = dt.datetime.fromisoformat(c["created_time"].replace("+0000", "+00:00"))
                kimden = (c.get("from") or {}).get("id")
                if zaman < sinir or c["id"] in islenen or kimden == h["sayfa_id"]:
                    continue
                if any((r.get("from") or {}).get("id") == h["sayfa_id"] for r in (c.get("comments") or {}).get("data", [])):
                    continue
                sonuc.append({"platform": "facebook", "kanal": k, "kanal_ad": h.get("sayfa", k), "id": c["id"],
                              "yazar": (c.get("from") or {}).get("name", ""), "metin": c.get("message", "")[:600],
                              "tarih": c["created_time"], "video_baslik": (v.get("description") or "").split("\n")[0][:120],
                              "dil": "tr"})
                adet += 1
            if adet >= KANAL_BASI:
                break
    return sonuc, hatalar


def play_topla(islenen):
    """Google Play uygulama yorumları (3 Ara 2026). Hepsi ayrıca uygulama geri bildirim arşivine yazılır
    (uygulamaları geliştirmek için: hata bildirimi, istek, puan)."""
    if not os.path.exists(os.path.join(KOK, "kasa", "play_servis.json")):
        return [], []
    from play_ortak import UYGULAMALAR, yorumlar
    sonuc, hatalar = [], []
    arsiv = oku(GERI_BILDIRIM, {"yorumlar": {}})
    sinir = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=180)).isoformat()
    for paket, ad in UYGULAMALAR.items():
        try:
            liste = yorumlar(paket)
        except Exception as e:
            hatalar.append(f"Play {ad}: {str(e)[:160]}")
            continue
        for r in liste:
            kul, gel = None, None
            for c in r.get("comments", []):
                kul = kul or c.get("userComment")
                gel = gel or c.get("developerComment")
            if not kul:
                continue
            zaman = dt.datetime.fromtimestamp(int(kul["lastModified"]["seconds"]), dt.timezone.utc).isoformat()
            metin = (kul.get("text") or "").strip()
            kayit = {"paket": paket, "uygulama": ad, "yazar": r.get("authorName", ""), "metin": metin[:1000],
                     "orijinal": kul.get("originalText"), "yildiz": kul.get("starRating"),
                     "surum": kul.get("appVersionName"), "cihaz": (kul.get("deviceMetadata") or {}).get("productName"),
                     "android": kul.get("androidOsVersion"), "dil": kul.get("reviewerLanguage"), "tarih": zaman,
                     "cevaplandi": bool(gel)}
            eski = arsiv["yorumlar"].get(r["reviewId"], {})
            arsiv["yorumlar"][r["reviewId"]] = {**eski, **kayit}
            if gel or r["reviewId"] in islenen or not metin:
                continue
            sonuc.append({"platform": "play", "kanal": paket, "kanal_ad": ad, "id": r["reviewId"],
                          "yazar": r.get("authorName", ""), "metin": metin[:600], "yildiz": kul.get("starRating"),
                          "surum": kul.get("appVersionName"), "tarih": zaman, "video_baslik": ad,
                          "dil": (kul.get("reviewerLanguage") or "tr")[:2]})
    arsiv["yorumlar"] = {k: v for k, v in arsiv["yorumlar"].items() if v.get("tarih", "") >= sinir}
    arsiv["guncelleme"] = dt.datetime.now(dt.timezone.utc).isoformat()
    yaz(GERI_BILDIRIM, arsiv)
    return sonuc, hatalar


def topla():
    g = gunluk()
    y1, h1 = yt_topla(g["islenen"])
    y2, h2 = ig_topla(g["islenen"])
    y3, h3 = fb_topla(g["islenen"])
    y4, h4 = play_topla(g["islenen"])
    y2, h2 = y2 + y3 + y4, h2 + h3 + h4
    veri = {"zaman": dt.datetime.now(dt.timezone.utc).isoformat(), "yorumlar": y1 + y2, "hatalar": h1 + h2,
            "azami_youtube_cevap": AZAMI_YT}
    yaz(BEKLEYEN, veri)
    yaz(GUNLUK, g)
    print(f"bekleyen: YouTube {len(y1)}, Instagram+Facebook {len(y2) - len(y4)} (Facebook {len(y3)}), "
          f"Play {len(y4)}; hata: {len(h1 + h2)}")
    for h in h1 + h2:
        print(" -", h)


def yt_cevapla(kanal, yorum_id, metin):
    token = erisim_anahtari(kanal)
    kod, _, veri = istek("https://www.googleapis.com/youtube/v3/comments?part=snippet", method="POST",
                         json_govde={"snippet": {"parentId": yorum_id, "textOriginal": metin}},
                         headers={"Authorization": f"Bearer {token}"})
    return kod == 200, (None if kod == 200 else f"{kod} {str(veri)[:200]}")


def ig_cevapla(kanal, yorum_id, metin):
    from ig_ortak import API, ig_hesap
    h = ig_hesap(kanal)
    kod, _, veri = istek(f"{API}/{yorum_id}/replies", veri={"message": metin, "access_token": h["token"]},
                         method="POST")
    return kod == 200, (None if kod == 200 else f"{kod} {str(veri)[:200]}")


def fb_cevapla(kanal, yorum_id, metin):
    from ig_ortak import API, ig_hesap
    h = ig_hesap(kanal)
    kod, _, veri = istek(f"{API}/{yorum_id}/comments", veri={"message": metin, "access_token": h["token"]},
                         method="POST")
    return kod == 200, (None if kod == 200 else f"{kod} {str(veri)[:200]}")


def gonder():
    istek_ = oku(CEVAP, {})
    g = gunluk()
    simdi = dt.datetime.now(dt.timezone.utc).isoformat()
    sayac = {"gonderildi": 0, "atlandi": 0, "hata": 0}
    yt_sayi = 0
    hatalar = []
    for c in istek_.get("cevaplar", []):
        yid = c.get("id")
        if not yid or yid in g["islenen"]:
            continue
        if c.get("atla"):
            g["islenen"][yid] = {"zaman": simdi, "durum": "atlandi", "neden": c["atla"][:60]}
            sayac["atlandi"] += 1
            continue
        metin = (c.get("cevap") or "").strip()
        if not metin or "http" in metin.lower() or "www." in metin.lower():   # cevapta link olmaz
            continue
        if c.get("platform") == "youtube":
            if yt_sayi >= AZAMI_YT:
                continue
            yt_sayi += 1
            ok, hata = yt_cevapla(c["kanal"], yid, metin[:500])
        elif c.get("platform") == "instagram":
            ok, hata = ig_cevapla(c["kanal"], yid, metin[:300])
        elif c.get("platform") == "facebook":
            ok, hata = fb_cevapla(c["kanal"], yid, metin[:500])
        elif c.get("platform") == "play":
            from play_ortak import cevapla
            ok, hata = cevapla(c["kanal"], yid, metin[:350])
        else:
            continue
        if ok:
            g["islenen"][yid] = {"zaman": simdi, "durum": "cevaplandi", "kanal": c["kanal"],
                                 "platform": c["platform"]}
            sayac["gonderildi"] += 1
        else:
            sayac["hata"] += 1
            hatalar.append(f"{c['platform']} {c['kanal']}: {hata}")
            if "403" in (hata or "")[:4] and c.get("platform") == "instagram":
                # izin yoksa aynı yorumu tekrar tekrar deneme
                g["islenen"][yid] = {"zaman": simdi, "durum": "izin_yok", "platform": "instagram"}
    g["son"] = {"zaman": simdi, **sayac, "hatalar": hatalar[:10]}
    yaz(GUNLUK, g)
    print(json.dumps(g["son"], ensure_ascii=False))


if __name__ == "__main__":
    {"topla": topla, "gonder": gonder}[sys.argv[1]]()
