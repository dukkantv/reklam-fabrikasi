"""Kanal profil ayarları: YouTube kanallarını (ve Instagram hesaplarını) denetler, YouTube ayarlarını günceller.

Kullanım:
  python3 kanal_ayar.py denetle                 # 3 kanalın eksiklerini yazdırır
  python3 kanal_ayar.py guncelle                # kanal_ayarlari.json'daki YouTube ayarlarını uygular
  python3 kanal_ayar.py listeler                # oynatma listelerini kurar, eski videoları kurallara göre ekler
  python3 kanal_ayar.py banner                  # bannerlar/<kanal>.png dosyalarını kapak görseli yapar
"""
import json
import os
import sys

from yt_ortak import KOK, erisim_anahtari, istek

KANALLAR = ["dukkantv", "dramabite", "kasakurgu", "gizlitarih", "ilturnuva", "historymaps", "ringout"]  # 13 Ara: İngilizce kanallar eklendi
TEK_KANAL = os.environ.get("TEK_KANAL", "").strip()   # denetle / guncelle / listeler yalnız bu kanal için çalışsın (24 Ara 2026)
if TEK_KANAL in KANALLAR:
    KANALLAR = [TEK_KANAL]
YT = "https://www.googleapis.com/youtube/v3"


def yt_get(kanal, yol):
    tok = erisim_anahtari(kanal)
    kod, _, veri = istek(f"{YT}/{yol}", headers={"Authorization": f"Bearer {tok}"})
    if kod != 200:
        raise RuntimeError(f"{kanal} {yol}: {kod} {str(veri)[:300]}")
    return veri


def denetle():
    for kanal in KANALLAR:
        print(f"\n===================== {kanal} (YouTube)")
        try:
            c = yt_get(kanal, "channels?part=snippet,brandingSettings,status,statistics,contentDetails&mine=true")["items"][0]
        except Exception as e:
            print("HATA:", e)
            continue
        sn, br, st = c["snippet"], c.get("brandingSettings", {}), c.get("status", {})
        ch = br.get("channel", {})
        print(json.dumps({
            "ad": sn.get("title"), "kullanici_adi": sn.get("customUrl"),
            "aciklama": sn.get("description"), "ulke": sn.get("country") or ch.get("country"),
            "dil": sn.get("defaultLanguage") or ch.get("defaultLanguage"),
            "anahtar_kelimeler": ch.get("keywords"), "tanitim_videosu": ch.get("unsubscribedTrailer"),
            "cocuklara_yonelik": st.get("madeForKids"), "istatistik": c.get("statistics"),
            "banner": bool(br.get("image", {}).get("bannerExternalUrl")),
            "profil_resmi": sn.get("thumbnails", {}).get("default", {}).get("url", "")[:60],
        }, ensure_ascii=False, indent=1))
        try:
            pl = yt_get(kanal, "playlists?part=snippet&mine=true&maxResults=50")
            print("Oynatma listeleri:", [p["snippet"]["title"] for p in pl.get("items", [])])
        except Exception as e:
            print("Oynatma listesi okunamadı:", e)
        ig_denetle(kanal)


def ig_denetle(kanal):
    try:
        from ig_ortak import API, ig_hesap
        h = ig_hesap(kanal)
        if not h:
            print("Instagram bağlı değil")
            return
        _, _, d = istek(f"{API}/{h['ig_id']}?fields=username,name,biography,website,followers_count,media_count,"
                        f"profile_picture_url&access_token={h['token']}")
        d.pop("id", None)
        d["profile_picture_url"] = bool(d.get("profile_picture_url"))
        print("Instagram:", json.dumps(d, ensure_ascii=False))
        if h.get("sayfa_id") or h.get("page_id"):
            pid = h.get("sayfa_id") or h.get("page_id")
            _, _, p = istek(f"{API}/{pid}?fields=name,about,website,category_list,followers_count,cover,"
                            f"picture.type(large)%7Bis_silhouette%7D&access_token={h['token']}")
            p["cover"] = bool(p.get("cover"))
            p["profil_resmi_var"] = not (p.pop("picture", {}) or {}).get("data", {}).get("is_silhouette", True)
            print("Facebook sayfası:", json.dumps(p, ensure_ascii=False)[:600])
    except Exception as e:
        print("Instagram okunamadı:", str(e)[:200])


def guncelle():
    ayar = json.load(open(os.path.join(KOK, "kanal_ayarlari.json"), encoding="utf-8"))
    for kanal, a in ayar.items():
        if kanal.startswith("_") or (TEK_KANAL and kanal != TEK_KANAL):
            continue
        c = yt_get(kanal, "channels?part=snippet,brandingSettings&mine=true")["items"][0]
        br = c.get("brandingSettings", {})
        ch = br.get("channel", {})
        ch["description"] = a["aciklama"]
        ch["keywords"] = a["anahtar_kelimeler"]
        ch["country"] = a.get("ulke", "TR")
        ch["defaultLanguage"] = a.get("dil", "tr")
        govde = {"id": c["id"], "brandingSettings": {"channel": ch}}
        tok = erisim_anahtari(kanal)
        kod, _, veri = istek(f"{YT}/channels?part=brandingSettings", method="PUT",
                             headers={"Authorization": f"Bearer {tok}"}, json_govde=govde)
        print(kanal, "güncellendi" if kod == 200 else f"HATA {kod} {str(veri)[:300]}")


