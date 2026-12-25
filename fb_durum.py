"""Facebook sayfalarını okur (yalnız okuma): gönderiler, tekrarlar, izlenme. Çıktı: rapor/fb_durum.json

24 Ara 2026: "Dukkan TV Yayin" Meta uygulaması Canlı moda alınınca eski paylaşımlar da herkese açıldı;
bu komut sayfaların durumunu ve tekrar eden paylaşımları gösterir. Kullanım: python3 fb_durum.py
"""
import datetime as dt
import json
import os
import re
from collections import defaultdict

from ig_ortak import API, ig_hesap
from yt_ortak import KOK, istek

KANALLAR = ["dukkantv", "dramabite", "kasakurgu", "gizlitarih", "ilturnuva", "historymaps", "ringout"]


def hepsi(url, azami=6):
    sonuc, sayfa = [], 0
    while url and sayfa < azami:
        kod, _, v = istek(url)
        if kod != 200:
            return sonuc, f"{kod} {str(v)[:200]}"
        sonuc += v.get("data", [])
        url = (v.get("paging") or {}).get("next")
        sayfa += 1
    return sonuc, None


def anahtar(metin):
    m = re.sub(r"[^\wçğıöşüâîû ]", " ", (metin or "").lower())
    return " ".join(m.split())[:60]


def main():
    cikti = {"zaman": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "sayfalar": {}}
    for kanal in KANALLAR:
        try:
            h = ig_hesap(kanal)
        except Exception as e:
            print(kanal, "anahtar okunamadı", str(e)[:80]); continue
        pid = h and (h.get("sayfa_id") or h.get("page_id"))
        if not pid:
            print(kanal, "Facebook sayfası yok"); continue
        tok = h["token"]
        _, _, p = istek(f"{API}/{pid}?fields=name,followers_count,fan_count&access_token={tok}")
        gonderi, hata = hepsi(f"{API}/{pid}/posts?fields=id,message,created_time,permalink_url,is_published,is_hidden,"
                              f"status_type,application%7Bname%7D,privacy&limit=100&access_token={tok}")
        reels, hata2 = hepsi(f"{API}/{pid}/video_reels?fields=id,description,created_time,permalink_url,views,post_id"
                             f"&limit=100&access_token={tok}")
        gruplar = defaultdict(list)
        for g in gonderi:
            if g.get("message"):
                gruplar[anahtar(g["message"])].append(g)
        tekrar = {k: [(x["id"], x["created_time"][:16], (x.get("application") or {}).get("name")) for x in v]
                  for k, v in gruplar.items() if len(v) > 1 and k}
        uygulama = defaultdict(int)
        for g in gonderi:
            uygulama[(g.get("application") or {}).get("name") or "elle"] += 1
        cikti["sayfalar"][kanal] = {"ad": (p or {}).get("name"), "takipci": (p or {}).get("followers_count"),
                                    "sayfa_id": pid, "gonderi": gonderi, "reels": reels, "tekrar": tekrar,
                                    "uygulama": dict(uygulama), "hata": hata, "hata_reels": hata2}
        izl = [r.get("views") or 0 for r in reels]
        print(f"{kanal}: {(p or {}).get('name')} | takipçi {(p or {}).get('followers_count')} | gönderi {len(gonderi)} "
              f"{dict(uygulama)} | reels {len(reels)} izlenme toplam {sum(izl)} | tekrar grubu {len(tekrar)} | {hata or ''} {hata2 or ''}")
    os.makedirs(os.path.join(KOK, "rapor"), exist_ok=True)
    json.dump(cikti, open(os.path.join(KOK, "rapor", "fb_durum.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def satis_linki_temizle():
    """Levent (14 Kas 2026): satış linkleri her yerden kalksın. 13 Kasım'daki 6 eski Facebook paylaşımında kalmıştı;
    yalnız "🛒 Dijital ürünlerimiz" satırını siler, metnin gerisine dokunmaz."""
    import sys
    d = json.load(open(os.path.join(KOK, "rapor", "fb_durum.json"), encoding="utf-8"))
    kalan = 0
    for kanal, s in d["sayfalar"].items():
        tok = ig_hesap(kanal)["token"]
        for g in s["gonderi"]:
            m = g.get("message") or ""
            if "🛒" not in m:
                continue
            yeni = re.sub(r"\n{3,}", "\n\n", "\n".join(x for x in m.split("\n") if "🛒" not in x)).strip()
            kod, _, v = istek(f"{API}/{g['id']}", veri={"message": yeni, "access_token": tok})
            print(kanal, g["id"], "tamam" if kod == 200 else f"HATA {kod} {str(v)[:200]}")
            if kod != 200:   # Reels gönderisi: açıklama video nesnesinde
                r = next((x for x in s["reels"] if x.get("post_id") and str(x["post_id"]) in g["id"]
                          or anahtar(x.get("description")) == anahtar(m)), None)
                if r:
                    kod, _, v = istek(f"{API}/{r['id']}", veri={"description": yeni, "access_token": tok})
                    print("   reels", r["id"], "tamam" if kod == 200 else f"HATA {kod} {str(v)[:200]}")
            kalan += kod != 200
    sys.exit(1 if kalan else 0)


def yazma_dene():
    """Paylaşım izinleri çalışıyor mu? Facebook'ta yayınlanmamış (gizli) bir gönderi açıp hemen siler; Instagram'da
    yayınlanmayan bir resim taslağı (container) açar, yayınlamaz (24 saatte kendiliğinden silinir)."""
    import sys
    resim = "https://raw.githubusercontent.com/dukkantv/reklam-fabrikasi/main/canli/yayin-kapak.jpg"
    hatali = 0
    for kanal in KANALLAR:
        h = ig_hesap(kanal)
        if not h:
            continue
        tok, pid = h["token"], h.get("sayfa_id") or h.get("page_id")
        kod, _, v = istek(f"{API}/{pid}/feed", veri={"message": "deneme", "published": "false", "access_token": tok})
        fb = "tamam" if kod == 200 else f"HATA {kod} {str(v)[:160]}"
        if kod == 200:
            k2, _, v2 = istek(f"{API}/{v['id']}?access_token={tok}", method="DELETE")
            fb += "" if k2 == 200 else f" (silinemedi {k2} {str(v2)[:100]})"
        kod2, _, v = istek(f"{API}/{h['ig_id']}/media", veri={"image_url": resim, "caption": "deneme", "access_token": tok})
        ig = "tamam" if kod2 == 200 and "id" in v else f"HATA {kod2} {str(v)[:160]}"
        hatali += (kod != 200) + (kod2 != 200)
        print(f"{kanal}: Facebook yazma {fb} | Instagram yazma {ig}")
    sys.exit(1 if hatali else 0)


def gizle(idler):
    """25 Ara 2026: düzeltilmiş kopyası yayınlanan eski videoyu sayfada gizler (SİLMEZ; Meta Business Suite'ten geri açılır).
    Yalnız kuyruk kaydında "yerine_gecti"/"yerine_gecen" olan videolara dokunur. Kullanım: fb_durum.py gizle <fb_id,fb_id>"""
    import glob
    import sys
    K = {}
    for f in glob.glob(os.path.join(KOK, "kuyruk", "*.json")) + glob.glob(os.path.join(KOK, "kuyruk", "arsiv", "*.json")):
        k = json.load(open(f, encoding="utf-8"))
        if isinstance(k, dict) and k.get("fb_id"):
            K[str(k["fb_id"])] = k
    kalan = 0
    for i in idler:
        k = K.get(i)
        if not k or not (k.get("yerine_gecti") or k.get("yerine_gecen")):
            print(i, "kuyrukta yerine yenisi konmuş bir video değil, dokunulmadı"); kalan += 1; continue
        h = ig_hesap(k["kanal"]); tok, pid = h["token"], h.get("sayfa_id") or h.get("page_id")
        _, _, v = istek(f"{API}/{i}?fields=id,post_id,permalink_url,published,created_time,length&access_token={tok}")
        print(k["id"], json.dumps(v, ensure_ascii=False)[:400])
        import time
        post = str((v or {}).get("post_id") or ""); g = post if "_" in post else f"{pid}_{post or i}"; son = int(time.time()) + 660
        oldu = False      # Sayfanın kendi gönderisi "is_hidden" ile gizlenemiyor (hata 100); süresi doldurulur, olmazsa yayından kaldırılır
        for ad_, veri in (("süresini şimdi bitir", {"expire_now": "true"}),
                          ("süre koy", {"expiration": json.dumps({"time": son, "type": "expire_only"})}),
                          ("süre koy (büyük harf)", {"expiration": json.dumps({"time": son, "type": "EXPIRE_ONLY"})}),
                          ("yayından kaldır", {"published": "false"})):
            kod, _, c = istek(f"{API}/{i}", veri=dict(veri, access_token=tok))
            print(f"   {ad_}:", kod, str(c)[:200])
            if kod == 200:
                oldu = True; break
        if not oldu:
            kod, _, c = istek(f"{API}/{g}", veri={"is_published": "false", "access_token": tok})
            print("   gönderiyi yayından kaldır:", kod, str(c)[:200]); oldu = kod == 200
        _, _, v = istek(f"{API}/{i}?fields=id,published,status,permalink_url&access_token={tok}")
        _, _, w = istek(f"{API}/{g}?fields=id,is_hidden,is_published,is_expired&access_token={tok}")
        print("   son durum:", json.dumps(v, ensure_ascii=False)[:300], json.dumps(w, ensure_ascii=False)[:300])
        kalan += not oldu
    sys.exit(1 if kalan else 0)


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["yaz_dene"]:
        yazma_dene()
    elif sys.argv[1:] == ["temizle"]:
        satis_linki_temizle()
    elif sys.argv[1:2] == ["gizle"]:
        gizle([x for x in sys.argv[2].replace(" ", ",").split(",") if x])
    else:
        main()