def ayarlar():
    return json.load(open(os.path.join(KOK, "kanal_ayarlari.json"), encoding="utf-8"))


def kural_uyar(kural, baslik):
    if kural == "*":
        return True
    b = baslik.lower().replace("İ", "i").replace("i̇", "i")
    if kural.startswith("!"):
        return not any(x.lower() in b for x in kural[1:].split("|"))
    return any(x.lower() in b for x in kural.split("|"))   # "a|b|c": herhangi biri geçerse (1 Ara 2026)


def yt_post(kanal, yol, govde, method="POST"):
    tok = erisim_anahtari(kanal)
    kod, _, veri = istek(f"{YT}/{yol}", method=method, headers={"Authorization": f"Bearer {tok}"}, json_govde=govde)
    if kod not in (200, 201):
        raise RuntimeError(f"{kanal} {yol}: {kod} {str(veri)[:300]}")
    return veri


def kanal_listeleri(kanal, olustur=False):
    """Kurallardaki oynatma listelerinin id'lerini döndürür; olustur=True ise eksikleri açar."""
    mevcut = {p["snippet"]["title"]: p["id"] for p in
              yt_get(kanal, "playlists?part=snippet&mine=true&maxResults=50").get("items", [])}
    sonuc = []
    for l in ayarlar().get(kanal, {}).get("listeler", []):
        pid = mevcut.get(l["ad"])
        if not pid and olustur:
            pid = yt_post(kanal, "playlists?part=snippet,status", {
                "snippet": {"title": l["ad"], "description": l["aciklama"],
                            "defaultLanguage": ayarlar().get(kanal, {}).get("dil", "tr")},
                "status": {"privacyStatus": "public"}})["id"]
            print(f"{kanal}: liste açıldı → {l['ad']}")
        if pid:
            sonuc.append((pid, l))
    return sonuc


def listeye_ekle(kanal, video_id, baslik, listeler=None):
    """Yeni yüklenen videoyu kuralına uyan oynatma listesine ekler (yt_kuyruk.py yüklemeden sonra çağırır)."""
    for pid, l in (listeler if listeler is not None else kanal_listeleri(kanal)):
        if kural_uyar(l["kural"], baslik):
            yt_post(kanal, "playlistItems?part=snippet", {"snippet": {
                "playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": video_id}}})
            print(f"{kanal}: {baslik[:40]} → {l['ad']}")


def listeler():
    for kanal in KANALLAR:
        ls = kanal_listeleri(kanal, olustur=True)
        yuklemeler = yt_get(kanal, "channels?part=contentDetails&mine=true")["items"][0]["contentDetails"][
            "relatedPlaylists"]["uploads"]
        videolar, sayfa = [], ""
        while True:
            v = yt_get(kanal, f"playlistItems?part=snippet,status&maxResults=50&playlistId={yuklemeler}{sayfa}")
            videolar += v.get("items", [])
            if not v.get("nextPageToken"):
                break
            sayfa = "&pageToken=" + v["nextPageToken"]
        for pid, l in ls:
            try:
                icinde = {i["snippet"]["resourceId"]["videoId"] for i in
                          yt_get(kanal, f"playlistItems?part=snippet&maxResults=50&playlistId={pid}").get("items", [])}
            except RuntimeError:  # yeni açılan liste birkaç saniye görünmeyebilir: boş say
                import time
                time.sleep(5)
                icinde = set()
            # eskiden yeniye ekle ki liste sırası doğal olsun
            for it in reversed(videolar):
                vid, bas = it["snippet"]["resourceId"]["videoId"], it["snippet"]["title"]
                if vid in icinde or not kural_uyar(l["kural"], bas):
                    continue
                try:
                    yt_post(kanal, "playlistItems?part=snippet", {"snippet": {
                        "playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}})
                    print(f"{kanal}: + {bas[:50]} → {l['ad']}")
                except Exception as e:
                    print("Eklenemedi:", bas[:40], str(e)[:150])


def banner():
    for kanal in KANALLAR:
        yol = os.path.join(KOK, "bannerlar", f"{kanal}.png")
        if not os.path.exists(yol):
            continue
        tok = erisim_anahtari(kanal)
        kod, _, veri = istek("https://www.googleapis.com/upload/youtube/v3/channelBanners/insert?uploadType=media",
                             method="POST", ham=open(yol, "rb").read(),
                             headers={"Authorization": f"Bearer {tok}", "Content-Type": "image/png"})
        if kod not in (200, 201) or "url" not in veri:
            print(kanal, "banner yüklenemedi:", kod, str(veri)[:300])
            continue
        c = yt_get(kanal, "channels?part=brandingSettings&mine=true")["items"][0]
        br = c.get("brandingSettings", {})
        govde = {"id": c["id"], "brandingSettings": {"channel": br.get("channel", {}),
                                                     "image": {"bannerExternalUrl": veri["url"]}}}
        kod, _, v2 = istek(f"{YT}/channels?part=brandingSettings", method="PUT",
                           headers={"Authorization": f"Bearer {tok}"}, json_govde=govde)
        print(kanal, "banner ayarlandı" if kod == 200 else f"HATA {kod} {str(v2)[:300]}")


FB_WEB = {"dukkantv": "https://www.youtube.com/@kanaldeneyi",
          "dramabite": "https://www.youtube.com/@dramabitetr",
          "kasakurgu": "https://www.youtube.com/@dedektifgolge",   # 24 Ara 2026: yeni kanal
          "ilturnuva": "https://www.youtube.com/@illersavasi",
          "gizlitarih": "https://www.youtube.com/@gizlitarihdosyasi",
          "historymaps": "https://www.youtube.com/@gizlitarihhistorymaps",
          "ringout": "https://www.youtube.com/@ringoutrace"}

# 13 Ara 2026 bakım: Facebook sayfa "hakkında" metinleri (kanalların güncel konusuna göre)
FB_HAKKINDA = {
    "dukkantv": "Dijital hayatın pratik rehberi 🧪 Telefon ipuçları, WhatsApp/Instagram güvenliği, dolandırıcılık tuzakları ve yapay zekâ. Her konu adım adım, sade ve kaynaklı.",
    "gizlitarih": "📜 Osmanlı'nın gizli kalmış hikâyeleri: saray entrikaları, padişahların bilinmeyen anları, büyük savaşların perde arkası. Kaynaklarıyla, belgesel tadında.",
    "ilturnuva": "⚔️ Türkiye'nin 81 ili kapışıyor! Her gün yeni maç, gruplar, turlar ve büyük final. Senin ilin kaçıncı olacak? İlini yorumlara yaz!",
    "historymaps": "🗺️ Empires year by year, on the map. Ottoman, Roman, Mongol, Byzantine and more — no narration, just maps, dates and music. New map every day!",
    "ringout": "🌍 Countries race inside a spinning ring. Escape the ring = OUT. Last country inside wins! New race every day — comment your country.",
}


def fb_bakim():
    """Facebook sayfaları: web sitesi + hakkında metni + kapak yoksa YouTube kanal görselinden kapak."""
    import subprocess
    from ig_ortak import API, ig_hesap
    for kanal, web in FB_WEB.items():
        try:
            h = ig_hesap(kanal)
        except Exception:
            h = None
        pid = h and (h.get("sayfa_id") or h.get("page_id"))
        if not pid:
            print(kanal, "Facebook sayfası bilgisi yok"); continue
        tok = h["token"]
        veri = {"website": web, "access_token": tok}
        if kanal in FB_HAKKINDA:
            veri["about"] = FB_HAKKINDA[kanal]
        kod, _, v = istek(f"{API}/{pid}", veri=veri)
        print(kanal, "web+hakkında:", "tamam" if kod == 200 else f"HATA {kod} {str(v)[:250]}")
        _, _, p = istek(f"{API}/{pid}?fields=cover&access_token={tok}")
        if (p or {}).get("cover"):
            print(kanal, "kapak zaten var"); continue
        try:
            c = yt_get(kanal, "channels?part=brandingSettings&mine=true")["items"][0]
            url = c.get("brandingSettings", {}).get("image", {}).get("bannerExternalUrl")
        except Exception as e:
            url = None; print(kanal, "YouTube banner okunamadı:", str(e)[:150])
        if not url:
            print(kanal, "kapak için görsel yok"); continue
        ham, kapak = f"/tmp/{kanal}_banner.jpg", f"/tmp/{kanal}_fbkapak.jpg"
        subprocess.run(["curl", "-sSL", "-o", ham, url + "=w2560"], check=True)
        # YouTube banner 2560x1440, güvenli alan ortadaki 1546x423; Facebook kapağı 1640x624
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", ham, "-vf",
                        "scale=2560:-2,crop=2560:974:0:(ih-974)/2,scale=1640:624", "-q:v", "2", kapak], check=True)
        r = subprocess.run(["curl", "-sS", "-F", f"source=@{kapak}", "-F", "published=false",
                            "-F", f"access_token={tok}", f"{API}/{pid}/photos"], capture_output=True, text=True)
        try:
            foto = json.loads(r.stdout).get("id")
        except Exception:
            foto = None
        if not foto:
            print(kanal, "kapak yüklenemedi:", (r.stdout or r.stderr)[:250]); continue
        kod, _, v = istek(f"{API}/{pid}", veri={"cover": foto, "access_token": tok})
        print(kanal, "kapak:", "tamam" if kod == 200 else f"HATA {kod} {str(v)[:250]}")


def bakim():
    """13 Ara 2026 genel bakım: YouTube açıklama/anahtar kelime, tanıtım videosu, oynatma listeleri, Facebook."""
    for ad, fn in (("youtube", guncelle), ("tanıtım", tanitim), ("listeler", listeler), ("facebook", fb_bakim)):
        print(f"\n######## {ad}")
        try:
            fn()
        except Exception as e:
            print(ad, "HATA:", str(e)[:300])


def facebook():
    """Facebook sayfalarına web sitesi linki ve kapak fotoğrafı (bannerlar/fb_<kanal>.jpg) koyar."""
    import subprocess
    from ig_ortak import API, ig_hesap
    for kanal, web in FB_WEB.items():
        h = ig_hesap(kanal)
        pid = h and (h.get("sayfa_id") or h.get("page_id"))
        if not pid:
            print(kanal, "Facebook sayfası bilgisi yok")
            continue
        tok = h["token"]
        kod, _, v = istek(f"{API}/{pid}", veri={"website": web, "access_token": tok})
        print(kanal, "web sitesi:", "tamam" if kod == 200 else f"HATA {kod} {str(v)[:250]}")
        yol = os.path.join(KOK, "bannerlar", f"fb_{kanal}.jpg")
        if not os.path.exists(yol):
            continue
        r = subprocess.run(["curl", "-sS", "-F", f"source=@{yol}", "-F", "published=false",
                            "-F", f"access_token={tok}", f"{API}/{pid}/photos"], capture_output=True, text=True)
        try:
            foto = json.loads(r.stdout).get("id")
        except Exception:
            foto = None
        if not foto:
            print(kanal, "kapak yüklenemedi:", (r.stdout or r.stderr)[:250])
            continue
        kod, _, v = istek(f"{API}/{pid}", veri={"cover": foto, "access_token": tok})
        print(kanal, "kapak fotoğrafı:", "tamam" if kod == 200 else f"HATA {kod} {str(v)[:250]}")


def liste_adi(kanal, eski, yeni):
    for p in yt_get(kanal, "playlists?part=snippet&mine=true&maxResults=50").get("items", []):
        if p["snippet"]["title"] == eski:
            sn = p["snippet"]
            sn["title"] = yeni
            kod, _, v = istek(f"{YT}/playlists?part=snippet", method="PUT",
                              headers={"Authorization": f"Bearer {erisim_anahtari(kanal)}"},
                              json_govde={"id": p["id"], "snippet": {"title": yeni, "description": sn.get("description", "")}})
            print(kanal, "liste adı:", eski, "→", yeni, "tamam" if kod == 200 else f"HATA {kod} {str(v)[:200]}")


ESKI_ISARETLER = ("Reklam Çektik", "Öz Getirenler", "Eserim", "Bursa Dedektifleri", "reklam videosu",
                  "Toptan Gıda", "Perde mi lazım")


def esnaf_gizle():
    """Dükkan TV'de eski esnaf reklam sisteminden kalan videoları GİZLİ yapar (silmez, geri açılabilir)."""
    from yt_ortak import yt
    tok = erisim_anahtari("dukkantv")
    up = yt(tok, "channels", part="contentDetails", mine="true")["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [i["contentDetails"]["videoId"] for i in
           yt(tok, "playlistItems", part="contentDetails", playlistId=up, maxResults=50).get("items", [])]
    for it in yt(tok, "videos", part="snippet,status", id=",".join(ids)).get("items", []):
        sn, stt = it["snippet"], it["status"]
        metin = sn["title"] + " " + sn.get("description", "")
        eski = any(i.lower() in metin.lower() for i in ESKI_ISARETLER)
        print(("GİZLE " if eski else "kalsın"), stt.get("privacyStatus"), "|", sn["title"][:70])
        if eski and stt.get("privacyStatus") != "private":
            kod, _, v = istek(f"{YT}/videos?part=status", method="PUT", headers={"Authorization": f"Bearer {tok}"},
                              json_govde={"id": it["id"], "status": {"privacyStatus": "private",
                                                                    "selfDeclaredMadeForKids": False}})
            print("   →", "gizlendi" if kod == 200 else f"HATA {kod} {str(v)[:200]}")


def profil():
    """Kasım 2026 profesyonel profil düzenlemesi: bannerlar + Facebook + liste adı."""
    banner()
    facebook()
    liste_adi("dukkantv", "Esnaf Reklamları 🏪", "Esnaf Videoları 🏪")


def videolar():
    """Her kanalın son 20 yüklemesi: durum, yayın zamanı, başlık (çift/yanlış zamanlama denetimi)."""
    for kanal in KANALLAR:
        try:
            up = yt_get(kanal, "channels?part=contentDetails&mine=true")["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
            ids = [i["contentDetails"]["videoId"] for i in
                   yt_get(kanal, f"playlistItems?part=contentDetails&maxResults=20&playlistId={up}")["items"]]
            v = yt_get(kanal, "videos?part=snippet,status,statistics,contentDetails&id=" + ",".join(ids))["items"]
            print(f"\n===== {kanal}")
            for x in v:
                s = x["status"]
                print("VID", kanal, x["id"], s["privacyStatus"], s.get("publishAt", x["snippet"]["publishedAt"])[:16],
                      "cocuk=" + str(s.get("madeForKids")), "izl=" + x.get("statistics", {}).get("viewCount", "?"),
                      x["contentDetails"]["duration"], "|", x["snippet"]["title"][:60])
        except Exception as e:
            print(kanal, "HATA", e)


def turnuva_profil():
    """81 İl Turnuvası: YouTube kapak + oynatma listesi, Facebook sayfası kapak/profil fotoğrafı/web/açıklama."""
    global KANALLAR, FB_WEB
    import subprocess
    from ig_ortak import API, ig_hesap
    eski_k, eski_f = KANALLAR, FB_WEB
    KANALLAR, FB_WEB = ["ilturnuva"], {"ilturnuva": eski_f["ilturnuva"]}
    try:
        guncelle(); banner(); facebook(); listeler()
    finally:
        KANALLAR, FB_WEB = eski_k, eski_f
    h = ig_hesap("ilturnuva")
    pid, tok = h.get("sayfa_id") or h.get("page_id"), h["token"]
    yol = os.path.join(KOK, "bannerlar", "ilturnuva-profil.png")
    r = subprocess.run(["curl", "-sS", "-F", f"source=@{yol}", "-F", f"access_token={tok}", f"{API}/{pid}/picture"],
                       capture_output=True, text=True)
    print("facebook profil fotoğrafı:", r.stdout[:200] or r.stderr[:200])
    aciklama = json.load(open(os.path.join(KOK, "kanal_ayarlari.json"), encoding="utf-8"))["ilturnuva"]["aciklama"]
    for alan, deger in (("about", "81 il fizik oyunlarında kapışıyor! Her akşam yeni maç 🏆"), ("description", aciklama)):
        kod, _, v = istek(f"{API}/{pid}", veri={alan: deger, "access_token": tok})
        print("facebook", alan, "tamam" if kod == 200 else f"HATA {kod} {str(v)[:200]}")


def kasa_profil():
    """Kasa Kurgu dedektif teması (1 Ara 2026): YouTube banner, Facebook kapak + profil fotoğrafı."""
    global KANALLAR, FB_WEB
    import subprocess
    from ig_ortak import API, ig_hesap
    eski_k, eski_f = KANALLAR, FB_WEB
    KANALLAR, FB_WEB = ["kasakurgu"], {"kasakurgu": eski_f["kasakurgu"]}
    try:
        banner(); facebook()
    finally:
        KANALLAR, FB_WEB = eski_k, eski_f
    h = ig_hesap("kasakurgu")
    pid, tok = h.get("sayfa_id") or h.get("page_id"), h["token"]
    yol = os.path.join(KOK, "bannerlar", "kasakurgu-profil.png")
    r = subprocess.run(["curl", "-sS", "-F", f"source=@{yol}", "-F", f"access_token={tok}", f"{API}/{pid}/picture"],
                       capture_output=True, text=True)
    print("facebook profil fotoğrafı:", r.stdout[:200] or r.stderr[:200])


def kasa_foto_link():
    """Kasa Kurgu görsellerini sayfaya YAYINLANMAMIŞ foto olarak yükler, fbcdn adreslerini yazar (tarayıcıdan kapak/profil seçmek için)."""
    import subprocess
    from ig_ortak import API, ig_hesap
    h = ig_hesap("kasakurgu")
    pid, tok = h.get("sayfa_id") or h.get("page_id"), h["token"]
    for ad in ("fb_kasakurgu.jpg", "kasakurgu-profil.png"):
        yol = os.path.join(KOK, "bannerlar", ad)
        r = subprocess.run(["curl", "-sS", "-F", f"source=@{yol}", "-F", "published=false",
                            "-F", f"access_token={tok}", f"{API}/{pid}/photos"], capture_output=True, text=True)
        foto = json.loads(r.stdout or "{}").get("id")
        if not foto:
            print(ad, "yüklenemedi", r.stdout[:200]); continue
        _, _, d = istek(f"{API}/{foto}?fields=images&access_token={tok}")
        url = max(d["images"], key=lambda i: i["width"])["source"]
        print("FOTO", ad, foto, url)


def fikstur_paylas():
    """81 İl fikstür görselini (spoilersiz) Facebook sayfasına ve Instagram'a fotoğraf olarak paylaşır."""
    import subprocess, time, datetime as dt
    sys.path.insert(0, os.path.join(KOK, "arena"))
    from fikstur import ciz
    from ig_ortak import API, ig_hesap
    s = json.load(open(os.path.join(KOK, "arena", "sezon.json"), encoding="utf-8"))
    yol = ciz(s, "/tmp/fikstur.jpg", dt.date.fromisoformat(s["baslangic"]))
    metin = (f"🗓 81 İl Turnuvası · Sezon {s['sezon']} fikstürü!\n\n"
             "9 grup, 81 il. Her grubun son 3 kalanı tur atlar, 9 il büyük finalde kapışır. "
             "Her akşam yeni maç 🏆\n\nŞehrin hangi grupta? Yorumlara yaz, takımını destekle! 👇\n\n"
             "#81ilturnuvası #türkiye #fikstür #şehirler #simülasyon #ilil")
    h = ig_hesap("ilturnuva")
    tok, sayfa, ig = h["token"], h.get("sayfa_id") or h.get("page_id"), h["ig_id"]
    r = subprocess.run(["curl", "-sS", "-F", f"source=@{yol}", "-F", f"caption={metin}", "-F", "published=true",
                        "-F", f"access_token={tok}", f"{API}/{sayfa}/photos"], capture_output=True, text=True)
    fb = json.loads(r.stdout or "{}")
    print("facebook:", fb)
    foto = fb.get("id")
    if not foto:
        return
    _, _, d = istek(f"{API}/{foto}?fields=images&access_token={tok}")
    url = max(d["images"], key=lambda i: i["width"])["source"]
    kod, _, kap = istek(f"{API}/{ig}/media", veri={"image_url": url, "caption": metin, "access_token": tok})
    print("instagram kapsayıcı:", kod, kap)
    for _ in range(12):
        _, _, st = istek(f"{API}/{kap['id']}?fields=status_code&access_token={tok}")
        if (st or {}).get("status_code") == "FINISHED":
            break
        time.sleep(5)
    kod, _, yay = istek(f"{API}/{ig}/media_publish", veri={"creation_id": kap["id"], "access_token": tok})
    print("instagram:", kod, yay)


def yorum_dene():
    """Mevcut 'youtube' izniyle kanal adına yorum yazılabiliyor mu? (81 İl A Grubu videosuna seri listesi yorumu)"""
    pid = kanal_listeleri("ilturnuva")[0][0]
    try:
        v = yt_post("ilturnuva", "commentThreads?part=snippet", {"snippet": {
            "videoId": "IBiS8dwf2Tk", "topLevelComment": {"snippet": {"textOriginal":
                f"🏆 Bütün maçlar sırayla burada 👉 https://www.youtube.com/playlist?list={pid}\n"
                "Şehrin hangi grupta? Yorumlara yaz, takip et, maçını kaçırma!"}}}})
        print("YORUM TAMAM", v.get("id"))
    except Exception as e:
        print("YORUM HATA", str(e)[:400])


# 13 Ara 2026: Gizli Tarih artık yalnız Osmanlı; eski "Ne Olur?" videoları tanıtım videosu olmasın
TANITIM_KURAL = {"gizlitarih": "osmanlı|sultan|paşa|padişah|saray|kanuni|fatih|ibrahim|cem |hürrem|yeniçeri"}


def bozuk_baslik(kanal="gizlitarih", ara="raliçeden"):
    """Bozuk başlıklı videoyu bulur, başlığını ve açıklamasının başını yazdırır (düzeltmeden önce bakmak için)."""
    yuk = yt_get(kanal, "channels?part=contentDetails&mine=true")["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    idler, sayfa = [], ""
    while True:
        v = yt_get(kanal, f"playlistItems?part=contentDetails&maxResults=50&playlistId={yuk}{sayfa}")
        idler += [i["contentDetails"]["videoId"] for i in v.get("items", [])]
        if not v.get("nextPageToken"):
            break
        sayfa = "&pageToken=" + v["nextPageToken"]
    for i in range(0, len(idler), 50):
        for v in yt_get(kanal, "videos?part=snippet,status&id=" + ",".join(idler[i:i+50])).get("items", []):
            t = v["snippet"]["title"]
            if ara.lower() in t.lower() or t.startswith("K #"):
                print("VIDEO", v["id"], repr(t), v["status"].get("privacyStatus"))
                print("ACIKLAMA", repr(v["snippet"].get("description", "")[:400]))
                print("ETIKET", v["snippet"].get("tags"))
                yeni = os.environ.get("YENI_BASLIK")
                if yeni:
                    sn = {k: v["snippet"][k] for k in ("title", "description", "categoryId", "tags", "defaultLanguage",
                                                      "defaultAudioLanguage") if k in v["snippet"]}
                    sn["title"] = yeni
                    yt_post(kanal, "videos?part=snippet", {"id": v["id"], "snippet": sn}, method="PUT")
                    print("BAŞLIK DÜZELTİLDİ →", yeni)


def baslik_yaz():
    """Yayındaki tek bir videonun başlığını değiştirir. TEK_KANAL="kanal:video_id", YENI_BASLIK="..." (boşsa yalnız gösterir)."""
    kanal, vid = os.environ["TEK_KANAL"].split(":", 1)
    v = yt_get(kanal, "videos?part=snippet&id=" + vid)["items"][0]["snippet"]
    print("ŞİMDİKİ:", v["title"])
    yeni = os.environ.get("YENI_BASLIK")
    if yeni:
        sn = {k: v[k] for k in ("title", "description", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage") if k in v}
        sn["title"] = yeni
        yt_post(kanal, "videos?part=snippet", {"id": vid, "snippet": sn}, method="PUT")
        print("BAŞLIK DÜZELTİLDİ →", yeni)


KARDES = {"tr": ["gizlitarih", "dukkantv", "dramabite", "ilturnuva", "kasakurgu"], "en": ["historymaps", "ringout"]}


def kardes_kanallar():
    """1 Oca 2027: her kanalın ana sayfasına aynı dildeki diğer kanallarımızın rafı ("Diğer kanallarımız"). Yeni açılan kanallar (Dedektif Gölge) görünsün."""
    kimlik = {}
    for L in KARDES.values():
        for k in L:
            try:
                kimlik[k] = yt_get(k, "channels?part=id&mine=true")["items"][0]["id"]
            except Exception as e:
                print(k, "kimlik okunamadı:", str(e)[:120])
    for dil, L in KARDES.items():
        for k in L:
            try:
                istenen = [kimlik[x] for x in L if x != k and x in kimlik]
                var = [x for x in yt_get(k, "channelSections?part=snippet,contentDetails&mine=true").get("items", []) if x["snippet"]["type"] == "multipleChannels"]
                if var:
                    print(k, "raf zaten var:", len(var[0].get("contentDetails", {}).get("channels", [])), "kanal"); continue
                r = yt_post(k, "channelSections?part=snippet,contentDetails", {"snippet": {"type": "multipleChannels", "title": "Diğer kanallarımız" if dil == "tr" else "Our other channel"},
                                                                          "contentDetails": {"channels": istenen}})
                print(k, "raf eklendi:", len(istenen), "kanal", str(r)[:80])
            except Exception as e:
                print(k, "raf eklenemedi:", str(e)[:200])


def tanitim():
    """Her kanalın en çok izlenen herkese açık videosunu kanal sayfasının tanıtım videosu (abone olmayanlara
    gösterilen) yapar. Daha iyi bir video öne geçerse tekrar çalıştırmak yeterli."""
    for kanal in KANALLAR:
        try:
            yuk = yt_get(kanal, "channels?part=contentDetails&mine=true")["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
            idler = [v["contentDetails"]["videoId"] for v in
                     yt_get(kanal, f"playlistItems?part=contentDetails&maxResults=50&playlistId={yuk}").get("items", [])]
            if not idler:
                print(kanal, "video yok"); continue
            vs = yt_get(kanal, "videos?part=statistics,status,snippet&id=" + ",".join(idler[:50])).get("items", [])
            vs = [v for v in vs if v["status"].get("privacyStatus") == "public"
                  and kural_uyar(TANITIM_KURAL.get(kanal, "*"), v["snippet"]["title"])]
            if not vs:
                print(kanal, "herkese açık video yok"); continue
            en = max(vs, key=lambda v: int(v["statistics"].get("viewCount", 0)))
            c = yt_get(kanal, "channels?part=brandingSettings&mine=true")["items"][0]
            ch = c.get("brandingSettings", {}).get("channel", {})
            if ch.get("unsubscribedTrailer") == en["id"]:
                print(kanal, "tanıtım videosu zaten:", en["snippet"]["title"][:50]); continue
            ch["unsubscribedTrailer"] = en["id"]
            yt_post(kanal, "channels?part=brandingSettings", {"id": c["id"], "brandingSettings": {"channel": ch}}, method="PUT")
            print(kanal, "tanıtım videosu:", en["snippet"]["title"][:50], en["statistics"].get("viewCount"), "izlenme")
        except Exception as e:
            print(kanal, "tanıtım HATA:", str(e)[:300])


def eksikleri_tamamla():
    """16 Kasım 2026 denetimi: tanıtım videoları, eksik oynatma listeleri (Gizli Tarih), Facebook web bağlantıları."""
    for ad, fn in (("tanıtım", tanitim), ("listeler", listeler), ("facebook", facebook)):
        print(f"\n######## {ad}")
        try:
            fn()
        except Exception as e:
            print(ad, "HATA:", str(e)[:300])


def canli_durum():
    """İller Savaşı'nda canlı yayın açık mı? (yalnız okur)"""
    import yt_ortak as y
    b = {"Authorization": "Bearer " + y.erisim_anahtari("ilturnuva")}
    for ad, u in (("kanal", "channels?part=snippet,statistics,status&mine=true"), ("yayinlar", "liveBroadcasts?part=snippet,status,contentDetails&mine=true&maxResults=5"), ("akis", "liveStreams?part=snippet,status&mine=true")):
        k, _, c = y.istek("https://www.googleapis.com/youtube/v3/" + u, headers=b)
        if isinstance(c, dict) and "error" in c: print(ad, k, c["error"].get("message"), [e.get("reason") for e in c["error"].get("errors", [])]); continue
        for i in c.get("items", []) or [{}]: print(ad, k, i.get("snippet", {}).get("title"), i.get("status"), i.get("statistics", ""))


def kasakurgu_fb_web():
    """24 Ara 2026 (Levent onayladı): yalnız Kasa Kurgu Facebook sayfasının web adresi yeni YouTube kanalına çevrilir."""
    from ig_ortak import API, ig_hesap
    h = ig_hesap("kasakurgu")
    pid, tok = h.get("sayfa_id") or h.get("page_id"), h["token"]
    alan = "?fields=name,website&access_token=" + tok
    _, _, eski = istek(f"{API}/{pid}{alan}")
    print("önce:", eski.get("name"), "|", eski.get("website"))
    web = (eski.get("website") or "").replace("https://www.youtube.com/@kasakurgu", FB_WEB["kasakurgu"])
    if FB_WEB["kasakurgu"] not in web:
        web = FB_WEB["kasakurgu"]
    kod, _, v = istek(f"{API}/{pid}", veri={"website": web, "access_token": tok})
    print("değiştirildi" if kod == 200 else f"HATA {kod} {str(v)[:300]}")
    _, _, yeni = istek(f"{API}/{pid}{alan}")
    print("sonra:", yeni.get("name"), "|", yeni.get("website"))


def kasakurgu_gecis():
    """24 Ara 2026: Kasa Kurgu'nun YouTube'u yeni kanala (Kasa Kurgu | Dedektif Gölge) geçti. Eski kanalda henüz yayına
    girmemiş planlı videoların planını iptal eder (gizli kalır, silinmez) ve kayıtları yeni kanala yüklenmek üzere
    aynı yayın saatiyle sıraya geri koyar. Yayınlanmış eski kayıtlara dokunmaz, yalnız kanalını işaretler."""
    import datetime as dt
    import glob
    from yt_kuyruk import KUYRUK, TR, kaydet
    ben = yt_get("kasakurgu", "channels?part=snippet&mine=true")["items"][0]
    beklenen = json.load(open(os.path.join(KOK, "tokens", "kasakurgu.json"), encoding="utf-8"))["kanal_id"]
    if ben["id"] != beklenen:
        sys.exit("izin hâlâ eski kanalın: " + ben["snippet"]["title"])
    print("Yeni kanal bağlı:", ben["snippet"]["title"])
    eski = erisim_anahtari("eski/kasakurgu")
    simdi = dt.datetime.now(TR)
    for yol in glob.glob(os.path.join(KUYRUK, "*.json")) + glob.glob(os.path.join(KUYRUK, "arsiv", "*.json")):
        k = json.load(open(yol, encoding="utf-8"))
        if not (isinstance(k, dict) and k.get("kanal") == "kasakurgu" and k.get("video_id")) or k.get("yt_kanal"):
            continue
        ileri = k.get("yayin") and dt.datetime.fromisoformat(k["yayin"]) > simdi + dt.timedelta(minutes=35)
        if ileri and k.get("durum") == "yuklendi" and not k.get("yt_gizlendi"):
            kod, _, v = istek(f"{YT}/videos?part=status", method="PUT", headers={"Authorization": f"Bearer {eski}"},
                              json_govde={"id": k["video_id"], "status": {"privacyStatus": "private",
                                                                         "selfDeclaredMadeForKids": False}})
            print("eski kanalda plan iptal:", k["id"], kod, "" if kod == 200 else str(v)[:200])
            if kod != 200:
                continue
            k.update(durum="onaylandi", sabit_yayin=k["yayin"], eski_video_id=k.pop("video_id"), tasindi=True,
                     yt_kanal="yeni")
            for a in ("kapak_tamam", "kapak_deneme", "kapak_vazgec", "kapak_mola", "yayin"):
                k.pop(a, None)
            kaydet(k)
        else:
            k["yt_kanal"] = "eski"
            k.setdefault("yorum", "eski_kanal")          # yeni kanal adına eski kanalın videosuna yorum yazılmasın
            if not k.get("kapak_tamam"):
                k["kapak_vazgec"] = True
            json.dump(k, open(yol, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def yt_gizle():
    """25 Ara 2026: kuyrukta "yt_atla" işaretli, henüz yayına girmemiş planlı videoları hemen gizler (yayın işinin sırasını beklemeden).
    Kaydı yayın işi sonra kendisi günceller."""
    import datetime as dt
    import glob
    import yt_kuyruk as q
    K = {}
    for f in glob.glob(os.path.join(KOK, "kuyruk", "*.json")):
        k = json.load(open(f, encoding="utf-8"))
        if isinstance(k, dict) and "kanal" in k:
            K[k["id"]] = k
    q.yt_atlananlari_gizle(K, dt.datetime.now(q.TR))


def dil_duzelt():
    """26 Ara 2026: konuşma dili yanlış kalmış videoları (Türkçe kanalda en-US gibi) düzeltir; başka hiçbir şeye dokunmaz."""
    from yt_kuyruk import konusma_dili
    for kanal in KANALLAR:
        up = yt_get(kanal, "channels?part=contentDetails&mine=true")["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        idler, sayfa = [], ""
        while True:
            v = yt_get(kanal, f"playlistItems?part=contentDetails&maxResults=50&playlistId={up}{sayfa}")
            idler += [i["contentDetails"]["videoId"] for i in v.get("items", [])]
            if not v.get("nextPageToken"):
                break
            sayfa = "&pageToken=" + v["nextPageToken"]
        olmasi, say = konusma_dili(kanal), 0
        for i in range(0, len(idler), 50):
            for v in yt_get(kanal, "videos?part=snippet&id=" + ",".join(idler[i:i + 50])).get("items", []):
                sn = v["snippet"]
                if (sn.get("defaultAudioLanguage") or olmasi).split("-")[0] == olmasi:   # boşsa YouTube kendisi tanır, dokunma
                    continue
                say += 1
                print(kanal, v["id"], sn.get("defaultAudioLanguage"), "->", olmasi, "|", sn["title"][:50])
                if os.environ.get("YENI_BASLIK") == "uygula":
                    yeni = {a: sn[a] for a in ("title", "description", "categoryId", "tags", "defaultLanguage") if a in sn}
                    yt_post(kanal, "videos?part=snippet", {"id": v["id"], "snippet": {**yeni, "defaultAudioLanguage": olmasi}}, method="PUT")
        print(kanal, len(idler), "video,", say, "yanlış dil")


if __name__ == "__main__":
    {"dil_duzelt": dil_duzelt, "yt_gizle": yt_gizle, "denetle": denetle, "guncelle": guncelle, "listeler": listeler, "banner": banner,
     "facebook": facebook, "profil": profil, "esnaf_gizle": esnaf_gizle, "videolar": videolar, "turnuva_profil": turnuva_profil, "kasa_profil": kasa_profil, "kasa_foto_link": kasa_foto_link, "fikstur_paylas": fikstur_paylas, "yorum_dene": yorum_dene,
     "tanitim": tanitim, "eksikleri_tamamla": eksikleri_tamamla, "bakim": bakim, "fb_bakim": fb_bakim, "bozuk_baslik": bozuk_baslik, "canli_durum": canli_durum,
     "kasakurgu_gecis": kasakurgu_gecis, "kasakurgu_fb_web": kasakurgu_fb_web, "baslik_yaz": baslik_yaz, "kardes_kanallar": kardes_kanallar}[sys.argv[1]]()
